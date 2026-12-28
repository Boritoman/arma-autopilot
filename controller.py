
import time
import math


class PIDController:

    def __init__(self, kp=0.85, ki=0.0, kd=0.08):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.reset()

    def reset(self):
        self.integral = 0.0
        self.previous_error = 0.0
        self.filtered_error = None
        self.last_time = None

    def update(self, error):
        now = time.perf_counter()
        error = error / 100.0

        if self.last_time is None:
            dt = 1 / 30
            self.filtered_error = error
            self.previous_error = error
        else:
            dt = max(now - self.last_time, 0.001)

            if dt > 0.4:
                self.reset()
                return 0.0

        self.last_time = now

        alpha = 1 - math.exp(-dt / 0.18)

        self.filtered_error += alpha * (
            error - self.filtered_error
        )

        error = self.filtered_error

        self.integral += error * dt
        self.integral = max(-1.0, min(1.0, self.integral))

        derivative = (
            error - self.previous_error
        ) / dt

        output = (
            self.kp * error
            + self.ki * self.integral
            + self.kd * derivative
        )

        self.previous_error = error

        return max(-1.0, min(1.0, output))
