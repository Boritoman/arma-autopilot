
import os
import time
import ctypes
import threading
import vgamepad as vg

from ctypes import wintypes


user32 = ctypes.windll.user32

user32.GetForegroundWindow.restype = wintypes.HWND

user32.GetWindowTextW.argtypes = [
    wintypes.HWND,
    wintypes.LPWSTR,
    ctypes.c_int
]

user32.GetWindowThreadProcessId.argtypes = [
    wintypes.HWND,
    ctypes.POINTER(wintypes.DWORD)
]


def game_is_active():

    hwnd = user32.GetForegroundWindow()

    if not hwnd:
        return False

    process_id = wintypes.DWORD()

    user32.GetWindowThreadProcessId(
        hwnd,
        ctypes.byref(process_id)
    )

    if process_id.value == os.getpid():
        return False

    title = ctypes.create_unicode_buffer(512)

    user32.GetWindowTextW(hwnd, title, 512)

    return "arma reforger" in title.value.lower()


class GamepadSteering:

    def __init__(self, auto_gas=False):

        self.gamepad = vg.VX360Gamepad()

        self.auto_gas = auto_gas
        self.enabled = False
        self.steering = None
        self.gas = 0.0

        self.last_update = 0
        self.start_time = None
        self.lost_since = None
        self.recovery_since = None
        self.run_until = None
        self.status = "OFF"

        self.lock = threading.Lock()
        self.closed = threading.Event()

        self.thread = threading.Thread(
            target=self.loop,
            daemon=True
        )

        self.thread.start()

        print("Virtual gamepad connected", flush=True)

    def arm(self):

        with self.lock:
            self.enabled = False
            self.start_time = time.perf_counter() + 5
            self.lost_since = None
            self.recovery_since = None
            self.run_until = None
            self.status = "STARTING"

        print("Starting in 5 seconds", flush=True)

    def stop(self):

        with self.lock:
            self.enabled = False
            self.start_time = None
            self.lost_since = None
            self.recovery_since = None
            self.run_until = None
            self.status = "OFF"

    def update(self, steering):

        with self.lock:
            self.steering = steering
            self.last_update = time.perf_counter()

    def loop(self):

        try:

            while not self.closed.is_set():

                active = game_is_active()

                with self.lock:

                    now = time.perf_counter()

                    valid = (
                        active
                        and self.steering is not None
                        and now - self.last_update < 0.35
                    )

                    # Start countdown
                    if self.start_time is not None:

                        remaining = self.start_time - now

                        if remaining > 0:
                            self.status = (
                                f"STARTING: {remaining:.1f}"
                            )

                        else:
                            self.start_time = None
                            self.enabled = valid

                            if valid:

                                if self.auto_gas:
                                    self.run_until = now + 50

                                self.status = "ON"
                                print("Autopilot ON", flush=True)

                            else:
                                self.status = "START FAILED"

                    # Safety checks
                    if self.enabled:

                        if not active:
                            self.enabled = False
                            self.lost_since = None
                            self.recovery_since = None
                            self.status = "WINDOW LOST"

                        elif not valid:

                            self.recovery_since = None

                            if self.lost_since is None:
                                self.lost_since = now

                            if now - self.lost_since > 1.0:
                                self.status = "ROAD LOST"
                            else:
                                self.status = "WAITING FOR ROAD"

                        elif self.lost_since is not None:

                            if self.recovery_since is None:
                                self.recovery_since = now

                            if now - self.recovery_since < 0.5:
                                valid = False
                                self.status = "RECOVERING ROAD"

                            else:
                                self.lost_since = None
                                self.recovery_since = None
                                self.status = "ON"

                                print(
                                    "Road recovered - Autopilot resumed",
                                    flush=True
                                )
                    # Automatic test timeout
                    if self.enabled and self.run_until is not None:

                        if now >= self.run_until:
                            self.enabled = False
                            self.status = "TEST COMPLETED"

                    # Default neutral position
                    steering = 0.0
                    target_gas = 0.0

                    if self.enabled and valid:

                        steering = max(
                            -1.0,
                            min(1.0, self.steering)
                        )

                        if abs(steering) < 0.08:
                            steering = 0.0

                        # Automatic gas
                        if self.auto_gas:

                            turn = abs(steering)

                            if turn < 0.15:
                                target_gas = 1

                            elif turn < 0.50:
                                target_gas = 0.90

                            else:
                                target_gas = 0.60

                        self.status = (
                            f"ON: {steering:.2f} "
                            f"GAS: {target_gas * 100:.0f}%"
                        )

                    # Smooth acceleration
                    if target_gas > self.gas:

                        self.gas = min(
                            target_gas,
                            self.gas + 0.02
                        )

                    else:
                        self.gas = target_gas

                    # Steering
                    self.gamepad.left_joystick(
                        x_value=int(steering * 32767),
                        y_value=0
                    )

                    # Gas
                    self.gamepad.right_trigger(
                        value=int(self.gas * 255)
                    )

                    # Brake remains disabled
                    self.gamepad.left_trigger(value=0)

                    self.gamepad.update()

                time.sleep(0.02)

        finally:

            # Send neutral state before disconnecting
            for i in range(10):
                self.gamepad.reset()
                self.gamepad.update()
                time.sleep(0.05)

    def close(self):

        self.stop()
        self.closed.set()
        self.thread.join()
