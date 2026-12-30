# Architecture

## Product baseline

The authoritative product scope is [FMBEATS CLOCK — Minimal Master Clock Appliance](MILESTONE_FMBEATS_CLOCK.md). This document describes the technical architecture needed to deliver it.

FMBEATS CLOCK is a focused RaspiMIDIHub derivative: retain selected appliance foundations and upgradeability, remove the general-purpose plugin host and unrelated features.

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
              ALSA scheduled MIDI clock
                         |
                USB output manager
                 /    /    |    \
               USB1 USB2 USB3 USB4
```

The clock service must remain independent of the browser. Closing or disconnecting the UI must not stop, restart or alter the clock.

## Core components

1. **Clock engine:** global BPM, transport state, 24-PPQN clock and panic sequence.
2. **ALSA backend:** scheduled output, MIDI transport events and queue lifecycle.
3. **USB output manager:** discover up to four eligible output ports, handle hot-plug and isolate per-device errors.
4. **Control API:** validate explicit commands and expose current state.
5. **Minimal UI:** one screen with Play, Pause, Stop, Panic, BPM down/up, optional locked numeric entry and device status.
6. **Appliance layer:** boot, local network, systemd supervision, packaging, upgrades and recovery.

## Timing

The initial prototype uses a Python thread and `time.monotonic()` to emit ticks. It is not the final timing architecture. The preferred direction is ALSA sequencer queue scheduling, adapting the smallest necessary components from RaspiMIDIHub's clock scheduler rather than importing its plugin framework.

ALSA scheduling can reduce user-space scheduling jitter; it does not make the Pi a hard real-time system. Measure timing on the actual Raspberry Pi 3 and across all four USB outputs.

## Transport

- PLAY sends MIDI Start and begins clock output.
- PAUSE suspends clock output and uses MIDI Continue when resumed.
- STOP sends MIDI Stop and returns the transport to its stopped state; a later PLAY starts again.
- PANIC stops clock and sends Stop plus CC120, CC121 and CC123 on all 16 MIDI channels to each available output.

MIDI Clock does not carry song position. Resume behavior is therefore device-dependent and must be tested with the target FM-1 units and other intended devices. Do not promise universal position-preserving pause.

## Tempo

One global tempo, 30–300 BPM, is distributed to every connected output. The main interface changes tempo through increment/decrement buttons. Direct numeric entry is an optional feature locked by default.

Live tempo changes must update scheduling safely without spawning duplicate clock workers or leaving stale queued events.

## USB lifecycle

- Enumerate eligible ALSA MIDI output ports.
- Maintain up to four output connections.
- Detect removal and release stale handles.
- Re-enumerate on device events or a bounded polling interval.
- A failure on one output must not block the other outputs.
- Panic should reach every currently available output.

## Appliance foundations inherited from RaspiMIDIHub

Reuse only the necessary and reviewed components for:
- first boot and base system setup;
- Wi-Fi access point and local UI access;
- USB MIDI discovery;
- systemd startup and supervision;
- Debian packaging and upgrade flow;
- recovery and maintenance.

Do not carry over the plugin host, sequencer, general MIDI routing, Bluetooth MIDI or unrelated application services. The upstream bootstrap and read-only filesystem setup must be adapted and tested rather than copied blindly.

## Raspberry Pi 3

Pi 3 Model B / B+ is mandatory. Baseline target is Raspberry Pi OS Lite 64-bit ARM. Keep runtime dependencies light and ARM64-compatible. No desktop environment, container runtime, GPU dependency or remote computer may be required for clock operation. See [PLATFORM_RASPBERRY_PI_3.md](PLATFORM_RASPBERRY_PI_3.md).

## Security

The local control API must be restricted to the appliance's trusted local network. Do not expose an unauthenticated control endpoint to the public internet. The network and update design must preserve a safe maintenance path.

## Explicitly out of scope

Plugin host, sequencing, routing matrix, Bluetooth MIDI, per-channel swing, note processing, sound generation and firmware flashing are not part of the initial product. Future utilities must be isolated and must not affect clock reliability.
