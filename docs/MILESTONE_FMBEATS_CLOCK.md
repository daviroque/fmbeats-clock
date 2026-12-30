# FMBEATS CLOCK — Minimal Master Clock Appliance

**Product-definition milestone · 2026-12-30**

**Status:** product definition agreed; first ALSA-backed implementation slice and automated fake-backend tests now exist. Raspberry Pi 3 and physical MIDI validation remain pending. See [implementation status](IMPLEMENTATION_STATUS.md).

This document establishes the current product baseline for FMBEATS CLOCK. It supersedes the earlier 0.1 and 0.2 milestone documents as the active definition of the project. Their Git history remains available.

## 1. Product identity

FMBEATS CLOCK is a minimal, standalone derivative of RaspiMIDIHub. It retains useful appliance foundations and upgradeability while removing the general-purpose plugin environment and features not required by a dedicated master clock.

The product should feel like a purpose-built instrument: power it on, access its local interface, set a tempo and operate the transport. The user should not need to manage Linux, plugins or MIDI routing to use the clock.

## 2. Hardware target

- Mandatory platform: Raspberry Pi 3 Model B / B+.
- Operating system baseline: Raspberry Pi OS Lite 64-bit (ARM64), subject to package and hardware validation.
- Four USB MIDI output ports are the design target.
- A reliable, externally powered USB hub is recommended.
- Wired USB MIDI is the initial output path.
- Clock operation must not depend on a browser, touchscreen, internet connection or remote computer.

The four-output target is a design requirement, not a claim of completed testing. The current implementation caps ALSA output ports, not grouped physical devices with multiple ports.

## 3. Operator interface — intentionally minimal

The entire operator UI is one screen and must not grow into a settings dashboard.

### Transport

- **PLAY:** start MIDI Clock and send MIDI Start (FA).
- **PAUSE:** suspend clock output and send MIDI Stop (FC); resuming sends MIDI Continue (FB).
- **STOP:** stop clock output and send MIDI Stop (FC). A subsequent PLAY sends Start.
- **PANIC:** stop clock, send MIDI Stop, then send CC120 (All Sound Off), CC121 (Reset All Controllers) and CC123 (All Notes Off) on MIDI channels 1–16 to every currently available output.

Pause/Continue and Stop/Start behavior must be verified with target devices. MIDI Clock itself has no song-position state; device-specific behavior may differ.

### Tempo

- One global BPM value shared by every output.
- Supported range: 30–300 BPM.
- Large, clear BPM display.
- Two controls: BPM down and BPM up, normally one BPM per press.
- Numeric BPM entry is optional, locked by default and explicitly unlocked when needed.
- Tempo changes while running cancel stale scheduled events and safely re-anchor the clock.

### Device status

Show connected USB MIDI outputs and meaningful connection/error state. Device status must not turn the interface into a routing matrix or plugin manager.

## 4. Clock and USB behavior

- Standard MIDI Clock at 24 pulses per quarter note (24 PPQN).
- One global tempo and transport for all outputs.
- Up to four USB MIDI output ports are the target.
- A device disconnect must not interrupt clock delivery to remaining devices.
- Reconnected devices should be rediscovered without restarting the appliance.
- Clock service must remain independent of UI refreshes and browser connections.
- Clock must remain stopped after system boot until PLAY is pressed.

The first implementation uses ALSA sequencer queue scheduling with timestamped events and a Python look-ahead refill worker. Physical timing and jitter remain unvalidated.

## 5. What is inherited from RaspiMIDIHub

Preserve or adapt useful appliance foundations:
- Raspberry Pi OS bootstrap and first-boot configuration, after review.
- Local network / Wi-Fi access-point setup.
- USB MIDI discovery and hot-plug handling.
- systemd service lifecycle and automatic startup.
- Packaging, installation and upgrade mechanisms.
- Recovery and maintenance mechanisms compatible with Pi 3.

These are foundations to adapt and validate, not permission to copy the entire upstream system unchanged. Preserve GPL-3.0 obligations and source attribution.

## 6. What is deliberately removed

- General-purpose plugin system and plugin UI.
- Sequencer and pattern playback.
- MIDI routing matrix and user-configurable patching.
- Bluetooth MIDI.
- Per-channel swing and note processing.
- Synthesizer, mixer and sound-generation functions.
- Firmware flashing in the initial clock appliance.

Future firmware-management or other device utilities may be considered as isolated upgradeable modules. They must not complicate the clock UI or compromise timing.

## 7. Upgradeability

Minimal does not mean frozen. FMBEATS CLOCK should retain a maintainable package and system-upgrade path. Future additions must be optional, isolated and compatible with the Pi 3 baseline. A future module must not block or destabilize the clock engine.

## 8. Implementation sequence

1. [Implemented in first slice] Extract a minimal ALSA scheduled-clock approach without the plugin host.
2. [Implemented in first slice] Build a standalone clock engine with a testable backend boundary.
3. [Implemented in first slice] Implement Play, Pause, Stop, Panic and live BPM changes; verify state logic with fake-backend tests.
4. [Partially implemented] Discover and connect up to four ALSA output ports with periodic polling and prime newly connected outputs; physical hot-plug validation and multi-port device grouping remain open.
5. [Implemented in first slice] Build the single-screen minimal UI.
6. [Pending] Adapt RaspiMIDIHub appliance boot, networking, packaging and upgrade foundations.
7. [Pending] Produce a reproducible Raspberry Pi 3 installation/image only after the package path works.
8. [Pending] Validate on physical Pi 3 hardware with four USB MIDI outputs and the intended powered hub.

## 9. Release and validation gate

Do not describe the product as a finished appliance or Pi 3 validated until tests pass on a physical Raspberry Pi 3.

At minimum, verify:
- 30, 60, 120 and 300 BPM.
- 24 PPQN and measured timing/jitter.
- Play, Pause/Continue, Stop/Start and Panic behavior on target devices.
- Four simultaneous USB MIDI outputs.
- Hot-plug and reconnection without interrupting other outputs.
- Clock operation with browser closed and without internet.
- Reboot with clock stopped until Play.
- CPU and memory use during sustained operation.
- Installation, upgrade and recovery from a clean SD card.

## 10. Definition of done for this product milestone

This milestone defines the product. It does not mean implementation or hardware validation is complete. Engineering completion is governed by the tests and release gate above.
