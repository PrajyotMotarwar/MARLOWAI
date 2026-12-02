"""Day and night lighting system for the Marlow AI 2D Minecraft Headquarters."""

import math
from typing import Any, Optional


class DayNightCycle:
    """Simulates day and night cycle progression and 2D sky/ambient tinting."""

    def __init__(
        self,
        cycle_duration_seconds: float = 300.0,  # 5 minutes full cycle
        start_time_ratio: float = 0.25,        # 0.25 = morning / 06:00
    ) -> None:
        self.duration = cycle_duration_seconds
        self.time_ratio = start_time_ratio  # 0.0 to 1.0 (0.0 = midnight, 0.5 = noon)
        self.sky_hex: str = "#87CEEB"
        self.ambient_level: int = 200
        self.sun_angle_degrees: float = 0.0
        self.is_day: bool = True

    def setup_lights(self) -> None:
        """Initialize 2D ambient lighting state."""
        self.update(0.0)

    def update(self, dt: float) -> None:
        """Progress time of day and compute 2D sky color & ambient brightness."""
        self.time_ratio = (self.time_ratio + (dt / self.duration)) % 1.0
        self.sun_angle_degrees = (self.time_ratio * 360.0) - 90.0
        sun_altitude = math.sin(self.time_ratio * 2.0 * math.pi)
        self.is_day = sun_altitude > 0.0

        if self.is_day:
            if sun_altitude < 0.2:
                self.sky_hex = "#D97746"
                self.ambient_level = 140
            else:
                self.sky_hex = "#87CEEB"
                self.ambient_level = 200
        else:
            self.sky_hex = "#0B0E1B"
            self.ambient_level = 70

    def get_clock_string(self) -> str:
        """Return 24-hour formatted time (e.g. 08:30)."""
        total_minutes = int(self.time_ratio * 24.0 * 60.0)
        hours = (total_minutes // 60) % 24
        minutes = total_minutes % 60
        return f"{hours:02d}:{minutes:02d}"
