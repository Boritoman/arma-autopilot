import pyautogui
import time

print("PyAutoGUI version:", pyautogui.__version__, flush=True)
print("Screen size:", pyautogui.size(), flush=True)

for i in range(5):
    print("Before:", pyautogui.position(), flush=True)

    pyautogui.moveRel(100, 0, duration=0.5)

    print("After:", pyautogui.position(), flush=True)

    time.sleep(2)

print("Test finished", flush=True)
