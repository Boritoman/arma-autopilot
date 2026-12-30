import time
import vgamepad as vg

gamepad = vg.VX360Gamepad()

try:
    gamepad.reset()
    gamepad.update()

    print("RT will be pressed in 10 seconds")
    time.sleep(10)

    print("RT pressed")

    gamepad.right_trigger(value=255)
    gamepad.update()

    time.sleep(2)

    gamepad.reset()
    gamepad.update()

    print("RT released")

    while True:
        time.sleep(1)

finally:
    gamepad.reset()
    gamepad.update()