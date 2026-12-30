# Architecture

## Runtime structure

```text
                 Local minimal UI
     Play · Pause · Stop · Panic · BPM − / +
                         |
                   Control API
                         |
              FMBEATS clock service
             transport · tempo · panic
                         |
             ALSA sequencer queue
             timestamped 24-PPQN events
                         |
               USB output manager
                 /    /    |    \
               USB1 USB2 USB3 USB4
```

The clock service is independent of the browser. Closing or disconnecting the UI must not stop, restart or alter the clock.

## Core components

1. **Clock engine:** global BPM, transport state, clock refill scheduling and panic sequence.
2. **ALSA backend:** minimal `ctypes` bindings to system `libasound`, one ALSA sequencer client, output port and queue.
3. **USB output manager:** discover eligible ALSA output ports, connect up to four and periodically scan for hot-plug.
4. **Control API:** validate explicit commands and expose current state.
5. **Minimal UI:** one screen with Play, Pause, Stop, Panic, BPM down/up, optional locked numeric entry and device status.
6. **Appliance layer:** boot, local network, systemd supervision, packaging, upgrades and recovery. These are not yet a complete appliance implementation.

## Timing

The engine pre-schedules clock events 500 ms ahead on an ALSA real-time queue. A small Python worker refills that queue every 50 ms. ALSA dispatches timestamped events; Python is not responsible for waking at every 24-PPQN tick.

This follows the scheduled-clock approach in RaspiMIDIHub's `ScheduledClockGenerator` and `PluginAlsaClient`, without importing the plugin host. ALSA scheduling does not make Linux hard real-time. Measure jitter on a physical Pi 3 across all four USB outputs.

The queue time base is anchored to `time.monotonic()` immediately after queue start. Clock events use absolute real-time timestamps relative to that queue epoch and a dedicated tag so pending clock events can be cancelled on Pause, Stop, Panic or BPM changes.

## Transport

- PLAY sends MIDI Start and begins scheduling clock.
- PAUSE cancels pending clock events without sending MIDI Stop; resume sends MIDI Continue.
- STOP cancels pending clock, sends MIDI Stop and clears paused state; later PLAY sends MIDI Start.
- PANIC cancels pending clock, sends MIDI Stop and sends CC120, CC121 and CC123 on all 16 channels.

MIDI Clock has no song-position state. Resume behavior is device-dependent and must be tested with the target FM-1 units.

## Tempo

One global tempo, 30–300 BPM, is distributed to every connected output. Main UI changes tempo with increment/decrement buttons. Direct numeric entry is optional and locked by default. A tempo change cancels the old look-ahead burst and re-anchors scheduling without creating a second worker.

## USB lifecycle

- Enumerate ALSA ports that accept subscriptions from external output ports.
- Connect at most four output ports.
- Periodically rescan for disconnects and newly connected ports.
- Remove stale subscriptions and connect newly discovered ports.
- A failed discovery must not crash the HTTP service.

A device connected while running or paused receives a device-specific Start so it can join the clock without restarting already connected devices; when paused, the global Continue follows on resume. This is covered by a fake-backend test but not yet physical hardware validation. Discovery is polling-based (two seconds), not announce-event-driven. The four-port cap is a port cap, not physical-device grouping for multi-port devices.

## Raspberry Pi 3

Pi 3 Model B / B+ is mandatory. Baseline target is Raspberry Pi OS Lite 64-bit ARM. Runtime dependencies are Python standard library and system `libasound`. No desktop environment, container runtime, GPU dependency or remote computer is required for clock operation. See [PLATFORM_RASPBERRY_PI_3.md](PLATFORM_RASPBERRY_PI_3.md).

## Security

The current local control API binds to all interfaces and has no authentication. Keep it on a trusted private LAN; do not expose it to the public internet. A hardened appliance network/AP configuration is future work.

## Explicitly out of scope

Plugin host, sequencing, routing matrix, Bluetooth MIDI, per-channel swing, note processing, sound generation and firmware flashing are not part of the initial product. Future utilities must be isolated and must not affect clock reliability.
