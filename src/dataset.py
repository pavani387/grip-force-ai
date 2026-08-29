"""
Synthetic Warehouse Grasp Dataset Generator.
Simulates 3,000 realistic robotic pick-and-place grasp trials with physics-grounded
contact mechanics, Coulomb friction, dynamic acceleration, and elasticity thresholds.
"""
from pathlib import Path
import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).parent.parent / "data"
DATASET_PATH = DATA_DIR / "warehouse_grasp_dataset.csv"

PACKAGING_MATERIALS = [
    "corrugated_cardboard",
    "polypropylene_film",
    "molded_pulp",
    "glass_ceramic",
    "rigid_hdpe",
    "aluminum_can",
    "shrink_wrapped_bundle",
    "flexible_polybag"
]

GRIPPER_TYPES = [
    "2_finger_parallel_silicone",
    "3_finger_adaptive_soft",
    "vacuum_hybrid_suction",
    "rigid_steel_v_jaw"
]

GRASP_ORIENTATIONS = [
    "vertical_top_pick",
    "horizontal_side_pinch",
    "diagonal_45_degree"
]


def generate_synthetic_grasp_dataset(n_samples: int = 3000, random_state: int = 42) -> pd.DataFrame:
    np.random.seed(random_state)
    records = []

    for i in range(n_samples):
        # 1. Physical properties
        mass_kg = float(np.random.choice([
            np.random.uniform(0.05, 0.5),   # Light items (40%)
            np.random.uniform(0.5, 3.0),    # Medium packages (40%)
            np.random.uniform(3.0, 12.0)    # Heavy parcels (20%)
        ], p=[0.4, 0.4, 0.2]))

        material = np.random.choice(PACKAGING_MATERIALS)
        gripper = np.random.choice(GRIPPER_TYPES)
        orientation = np.random.choice(GRASP_ORIENTATIONS)

        # Baseline friction & stiffness parameters per material
        material_physics = {
            "corrugated_cardboard": {"mu": (0.40, 0.65), "E_mpa": (8, 25), "yield_N": (40, 180)},
            "polypropylene_film": {"mu": (0.22, 0.45), "E_mpa": (150, 400), "yield_N": (60, 220)},
            "molded_pulp": {"mu": (0.45, 0.70), "E_mpa": (4, 15), "yield_N": (20, 75)},
            "glass_ceramic": {"mu": (0.18, 0.35), "E_mpa": (50000, 70000), "yield_N": (150, 450)},
            "rigid_hdpe": {"mu": (0.28, 0.48), "E_mpa": (600, 1200), "yield_N": (120, 350)},
            "aluminum_can": {"mu": (0.25, 0.42), "E_mpa": (65000, 75000), "yield_N": (25, 85)},
            "shrink_wrapped_bundle": {"mu": (0.35, 0.55), "E_mpa": (15, 60), "yield_N": (45, 140)},
            "flexible_polybag": {"mu": (0.30, 0.50), "E_mpa": (2, 8), "yield_N": (15, 50)}
        }[material]

        friction_coeff = float(np.random.uniform(*material_physics["mu"]))
        elasticity_mpa = float(np.random.uniform(*material_physics["E_mpa"]))
        yield_crush_N = float(np.random.uniform(*material_physics["yield_N"]))

        # 2. Dimensions
        width_mm = float(np.random.uniform(30.0, 380.0))
        height_mm = float(np.random.uniform(30.0, 450.0))
        contact_area_cm2 = float(np.random.uniform(4.0, 50.0))
        com_offset_mm = float(np.random.exponential(scale=12.0)) # Center of mass eccentricity

        # 3. Dynamic robotic motion
        arm_accel_mps2 = float(np.random.uniform(0.5, 4.5)) # Up to ~0.45g
        arm_velocity_mps = float(np.random.uniform(0.2, 2.5))
        angular_vel_rads = float(np.random.uniform(0.0, 2.8))
        vibration_jerk = float(np.random.uniform(0.1, 2.0))
        humidity_pct = float(np.random.uniform(25.0, 80.0))

        # Adjust friction for humidity on cardboard / pulp
        if material in ["corrugated_cardboard", "molded_pulp"] and humidity_pct > 65.0:
            friction_coeff *= 0.88
            yield_crush_N *= 0.82

        # 4. Physics Coulomb force calculation + safety margin
        gravity = 9.81
        eff_accel = ((gravity + arm_accel_mps2)**2 + (arm_accel_mps2 * 0.7)**2)**0.5
        dynamic_inertial_force = mass_kg * eff_accel

        # Additional moment of inertia load from COM offset
        lever_arm = (com_offset_mm / 1000.0)
        rotational_load = mass_kg * (angular_vel_rads**2) * lever_arm * 10.0

        total_shear_force = dynamic_inertial_force + rotational_load + (vibration_jerk * mass_kg * 0.5)

        # Gripper multiplier
        gripper_factor = {
            "2_finger_parallel_silicone": 1.0,
            "3_finger_adaptive_soft": 0.82,  # Wraps around object
            "vacuum_hybrid_suction": 0.65,   # Suction shares load
            "rigid_steel_v_jaw": 1.25        # High slip tendency
        }[gripper]

        f_coulomb_min = total_shear_force / (2.0 * friction_coeff) * gripper_factor

        # Optimal grip force = Coulomb min * dynamic safety factor (1.30 to 1.50)
        safety_factor = 1.35 + (vibration_jerk * 0.08)
        optimal_grip_force = float(f_coulomb_min * safety_factor)

        # Add Gaussian measurement noise (+- 2.5%)
        optimal_grip_force = max(1.0, optimal_grip_force * np.random.normal(1.0, 0.025))

        # Check slip and crush labels
        is_safe_grasp = optimal_grip_force < (yield_crush_N * 0.90)
        slip_probability = float(np.clip(np.exp(- (optimal_grip_force / max(0.1, f_coulomb_min)) * 2.0) * 100.0, 0.05, 99.0))
        deformation_risk = float(np.clip((optimal_grip_force / max(1.0, yield_crush_N)) * 100.0, 0.1, 100.0))

        records.append({
            "sample_id": f"GRASP-{10000 + i}",
            "mass_kg": round(mass_kg, 3),
            "packaging_material": material,
            "friction_coefficient": round(friction_coeff, 3),
            "elasticity_modulus_mpa": round(elasticity_mpa, 2),
            "yield_crush_force_n": round(yield_crush_N, 1),
            "width_mm": round(width_mm, 1),
            "height_mm": round(height_mm, 1),
            "contact_area_cm2": round(contact_area_cm2, 2),
            "com_offset_mm": round(com_offset_mm, 2),
            "gripper_type": gripper,
            "grasp_orientation": orientation,
            "arm_acceleration_mps2": round(arm_accel_mps2, 2),
            "arm_velocity_mps": round(arm_velocity_mps, 2),
            "angular_velocity_rads": round(angular_vel_rads, 2),
            "vibration_jerk_index": round(vibration_jerk, 2),
            "ambient_humidity_pct": round(humidity_pct, 1),
            "optimal_grip_force_n": round(optimal_grip_force, 2),
            "slip_probability_pct": round(slip_probability, 1),
            "deformation_risk_pct": round(deformation_risk, 1),
            "is_safe_grasp": int(is_safe_grasp)
        })

    df = pd.DataFrame(records)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(DATASET_PATH, index=False)
    return df


def get_or_create_grasp_dataset() -> pd.DataFrame:
    if DATASET_PATH.exists():
        return pd.read_csv(DATASET_PATH)
    return generate_synthetic_grasp_dataset(3000)
