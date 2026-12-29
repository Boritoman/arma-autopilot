
import vgamepad as vg
import time

gamepad = vg.VX360Gamepad()

print("Virtual controller connected")
print("Test starts in 10 seconds")

try:
    time.sleep(10)

    print("LEFT")

    gamepad.left_joystick_float(
        x_value_float=-0.7,
        y_value_float=0.0
    )
    gamepad.update()

    time.sleep(3)

    print("RIGHT")

    gamepad.left_joystick_float(
        x_value_float=0.7,
        y_value_float=0.0
    )
    gamepad.update()

    time.sleep(3)

finally:
    gamepad.reset()
    gamepad.update()

    print("Controller reset")

    time.sleep(3)
