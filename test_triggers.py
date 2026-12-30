import vgamepad as vg
import time

gamepad = vg.VX360Gamepad()

print("Open joy.cpl - Properties")

time.sleep(15)

try:
    while True:
        print("RT - GAS", flush=True)

        gamepad.right_trigger(value=255)
        gamepad.left_trigger(value=0)
        gamepad.update()

        time.sleep(5)

        print("LT - BRAKE", flush=True)

        gamepad.right_trigger(value=0)
        gamepad.left_trigger(value=255)
        gamepad.update()

        time.sleep(5)

        print("NEUTRAL", flush=True)

        gamepad.reset()
        gamepad.update()

        time.sleep(5)

finally:
    gamepad.reset()
    gamepad.update()