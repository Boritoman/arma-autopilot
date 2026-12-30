
import pydirectinput
import time

print("Test starts in 5 seconds")

time.sleep(5)

try:
    print("Turning LEFT")

    pydirectinput.keyDown("a")
    time.sleep(3)
    pydirectinput.keyUp("a")

    time.sleep(1)

    print("Turning RIGHT")

    pydirectinput.keyDown("d")
    time.sleep(3)
    pydirectinput.keyUp("d")

finally:
    pydirectinput.keyUp("a")
    pydirectinput.keyUp("d")

print("Test finished")
