import pyautogui
import time

print("Test starts in 5 seconds")
time.sleep(5)

for i in range(5):
    pyautogui.click()
    print(f"Click {i + 1}")
    time.sleep(1)

print("Test completed")
