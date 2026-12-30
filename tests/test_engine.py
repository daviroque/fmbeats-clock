import time
import unittest
from fmbeats_clock.engine import ClockEngine
from fmbeats_clock.alsa_backend import EVENT_START, EVENT_CONTINUE, EVENT_STOP

class FakeBackend:
    def __init__(self):
        self.events, self.ticks = [], []
        self.cancel_count, self.closed = 0, False
        self.primed = []
    def discover(self): return ["FM-1 A", "FM-1 B"]
    def send_transport(self, event_type): self.events.append(event_type)
    def send_transport_to(self, name, event_type): self.primed.append((name, event_type))
    def schedule_clock(self, when): self.ticks.append(when)
    def cancel_clock(self): self.cancel_count += 1
    def send_panic(self): self.events.append("PANIC")
    def close(self): self.closed = True

class ClockEngineTests(unittest.TestCase):
    def setUp(self):
        self.backend = FakeBackend()
        self.engine = ClockEngine(self.backend)
    def tearDown(self): self.engine.close()

    def test_starts_stopped_and_reports_four_output_limit(self):
        status = self.engine.status()
        self.assertFalse(status["running"])
        self.assertEqual(status["outputs"], ["FM-1 A", "FM-1 B"])
        self.assertEqual(status["output_limit"], 4)

    def test_bpm_range(self):
        self.assertEqual(self.engine.set_bpm(137), 137)
        for value in (29, 301, "bad"):
            with self.assertRaises((ValueError, TypeError)):
                self.engine.set_bpm(value)

    def test_play_pause_continue_stop(self):
        self.engine.start()
        self.assertEqual(self.backend.events[-1], EVENT_START)
        time.sleep(0.08)
        self.assertTrue(self.backend.ticks)
        self.engine.pause()
        self.assertTrue(self.engine.status()["paused"])
        self.assertEqual(self.backend.events[-1], EVENT_STOP)
        self.engine.start()
        self.assertEqual(self.backend.events[-1], EVENT_CONTINUE)
        self.engine.stop()
        self.assertEqual(self.backend.events[-1], EVENT_STOP)
        self.assertEqual(self.engine.status()["transport"], "stopped")

    def test_panic_stops_and_sends_panic(self):
        self.engine.start()
        self.engine.panic()
        self.assertEqual(self.backend.events[-2:], [EVENT_STOP, "PANIC"])
        self.assertFalse(self.engine.status()["running"])

    def test_hotplugged_output_is_primed_without_restarting_others(self):
        self.engine.start()
        self.backend.discover = lambda: ["FM-1 A", "FM-1 B", "New MIDI device"]
        self.engine.refresh_outputs()
        self.assertEqual(self.backend.primed, [("New MIDI device", EVENT_START)])
        self.assertTrue(self.engine.status()["running"])

    def test_live_bpm_reanchors_clock(self):
        self.engine.start()
        time.sleep(0.06)
        before = self.backend.cancel_count
        self.engine.set_bpm(90)
        self.assertGreater(self.backend.cancel_count, before)
        self.assertTrue(self.engine.status()["running"])

    def test_repeated_transport_invalidates_old_clock_worker(self):
        self.engine.start()
        old_generation = self.engine._clock_generation
        self.engine.stop()
        self.engine.start()
        self.assertGreater(self.engine._clock_generation, old_generation + 1)
        self.assertTrue(self.engine.status()["running"])

if __name__ == "__main__":
    unittest.main()
