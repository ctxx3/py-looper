import time
from gpiozero import Button, Device, LED
from gpiozero.pins.pigpio import PiGPIOFactory

def gpio_control(loop_station):
    try:
        # Raises if the pigpiod daemon isn't running
        Device.pin_factory = PiGPIOFactory()
        # Setup Buttons with debounce
        btn_track1 = Button(5, bounce_time=0.1)
        btn_track2 = Button(6, bounce_time=0.1)
        btn_track3 = Button(13, bounce_time=0.1)
        btn_stop   = Button(19, bounce_time=0.1)
        btn_metro  = Button(26, bounce_time=0.1)
        # Setup LEDs
        led_record = LED(20)
        led_metro  = LED(21)
    except Exception as e:
        print("GPIO initialization error:", e)
        return
    
    def on_track_released(track_index):
        # Ignore buttons pressed while another track was already recording
        if loop_station.current_track == track_index:
            loop_station.stop_recording()
    
    # Assign events for track buttons
    btn_track1.when_pressed = lambda: loop_station.start_recording(0)
    btn_track1.when_released = lambda: on_track_released(0)
    
    btn_track2.when_pressed = lambda: loop_station.start_recording(1)
    btn_track2.when_released = lambda: on_track_released(1)
    
    btn_track3.when_pressed = lambda: loop_station.start_recording(2)
    btn_track3.when_released = lambda: on_track_released(2)
    
    # Stop button clears all recordings
    btn_stop.when_pressed = loop_station.clear_recordings
    
    btn_metro.when_pressed = loop_station.toggle_metronome
    
    print("GPIO controls active. Waiting for button presses...")
    while loop_station.is_running:
        # Poll state so the LEDs also follow keyboard and web commands
        led_record.value = loop_station.is_recording
        led_metro.value = loop_station.metronome_enabled
        time.sleep(0.1)
