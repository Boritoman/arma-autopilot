
import cv2
import dxcam
import numpy as np
from controller import PIDController
from input_control import KeyboardSteering


def nothing(value):
    pass


# Настройки распознавания
cv2.namedWindow("Settings")

cv2.createTrackbar("S Max", "Settings", 65, 255, nothing)
cv2.createTrackbar("V Min", "Settings", 125, 255, nothing)
cv2.createTrackbar("Car Center", "Settings", 520, 959, nothing)
cv2.createTrackbar("Autopilot", "Settings", 0, 1, nothing)

# Создание PID-регулятора
controller = PIDController()

# Область поиска дороги
polygon = np.array([
    [280, 282],
    [370, 248],
    [650, 248],
    [720, 282]
], dtype=np.int32)

roi = np.zeros((540, 960), dtype=np.uint8)
cv2.fillPoly(roi, [polygon], 255)

kernel = np.ones((3, 3), np.uint8)

# Запуск захвата экрана
camera = dxcam.create(
    output_idx=0,
    output_color="BGR"
)


camera.start(target_fps=60, video_mode=False)
driver = KeyboardSteering(test_only=False)
last_switch = 0
print("Keyboard controller started", flush=True)

try:
    while True:
        switch = cv2.getTrackbarPos("Autopilot", "Settings")

        if switch != last_switch:
            if switch == 1:
                driver.arm()
            else:
                driver.stop()

            last_switch = switch

        frame = camera.get_latest_frame()

        if frame is None:
            continue

        frame = cv2.resize(frame, (960, 540))

        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # Получение настроек
        s_max = cv2.getTrackbarPos("S Max", "Settings")
        v_min = cv2.getTrackbarPos("V Min", "Settings")
        car_center = cv2.getTrackbarPos(
            "Car Center", "Settings"
        )

        # Цветовой фильтр
        lower = np.array([0, 0, v_min])
        upper = np.array([179, s_max, 255])

        mask = cv2.inRange(hsv, lower, upper)

        # Ограничение области поиска
        mask = cv2.bitwise_and(mask, roi)

        # Удаление шума
        mask = cv2.morphologyEx(
            mask, cv2.MORPH_OPEN, kernel
        )

        # Подсветка дороги
        overlay = frame.copy()
        overlay[mask > 0] = (0, 255, 0)

        result = cv2.addWeighted(
            frame, 0.6, overlay, 0.4, 0
        )

        # Поиск центра дороги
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

        # Опорное направление машины
        cv2.line(
            result,
            (car_center, 240),
            (car_center, 320),
            (0, 255, 255),
            2
        )

        # Если дорога найдена
        if len(centers) >= 3:

            road_center = int(np.median(centers))

            # Расчёт отклонения
            error = road_center - car_center

            # Расчёт силы поворота
            steering = controller.update(error)
            driver.update(steering)

            # Центр дороги
            cv2.line(
                result,
                (road_center, 240),
                (road_center, 320),
                (0, 255, 0),
                2
            )

            # Направление коррекции
            if error < -15:
                direction = "LEFT"

            elif error > 15:
                direction = "RIGHT"

            else:
                direction = "STRAIGHT"

            # Отображение направления
            cv2.putText(
                result,
                f"Direction: {direction}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

            # Отображение отклонения
            cv2.putText(
                result,
                f"Error: {error}",
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 255),
                2
            )

            # Отображение силы поворота
            cv2.putText(
                result,
                f"Steering: {steering:.2f}",
                (20, 120),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255, 255, 0),
                2
            )

        # Если дорога потеряна
        else:
            controller.reset()
            driver.update(None)

            cv2.putText(
                result,
                "Road Not Found",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 0, 255),
                2

            )

        # Границы области поиска
        cv2.polylines(
            result,
            [polygon],
            True,
            (255, 255, 0),
            2
        )

        # Отображение окон
        cv2.putText(
            result,
            f"Autopilot: {driver.status}",
            (20, 160),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 255),
            2
        )
        cv2.imshow("Road Detection", result)
        cv2.imshow("Road Mask", mask)

        # Выход по Q
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    driver.close()
    camera.stop()
    cv2.destroyAllWindows()