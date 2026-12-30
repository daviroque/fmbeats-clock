# Raspberry Pi 3 platform requirement

**Raspberry Pi 3 is mandatory. It is not an optional compatibility target.**

## Baseline

- Raspberry Pi 3 Model B / B+.
- Raspberry Pi OS Lite 64-bit (ARM64 / aarch64), subject to validation against the selected release.
- 1 GB RAM on the B/B+ baseline.
- Up to four USB MIDI devices, with an externally powered USB hub recommended.
- Headless operation; no desktop environment.
- Wired USB MIDI for the initial product.

Pi 3 Model A+ compatibility may be maintained where practical, but must not be claimed as validated without separate testing.

## Software constraints

- Use lightweight dependencies available for ARM64 and the selected Raspberry Pi OS release.
- No x86-only binaries, GPU acceleration, containers, desktop services or runtime Node requirement.
- Clock operation must not depend on browser, touchscreen, internet or remote computer.
- UI refresh and network state must not be part of the MIDI timing loop.
- Do not copy upstream CPU-affinity, governor or kernel assumptions without review.
- ALSA sequencer queue scheduling is preferred, but timing must be measured on real Pi 3 hardware.
- Defer read-only filesystem changes until ordinary boot, installation and upgrades are proven.

## Four-device requirement

Four simultaneous USB MIDI outputs are the product design target. Test with the intended powered USB hub and power supply. Confirm that disconnecting or reconnecting one device does not interrupt the other outputs.

## Validation matrix

| Target | Status |
|---|---|
| Pi 3 Model B | Mandatory; validation pending |
| Pi 3 Model B+ | Mandatory; validation pending |
| Pi 3 Model A+ | Compatibility desired; validation pending |
| Pi 4 / Pi 5 | Not a substitute for Pi 3 validation |

## Release gate

Do not claim Pi 3 compatibility until a clean installation and the complete clock/USB test plan pass on physical Pi 3 hardware. Record OS image, kernel, Python version, power supply, USB hub, connected devices, CPU/RAM and measured clock timing.
