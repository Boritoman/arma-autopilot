import time
import vgamepad as vg
from input_control import game_is_active

gamepad = vg.VX360Gamepad()

try:
    gamepad.reset()
    gamepad.update()

    print("Switch to game in 10 seconds")
    time.sleep(10)

    print("Game active:", game_is_active())

    for i in range(5):

        if not game_is_active():
            print("GAME FOCUS LOST")
            break

        gamepad.right_trigger(value=255)
        gamepad.left_trigger(value=0)
        gamepad.update()

        print(f"GAS 100% - second {i + 1}", flush=True)

        time.sleep(1)

    gamepad.reset()
    gamepad.update()

    print("GAS RELEASED")

    while True:
        gamepad.reset()
        gamepad.update()
        time.sleep(0.1)

finally:
    gamepad.reset()
    gamepad.update()