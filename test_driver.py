from input_control import GamepadSteering
import time

driver = GamepadSteering()

print("Controller created")
print("Open joy.cpl now")

try:
    while True:
        time.sleep(1)

finally:
    driver.close()