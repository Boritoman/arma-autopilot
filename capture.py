
import cv2
import dxcam
import time

# Создание камеры DirectX
camera = dxcam.create(
    output_idx=0,
    output_color="BGR"
)

# Запуск захвата
camera.start(
    target_fps=60,
    video_mode=False
)

previous_time = time.perf_counter()
fps = 0

try:
    while True:
        frame = camera.get_latest_frame()

        if frame is None:
            continue

        frame = cv2.resize(frame, (960, 540))

        # Расчёт среднего FPS
        current_time = time.perf_counter()
        delta = current_time - previous_time
        previous_time = current_time

        current_fps = 1 / max(delta, 0.000001)
        fps = fps * 0.9 + current_fps * 0.1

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

        cv2.imshow("Arma Autopilot - DXcam", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    camera.stop()
    cv2.destroyAllWindows()
s