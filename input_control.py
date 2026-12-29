
import time
import ctypes
import threading
from ctypes import wintypes
from pynput.keyboard import Controller

user32 = ctypes.windll.user32

user32.GetForegroundWindow.restype = wintypes.HWND

user32.GetWindowTextW.argtypes = [
    wintypes.HWND,
    wintypes.LPWSTR,
    ctypes.c_int
]


def game_is_active():
    hwnd = user32.GetForegroundWindow()
    title = ctypes.create_unicode_buffer(512)

    user32.GetWindowTextW(hwnd, title, 512)

    return "arma reforger" in title.value.lower()


class KeyboardSteering:

    def __init__(self, test_only=True):
        self.keyboard = Controller()
        self.test_only = test_only
        self.enabled = False
        self.steering = None
        self.last_update = 0
        self.held_key = None
        self.running = True
        self.start_time = None
        self.status = "OFF"
        self.lost_since = None

        self.thread = threading.Thread(
            target=self.loop,
            daemon=True
        )

        self.thread.start()

    def arm(self):
        self.enabled = False
        self.start_time = time.perf_counter() + 5
        self.status = "STARTING"

        print("Starting in 5 seconds", flush=True)

    def stop(self):
        self.enabled = False
        self.start_time = None
        self.status = "OFF"

    def update(self, steering):
        self.steering = steering
        self.last_update = time.perf_counter()

    def release(self):
        if self.held_key is not None:

            if not self.test_only:
                self.keyboard.release(self.held_key)

            self.held_key = None

    def set_key(self, key):
        if key == self.held_key:
            return

        self.release()

        if key is not None:

            if not self.test_only:
                self.keyboard.press(key)

            self.held_key = key

    def loop(self):

        try:
            while self.running:

                now = time.perf_counter()
                steering = self.steering

                valid = (
                    game_is_active()
                    and steering is not None
                    and now - self.last_update < 0.35
                )

                if self.start_time is not None:

                    remaining = self.start_time - now

                    if remaining > 0:
                        self.status = f"STARTING: {remaining:.1f}"

                    else:
                        self.start_time = None
                        self.enabled = valid

                        if valid:
                            self.status = "ON"
                            print("Autopilot ON", flush=True)
                        else:
                            self.status = "START FAILED"
                            print("Start failed", flush=True)

                if self.enabled:

                    if not game_is_active():
                        self.stop()
                        self.lost_since = None
                        print("OFF: window lost", flush=True)

                    elif not valid:

                        self.status = "WAITING FOR ROAD"

                        if self.lost_since is None:
                            self.lost_since = now

                        elif now - self.lost_since > 1.0:
                            self.stop()
                            self.lost_since = None
                            print("OFF: road lost", flush=True)

                    else:
                        self.lost_since = None

                else:
                    self.lost_since = None

                key = None

                if self.enabled and valid and steering is not None:

                    strength = min(abs(steering), 1.0)
                    phase = (now % 0.25) / 0.25

                    if strength > 0.12 and phase < strength:

                        key = "a" if steering < 0 else "d"

                    direction = "NONE"

                    if steering < -0.12:
                        direction = "LEFT"

                    elif steering > 0.12:
                        direction = "RIGHT"

                    prefix = "TEST" if self.test_only else "ON"

                    self.status = f"{prefix}: {direction}"

                self.set_key(key)

                time.sleep(0.01)

        finally:
            self.release()

    def close(self):
        self.stop()
        self.running = False
        self.thread.join()
