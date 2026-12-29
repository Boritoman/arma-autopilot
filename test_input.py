import time
from pynput.keyboard import Controller

keyboard = Controller()

print("Test starts in 5 seconds")

time.sleep(5)

keyboard.press("a")

try:
    time.sleep(2)
finally:
    keyboard.release("a")

print("Test completed")
