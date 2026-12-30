import pyaudio
import numpy as np
import threading
import time
import os
from pydub import AudioSegment

class LoopStation:
    def __init__(self, bpm=120, beats_per_loop=16, sample_rate=44100):
        self.bpm = bpm
        self.beats_per_loop = beats_per_loop
        self.sample_rate = sample_rate
        self.loop_samples = int(60 / bpm * beats_per_loop * sample_rate)
        # Control threads change state that the audio callback reads mid-buffer
        self.lock = threading.Lock()
        
        # Initialize PyAudio
        self.p = pyaudio.PyAudio()
        
        # Create tracks (initially empty)
        self.tracks = [
            np.zeros(self.loop_samples, dtype=np.float32),
            np.zeros(self.loop_samples, dtype=np.float32),
            np.zeros(self.loop_samples, dtype=np.float32)
        ]
        
        # Track states
        self.track_active = [False, False, False]
        self.is_recording = False
        self.current_track = 0
        self.is_running = True
        self.position = 0
        
        # Create metronome sounds
        self.click_high = self.load_metronome(pitch_shift=1.2) 
        self.click_low = self.load_metronome(pitch_shift=1)
        self.metronome_loop = self.render_metronome()
        self.metronome_enabled = True
        
        # Open audio stream
        self.stream = self.p.open(
            format=pyaudio.paFloat32,
            channels=1,
            rate=self.sample_rate,
            output=True,
            input=True,
            stream_callback=self.audio_callback,
            frames_per_buffer=1024
        )
    
    def load_metronome(self, pitch_shift=1.0):
        """Load metronome.mp3 from a relative path and apply optional pitch shift"""
        # use relative path based on this file's directory
        metronome_path = os.path.join(os.path.dirname(__file__), 'audio', 'metronome.mp3')
        audio = AudioSegment.from_mp3(metronome_path)
        
        if pitch_shift != 1.0:
            # Reinterpreting the frame rate shifts the pitch (and shortens the click)
            audio = audio._spawn(audio.raw_data, overrides={
                'frame_rate': int(audio.frame_rate * pitch_shift)
            })
        # Match the output stream: mono at our sample rate
        audio = audio.set_channels(1).set_frame_rate(self.sample_rate)
        
        # Convert to numpy array
        samples = np.array(audio.get_array_of_samples(), dtype=np.float32)
        
        # Normalize to float32 range (-1.0 to 1.0)
        return samples / np.float32(2.0**(8 * audio.sample_width - 1))
    
    def render_metronome(self):
        """Pre-render one loop of clicks, so beats land on the exact sample"""
        loop = np.zeros(self.loop_samples, dtype=np.float32)
        for beat in range(self.beats_per_loop):
            start = beat * self.loop_samples // self.beats_per_loop
            end = (beat + 1) * self.loop_samples // self.beats_per_loop
            click = (self.click_high if beat == 0 else self.click_low)[:end - start]
            loop[start:start + len(click)] = click
        return loop
    
    def audio_callback(self, in_data, frame_count, time_info, status):
        """Audio callback function for PyAudio stream"""
        input_data = np.frombuffer(in_data, dtype=np.float32)
        
        output_data = np.zeros(frame_count, dtype=np.float32)
        
        with self.lock:
            # Loop positions covered by this buffer, wrapping at the loop end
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
        """Start recording to the specified track"""
        with self.lock:
            if self.is_recording:
                return
            self.current_track = track_num
            # Clear the track before recording
            self.tracks[track_num] = np.zeros(self.loop_samples, dtype=np.float32)
            self.is_recording = True
        print(f"Started recording on track {track_num + 1}")
    
    def stop_recording(self):
        """Stop recording"""
        with self.lock:
            if not self.is_recording:
                return
            self.is_recording = False
            self.track_active[self.current_track] = True
        print(f"Stopped recording on track {self.current_track + 1}")
    
    def toggle_track(self, track_num):
        """Toggle a track on/off"""
        self.track_active[track_num] = not self.track_active[track_num]
        status = "on" if self.track_active[track_num] else "off"
        print(f"Track {track_num + 1} turned {status}")
    
    def toggle_metronome(self):
        self.metronome_enabled = not self.metronome_enabled
        print("Metronome turned", "on" if self.metronome_enabled else "off")
    
    def change_bpm(self, new_bpm):
        """Change the BPM (keeping the same number of beats)"""
        with self.lock:
            # Recordings are tied to the loop length, so a new tempo would cut or misalign them
            if self.is_recording or any(track.any() for track in self.tracks):
                print("Clear recordings before changing BPM")
                return
            self.bpm = new_bpm
            self.loop_samples = int(60 / new_bpm * self.beats_per_loop * self.sample_rate)
            self.tracks = [np.zeros(self.loop_samples, dtype=np.float32) for _ in self.tracks]
            self.metronome_loop = self.render_metronome()
            self.position = 0
        print(f"BPM changed to {new_bpm}")
    
    def clear_recordings(self):
        """Clear all recordings from the tracks"""
        with self.lock:
            self.is_recording = False
            for i in range(3):
                self.tracks[i] = np.zeros(self.loop_samples, dtype=np.float32)
                self.track_active[i] = False
        print("All recordings cleared")

    def shutdown(self):
        """Clean shutdown of the loop station"""
        self.is_running = False
        time.sleep(0.2)  # Give time for threads to exit
        
        if self.stream.is_active():
            self.stream.stop_stream()
        self.stream.close()
        self.p.terminate()
        print("Loop station shut down")
