"""
Automated Test Suite for RoboGrip AI Platform.
Tests dataset generation, feature engineering, ML models, inference safety limits,
tactile streaming, SKU catalog, and role-based authentication.
"""
import unittest
import numpy as np
import pandas as pd

from src.auth import authenticate_user, create_system_user, list_all_users
from src.dataset import generate_synthetic_grasp_dataset, get_or_create_grasp_dataset
from src.explainability import simulate_trajectory_what_if
from src.fleet_manager import get_fleet_telemetry
from src.models import get_model_zoo
from src.predict import GripForcePredictor
from src.preprocessor import RoboticPhysicsFeatureEngineer
from src.sku_manager import add_new_sku, get_all_skus
from src.tactile_stream import get_live_tactile_sample


class TestRoboGripAI(unittest.TestCase):

    def test_dataset_generation(self):
        df = generate_synthetic_grasp_dataset(n_samples=200)
        self.assertEqual(len(df), 200)
        self.assertIn("optimal_grip_force_n", df.columns)
        self.assertIn("mass_kg", df.columns)
        self.assertTrue((df["optimal_grip_force_n"] > 0).all())

    def test_physics_feature_engineer(self):
        df_raw = pd.DataFrame([{
            "mass_kg": 2.0,
            "friction_coefficient": 0.4,
            "elasticity_modulus_mpa": 15.0,
            "yield_crush_force_n": 100.0,
            "width_mm": 100.0,
            "height_mm": 200.0,
            "contact_area_cm2": 20.0,
            "com_offset_mm": 10.0,
            "arm_acceleration_mps2": 2.0,
            "arm_velocity_mps": 1.0,
            "angular_velocity_rads": 0.5,
            "vibration_jerk_index": 0.5,
            "ambient_humidity_pct": 50.0,
            "packaging_material": "corrugated_cardboard",
            "gripper_type": "2_finger_parallel_silicone",
            "grasp_orientation": "vertical_top_pick"
        }])
        engineer = RoboticPhysicsFeatureEngineer()
        df_trans = engineer.transform(df_raw)
        self.assertIn("dynamic_inertial_load_n", df_trans.columns)
        self.assertIn("coulomb_base_force_n", df_trans.columns)
        self.assertIn("aspect_ratio", df_trans.columns)
        self.assertAlmostEqual(df_trans["aspect_ratio"].iloc[0], 2.0)

    def test_model_zoo_structure(self):
        zoo = get_model_zoo()
        self.assertGreaterEqual(len(zoo), 5)
        self.assertIn("GradientBoostingRegressor", zoo)
        self.assertIn("RandomForestRegressor", zoo)

    def test_prediction_engine_safety_limits(self):
        predictor = GripForcePredictor()
        res = predictor.predict_grasp({
            "mass_kg": 1.5,
            "friction_coefficient": 0.5,
            "arm_acceleration_mps2": 2.0,
            "yield_crush_force_n": 120.0,
            "packaging_material": "corrugated_cardboard"
        })
        self.assertIn("optimal_grip_force_n", res)
        self.assertIn("slip_margin_pct", res)
        self.assertGreater(res["optimal_grip_force_n"], res["coulomb_min_force_n"])
        self.assertLess(res["optimal_grip_force_n"], 120.0)

    def test_tactile_stream_simulation(self):
        sample = get_live_tactile_sample(target_force_n=20.0, mass_kg=1.0, mu=0.5)
        self.assertIn("normal_force_fn", sample)
        self.assertIn("shear_force_ft", sample)
        self.assertIn("sensor_quadrants_n", sample)
        self.assertEqual(len(sample["sensor_quadrants_n"]), 4)

    def test_sku_manager_crud(self):
        skus = get_all_skus()
        self.assertGreaterEqual(len(skus), 5)
        new_res = add_new_sku({
            "name": "Test Fragile Sensor Box",
            "category": "Test Electronics",
            "mass_kg": 0.8,
            "friction_coefficient": 0.35,
            "yield_crush_force_n": 85.0
        })
        self.assertTrue(new_res["success"])
        self.assertEqual(get_all_skus()[0]["name"], "Test Fragile Sensor Box")

    def test_fleet_manager_telemetry(self):
        fleet = get_fleet_telemetry()
        self.assertGreaterEqual(len(fleet), 4)
        self.assertEqual(fleet[0]["cell_id"], "CELL-UR10E-01")

    def test_auth_and_user_lifecycle(self):
        # 1. Login success
        auth = authenticate_user("admin", "admin123")
        self.assertTrue(auth["authenticated"])
        self.assertEqual(auth["user"]["role"], "SUPERVISOR")

        # 2. Login fail
        fail = authenticate_user("admin", "wrongpassword")
        self.assertFalse(fail["authenticated"])

        # 3. Create user
        new_user = create_system_user("admin", "tech_john", "pass1234", "John Doe, Technician", "OPERATOR")
        self.assertTrue(new_user["success"])

        # 4. Authenticate new user
        auth_new = authenticate_user("tech_john", "pass1234")
        self.assertTrue(auth_new["authenticated"])


if __name__ == "__main__":
    unittest.main()
