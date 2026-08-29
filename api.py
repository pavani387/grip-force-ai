"""
RoboGrip AI — Full-Stack REST API & Web Server.
Serves prediction endpoints, high-frequency tactile telemetry, SKU catalog,
robotic fleet monitoring, pick-and-place cycle simulations, and role-based authentication.
"""
import json
import os
from pathlib import Path
from flask import Flask, jsonify, render_template, request, send_from_directory

from src.auth import authenticate_user, change_user_password, create_system_user, list_all_users, toggle_user_active
from src.explainability import simulate_trajectory_what_if
from src.fleet_manager import get_fleet_telemetry
from src.predict import GripForcePredictor
from src.sku_manager import add_new_sku, get_all_skus
from src.tactile_stream import get_live_tactile_sample

app = Flask(__name__, template_folder="templates", static_folder="templates")
predictor = GripForcePredictor()

# -------------------------------------------------------------
# Web & Static Routes
# -------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")

# -------------------------------------------------------------
# Authentication Endpoints
# -------------------------------------------------------------
@app.route("/api/auth/login", methods=["POST"])
def api_login():
    data = request.get_json() or {}
    u = data.get("username", "")
    p = data.get("password", "")
    res = authenticate_user(u, p)
    if res.get("authenticated"):
        return jsonify({"success": True, "user": res["user"]})
    return jsonify({"success": False, "error": res.get("error", "Authentication failed.")}), 401


@app.route("/api/auth/users", methods=["GET"])
def api_list_users():
    sup = request.args.get("supervisor_username", "admin")
    return jsonify(list_all_users(sup))


@app.route("/api/auth/create-user", methods=["POST"])
def api_create_user():
    data = request.get_json() or {}
    res = create_system_user(
        supervisor_username=data.get("supervisor_username", "admin"),
        new_username=data.get("username", ""),
        new_password=data.get("password", ""),
        full_name=data.get("full_name", ""),
        role=data.get("role", "OPERATOR"),
        email=data.get("email", ""),
        facility_zone=data.get("facility_zone", "Cell #1")
    )
    return jsonify(res)


@app.route("/api/auth/toggle-status", methods=["POST"])
def api_toggle_user_status():
    data = request.get_json() or {}
    res = toggle_user_active(
        supervisor_username=data.get("supervisor_username", "admin"),
        target_username=data.get("target_username", ""),
        active=data.get("active", True)
    )
    return jsonify(res)


@app.route("/api/auth/change-password", methods=["POST"])
def api_change_password():
    data = request.get_json() or {}
    res = change_user_password(
        username=data.get("username", ""),
        old_password=data.get("old_password", ""),
        new_password=data.get("new_password", "")
    )
    return jsonify(res)

# -------------------------------------------------------------
# Robotic Grip Prediction Endpoints
# -------------------------------------------------------------
@app.route("/api/predict", methods=["POST"])
def api_predict_grip():
    data = request.get_json() or {}
    try:
        res = predictor.predict_grasp(data)
        return jsonify({"success": True, "data": res})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# -------------------------------------------------------------
# Tactile Sensor Telemetry
# -------------------------------------------------------------
@app.route("/api/telemetry/stream", methods=["GET"])
def api_telemetry_stream():
    target_f = float(request.args.get("target_force_n", 24.5))
    mass = float(request.args.get("mass_kg", 1.2))
    mu = float(request.args.get("friction_coefficient", 0.45))
    sample = get_live_tactile_sample(target_force_n=target_f, mass_kg=mass, mu=mu)
    return jsonify({"success": True, "telemetry": sample})

# -------------------------------------------------------------
# SKU Packaging Catalog
# -------------------------------------------------------------
@app.route("/api/sku/list", methods=["GET"])
def api_list_skus():
    return jsonify({"success": True, "skus": get_all_skus()})


@app.route("/api/sku/add", methods=["POST"])
def api_add_sku():
    data = request.get_json() or {}
    res = add_new_sku(data)
    return jsonify(res)

