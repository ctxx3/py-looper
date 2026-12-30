# Looper Project

A simple loop station app implemented in Python. Use the keyboard controls to record and toggle playback of different tracks.

## Features

- **Record** multiple tracks.
- **Toggle** playback for seamless looping.
- **Lightweight:** Designed for ease of use and quick setup.

## Prerequisites

- **Python 3.10+** and [uv](https://docs.astral.sh/uv/)
- **PortAudio:** Required to build PyAudio (`brew install portaudio` or `sudo apt install portaudio19-dev`).

## Installation

```bash
uv sync
```

## Usage

```bash
uv run looper
```

- **Web:** open `http://<your-ip>:8080`. There is no login, so only run it on a network you trust.
- **Keyboard:** needs root on macOS and Linux (`sudo .venv/bin/looper`). Keys are captured system-wide, even when another window has focus.
- **GPIO (Raspberry Pi):** needs the `pigpiod` daemon running.

Clear the recordings before changing the BPM: they are tied to the loop length.

Enjoy creating your loops!

## Development

Code style is handled by [Ruff](https://docs.astral.sh/ruff/), with the rules in `pyproject.toml`. Before committing, run:

```bash
uv run ruff format
uv run ruff check --fix
uv run python -m unittest discover tests
```

## Credits

- **Metronome Sound:** [Metronome](https://pixabay.com/sound-effects/metronome-85688/) by Druminfected (Freesound). Free to use, with credit appreciated.
