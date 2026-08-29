"""
Helper utility functions for RoboGrip AI.
"""
import logging
from typing import Any, Dict

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("RoboGripAI")

def format_force(n: float) -> str:
    return f"{n:.2f} N"

def calculate_coulomb_limit(mass_kg: float, friction_coeff: float, accel_mps2: float = 2.0, gravity: float = 9.81) -> float:
    total_accel = ((gravity + accel_mps2)**2)**0.5
    f_weight = mass_kg * total_accel
    return max(0.5, f_weight / (2.0 * max(0.05, friction_coeff)))
