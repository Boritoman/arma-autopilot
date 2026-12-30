import time
import vgamepad as vg
from input_control import game_is_active

gamepad = vg.VX360Gamepad()

try:
    gamepad.reset()
    gamepad.update()

    print("Switch to game in 10 seconds")
    time.sleep(10)

    # Acceleration
    for i in range(3):

        if not game_is_active():
            raise RuntimeError("Game focus lost")

        gamepad.right_trigger(value=255)
        gamepad.left_trigger(value=0)
        gamepad.update()

        print("ACCELERATING", flush=True)
        time.sleep(1)

    # Braking
    if game_is_active():

        gamepad.right_trigger(value=0)
        gamepad.left_trigger(value=150)
        gamepad.update()

        print("BRAKING", flush=True)
        time.sleep(0.7)

    # Neutral position
    gamepad.reset()
    gamepad.update()

    print("NEUTRAL", flush=True)

    while True:
        gamepad.reset()
        gamepad.update()
        time.sleep(0.1)

finally:
    gamepad.reset()
    gamepad.update()