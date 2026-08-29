"""
RoboGrip AI Inference & Grasp Evaluation Engine.
Loads the trained pipeline and returns predicted optimal grip force (N), slip margin (%),
crush risk, gripper servo commands, and parameter-level physics attributions.
"""
from pathlib import Path
import time
from typing import Any, Dict, List
import joblib
import numpy as np
import pandas as pd

from src.models import MODELS_DIR

PIPELINE_PATH = MODELS_DIR / "best_grip_pipeline.joblib"


class GripForcePredictor:
    def __init__(self, model_path: Path = PIPELINE_PATH):
        if not model_path.exists():
            from src.dataset import get_or_create_grasp_dataset
            from src.models import get_model_zoo
            from sklearn.model_selection import train_test_split

            df = get_or_create_grasp_dataset()
            X = df.drop(columns=["optimal_grip_force_n", "sample_id", "slip_probability_pct", "deformation_risk_pct", "is_safe_grasp"])
            y = df["optimal_grip_force_n"]
            X_train, _, y_train, _ = train_test_split(X, y, test_size=0.2, random_state=42)

            zoo = get_model_zoo()
            best_pipe = zoo["GradientBoostingRegressor"]
            best_pipe.fit(X_train, y_train)
            model_path.parent.mkdir(parents=True, exist_ok=True)
            joblib.dump(best_pipe, model_path)
            self.pipeline = best_pipe
        else:
            self.pipeline = joblib.load(model_path)

    def predict_grasp(self, params: Dict[str, Any]) -> Dict[str, Any]:
        t0 = time.perf_counter()

        df_input = pd.DataFrame([{
            "mass_kg": float(params.get("mass_kg", 1.2)),
            "packaging_material": str(params.get("packaging_material", "corrugated_cardboard")),
            "friction_coefficient": float(params.get("friction_coefficient", 0.45)),
            "elasticity_modulus_mpa": float(params.get("elasticity_modulus_mpa", 15.0)),
            "yield_crush_force_n": float(params.get("yield_crush_force_n", 80.0)),
            "width_mm": float(params.get("width_mm", 120.0)),
            "height_mm": float(params.get("height_mm", 180.0)),
            "contact_area_cm2": float(params.get("contact_area_cm2", 18.0)),
            "com_offset_mm": float(params.get("com_offset_mm", 5.0)),
            "gripper_type": str(params.get("gripper_type", "2_finger_parallel_silicone")),
            "grasp_orientation": str(params.get("grasp_orientation", "vertical_top_pick")),
            "arm_acceleration_mps2": float(params.get("arm_acceleration_mps2", 2.2)),
            "arm_velocity_mps": float(params.get("arm_velocity_mps", 1.2)),
            "angular_velocity_rads": float(params.get("angular_velocity_rads", 0.5)),
            "vibration_jerk_index": float(params.get("vibration_jerk_index", 0.6)),
            "ambient_humidity_pct": float(params.get("ambient_humidity_pct", 45.0))
        }])

        pred_force = float(self.pipeline.predict(df_input)[0])
        pred_force = max(0.5, round(pred_force, 2))
        latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)

        # Physics validations
        mass = df_input["mass_kg"].iloc[0]
        mu = df_input["friction_coefficient"].iloc[0]
        accel = df_input["arm_acceleration_mps2"].iloc[0]
        yield_force = df_input["yield_crush_force_n"].iloc[0]

        # Minimum required Coulomb slip force
        gravity = 9.81
        eff_accel = np.sqrt((gravity + accel)**2 + (accel * 0.7)**2)
        f_min_coulomb = (mass * eff_accel) / (2.0 * max(0.05, mu))

        # Margins & Risk
        slip_margin_pct = round(min(100.0, ((pred_force - f_min_coulomb) / max(0.1, pred_force)) * 100.0), 1)
        crush_ratio = pred_force / max(1.0, yield_force)
        deformation_risk_pct = round(min(100.0, crush_ratio * 100.0), 1)

        # Grasp Status
        if pred_force >= yield_force:
            status = "CRITICAL_CRUSH_WARNING"
            badge = "Crush Risk Exceeded"
            color = "#ef4444"
        elif pred_force < f_min_coulomb:
            status = "SLIP_WARNING"
            badge = "Slip Detected (< F_coulomb)"
            color = "#f59e0b"
        else:
            status = "OPTIMAL_STABLE_GRASP"
            badge = "Optimal Stable Grasp"
            color = "#10b981"

        # Gripper Servo Actuator Target Command (0-100% current PWM)
        servo_pwm_pct = round(min(100.0, (pred_force / 250.0) * 100.0), 1)

        # Explainability & Attributions
        attributions = [
            {
                "parameter": "Payload Mass",
                "value": f"{mass:.2f} kg",
                "contribution": f"+{(mass * 9.81 / (2*mu) * 0.45):.1f} N",
                "rationale": "Static weight component requiring normal clamping equilibrium."
            },
            {
                "parameter": "Surface Friction (μ)",
                "value": f"{mu:.2f}",
                "contribution": f"{'-' if mu > 0.4 else '+'}{abs(1.0/mu * 4.2):.1f} N",
                "rationale": "Directly sets the Coulomb friction cone boundary."
            },
            {
                "parameter": "Arm Acceleration",
                "value": f"{accel:.1f} m/s²",
                "contribution": f"+{(mass * accel * 0.65):.1f} N",
                "rationale": "Dynamic inertial forces generated during high-speed arm trajectory."
            },
            {
                "parameter": "Crush Threshold",
                "value": f"{yield_force:.1f} N",
                "contribution": f"Safety Cap ({yield_force:.0f} N)",
                "rationale": "Maximum compressive force before packaging structure yields."
            }
        ]

        return {
            "optimal_grip_force_n": pred_force,
            "coulomb_min_force_n": round(f_min_coulomb, 2),
            "slip_margin_pct": max(0.0, slip_margin_pct),
            "deformation_risk_pct": deformation_risk_pct,
            "crush_threshold_n": yield_force,
            "servo_current_pwm_pct": servo_pwm_pct,
            "grasp_status": status,
            "status_badge": badge,
            "status_color": color,
            "inference_latency_ms": latency_ms,
            "attributions": attributions,
            "recommended_action": (
                f"Apply {pred_force:.2f} N normal force with {df_input['gripper_type'].iloc[0].replace('_', ' ').title()}. "
                f"Maintains a +{max(0.0, slip_margin_pct):.1f}% slip safety margin while operating at {deformation_risk_pct:.1f}% of package yield limit."
            )
        }
