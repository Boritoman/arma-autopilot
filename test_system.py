import cv2
import dxcam
import numpy as np
from input_control import GamepadSteering

print("STEP 1: Imports OK", flush=True)

cv2.namedWindow("Test Settings")
cv2.namedWindow("Test Camera")

cv2.createTrackbar(
    "Test", "Test Settings", 0, 100, lambda x: None
)

image = np.zeros((540, 960, 3), dtype=np.uint8)

cv2.imshow("Test Camera", image)
cv2.waitKey(100)

print("STEP 2: Windows created", flush=True)

camera = dxcam.create(output_color="BGR")

print("STEP 3: Camera created", flush=True)

driver = GamepadSteering()

print("STEP 4: Gamepad created", flush=True)

print("STEP 5: Starting capture", flush=True)

try:
    while True:
        frame = camera.grab()

        if frame is not None:
            frame = cv2.resize(frame, (960, 540))
            cv2.imshow("Test Camera", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    driver.close()
    cv2.destroyAllWindows()