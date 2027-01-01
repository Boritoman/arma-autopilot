
import cv2
import mss
import numpy as np


def nothing(value):
    pass


cv2.namedWindow("Filter Settings", cv2.WINDOW_NORMAL)

cv2.createTrackbar(
    "S Max", "Filter Settings", 85, 255, nothing
)

cv2.createTrackbar(
    "V Min", "Filter Settings", 70, 255, nothing
)

cv2.createTrackbar(
    "Chroma Max", "Filter Settings", 25, 100, nothing
)

cv2.createTrackbar(
    "Shadow Assist", "Filter Settings", 1, 1, nothing
)

polygon = np.array([
    [280, 282],
    [370, 248],
    [650, 248],
    [720, 282]
], dtype=np.int32)

roi = np.zeros((540, 960), dtype=np.uint8)

cv2.fillPoly(roi, [polygon], 255)

clahe = cv2.createCLAHE(
    clipLimit=1.3,
    tileGridSize=(8, 8)
)

kernel = np.ones((3, 3), np.uint8)

with mss.MSS() as camera:

    monitor = camera.monitors[1]

    while True:

        frame = np.array(camera.grab(monitor))

        frame = cv2.cvtColor(
            frame, cv2.COLOR_BGRA2BGR
        )

        frame = cv2.resize(frame, (960, 540))

        s_max = cv2.getTrackbarPos(
            "S Max", "Filter Settings"
        )

        v_min = cv2.getTrackbarPos(
            "V Min", "Filter Settings"
        )

        chroma_max = cv2.getTrackbarPos(
            "Chroma Max", "Filter Settings"
        )

        shadow_assist = cv2.getTrackbarPos(
            "Shadow Assist", "Filter Settings"
        )

        # HSV
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        h, s, v = cv2.split(hsv)

        enhanced_v = clahe.apply(v)

        enhanced_hsv = cv2.merge(
            (h, s, enhanced_v)
        )

        # Original road filter
        old_mask = cv2.inRange(
            enhanced_hsv,
            np.array([0, 0, v_min]),
            np.array([179, s_max, 255])
        )

        old_mask = cv2.bitwise_and(old_mask, roi)

        old_mask = cv2.morphologyEx(
            old_mask, cv2.MORPH_OPEN, kernel
        )

        # LAB color analysis
        lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)

        light, a, b = cv2.split(lab)

        a = a.astype(np.float32) - 128
        b = b.astype(np.float32) - 128

        chroma = np.sqrt(a * a + b * b)

        # Detect low-color surfaces in shadows
        shadow_mask = (
            (chroma <= chroma_max)
            & (s <= min(s_max + 25, 255))
            & (v >= max(18, v_min // 3))
            & (v <= min(v_min + 20, 255))
        ).astype(np.uint8) * 255

        shadow_mask = cv2.bitwise_and(
            shadow_mask, roi
        )

        # Combine filters
        if shadow_assist == 1:

            new_mask = cv2.bitwise_or(
                old_mask, shadow_mask
            )

        else:

            new_mask = old_mask.copy()

        new_mask = cv2.morphologyEx(
            new_mask,
            cv2.MORPH_CLOSE,
            kernel
        )

        new_mask = cv2.bitwise_and(
            new_mask, roi
        )

        # Old filter visualization
        old_overlay = frame.copy()

        old_overlay[old_mask > 0] = (0, 255, 0)

        old_result = cv2.addWeighted(
            frame, 0.6,
            old_overlay, 0.4,
            0
        )

        # Improved filter visualization
        new_overlay = frame.copy()

        new_overlay[new_mask > 0] = (0, 255, 0)

        new_result = cv2.addWeighted(
            frame, 0.6,
            new_overlay, 0.4,
            0
        )

        cv2.polylines(
            old_result, [polygon], True,
            (0, 255, 255), 2
        )

        cv2.polylines(
            new_result, [polygon], True,
            (0, 255, 255), 2
        )

        cv2.putText(
            old_result,
            "OLD FILTER",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1, (0, 255, 255), 2
        )

        cv2.putText(
            new_result,
            "NEW FILTER",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1, (0, 255, 0), 2
        )

        cv2.imshow("Old Road Filter", old_result)
        cv2.imshow("New Road Filter", new_result)
        cv2.imshow("New Road Mask", new_mask)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

cv2.destroyAllWindows()
