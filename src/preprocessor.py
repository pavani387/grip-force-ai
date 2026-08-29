"""
Physics-Grounded Feature Engineering Transformer for Robotic Grasping.
Computes non-linear physical interactions: inertial load, aspect ratio, contact pressure,
dynamic Coulomb slip baseline, and material compressibility index.
"""
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin

FEATURE_NAMES = [
    "mass_kg",
    "friction_coefficient",
    "elasticity_modulus_mpa",
    "yield_crush_force_n",
    "width_mm",
    "height_mm",
    "contact_area_cm2",
    "com_offset_mm",
    "arm_acceleration_mps2",
    "arm_velocity_mps",
    "angular_velocity_rads",
    "vibration_jerk_index",
    "ambient_humidity_pct",
    "packaging_material",
    "gripper_type",
    "grasp_orientation"
]

NUMERIC_FEATURES = [
    "mass_kg",
    "friction_coefficient",
    "elasticity_modulus_mpa",
    "yield_crush_force_n",
    "width_mm",
    "height_mm",
    "contact_area_cm2",
    "com_offset_mm",
    "arm_acceleration_mps2",
    "arm_velocity_mps",
    "angular_velocity_rads",
    "vibration_jerk_index",
    "ambient_humidity_pct",
    "dynamic_inertial_load_n",
    "aspect_ratio",
    "coulomb_base_force_n",
    "rotational_moment_n",
    "surface_compliance_index"
]

CATEGORICAL_FEATURES = [
    "packaging_material",
    "gripper_type",
    "grasp_orientation"
]


class RoboticPhysicsFeatureEngineer(BaseEstimator, TransformerMixin):
    """Engineers explicit physics-based interaction terms for regression models."""

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        df = X.copy() if isinstance(X, pd.DataFrame) else pd.DataFrame(X)

        # 1. Total dynamic inertial load: m * sqrt((g + a_z)^2 + a_x^2)
        gravity = 9.81
        eff_accel = np.sqrt((gravity + df["arm_acceleration_mps2"])**2 + (df["arm_acceleration_mps2"] * 0.7)**2)
        df["dynamic_inertial_load_n"] = df["mass_kg"] * eff_accel

        # 2. Aspect ratio of package (Height / Width)
        df["aspect_ratio"] = df["height_mm"] / np.maximum(df["width_mm"], 1.0)

        # 3. Base Coulomb normal force required: F_load / (2 * mu)
        df["coulomb_base_force_n"] = df["dynamic_inertial_load_n"] / (2.0 * np.maximum(df["friction_coefficient"], 0.05))

        # 4. Rotational moment from COM offset: m * w^2 * r
        df["rotational_moment_n"] = df["mass_kg"] * (df["angular_velocity_rads"]**2) * (df["com_offset_mm"] / 1000.0) * 10.0

        # 5. Surface compliance index: Contact Area / log(Elasticity)
        df["surface_compliance_index"] = df["contact_area_cm2"] / np.log1p(np.maximum(df["elasticity_modulus_mpa"], 0.1))

        return df
