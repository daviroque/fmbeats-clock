# FMBEATS CLOCK — Minimal Master Clock Appliance

**Product-definition milestone · 2026-12-30**

**Status:** scope and product direction agreed; implementation and hardware validation pending.

This document establishes the current product baseline for FMBEATS CLOCK. It supersedes the earlier 0.1 and 0.2 milestone documents as the active definition of the project. Those earlier files are removed from the current documentation tree; their Git history remains available.

## 1. Product identity

FMBEATS CLOCK is a minimal, standalone derivative of RaspiMIDIHub. It retains the useful appliance foundations and upgradeability of the upstream system, but removes the general-purpose plugin environment and all features not required by a dedicated master clock.

The product should feel like a purpose-built instrument: power it on, access its local interface, set a tempo and operate the transport. The user should not need to manage Linux, plugins or MIDI routing to use the clock.

## 2. Hardware target

- Mandatory platform: Raspberry Pi 3 Model B / B+.
- Operating system baseline: Raspberry Pi OS Lite 64-bit (ARM64), subject to package and hardware validation.
- Four USB MIDI devices connected to the Pi are the design target.
- A reliable, externally powered USB hub is recommended for four connected devices.
- Wired USB MIDI is the initial output path.
- The clock engine must operate without a browser, touchscreen, internet connection or remote computer.

The four-device target is a design requirement, not a claim of completed testing.

## 3. Operator interface — intentionally minimal

The entire operator UI is one screen. It must not grow into a settings dashboard.

### Transport

- **PLAY:** start MIDI Clock and send MIDI Start (FA).
- **PAUSE:** suspend clock output while preserving the paused transport state; resuming uses MIDI Continue (FB).
- **STOP:** stop clock output and send MIDI Stop (FC). A subsequent PLAY starts from the beginning.
- **PANIC:** stop clock output, send MIDI Stop, then send CC120 (All Sound Off), CC121 (Reset All Controllers) and CC123 (All Notes Off) on MIDI channels 1–16 to every currently available output.

Pause/Continue and Stop/Start behavior must be verified with the target devices. MIDI Clock itself has no song-position state; device-specific behavior may differ. The implementation must not claim universal resume-position behavior.

### Tempo

- One global BPM value shared by every output.
- Supported range: 30–300 BPM.
- Large, clear BPM display.
- Two controls: BPM down and BPM up. Tempo changes are made by pressing these buttons.
- Numeric BPM entry exists only as an optional locked feature. It is disabled by default and can be explicitly unlocked when direct entry is needed.
- Tempo changes while running must not create duplicate clocks, a long interruption or an uncontrolled timing jump.

### Device status

Show the connected USB MIDI outputs and meaningful connection/error state. Device status is informational; it must not turn the interface into a routing matrix or plugin manager.

## 4. Clock and USB behavior

- Standard MIDI Clock at 24 pulses per quarter note (24 PPQN).
- One global tempo and transport for all outputs.
- Up to four USB MIDI output devices are the target.
- A device disconnect must not interrupt clock delivery to the remaining devices.
- Reconnected devices should be rediscovered without restarting the appliance.
- The clock service must remain independent from UI refreshes and browser connections.
- Clock must remain stopped after system boot until PLAY is pressed.

ALSA sequencer queue scheduling is the preferred timing strategy, based on the relevant RaspiMIDIHub implementation. The smallest necessary scheduling components should be adapted; the full plugin host must not be imported merely to obtain the clock engine.

## 5. What is inherited from RaspiMIDIHub

Preserve or adapt the appliance foundations that are useful to this focused product:
- Raspberry Pi OS bootstrap and first-boot configuration, after review.
- Local network / Wi-Fi access-point setup.
- USB MIDI discovery and hot-plug handling.
- systemd service lifecycle and automatic startup.
- Packaging, installation and upgrade mechanisms.
- Recovery and maintenance mechanisms where they are compatible with the Pi 3 target.

These are foundations to adapt and validate, not permission to copy the entire upstream system unchanged. Preserve GPL-3.0 obligations and source attribution.

## 6. What is deliberately removed

- General-purpose plugin system and plugin UI.
- Sequencer and pattern playback.
- MIDI routing matrix and user-configurable patching.
- Bluetooth MIDI.
- Per-channel swing and note processing.
- Synthesizer, mixer and sound-generation functions.
- Firmware flashing in the initial clock appliance.

Future firmware-management or other device utilities may be considered as isolated upgradeable modules. They must not complicate the clock UI or compromise clock timing.

## 7. Upgradeability

Minimal does not mean frozen. FMBEATS CLOCK should retain a maintainable package and system-upgrade path. Future additions must be optional, isolated and compatible with the Pi 3 baseline. A future module must not be allowed to block or destabilize the clock engine.

## 8. Implementation sequence

1. Inspect and extract the smallest suitable ALSA scheduled-clock implementation from RaspiMIDIHub.
2. Build a standalone clock engine with a testable backend boundary.
3. Implement and test Play, Pause, Stop, Panic and live BPM changes.
4. Implement USB output discovery, reconnection and isolated per-device failure handling for four outputs.
5. Build the single-screen minimal UI.
6. Adapt the RaspiMIDIHub appliance boot, networking, packaging and upgrade foundations.
7. Produce a reproducible Raspberry Pi 3 installation/image only after the package path works.
8. Validate on physical Pi 3 hardware with four USB MIDI outputs and the intended powered hub.

## 9. Release and validation gate

The project must not be described as a finished appliance or Pi 3 validated until tests have been run and recorded on a physical Raspberry Pi 3.

At minimum, verify:
- 30, 60, 120 and 300 BPM.
- 24 PPQN and measured timing/jitter.
- Play, Pause/Continue, Stop/Start and Panic behavior on the target devices.
- Four simultaneous USB MIDI outputs.
- Hot-plug and reconnection without interrupting other outputs.
- Clock operation with the browser closed and without internet.
- Reboot with clock stopped until Play.
- CPU and memory use during sustained operation.
- Installation, upgrade and recovery from a clean SD card.

## 10. Definition of done for this product milestone

This milestone is complete as a **product definition** when this document is the single active scope reference. It does not mean the implementation is complete. Engineering completion is governed by the tests and release gate above.
