
import pygame
import time

pygame.init()
pygame.joystick.init()

if pygame.joystick.get_count() == 0:
    print("Gamepad not found")
    exit()

joystick = pygame.joystick.Joystick(0)
joystick.init()

print("Gamepad:", joystick.get_name())

try:
    while True:
        pygame.event.pump()

        axes = [
            round(joystick.get_axis(i), 2)
            for i in range(joystick.get_numaxes())
        ]

        print("Axes:", axes, flush=True)

        time.sleep(0.2)

except KeyboardInterrupt:
    pygame.quit()
