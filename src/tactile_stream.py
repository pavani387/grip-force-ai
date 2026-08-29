"""
Real-Time 50Hz Tactile Sensor Stream Simulator.
Streams high-frequency normal force, tangential shear force, friction ratio,
and detects dynamic micro-slip events in real time.
"""
from datetime import datetime
import numpy as np
from typing import Any, Dict, List

class TactileSensorStreamer:
    def __init__(self):
        self.step_counter = 0

    def generate_tactile_sample(self, target_force_n: float = 24.5, mass_kg: float = 1.2, mu: float = 0.45) -> Dict[str, Any]:
        self.step_counter += 1
        t = self.step_counter * 0.05  # 50Hz (20ms step)

        # Micro-vibrations and oscillation
        vib = 0.8 * np.sin(2 * np.pi * 3.5 * t) + 0.3 * np.random.normal(0, 0.4)
        current_fn = max(0.1, target_force_n + vib)

        # Shear force Ft varies with acceleration phase
        accel_pulse = 2.0 * np.sin(2 * np.pi * 0.8 * t)
        current_ft = max(0.05, (mass_kg * (9.81 + accel_pulse) / 2.0) + (vib * 0.5))

        # Dynamic friction ratio Ft / Fn
        friction_ratio = current_ft / max(0.1, current_fn)
        is_micro_slip = friction_ratio > (mu * 0.85)

        # 4-quadrant tactile pressure array (4 contact sensors on gripper pad)
        q1 = round(current_fn * 0.26 + np.random.uniform(-0.3, 0.3), 2)
        q2 = round(current_fn * 0.24 + np.random.uniform(-0.3, 0.3), 2)
        q3 = round(current_fn * 0.25 + np.random.uniform(-0.3, 0.3), 2)
        q4 = round(current_fn * 0.25 + np.random.uniform(-0.3, 0.3), 2)

        return {
            "timestamp": datetime.now().strftime("%H:%M:%S.%f")[:-3],
            "step": self.step_counter,
            "normal_force_fn": round(current_fn, 2),
            "shear_force_ft": round(current_ft, 2),
            "friction_ratio": round(friction_ratio, 3),
            "friction_limit_mu": round(mu, 2),
            "micro_slip_detected": bool(is_micro_slip),
            "sensor_quadrants_n": {"Q1_TopLeft": q1, "Q2_TopRight": q2, "Q3_BottomLeft": q3, "Q4_BottomRight": q4}
        }

STREAMER_INSTANCE = TactileSensorStreamer()

def get_live_tactile_sample(target_force_n: float = 24.5, mass_kg: float = 1.2, mu: float = 0.45) -> Dict[str, Any]:
    return STREAMER_INSTANCE.generate_tactile_sample(target_force_n, mass_kg, mu)
