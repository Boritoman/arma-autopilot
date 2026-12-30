
import cv2
import mss
import numpy as np
import time

from controller import PIDController
from input_control import GamepadSteering


def nothing(value):
    pass


# ==========================================
# SETTINGS
# ==========================================

cv2.namedWindow("Settings", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Settings", 450, 220)

cv2.createTrackbar("S Max", "Settings", 85, 255, nothing)
cv2.createTrackbar("V Min", "Settings", 70, 255, nothing)
cv2.createTrackbar("Car Center", "Settings", 520, 959, nothing)
cv2.createTrackbar("Autopilot", "Settings", 0, 1, nothing)

cv2.namedWindow("Road Detection", cv2.WINDOW_NORMAL)
cv2.namedWindow("Road Mask", cv2.WINDOW_NORMAL)

cv2.resizeWindow("Road Detection", 960, 540)
cv2.resizeWindow("Road Mask", 960, 540)


# ==========================================
# CONTROLLER
# ==========================================

controller = PIDController()


# ==========================================
# ROAD AREA
# ==========================================

polygon = np.array([
    [280, 282],
    [370, 248],
    [650, 248],
    [720, 282]
], dtype=np.int32)

roi = np.zeros((540, 960), dtype=np.uint8)

cv2.fillPoly(roi, [polygon], 255)

kernel = np.ones((3, 3), np.uint8)


# ==========================================
# LIGHT CORRECTION
# ==========================================

clahe = cv2.createCLAHE(
    clipLimit=2.0,
    tileGridSize=(8, 8)
)


# ==========================================
# SCREEN CAPTURE
# ==========================================

camera = mss.MSS()
monitor = camera.monitors[1]

print("Camera initialized", flush=True)

driver = GamepadSteering(auto_gas=True)

last_switch = 0
last_frame_time = time.perf_counter()

# Initial preview
preview = np.zeros((540, 960, 3), dtype=np.uint8)

cv2.putText(
    preview,
    "Waiting for screen capture...",
    (30, 60),
    cv2.FONT_HERSHEY_SIMPLEX,
    1,
    (255, 255, 255),
    2
)

cv2.imshow("Road Detection", preview)
cv2.imshow("Road Mask", roi * 0)

print("Road detection started", flush=True)


# ==========================================
# MAIN LOOP
# ==========================================

try:

    while True:

        # Process window events
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

        # Autopilot switch
        switch = cv2.getTrackbarPos(
            "Autopilot", "Settings"
        )

        if switch != last_switch:

            if switch == 1:
                driver.arm()

            else:
                driver.stop()

            last_switch = switch

                # Capture a fresh frame
        frame = np.array(camera.grab(monitor))

        frame = cv2.cvtColor(
            frame, cv2.COLOR_BGRA2BGR
        )

        last_frame_time = time.perf_counter()

        frame = cv2.resize(frame, (960, 540))

        # Convert to HSV
        hsv = cv2.cvtColor(
            frame, cv2.COLOR_BGR2HSV
        )

        # Improve contrast in shadows
        h, s, v = cv2.split(hsv)

        v = clahe.apply(v)

        hsv = cv2.merge((h, s, v))

        # Get settings
        s_max = cv2.getTrackbarPos(
            "S Max", "Settings"
        )

        v_min = cv2.getTrackbarPos(
            "V Min", "Settings"
        )

        car_center = cv2.getTrackbarPos(
            "Car Center", "Settings"
        )

        # Road color filter
        lower = np.array([0, 0, v_min])
        upper = np.array([179, s_max, 255])

        mask = cv2.inRange(
            hsv, lower, upper
        )

        mask = cv2.bitwise_and(mask, roi)

        # Remove noise
        mask = cv2.morphologyEx(
            mask,
            cv2.MORPH_OPEN,
            kernel
        )

        # Highlight detected road
        overlay = frame.copy()

        overlay[mask > 0] = (0, 255, 0)

        result = cv2.addWeighted(
            frame, 0.6,
            overlay, 0.4,
            0
        )

        # Find road center
        centers = []

        for y in [252, 258, 264, 270, 276]:

            pixels = np.where(mask[y] > 0)[0]

            if len(pixels) == 0:
                continue

            groups = np.split(
                pixels,
                np.where(np.diff(pixels) > 1)[0] + 1
            )

            longest = max(groups, key=len)

            if len(longest) < 30:
                continue

            left = int(longest[0])
            right = int(longest[-1])

            center = (left + right) // 2

            centers.append(center)

            cv2.circle(
                result,
                (center, y),
                4,
                (0, 255, 0),
                -1
            )

        # Vehicle center
        cv2.line(
            result,
            (car_center, 240),
            (car_center, 320),
            (0, 255, 255),
            2
        )

        # Road detected
        if len(centers) >= 3:

            road_center = int(np.median(centers))

            error = road_center - car_center

            steering = controller.update(error)

            # Send steering to virtual gamepad
            driver.update(steering)

            # Draw road center
            cv2.line(
                result,
                (road_center, 240),
                (road_center, 320),
                (0, 255, 0),
                2
            )

            if error < -15:
                direction = "LEFT"

            elif error > 15:
                direction = "RIGHT"

            else:
                direction = "STRAIGHT"

            cv2.putText(
                result,
                f"Direction: {direction}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

            cv2.putText(
                result,
                f"Error: {error}",
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 255),
                2
            )

            cv2.putText(
                result,
                f"Steering: {steering:.2f}",
                (20, 120),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255, 255, 0),
                2
            )

        # Road lost
        else:

            controller.reset()

            driver.update(None)

            cv2.putText(
                result,
                "ROAD NOT FOUND",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 0, 255),
                2
            )

        # Autopilot status
        cv2.putText(
            result,
            f"Autopilot: {driver.status}",
            (20, 160),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 255),
            2
        )

        # Draw detection area
        cv2.polylines(
            result,
            [polygon],
            True,
            (255, 255, 0),
            2
        )

        # Show windows
        cv2.imshow("Road Detection", result)
        cv2.imshow("Road Mask", mask)


except KeyboardInterrupt:

    print("Program stopped", flush=True)


finally:

    driver.close()

    camera.close()
    cv2.destroyAllWindows()

    print("All devices disconnected", flush=True)
