"""Jerk-limited velocity ramp used by the VR chassis teleoperation path."""


class SCurveController:
    def __init__(self, max_velocity, acceleration_time=0.6, smoothness=0.3, dt=0.05):
        self.max_velocity = max(0.0, float(max_velocity))
        self.acceleration_time = max(0.1, float(acceleration_time))
        self.smoothness = max(0.05, min(0.95, float(smoothness)))
        self.dt = max(0.001, float(dt))
        self.current_velocity = 0.0
        self.current_acceleration = 0.0
        self._calculate_physical_params()

    def _calculate_physical_params(self):
        self.max_acceleration = self.max_velocity / self.acceleration_time
        jerk_time = self.acceleration_time * self.smoothness
        self.max_jerk = self.max_acceleration / max(jerk_time, 0.01)

    def update(self, target_velocity):
        target_velocity = max(
            -self.max_velocity,
            min(self.max_velocity, float(target_velocity)),
        )
        velocity_error = target_velocity - self.current_velocity
        desired_acceleration = velocity_error / self.dt
        desired_acceleration = max(
            -self.max_acceleration,
            min(self.max_acceleration, desired_acceleration),
        )

        acceleration_change = desired_acceleration - self.current_acceleration
        max_jerk_change = self.max_jerk * self.dt
        if abs(acceleration_change) > max_jerk_change:
            acceleration_change = (
                max_jerk_change if acceleration_change > 0 else -max_jerk_change
            )

        self.current_acceleration += acceleration_change
        self.current_acceleration = max(
            -self.max_acceleration,
            min(self.max_acceleration, self.current_acceleration),
        )
        self.current_velocity += self.current_acceleration * self.dt
        self.current_velocity = max(
            -self.max_velocity,
            min(self.max_velocity, self.current_velocity),
        )
        return self.current_velocity

    def reset(self):
        self.current_velocity = 0.0
        self.current_acceleration = 0.0

    def update_params(self, max_velocity=None, acceleration_time=None, smoothness=None):
        if max_velocity is not None:
            self.max_velocity = max(0.0, float(max_velocity))
        if acceleration_time is not None:
            self.acceleration_time = max(0.1, float(acceleration_time))
        if smoothness is not None:
            self.smoothness = max(0.05, min(0.95, float(smoothness)))
        self._calculate_physical_params()
