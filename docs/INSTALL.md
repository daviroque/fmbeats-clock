# Installation and upgrade status

## Current status

**FMBEATS CLOCK is not yet available as a finished installer or bootable appliance image.**

The existing `scripts/install.sh` belongs to the early Python/HTTP prototype. It is not the final appliance installation path and must not be presented as a production installer.

## Intended user experience

The target installation flow is:
1. Flash a reproducible FMBEATS CLOCK image to a microSD card.
2. Power on a Raspberry Pi 3.
3. Connect to the appliance's local Wi-Fi network or a directly attached supported touchscreen.
4. Open the single-screen FMBEATS CLOCK interface.
5. Connect up to four USB MIDI devices and press PLAY when ready.

This is a product target, not a currently available workflow.

## Upgradeability

The appliance must retain a safe upgrade path inherited and adapted from RaspiMIDIHub. Updates should be package-based and recoverable, and must not require the user to manage plugins. Upgrade mechanisms must be tested on Pi 3 before release.

## Development warning

Do not use the prototype installer as evidence that the appliance can be installed. The ALSA clock backend, USB lifecycle, minimal UI, first-boot flow, Wi-Fi access point, package and image still require implementation and validation.
