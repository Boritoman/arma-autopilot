import vgamepad as vg
import time

gamepad = vg.VX360Gamepad()

print("Controller connected")
print("Steering set to ZERO")

try:
    while True:
        gamepad.reset()

        gamepad.left_joystick(
            x_value=0,
            y_value=0
        )

        gamepad.update()

        time.sleep(0.02)

finally:
    gamepad.reset()
    gamepad.update()