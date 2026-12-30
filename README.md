# FMBEATS CLOCK

**A dedicated MIDI master-clock appliance for Raspberry Pi 3.**

FMBEATS CLOCK is a deliberately minimal derivative of the RaspiMIDIHub appliance. It preserves the useful system foundations—device discovery, local access, service management, installation and upgrade paths—while removing the general-purpose plugin environment and unrelated MIDI features.

Its job is simple: provide a stable global MIDI Clock to up to four USB MIDI devices connected to a Raspberry Pi 3.

## Product definition

The official product baseline is documented in [FMBEATS CLOCK — Minimal Master Clock Appliance](docs/MILESTONE_FMBEATS_CLOCK.md).

The operator interface contains only:
- **PLAY** — start clock and send MIDI Start.
- **PAUSE** — pause clock and allow MIDI Continue on resume.
- **STOP** — stop transport; the next PLAY starts from the beginning.
- **PANIC** — stop clock and send emergency all-channel messages to connected outputs.
- **BPM − / +** — change tempo using buttons.
- **BPM entry unlock** — optional, locked by default, for typing a tempo when explicitly enabled.

The tempo is global, from 30 to 300 BPM, and the clock uses standard MIDI Clock at 24 PPQN. Four USB MIDI outputs are the design target.

## Appliance principles

- Raspberry Pi 3 Model B / B+ is a mandatory platform target.
- Clock generation must run independently of the browser and touchscreen.
- The clock remains stopped after boot.
- USB MIDI devices are discovered and reconnected automatically.
- A powered USB hub is recommended for four devices.
- Existing RaspiMIDIHub appliance foundations should be reused where appropriate, without carrying over its plugin system.
- Upgrades remain possible; the minimal interface must not prevent future isolated system improvements.

## Current implementation status

This repository is a development foundation, **not yet a validated or installable appliance**. The current Python prototype and installer are not approved as the final timing or installation architecture. ALSA scheduled-clock implementation, four-device behavior, the minimal UI, packaging and Raspberry Pi 3 hardware validation remain work items.

No claim is made that timing precision, Pause/Continue behavior, USB hot-plug, Wi-Fi setup, upgrades or a bootable image have been validated on physical hardware.

## Project lineage

FMBEATS CLOCK is an independent derivative project informed by [RaspiMIDIHub](https://github.com/wamdam/raspimidihub). The upstream project remains separate and unchanged. See [provenance and credits](docs/PROVENANCE_AND_CREDITS.md).

## License

GPL-3.0-only. See [LICENSE](LICENSE).
