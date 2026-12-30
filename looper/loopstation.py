import os
import threading
import time
import wave

import numpy as np
import pyaudio


class LoopStation:
    def __init__(self, bpm=120, beats_per_loop=16, sample_rate=44100):
        self.bpm = bpm
        self.beats_per_loop = beats_per_loop
        self.sample_rate = sample_rate
        self.loop_samples = int(60 / bpm * beats_per_loop * sample_rate)
        # guards state shared between the control threads and the audio callback
        self.lock = threading.Lock()

        self.p = pyaudio.PyAudio()

        self.tracks = [
            np.zeros(self.loop_samples, dtype=np.float32),
            np.zeros(self.loop_samples, dtype=np.float32),
            np.zeros(self.loop_samples, dtype=np.float32),
        ]

        self.track_active = [False, False, False]
        self.is_recording = False
        self.current_track = 0
        self.is_running = True
        self.position = 0

        self.click_high = self.load_metronome(pitch_shift=1.2)
        self.click_low = self.load_metronome(pitch_shift=1)
        self.metronome_loop = self.render_metronome()
        self.metronome_enabled = True

        self.stream = self.p.open(
            format=pyaudio.paFloat32,
            channels=1,
            rate=self.sample_rate,
            output=True,
            input=True,
            stream_callback=self.audio_callback,
            frames_per_buffer=1024,
        )

    def load_metronome(self, pitch_shift=1.0):
        """load the click sound, the file must be 16 bit mono"""
        metronome_path = os.path.join(
            os.path.dirname(__file__), "audio", "metronome.wav"
        )
        with wave.open(metronome_path) as wav:
            samples = (
                np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2") / 32768
            )
            # reading faster raises the pitch and shortens the click
            step = pitch_shift * wav.getframerate() / self.sample_rate

        positions = np.arange(0, len(samples), step)
        return np.interp(positions, np.arange(len(samples)), samples).astype(np.float32)

    def render_metronome(self):
        """render one full loop of clicks so beats land on the exact sample"""
        loop = np.zeros(self.loop_samples, dtype=np.float32)
        for beat in range(self.beats_per_loop):
            start = beat * self.loop_samples // self.beats_per_loop
            end = (beat + 1) * self.loop_samples // self.beats_per_loop
            click = (self.click_high if beat == 0 else self.click_low)[: end - start]
            loop[start : start + len(click)] = click
        return loop

    def audio_callback(self, in_data, frame_count, time_info, status):
        """mix active tracks and metronome into the output and record the input"""
        input_data = np.frombuffer(in_data, dtype=np.float32)

        output_data = np.zeros(frame_count, dtype=np.float32)

        with self.lock:
            # loop positions covered by this buffer, wrapping at the loop end
            idx = (self.position + np.arange(frame_count)) % self.loop_samples

            for track, active in zip(self.tracks, self.track_active):
                if active:
                    output_data += track[idx]

            if self.metronome_enabled:
                output_data += self.metronome_loop[idx]

            if self.is_recording:
                self.tracks[self.current_track][idx] = input_data

            self.position = (self.position + frame_count) % self.loop_samples

        return (output_data.tobytes(), pyaudio.paContinue)

    def start_recording(self, track_num):
        with self.lock:
            if self.is_recording:
                return
            self.current_track = track_num
            self.tracks[track_num] = np.zeros(self.loop_samples, dtype=np.float32)
            self.is_recording = True
        print(f"Started recording on track {track_num + 1}")

    def stop_recording(self):
        with self.lock:
            if not self.is_recording:
                return
            self.is_recording = False
            self.track_active[self.current_track] = True
        print(f"Stopped recording on track {self.current_track + 1}")

    def toggle_track(self, track_num):
        self.track_active[track_num] = not self.track_active[track_num]
        status = "on" if self.track_active[track_num] else "off"
        print(f"Track {track_num + 1} turned {status}")

    def toggle_metronome(self):
        self.metronome_enabled = not self.metronome_enabled
        print("Metronome turned", "on" if self.metronome_enabled else "off")

    def change_bpm(self, new_bpm):
        with self.lock:
            # recordings are tied to the loop length so a new tempo would cut or misalign them
            if self.is_recording or any(track.any() for track in self.tracks):
                print("Clear recordings before changing BPM")
                return
            self.bpm = new_bpm
            self.loop_samples = int(
                60 / new_bpm * self.beats_per_loop * self.sample_rate
            )
            self.tracks = [
                np.zeros(self.loop_samples, dtype=np.float32) for _ in self.tracks
            ]
            self.metronome_loop = self.render_metronome()
            self.position = 0
        print(f"BPM changed to {new_bpm}")

    def clear_recordings(self):
        with self.lock:
            self.is_recording = False
            for i in range(3):
                self.tracks[i] = np.zeros(self.loop_samples, dtype=np.float32)
                self.track_active[i] = False
        print("All recordings cleared")

    def shutdown(self):
        self.is_running = False
        time.sleep(0.2)  # give control threads time to exit

        if self.stream.is_active():
            self.stream.stop_stream()
        self.stream.close()
        self.p.terminate()
        print("Loop station shut down")
