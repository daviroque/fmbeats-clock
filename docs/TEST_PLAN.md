# FMBEATS CLOCK — validation plan

This plan defines the tests required before calling FMBEATS CLOCK a reliable appliance. No item is complete until the result is recorded from an actual test.

## Clock engine

- [ ] Verify standard MIDI Clock at 24 PPQN.
- [ ] Verify 30, 60, 120 and 300 BPM.
- [ ] Measure tick interval distribution and jitter on Raspberry Pi 3.
- [ ] Change BPM while running; verify safe transition without duplicate events.
- [ ] Verify repeated Play/Stop does not create duplicate workers or queued events.
- [ ] Verify clean queue cancellation and shutdown.
- [ ] Verify clock remains stopped after boot.

## Transport and Panic

- [ ] PLAY sends Start and begins clock.
- [ ] PAUSE stops clock output and enters paused state.
- [ ] Resume from PAUSE sends Continue and behaves acceptably on each target device.
- [ ] STOP sends Stop; subsequent PLAY starts from the beginning.
- [ ] PANIC stops clock and sends Stop plus CC120, CC121 and CC123 on channels 1–16.
- [ ] Verify one failed output does not prevent Panic reaching the other outputs.

## USB — four-device target

- [ ] Detect devices present at service startup.
- [ ] Run four USB MIDI outputs simultaneously.
- [ ] Disconnect one output while running; verify the others continue.
- [ ] Reconnect an output without restarting the appliance.
- [ ] Repeat using the intended powered USB hub and power supply.
- [ ] Test two M-VAVE FM-1 units simultaneously.

## User interface

- [ ] One-screen layout contains only Play, Pause, Stop, Panic, BPM down/up and device status.
- [ ] BPM is changed using the buttons.
- [ ] Numeric BPM entry is locked by default and works only after explicit unlock.
- [ ] Invalid BPM values and API commands are rejected.
- [ ] Browser reload or disconnect does not affect clock state.
- [ ] Device errors are visible without exposing routing/plugin controls.

## Appliance and upgrades

- [ ] Build package from a clean checkout.
- [ ] Install on physical Raspberry Pi 3 Model B.
- [ ] Repeat on Pi 3 Model B+.
- [ ] Verify automatic service startup with clock stopped.
- [ ] Verify local Wi-Fi and UI access.
- [ ] Verify clock operation without internet.
- [ ] Verify service recovery after process failure.
- [ ] Verify upgrade path and recovery after an interrupted/failed update.
- [ ] Build and flash a reproducible image from a clean host.
- [ ] Test reboot and power interruption.

## Test record

Record Pi model, OS image/date, kernel, Python version, USB hub, power supply, connected device models, BPM, measured jitter, ALSA port names, CPU/RAM, transport behavior and reconnect results.

## Current validation status

All checks remain pending in this document. No physical Pi 3 validation or four-device timing result is claimed.
