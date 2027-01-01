
import cv2
import mss
import numpy as np
from controller import PIDController
from input_control import GamepadSteering


def nothing(value):
    pass


cv2.namedWindow("Edge Settings", cv2.WINDOW_NORMAL)

settings = [
    ("S Max", 65, 255),
    ("V Min", 70, 255),
    ("Chroma Max", 15, 100),
    ("Canny Low", 40, 255),
    ("Canny High", 100, 255),
    ("ROI Top", 248, 539),
    ("ROI Bottom", 282, 539),
    ("Top Width", 280, 960),
    ("Bottom Width", 440, 960),
    ("ROI Center", 510, 959),
    ("Car Center", 520, 959),
    ("Autopilot", 0, 1)
]

for name, value, maximum in settings:
    cv2.createTrackbar(
        name, "Edge Settings",
        value, maximum, nothing
    )


def get(name):
    return cv2.getTrackbarPos(
        name, "Edge Settings"
    )


def find_edge(edges, x, y, radius=18):

    left = max(0, x - radius)
    right = min(960, x + radius + 1)

    band = edges[
        max(0, y - 2):min(540, y + 3),
        left:right
    ]

    votes = np.sum(band > 0, axis=0)

    candidates = np.where(votes >= 2)[0] + left

    if len(candidates) == 0:
        return None

    return int(
        candidates[np.argmin(
            np.abs(candidates - x)
        )]
    )


clahe = cv2.createCLAHE(
    clipLimit=1.3,
    tileGridSize=(8, 8)
)

kernel = np.ones((3, 3), np.uint8)

controller = PIDController()
driver = GamepadSteering(auto_gas=False)
last_switch = 0
with mss.MSS() as camera:

    monitor = camera.monitors[1]

    while True:

        switch = get("Autopilot")

        if switch != last_switch:
            if switch == 1:
                driver.arm()
            else:
                driver.stop()

            last_switch = switch

        frame = np.array(camera.grab(monitor))

        frame = cv2.cvtColor(
            frame, cv2.COLOR_BGRA2BGR
        )

        frame = cv2.resize(frame, (960, 540))

        # Adjustable ROI
        top = min(get("ROI Top"), 525)
        bottom = max(top + 10, get("ROI Bottom"))

        center = get("ROI Center")
        tw = max(10, get("Top Width") // 2)
        bw = max(10, get("Bottom Width") // 2)

        polygon = np.array([
            [max(0, center - bw), bottom],
            [max(0, center - tw), top],
            [min(959, center + tw), top],
            [min(959, center + bw), bottom]
        ], dtype=np.int32)

        roi = np.zeros((540, 960), dtype=np.uint8)

        cv2.fillPoly(roi, [polygon], 255)

        # HSV and CLAHE
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        h, s, v = cv2.split(hsv)

        enhanced_v = clahe.apply(v)

        enhanced_hsv = cv2.merge(
            (h, s, enhanced_v)
        )

        s_max = get("S Max")
        v_min = get("V Min")

        color_mask = cv2.inRange(
            enhanced_hsv,
            np.array([0, 0, v_min]),
            np.array([179, s_max, 255])
        )

        # LAB filter for shadows
        lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)

        light, a, b = cv2.split(lab)

        a = a.astype(np.float32) - 128
        b = b.astype(np.float32) - 128

        chroma = np.sqrt(a * a + b * b)

        shadow_mask = (
            (chroma <= get("Chroma Max"))
            & (s <= min(s_max + 25, 255))
            & (v >= max(18, v_min // 3))
            & (v <= min(v_min + 20, 255))
        ).astype(np.uint8) * 255

        mask = cv2.bitwise_or(
            color_mask, shadow_mask
        )

        mask = cv2.bitwise_and(mask, roi)

        mask = cv2.morphologyEx(
            mask, cv2.MORPH_OPEN, kernel
        )

        mask = cv2.morphologyEx(
            mask, cv2.MORPH_CLOSE, kernel
        )

        mask = cv2.bitwise_and(mask, roi)

        # Canny edge detection
        gray = cv2.GaussianBlur(
            enhanced_v, (5, 5), 0
        )

        low = get("Canny Low")
        high = max(low + 1, get("Canny High"))

        edges = cv2.Canny(gray, low, high)

        edges = cv2.bitwise_and(edges, roi)

        # Visualization
        overlay = frame.copy()

        overlay[mask > 0] = (0, 255, 0)

        result = cv2.addWeighted(
            frame, 0.65,
            overlay, 0.35,
            0
        )

        result[edges > 0] = (255, 180, 0)

        # Find road boundaries
        centers = []
        center_points = []

        rows = np.linspace(
            top + 4, bottom - 4, 5
        ).astype(int)

        for y in rows:

            pixels = np.where(mask[y] > 0)[0]

            if len(pixels) < 30:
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

            roi_pixels = np.where(roi[y] > 0)[0]

            if len(roi_pixels) == 0:
                continue

            # Ignore boundaries clipped by ROI
            if left <= roi_pixels[0] + 3:
                continue

            if right >= roi_pixels[-1] - 3:
                continue

            left_edge = find_edge(edges, left, y)
            right_edge = find_edge(edges, right, y)

            if left_edge is None or right_edge is None:
                continue

            if right_edge - left_edge < 30:
                continue

            road_center = (
                left_edge + right_edge
            ) // 2

            centers.append(road_center)
            center_points.append((road_center, y))

            cv2.circle(
                result, (left_edge, y),
                4, (255, 0, 0), -1
            )

            cv2.circle(
                result, (right_edge, y),
                4, (255, 0, 0), -1
            )

            cv2.circle(
                result, (road_center, y),
                4, (0, 255, 0), -1
            )

        if len(center_points) >= 3 and np.ptp(
            [p[1] for p in center_points]
        ) >= 8:

            points = np.array(center_points)

            xs = points[:, 0]
            ys = points[:, 1]

            slope, intercept = np.polyfit(ys, xs, 1)

            near_y = int(max(ys))
            far_y = int(min(ys))

            near_center = int(slope * near_y + intercept)
            far_center = int(slope * far_y + intercept)

            target_center = (
                near_center * 0.35
                + far_center * 0.65
            )

            car_center = get("Car Center")
            error = target_center - car_center

            steering = controller.update(error)
            driver.update(steering)

            cv2.line(
                result,
                (near_center, near_y),
                (far_center, far_y),
                (0, 255, 0), 3
            )

            status = "ROAD FOUND"
            color = (0, 255, 0)

        else:
            controller.reset()
            driver.update(None)

            status = "LOW CONFIDENCE"
            color = (0, 0, 255)

        cv2.putText(
            result, status, (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9, color, 2
        )

        cv2.putText(
            result,
            f"Matched rows: {len(centers)}/5",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8, (0, 255, 255), 2
        )

        cv2.polylines(
            result, [polygon], True,
            (0, 255, 255), 2
        )

        cv2.putText(
            result,
            f"Autopilot: {driver.status}",
            (20, 120),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8, (0, 255, 255), 2
        )

        cv2.imshow("Road Edges", result)
        cv2.imshow("Edge Mask", edges)
        cv2.imshow("Road Mask", mask)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

driver.close()
cv2.destroyAllWindows()
