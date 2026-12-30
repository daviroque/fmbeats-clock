# FMBEATS CLOCK — validation plan

No item is complete until the result is recorded from an actual test. Automated fake-backend tests do not count as physical ALSA or MIDI hardware validation.

## Automated development checks

- [x] Python bytecode compilation in the development environment.
- [x] Fake-backend tests for stopped boot state, output cap, BPM range, transport, Pause/Continue, Stop, Panic and live BPM re-anchoring.
- [x] Worker-generation guard test for rapid transport changes.
- [x] ALSA event structure size and timestamp offset layout test.
- [x] UI JavaScript syntax check.

## Clock engine on ALSA hardware

- [ ] Open ALSA sequencer client and allocate/start/free queue on Pi 3.
- [ ] Verify standard MIDI Clock at 24 PPQN.
- [ ] Verify 30, 60, 120 and 300 BPM.
- [ ] Measure tick interval distribution and jitter on Raspberry Pi 3.
- [ ] Change BPM while running; verify safe transition without duplicate events.
- [ ] Verify repeated Play/Stop does not create duplicate workers or queued events.
- [ ] Verify clean queue cancellation and shutdown.
- [ ] Verify clock remains stopped after boot.

## Transport and Panic

- [ ] PLAY sends Start and begins clock.
- [ ] PAUSE stops clock output without sending Stop.
- [ ] Resume from PAUSE sends Continue and behaves acceptably on each target device.
- [ ] STOP sends Stop; subsequent PLAY sends Start.
- [ ] PANIC stops clock and sends Stop plus CC120, CC121 and CC123 on channels 1–16.
- [ ] Verify Panic reaches every available output.

## USB — four-device target

- [ ] Detect devices present at service startup.
- [ ] Run four USB MIDI output ports simultaneously.
- [ ] Disconnect one output while running; verify the others continue.
- [ ] Reconnect an output without restarting the appliance.
- [x] Fake-backend test for Start priming when a device is discovered while running.
- [ ] Verify transport priming for a device connected while clock is running or paused on physical FM-1 hardware.
- [ ] Repeat using the intended powered USB hub and power supply.
- [ ] Test two M-VAVE FM-1 units simultaneously.

## User interface

- [ ] One-screen layout contains Play, Pause, Stop, Panic, BPM down/up and device status.
- [ ] BPM is changed using the buttons.
- [ ] Numeric BPM entry is locked by default and works only after explicit unlock.
- [ ] Invalid BPM values and API commands are rejected.
- [ ] Browser reload or disconnect does not affect clock state.
- [ ] Device errors are visible without exposing routing/plugin controls.

## Appliance and upgrades

- [ ] Build package from a clean checkout.
- [ ] Install on physical Raspberry Pi 3 Model B and B+.
- [ ] Verify automatic service startup with clock stopped.
- [ ] Verify local network access and UI.
- [ ] Verify clock operation without internet after installation.
- [ ] Verify service recovery, upgrade and recovery after interrupted update.
- [ ] Build and flash a reproducible image from a clean host.
- [ ] Test reboot and power interruption.

## Test record

Record Pi model, OS image/date, kernel, Python version, USB hub, power supply, connected device models, BPM, measured jitter, ALSA port names, CPU/RAM, transport behavior and reconnect results.

## Current validation status

Automated development checks pass. The development environment has no `/dev/snd/seq`; no real ALSA, physical Pi 3, FM-1 or four-device test is claimed.
