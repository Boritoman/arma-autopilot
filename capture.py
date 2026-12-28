
import cv2
import mss
import numpy as np
import time

print("Запуск захвата экрана...")

with mss.mss() as sct:
    monitor = sct.monitors[1]

    previous_time = time.perf_counter()

    while True:
        # Захват изображения
        frame = np.array(sct.grab(monitor))

        # Преобразование цветов
        frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

        # Уменьшение размера изображения
        frame = cv2.resize(frame, (960, 540))

        # Подсчёт FPS
        current_time = time.perf_counter()
        fps = 1 / max(current_time - previous_time, 0.000001)
        previous_time = current_time

        # Отображение FPS
        cv2.putText(
            frame,
            f"FPS: {fps:.1f}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        # Отображение изображения
        cv2.imshow("Arma Autopilot - Camera", frame)

        # Выход при нажатии Q
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

cv2.destroyAllWindows()
