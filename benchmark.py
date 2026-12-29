import dxcam
import time

camera = dxcam.create(output_color="BGR")

print("Переключись на игру. Тест начнётся через 5 секунд.")
time.sleep(5)

camera.start(target_fps=60, video_mode=False)

frames = 0
start = time.perf_counter()

try:
    while time.perf_counter() - start < 10:
        frame = camera.get_latest_frame()

        if frame is not None:
            frames += 1

finally:
    camera.stop()

elapsed = time.perf_counter() - start

print(f"Получено кадров: {frames}")
print(f"Средний FPS: {frames / elapsed:.2f}")