# -------------------------------------------------------------
# Fleet Telemetry & Robotic Cells
# -------------------------------------------------------------
@app.route("/api/fleet/status", methods=["GET"])
def api_fleet_status():
    return jsonify({"success": True, "fleet": get_fleet_telemetry()})

# -------------------------------------------------------------
# Model Zoo Benchmark
# -------------------------------------------------------------
@app.route("/api/benchmark", methods=["GET"])
def api_benchmark():
    benchmark_path = Path(__file__).parent / "models" / "model_benchmark.json"
    if benchmark_path.exists():
        with open(benchmark_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return jsonify({"success": True, "benchmark": data})
    return jsonify({"success": False, "error": "Benchmark not found. Run train.py first."}), 404

# -------------------------------------------------------------
# What-If Trajectory Simulation
# -------------------------------------------------------------
@app.route("/api/simulate/trajectory", methods=["POST"])
def api_simulate_trajectory():
    data = request.get_json() or {}
    mass = float(data.get("mass_kg", 1.5))
    friction = float(data.get("friction_coefficient", 0.45))
    yield_n = float(data.get("yield_crush_force_n", 120.0))
    res = simulate_trajectory_what_if(mass, friction, yield_n)
    return jsonify({"success": True, "simulation": res})

# -------------------------------------------------------------
# Automated Pick-and-Place Cycle Simulator
# -------------------------------------------------------------
@app.route("/api/simulate/pick-cycle", methods=["POST"])
def api_simulate_pick_cycle():
    data = request.get_json() or {}
    pred = predictor.predict_grasp(data)
    opt_force = pred["optimal_grip_force_n"]
    crush_limit = pred["crush_threshold_n"]

    steps = [
        {"phase": "Approach & Contact Detection", "progress_pct": 10, "arm_status": "Moving to SKU Grasp Pose", "commanded_force_n": round(opt_force * 0.25, 2), "tactile_state": "Light Contact (4.2 N)", "slip_risk": "Low", "state_color": "#38bdf8"},
        {"phase": "Clamping & Force Build-Up", "progress_pct": 25, "arm_status": "Gripper Servo Engaging Normal Load", "commanded_force_n": opt_force, "tactile_state": f"Target Clamping ({opt_force:.1f} N)", "slip_risk": "Secure", "state_color": "#10b981"},
        {"phase": "Vertical Lift-Off (1.8 m/s²)", "progress_pct": 45, "arm_status": "Overcoming Static Gravity Load", "commanded_force_n": round(opt_force * 1.12, 2), "tactile_state": "Inertial Peak (+12% Boost)", "slip_risk": "Optimal", "state_color": "#10b981"},
        {"phase": "High-Speed S-Curve Transfer (3.5 m/s)", "progress_pct": 75, "arm_status": "Centrifugal & Tangential Acceleration", "commanded_force_n": round(opt_force * 1.08, 2), "tactile_state": "Dynamic Shear Equilibrium", "slip_risk": "Stable", "state_color": "#10b981"},
        {"phase": "Deceleration & Bin Placement", "progress_pct": 90, "arm_status": "Aligning to Fulfillment Tote", "commanded_force_n": opt_force, "tactile_state": "Deceleration Cushioning", "slip_risk": "Secure", "state_color": "#10b981"},
        {"phase": "Jaw Release & Cycle Complete", "progress_pct": 100, "arm_status": "Jaws Opened (0.0 N) • Ready Next SKU", "commanded_force_n": 0.0, "tactile_state": "Released Successfully", "slip_risk": "Done", "state_color": "#a855f7"}
    ]
    return jsonify({
        "success": True,
        "sku_name": data.get("name", "Target Warehouse SKU"),
        "optimal_grip_force_n": opt_force,
        "crush_threshold_n": crush_limit,
        "cycle_time_total_sec": 3.8,
        "steps": steps
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"[*] RoboGrip AI Flask Server running on http://localhost:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)
