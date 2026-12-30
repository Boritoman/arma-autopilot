import pyautogui
import time

print("Test started")
print("Place mouse over A on virtual keyboard")

time.sleep(10)

print("Mouse position:", pyautogui.position())

for i in range(5):
    pyautogui.click()
    print(f"Click {i + 1} sent")
    time.sleep(0.5)

print("Test completed")