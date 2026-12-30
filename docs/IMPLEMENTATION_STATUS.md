# FMBEATS CLOCK — implementation status

## First implementation slice

The repository now contains:
- A standalone ALSA sequencer backend using `ctypes` and system `libasound`.
- A kernel-queued, timestamped MIDI Clock scheduler at 24 PPQN with a 500 ms look-ahead refill window.
- One global BPM from 30 to 300, with live queue cancellation and re-anchoring.
- PLAY (MIDI Start), PAUSE (send MIDI Stop and suspend clock; resume with MIDI Continue), STOP (MIDI Stop), and PANIC (Stop plus CC120/121/123 on all 16 channels).
- Automatic ALSA output discovery and connection, limited to four output ports, with periodic hot-plug scanning.
- A single-screen UI with BPM down/up, locked-by-default numeric entry, transport controls and device status.
- A backend boundary and automated fake-backend tests.

## What has actually been verified

Python bytecode compilation and eight automated unit tests passed in the development environment. The suite covers the clock-engine state machine, BPM validation, transport semantics, panic invocation, live tempo re-anchoring, worker-generation protection and the 64-byte ALSA event structure layout. The UI JavaScript also passed a syntax check.

These checks do **not** prove that ALSA scheduling works on Raspberry Pi 3 or that four physical USB devices receive stable clock. This environment does not expose `/dev/snd/seq`; an attempt to open the ALSA sequencer failed with ENOENT. No physical MIDI output test has been performed.

## Known limitations

- Four is currently a limit on discovered ALSA output ports, not smart grouping of multi-port physical devices.
- A device hot-plugged while transport is running or paused receives a device-specific MIDI Start without restarting the already connected devices; on resume from Pause, the global Continue is sent. This path is covered by a fake-backend test, but still needs physical-device validation.
- USB discovery uses polling every two seconds, not ALSA announce-event subscription.
- The local HTTP API binds to all interfaces and has no authentication. Keep it on a trusted private LAN; do not expose it to the internet.
- The installer is a development convenience, not a signed package or bootable image. It has not been tested on Pi OS or Pi 3.
- ALSA Start/Continue/Stop semantics and Panic delivery still need tests against the target FM-1 devices.

## Next engineering gate

Run the backend on a clean Raspberry Pi 3 Model B/B+ installation, confirm ALSA client/port discovery, test two FM-1 devices and then four USB MIDI outputs, measure jitter at 30/60/120/300 BPM, and resolve hot-plug transport priming before calling this implementation hardware-ready.
