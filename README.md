<p align="center">
  <img src="assets/banner.png" alt="looper" width="100%">
      a loop station that does the bare minimum
</p>

## What is it?

a 3 track loop station written in Python. It records from a default input device, each loop is 8 beats long, starts at 120 BPM and has a metronome

it can be controlled with:

- web panel, e.g. from a phone
- buttons and LEDs on a Raspberry Pi

## Install

you need Python 3.10+, [uv] and [PortAudio]

```sh
brew install portaudio              # macOS
sudo apt install portaudio19-dev    # Debian / Raspberry Pi OS
```

then run it, dependencies are installed automatically

```sh
uv run looper
```

press Ctrl+C to quit

## Controls

to change the BPM clear the recordings first, they are tied to the loop length

### Web

by default looper will start at: `http://localhost:8080`

you can change that with command args:

```sh
uv run looper --host 0.0.0.0 --port 25565
```

note: there is no login so anyone who can reach it, has access

### Raspberry Pi

needs the `pigpiod` daemon running

<p align="center">
  <img src="assets/wiring.png" alt="wiring diagram. Buttons to ground: GPIO 5, 6 and 13 record tracks 1, 2 and 3 while held, GPIO 19 clears all recordings, GPIO 26 toggles the metronome. LEDs through a 330 ohm resistor to ground: GPIO 20 is on while recording, GPIO 21 is on when the metronome is enabled" width="100%">
</p>

## Development

```sh
uv run ruff format
uv run ruff check --fix
uv run python -m unittest discover tests
```

## Contributing

this was made as a college project so it's very likely I won't expand on it. Anyway feel free to do with this project whatever you please

## Credits

metronome sound by Druminfected, from [Pixabay][metronome]

## License

Copyright (C) 2025-2026 ctx3

looper is free software, licensed under [MIT](LICENSE)

[uv]: https://docs.astral.sh/uv/
[PortAudio]: https://www.portaudio.com
[metronome]: https://pixabay.com/sound-effects/metronome-85688/
