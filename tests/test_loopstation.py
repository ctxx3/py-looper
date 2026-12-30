import sys
import unittest
from unittest.mock import MagicMock, patch

import numpy as np

sys.modules["pyaudio"] = MagicMock()  # no audio hardware needed
from looper.loopstation import LoopStation

FRAMES = 1024


class LoopStationTest(unittest.TestCase):
    def setUp(self):
        with patch.object(
            LoopStation, "load_metronome", return_value=np.ones(100, dtype=np.float32)
        ):
            self.ls = LoopStation(bpm=120, beats_per_loop=8)

    def play(self, buffers, value=0.0):
        data = np.full(FRAMES, value, dtype=np.float32).tobytes()
        out = [self.ls.audio_callback(data, FRAMES, None, 0)[0] for _ in range(buffers)]
        return np.frombuffer(b"".join(out), dtype=np.float32)

    def test_every_click_starts_exactly_on_the_beat(self):
        out = self.play(400)
        for beat in range(16):
            start = beat * 22050
            self.assertTrue(out[start : start + 100].all())
            self.assertFalse(out[start + 100 : start + 22050].any())

    def test_recording_wraps_and_plays_back(self):
        self.ls.metronome_enabled = False
        self.ls.start_recording(0)
        self.play(self.ls.loop_samples // FRAMES + 1, value=0.5)
        self.ls.stop_recording()
        self.assertTrue((self.play(200) == 0.5).all())

    def test_bpm_changes_loop_length_but_never_a_recording(self):
        self.ls.change_bpm(90)
        self.assertEqual(self.ls.loop_samples, 235200)
        self.ls.start_recording(0)
        self.play(1, value=0.5)
        self.ls.stop_recording()
        self.ls.change_bpm(100)
        self.assertEqual(self.ls.bpm, 90)

    def test_clear_stops_recording(self):
        self.ls.start_recording(0)
        self.ls.clear_recordings()
        self.play(1, value=0.5)
        self.assertFalse(self.ls.tracks[0].any())

    def test_bundled_click_loads_and_pitch_shift_shortens_it(self):
        low = self.ls.load_metronome()
        high = self.ls.load_metronome(pitch_shift=1.2)
        self.assertGreater(np.abs(low).max(), 0.5)
        self.assertAlmostEqual(len(low) / len(high), 1.2, places=3)


if __name__ == "__main__":
    unittest.main()
