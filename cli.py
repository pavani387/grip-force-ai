"""
Command-Line Interface (CLI) for RoboGrip AI Grip Force Calculation.
Usage: python cli.py --mass 1.5 --friction 0.45 --accel 2.2 --material corrugated_cardboard
"""
import argparse
import json
from src.predict import GripForcePredictor


def main():
    parser = argparse.ArgumentParser(description="RoboGrip AI — Grip Force Prediction CLI")
    parser.add_argument("--mass", type=float, default=1.5, help="Payload mass in kg")
    parser.add_argument("--material", type=str, default="corrugated_cardboard", help="Packaging material")
    parser.add_argument("--friction", type=float, default=0.48, help="Surface friction coefficient")
    parser.add_argument("--accel", type=float, default=2.2, help="Arm max acceleration in m/s^2")
    parser.add_argument("--gripper", type=str, default="2_finger_parallel_silicone", help="Gripper type")
    parser.add_argument("--yield_force", type=float, default=120.0, help="Package crush yield limit in N")

    args = parser.parse_args()
    predictor = GripForcePredictor()

    payload = {
        "mass_kg": args.mass,
        "packaging_material": args.material,
        "friction_coefficient": args.friction,
        "arm_acceleration_mps2": args.accel,
        "gripper_type": args.gripper,
        "yield_crush_force_n": args.yield_force
    }

    res = predictor.predict_grasp(payload)
    print("=" * 60)
    print(" 🦾 ROBOGRIP AI — WAREHOUSE GRIP FORCE PREDICTION")
    print("=" * 60)
    print(f" Optimal Grip Force:     {res['optimal_grip_force_n']:.2f} N")
    print(f" Coulomb Min Slip Limit: {res['coulomb_min_force_n']:.2f} N")
    print(f" Slip Safety Margin:     +{res['slip_margin_pct']:.1f}%")
    print(f" Deformation Risk:       {res['deformation_risk_pct']:.1f}% of yield limit")
    print(f" Grasp Status:           {res['status_badge']}")
    print(f" Gripper Servo Target:   {res['servo_current_pwm_pct']:.1f}% PWM")
    print(f" Inference Latency:      {res['inference_latency_ms']:.2f} ms")
    print("-" * 60)
    print(f" Recommendation: {res['recommended_action']}")
    print("=" * 60)


if __name__ == "__main__":
    main()
