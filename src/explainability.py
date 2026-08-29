"""
Physics-Based Explainability & What-If Trajectory Simulation.
Simulates impact of arm speed, acceleration, and payload changes on required grip force.
"""
from typing import Any, Dict, List
import numpy as np

def simulate_trajectory_what_if(
    base_mass_kg: float,
    base_friction: float,
    base_yield_n: float,
    accel_steps: List[float] = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]
) -> Dict[str, Any]:
    gravity = 9.81
    results = []
    for a in accel_steps:
        eff_accel = np.sqrt((gravity + a)**2 + (a * 0.7)**2)
        f_min = (base_mass_kg * eff_accel) / (2.0 * max(0.05, base_friction))
        opt_force = round(f_min * 1.35, 2)
        is_safe = opt_force < base_yield_n
        results.append({
            "acceleration_mps2": a,
            "required_grip_force_n": opt_force,
            "coulomb_min_n": round(f_min, 2),
            "is_safe": bool(is_safe),
            "crush_percentage": round((opt_force / max(1.0, base_yield_n)) * 100.0, 1)
        })
    return {
        "mass_kg": base_mass_kg,
        "friction": base_friction,
        "yield_crush_n": base_yield_n,
        "trajectory_simulations": results
    }
