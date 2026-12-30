import time

import keyboard


def keyboard_control(loop_station):
    print("\n=== PYTHON LOOP STATION ===")
    print(f"BPM: {loop_station.bpm}, Beats per loop: {loop_station.beats_per_loop}")
    print(
        "\nKEYBOARD CONTROLS:\n1-3: Record tracks\nQ/W/E: Toggle tracks\nSPACE: Stop recording\nC: Clear all recordings\n+/-: Adjust BPM\nM: Toggle metronome\nESC: Quit\n"
    )
    key_actions = {
        "1": lambda: loop_station.start_recording(0),
        "2": lambda: loop_station.start_recording(1),
        "3": lambda: loop_station.start_recording(2),
        "q": lambda: loop_station.toggle_track(0),
        "w": lambda: loop_station.toggle_track(1),
        "e": lambda: loop_station.toggle_track(2),
        "space": lambda: loop_station.stop_recording(),
        "c": lambda: loop_station.clear_recordings(),
        "+": lambda: loop_station.change_bpm(loop_station.bpm + 5),
        "=": lambda: loop_station.change_bpm(loop_station.bpm + 5),
        "-": lambda: loop_station.change_bpm(max(60, loop_station.bpm - 5)),
        "m": lambda: loop_station.toggle_metronome(),
        "esc": lambda: setattr(
            loop_station, "is_running", False
        ),  # main does the actual shutdown
    }
    for key in list(key_actions):
        try:
            keyboard.key_to_scan_codes(key)
        except ValueError:
            del key_actions[key]  # some layouts have no separate plus key
    while loop_station.is_running:
        time.sleep(0.05)
        for key, action in key_actions.items():
            if keyboard.is_pressed(key):
                action()
                time.sleep(0.2)
                break
