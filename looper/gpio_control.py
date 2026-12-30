import time

from gpiozero import LED, Button, Device
from gpiozero.pins.pigpio import PiGPIOFactory


def gpio_control(loop_station):
    try:
        # raises if the pigpiod daemon is not running
        Device.pin_factory = PiGPIOFactory()
        btn_track1 = Button(5, bounce_time=0.1)
        btn_track2 = Button(6, bounce_time=0.1)
        btn_track3 = Button(13, bounce_time=0.1)
        btn_stop = Button(19, bounce_time=0.1)
        btn_metro = Button(26, bounce_time=0.1)
        led_record = LED(20)
        led_metro = LED(21)
    except Exception as e:
        print("GPIO initialization error:", e)
        return

    def on_track_released(track_index):
        # ignore buttons pressed while another track was already recording
        if loop_station.current_track == track_index:
            loop_station.stop_recording()

    # hold a track button to record
    btn_track1.when_pressed = lambda: loop_station.start_recording(0)
    btn_track1.when_released = lambda: on_track_released(0)

    btn_track2.when_pressed = lambda: loop_station.start_recording(1)
    btn_track2.when_released = lambda: on_track_released(1)

    btn_track3.when_pressed = lambda: loop_station.start_recording(2)
    btn_track3.when_released = lambda: on_track_released(2)

    btn_stop.when_pressed = loop_station.clear_recordings

    btn_metro.when_pressed = loop_station.toggle_metronome

    print("GPIO controls active. Waiting for button presses...")
    while loop_station.is_running:
        # poll state so the leds also follow keyboard and web commands
        led_record.value = loop_station.is_recording
        led_metro.value = loop_station.metronome_enabled
        time.sleep(0.1)
