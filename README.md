# tyefi

A custom, DSP-driven audio system for the Raspberry Pi (or similar embedded Linux device), built around the [HiFiBerry Beocreate](https://www.hifiberry.com/beocreate/) 4-channel amplifier and its on-board ADAU1451 DSP.

tyefi gives you a touchscreen mixer for the DSP: every EQ band, level, delay and effect in the signal chain can be changed while audio is playing, and the result saved as a profile. Physical controls such as rotary encoders, buttons and potentiometers can be wired to the same parameters.

<p align="center">
  <img src="docs/images/2.jpeg" width="420" alt="tyefi installed in a car dashboard, showing the home screen with the volume knob above it">
</p>

## What it does

- **Real-time DSP control.** Parameters are written straight to the running ADAU1451 program, so changes are heard immediately.
- **Deep EQ.** Up to 16 bands per EQ block, with separate blocks for the master bus, front speakers, rear speakers and each SPDIF output. Each band can be a peaking, parametric, low/high shelf, low/high pass, band pass, band stop, notch or all-pass filter, and can be bypassed or inverted individually. The frequency response of each band is plotted as you adjust it.
- **Six output channels.** Four amplified speaker channels from the Beocreate, plus a stereo SPDIF output for chaining further DACs and amplifiers.
- **Per-output levels, routing and delay.** Each output has its own level and time-alignment delay and can be fed the left, right, mid or side signal. A master limiter sits ahead of everything.
- **Effects.** Super Bass, Phat Stereo widening, subharmonic synthesis and dynamic bass, each switchable per output group.
- **Profiles.** All parameters can be saved to and loaded from named profiles, with optional auto-save.
- **Touchscreen UI.** A tabbed interface designed for a 1024×600 touch display.
- **Hardware controls.** A rotary encoder for volume and mute, plus GPIO buttons for reset and power. Pin assignments are configurable.
- **External audio sources.** tyefi processes whatever arrives at the DSP input, so any source device can feed it.

## Reference build

The system this project was built for is a car install:

| Part | Role |
|---|---|
| Raspberry Pi | Runs the UI and control service |
| HiFiBerry Beocreate 4-channel amplifier (ADAU1451) | DSP, and amplification for the four cabin speakers |
| 1024×600 touchscreen | UI |
| Rotary encoder and push buttons | Volume, mute, reset, power |
| SPDIF → DAC → external amplifier | Bass and mid-range speakers |
| Separate CarPlay head unit | Audio source, for streaming |

In the UI the two SPDIF channels are labelled **SUB** and **MIDS** to match this setup.

More photos of the build and screenshots of every screen are in the [gallery](docs/images.md).

## How it works

```
 touchscreen UI ─┐
                 ├─► tyefi ──REST──► sigmatcpserver ──SPI──► ADAU1451 ──► 4× amplified speakers
 encoder/buttons ┘                                              │
                                                                └──► SPDIF ──► DAC ──► external amp
```

- The DSP program is designed in SigmaStudio. The project lives in [dsp/projects/](dsp/projects/), and its exported parameter XML tells tyefi the name and address of every control.
- [sigmatcpserver](lib/hifiberry-dsp), from a fork of HiFiBerry's `hifiberry-dsp` toolkit, runs as a service and exposes the DSP's memory over a REST API.
- The `tyefi` Python package ([src/tyefi/](src/tyefi/)) reads the exported schema, calculates biquad coefficients for each filter, and writes parameter values through that API.
- Profiles are stored as JSON in [bin/dsp/settings/](bin/dsp/settings/).

## Repository layout

| Path | Contents |
|---|---|
| [src/tyefi/](src/tyefi/) | The Python package: `dsp/` (schema, filters, biquad maths, profiles), `ui/` (screens and mixer widgets), `controls.py` (GPIO controls), `clients/` and `video/` (CarPlay, moOde and camera integration) |
| [dsp/](dsp/) | SigmaStudio projects, exported parameters, and HiFiBerry's stock DSP profiles |
| [bin/](bin/) | Runtime scripts, UI settings and saved profiles |
| [lib/](lib/) | Git submodules (`hifiberry-dsp`, `ty3`, `ty3_pi`, `audio_dspy`, `utils`) and their install scripts |
| [root/](root/) | System files to copy onto the Pi: `config.txt`, `asound.conf`, systemd units |
| [config/](config/) | GPIO pinout notes and controller configuration |
| [pico/](pico/) | MicroPython firmware for a Raspberry Pi Pico that reads extra analogue controls |
| [tyefi.env](tyefi.env) | Environment configuration: GPIO pins, ALSA names, screen resolution, log level |

## Installation

> This is a personal project and the install is not yet portable. The service units, launcher scripts and `tyefi.env` assume the repository is at `/home/tye/src/tyefi` and the user is `tye`; change these to suit your system before installing.

Requirements: Raspberry Pi OS with Python 3.11, and a Beocreate board with SPI enabled.

```bash
git clone --recurse-submodules git@github.com:tye-begotten/tyefi.git
cd tyefi
export TYEFI_ROOT=$PWD        # also add this to ~/.bashrc

./install.sh -a               # build the libraries, install the package and the systemd service
```

`install.sh` creates a virtual environment in `.venv`, installs the submodule libraries and apt dependencies, installs the `tyefi` package in editable mode, then installs and starts the `tyefi` service. Other options:

| Flag | Action |
|---|---|
| `-t` | Install the `tyefi` Python package only |
| `-u` | Install and start the systemd service only |
| `-f` | Force a rebuild of the libraries |
| *(none)* | Rebuild whatever has changed since the last build |

The `sigmatcp` service must also be running. Its unit file is at [root/etc/systemd/system/sigmatcp.service](root/etc/systemd/system/sigmatcp.service) and is not installed by `install.sh`.

## Running

```bash
tyefi_ui        # start the touchscreen UI
tyefi           # start the control service without the full UI
```

Logs for the service are in the journal: `journalctl -u tyefi -f`.

## Configuration

- **[tyefi.env](tyefi.env)** holds GPIO pin numbers for the encoder and buttons, ALSA card and mixer names, screen resolution, and the log level.
- **[bin/ui_settings.json](bin/ui_settings.json)** holds UI preferences, which are also editable from the Settings screen.
- **Changing the DSP program.** Edit [dsp/projects/tyefi.dspproj](dsp/projects/tyefi.dspproj) in SigmaStudio, export it, and load the new profile from the DSP screen. The UI looks controls up by their SigmaStudio cell names, so renaming a cell means updating the matching screen in [src/tyefi/ui/](src/tyefi/ui/).

## Status

tyefi is under active development and is in daily use in one car. Expect rough edges outside that configuration.
