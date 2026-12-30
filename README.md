# FMBEATS CLOCK

**A dedicated MIDI master-clock appliance for Raspberry Pi 3.**

FMBEATS CLOCK is a deliberately minimal derivative of the RaspiMIDIHub appliance. It keeps the useful appliance foundations while removing the general-purpose plugin environment and unrelated MIDI features.

Its job is simple: provide one global MIDI Clock to up to four USB MIDI output ports connected to a Raspberry Pi 3.

## Operator interface

- **PLAY** — send MIDI Start and begin clock.
- **PAUSE** — send MIDI Stop and suspend clock; resume with MIDI Continue.
- **STOP** — send MIDI Stop; the next Play sends Start.
- **PANIC** — stop clock and send CC120, CC121 and CC123 on all 16 MIDI channels.
- **BPM − / +** — change global tempo in 1 BPM steps.
- **Numeric BPM entry** — optional and locked by default.

Tempo range is 30–300 BPM. Clock is standard 24 PPQN. The service boots stopped.

## Implementation

The first implementation uses an ALSA sequencer queue and timestamped clock events. Python maintains a short look-ahead queue; ALSA dispatches the events. The backend uses system `libasound` through `ctypes`, without a Python MIDI runtime dependency.

USB output ports are discovered and connected automatically, with a four-port cap and periodic hot-plug scanning. The clock engine is independent of the browser.

## Status

The first implementation slice and automated fake-backend tests are in place. The actual ALSA backend has **not** yet been exercised on a Raspberry Pi 3 because the development environment does not expose `/dev/snd/seq`. Four-device timing, FM-1 transport behavior, hot-plug transport priming and Pi 3 installation remain unvalidated.

See [implementation status and known limitations](docs/IMPLEMENTATION_STATUS.md), [product milestone](docs/MILESTONE_FMBEATS_CLOCK.md), [architecture](docs/ARCHITECTURE.md), [Pi 3 platform requirement](docs/PLATFORM_RASPBERRY_PI_3.md) and [test plan](docs/TEST_PLAN.md).

## Development tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

The tests use a fake backend for transport and scheduling logic. They do not replace tests with ALSA hardware.

## Development installer

`scripts/install.sh` is an early convenience installer, not a production image builder. Do not use it as evidence of Pi 3 validation. See [installation status](docs/INSTALL.md).

## Lineage and license

FMBEATS CLOCK is an independent derivative project informed by [RaspiMIDIHub](https://github.com/wamdam/raspimidihub). The upstream repository and the separate `raspimidihubfm1` repository are not modified by this project. See [provenance and credits](docs/PROVENANCE_AND_CREDITS.md).

GPL-3.0-only. See [LICENSE](LICENSE).
