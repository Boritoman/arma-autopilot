import time
from input_control import GamepadSteering

driver = GamepadSteering()

try:
    print("Switch to the game in 5 seconds")

    driver.arm()

    start = time.perf_counter()

    while time.perf_counter() - start < 9:
        driver.update(0.8)
        print(driver.status, flush=True)
        time.sleep(0.1)

    # Return steering to center
    driver.stop()
    driver.update(0.0)

    print("Steering reset to center")
    print("Controller remains connected")

    while True:
        time.sleep(1)

finally:
    driver.close()