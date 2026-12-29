import ctypes
import time

print("Press F6 or F7")

while True:

    if ctypes.windll.user32.GetAsyncKeyState(0x77) & 0x8000:
        print("F6 works!")
        time.sleep(0.5)

    if ctypes.windll.user32.GetAsyncKeyState(0x78) & 0x8000:
        print("F7 works!")
        time.sleep(0.5)

    time.sleep(0.01)