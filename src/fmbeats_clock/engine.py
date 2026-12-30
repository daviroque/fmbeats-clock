"""Transport and tempo state machine for the FMBEATS master clock."""
from __future__ import annotations
import threading
import time
from typing import Protocol
from .alsa_backend import AlsaQueueBackend, EVENT_CONTINUE, EVENT_START, EVENT_STOP

class ClockBackend(Protocol):
    def discover(self) -> list[str]: ...
    def send_transport(self, event_type: int) -> None: ...
    def send_transport_to(self, name: str, event_type: int) -> None: ...
    def schedule_clock(self, target_monotonic: float) -> None: ...
    def cancel_clock(self) -> None: ...
    def send_panic(self) -> None: ...
    def close(self) -> None: ...

class ClockEngine:
    MIN_BPM, MAX_BPM, PPQN = 30, 300, 24
    LOOKAHEAD_SECONDS, REFILL_SECONDS, DEVICE_SCAN_SECONDS = 0.5, 0.05, 2.0

    def __init__(self, backend: ClockBackend | None = None, bpm: float = 120):
        self._backend = backend or AlsaQueueBackend(max_outputs=4)
        self._lock = threading.RLock()
        self._bpm = self._validate_bpm(bpm)
        self._running = self._paused = self._closed = False
        self._last_error: str | None = None
        self._outputs: list[str] = []
        self._clock_thread: threading.Thread | None = None
        self._clock_wake, self._scan_stop = threading.Event(), threading.Event()
        self._scan_thread: threading.Thread | None = None
        self._schedule_revision = self._clock_generation = 0
        self.refresh_outputs()
        self._scan_thread = threading.Thread(target=self._device_scan_loop,
            name="fmbeats-usb-scan", daemon=True)
        self._scan_thread.start()

    @classmethod
    def _validate_bpm(cls, value) -> float:
        bpm = float(value)
        if not cls.MIN_BPM <= bpm <= cls.MAX_BPM:
            raise ValueError(f"BPM must be between {cls.MIN_BPM} and {cls.MAX_BPM}")
        return bpm

    def _ensure_open(self):
        if self._closed: raise RuntimeError("Clock engine is closed")

    def set_bpm(self, value) -> float:
        bpm = self._validate_bpm(value)
        with self._lock:
            self._ensure_open()
            if bpm == self._bpm: return bpm
            self._bpm = bpm
            if self._running:
                self._backend.cancel_clock()
                self._next_tick = time.monotonic() + 0.02
                self._schedule_revision += 1
                self._clock_wake.set()
        return bpm

    def refresh_outputs(self) -> list[str]:
        try:
            outputs = self._backend.discover()
            with self._lock:
                newly_connected = [name for name in outputs if name not in self._outputs]
                active = self._running or self._paused
                self._outputs = list(outputs)
                self._last_error = None
            if active:
                for name in newly_connected:
                    try:
                        self._backend.send_transport_to(name, EVENT_START)
                    except Exception as exc:
                        with self._lock:
                            self._last_error = f"Could not prime {name}: {exc}"
            return list(outputs)
        except Exception as exc:
            with self._lock:
                self._last_error = f"USB MIDI discovery failed: {exc}"
                return list(self._outputs)

    def _device_scan_loop(self):
        while not self._scan_stop.wait(self.DEVICE_SCAN_SECONDS):
            self.refresh_outputs()

    def start(self):
        self.refresh_outputs()
        with self._lock:
            self._ensure_open()
            if self._running: return
            self._backend.send_transport(EVENT_CONTINUE if self._paused else EVENT_START)
            self._paused = False
            self._running = True
            self._next_tick = time.monotonic() + 0.02
            self._clock_wake.clear()
            self._clock_generation += 1
            generation = self._clock_generation
            self._clock_thread = threading.Thread(target=self._clock_loop, args=(generation,),
                name="fmbeats-clock-refill", daemon=True)
            self._clock_thread.start()

    def pause(self):
        with self._lock:
            self._ensure_open()
            if not self._running: return
            self._running, self._paused = False, True
            self._clock_generation += 1
            self._backend.cancel_clock()
            self._backend.send_transport(EVENT_STOP)
            self._clock_wake.set()
            thread, self._clock_thread = self._clock_thread, None
        if thread and thread is not threading.current_thread(): thread.join(timeout=1.0)

    def stop(self):
        with self._lock:
            if self._closed: return
            was_active = self._running or self._paused
            self._running = self._paused = False
            self._clock_generation += 1
            self._backend.cancel_clock()
            self._clock_wake.set()
            thread, self._clock_thread = self._clock_thread, None
            if was_active: self._backend.send_transport(EVENT_STOP)
        if thread and thread is not threading.current_thread(): thread.join(timeout=1.0)

    def panic(self):
        with self._lock:
            self._ensure_open()
            self._running = self._paused = False
            self._clock_generation += 1
            self._backend.cancel_clock()
            self._clock_wake.set()
            thread, self._clock_thread = self._clock_thread, None
            self._backend.send_transport(EVENT_STOP)
            self._backend.send_panic()
        if thread and thread is not threading.current_thread(): thread.join(timeout=1.0)

    def _clock_loop(self, generation: int):
        next_tick, revision = self._next_tick, self._schedule_revision
        while True:
            with self._lock:
                if not self._running or self._closed or generation != self._clock_generation: return
                if revision != self._schedule_revision:
                    revision, next_tick = self._schedule_revision, self._next_tick
                now = time.monotonic()
                if next_tick < now: next_tick = now + 0.01
                try:
                    interval = 60.0 / (self._bpm * self.PPQN)
                    horizon = now + self.LOOKAHEAD_SECONDS
                    while next_tick < horizon:
                        self._backend.schedule_clock(next_tick)
                        next_tick += interval
                    self._last_error = None
                except Exception as exc:
                    self._last_error = f"Clock scheduling failed: {exc}"
                    self._running = self._paused = False
                    try:
                        self._backend.cancel_clock()
                        self._backend.send_transport(EVENT_STOP)
                    except Exception: pass
                    return
                self._next_tick = next_tick
                self._clock_wake.clear()
            self._clock_wake.wait(self.REFILL_SECONDS)

    def status(self) -> dict:
        with self._lock:
            return {"bpm": self._bpm, "running": self._running, "paused": self._paused,
                "transport": "running" if self._running else "paused" if self._paused else "stopped",
                "outputs": list(self._outputs), "output_limit": 4,
                "ppqn": self.PPQN, "error": self._last_error}

    def close(self):
        self.stop()
        with self._lock:
            if self._closed: return
            self._closed = True
        self._scan_stop.set()
        if self._scan_thread and self._scan_thread is not threading.current_thread():
            self._scan_thread.join(timeout=1.0)
        self._backend.close()
