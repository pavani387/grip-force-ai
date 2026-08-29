"""
Robotic Arm Fleet & Picking Cell Telemetry Manager.
Tracks active warehouse cells, arm kinematics, gripper motor current/temperature,
and predictive maintenance health scores.
"""
from typing import Any, Dict, List

FLEET_CELLS: List[Dict[str, Any]] = [
    {
        "cell_id": "CELL-UR10E-01",
        "name": "Robotic Picking Cell #1 (Inbound Induction)",
        "arm_model": "Universal Robots UR10e (6-DOF Cobot)",
        "payload_rating_kg": 12.5,
        "gripper_installed": "Robotiq 2F-85 Adaptive Parallel Gripper",
        "status": "Active • Optimal Grasping",
        "status_color": "#10b981",
        "servo_temp_c": 38.4,
        "motor_current_a": 1.82,
        "cycle_time_sec": 4.2,
        "picks_completed_today": 2840,
        "success_rate_pct": 99.82,
        "health_score_pct": 98
    },
    {
        "cell_id": "CELL-KUKA-02",
        "name": "Robotic Bin-Picking Cell #2 (High-Speed Sorter)",
        "arm_model": "KUKA KR CYBERTECH nano (6-Axis Industrial)",
        "payload_rating_kg": 10.0,
        "gripper_installed": "Schunk Co-act EGP-C Soft Finger Module",
        "status": "Active • High Throughput",
        "status_color": "#10b981",
        "servo_temp_c": 41.2,
        "motor_current_a": 2.45,
        "cycle_time_sec": 3.6,
        "picks_completed_today": 3410,
        "success_rate_pct": 99.74,
        "health_score_pct": 96
    },
    {
        "cell_id": "CELL-FANUC-03",
        "name": "Robotic Packaging Cell #3 (Fragile & Glass Line)",
        "arm_model": "Fanuc LR Mate 200iD/7L (High Precision)",
        "payload_rating_kg": 7.0,
        "gripper_installed": "Soft Robotics mGrip Adaptive Modular Pincer",
        "status": "Active • Precision Mode",
        "status_color": "#10b981",
        "servo_temp_c": 36.8,
        "motor_current_a": 1.35,
        "cycle_time_sec": 4.8,
        "picks_completed_today": 1980,
        "success_rate_pct": 99.95,
        "health_score_pct": 99
    },
    {
        "cell_id": "CELL-ABB-04",
        "name": "Robotic Palletizing Cell #4 (Heavy Freight)",
        "arm_model": "ABB IRB 1300 Heavy Payload Arm",
        "payload_rating_kg": 15.0,
        "gripper_installed": "Piab Kenos Vacuum Hybrid Clamping Grid",
        "status": "Maintenance Scheduled • Health 88%",
        "status_color": "#f59e0b",
        "servo_temp_c": 47.8,
        "motor_current_a": 3.12,
        "cycle_time_sec": 5.4,
        "picks_completed_today": 1420,
        "success_rate_pct": 98.90,
        "health_score_pct": 88
    }
]

def get_fleet_telemetry() -> List[Dict[str, Any]]:
    return FLEET_CELLS
