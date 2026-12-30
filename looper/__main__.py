import argparse
import threading
import time

from looper.loopstation import LoopStation


def start_control_thread(label, control_func, *args):
    try:
        thread = threading.Thread(target=control_func, args=args)
        thread.daemon = True
        thread.start()
        print(f"{label} enabled")
    except Exception as e:
        print(f"Error starting {label.lower()}:", e)


def main():
    parser = argparse.ArgumentParser(prog="looper")
    parser.add_argument(
        "--host", default="localhost", help="web page address (default: %(default)s)"
    )
    parser.add_argument(
        "--port", type=int, default=8080, help="web page port (default: %(default)s)"
    )
    args = parser.parse_args()

    loop_station = LoopStation(bpm=120, beats_per_loop=8)

    try:
        from looper import gpio_control

        start_control_thread("GPIO control", gpio_control.gpio_control, loop_station)
    except ImportError:
        print("gpio_control not available")

    try:
        from looper import web_control

        start_control_thread(
            "Web control", web_control.web_control, loop_station, args.host, args.port
        )
    except ImportError:
        print("web_control not available")

    try:
        while loop_station.is_running:
            time.sleep(0.1)
    except KeyboardInterrupt:
        pass
    finally:
        loop_station.shutdown()


if __name__ == "__main__":
    main()
