import ctypes
import time

from ctypes import wintypes

user32 = ctypes.windll.user32

user32.GetForegroundWindow.restype = wintypes.HWND

user32.GetWindowTextW.argtypes = [
    wintypes.HWND,
    wintypes.LPWSTR,
    ctypes.c_int
]

previous = ""

while True:

    hwnd = user32.GetForegroundWindow()

    title = ctypes.create_unicode_buffer(512)

    user32.GetWindowTextW(hwnd, title, 512)

    if title.value != previous:

        print("Active window:", title.value, flush=True)

        previous = title.value

    time.sleep(0.2)