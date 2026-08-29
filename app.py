"""
RoboGrip AI — Streamlit Robotics Engineering Decision Support Dashboard.
Run via: streamlit run app.py --server.port 8501
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import json
from pathlib import Path

from src.predict import GripForcePredictor
from src.sku_manager import get_all_skus
from src.fleet_manager import get_fleet_telemetry
from src.explainability import simulate_trajectory_what_if

st.set_page_config(page_title="RoboGrip AI — Robotics Decision Support", page_icon="🦾", layout="wide")

st.markdown("""
<style>
    .main { background-color: #0b0f19; }
    .stMetric { background-color: #161f30; padding: 15px; border-radius: 12px; border: 1px solid #23324d; }
</style>
""", unsafe_allow_html=True)

st.title("🦾 RoboGrip AI — Warehouse Robotic Gripper Tactile Force System")
st.caption("Physics-Informed Machine Learning for Optimal Robotic Manipulation & Slip Prevention")

tabs = st.tabs(["🦾 Grip Force Calculator", "📈 Tactile Sensor Analytics", "📦 SKU Catalog", "🤖 Fleet Status", "🧪 Model Zoo Benchmark"])

predictor = GripForcePredictor()

# Tab 1: Grip Force Calculator
with tabs[0]:
    st.subheader("Predictive Grasp & Gripper Clamping Calculation")
    c1, c2, c3 = st.columns(3)
    with c1:
        mass = st.slider("Payload Mass (kg)", 0.05, 12.0, 1.45, 0.05)
        friction = st.slider("Surface Friction Coeff (μ)", 0.10, 0.85, 0.52, 0.01)
        mat = st.selectbox("Packaging Material", ["corrugated_cardboard", "glass_ceramic", "molded_pulp", "polypropylene_film", "rigid_hdpe", "aluminum_can", "shrink_wrapped_bundle", "flexible_polybag"])
    with c2:
        accel = st.slider("Arm Acceleration (m/s²)", 0.5, 5.0, 2.4, 0.1)
        yield_f = st.slider("Crush Yield Force (N)", 10.0, 400.0, 120.0, 5.0)
        gripper = st.selectbox("Gripper Type", ["2_finger_parallel_silicone", "3_finger_adaptive_soft", "vacuum_hybrid_suction", "rigid_steel_v_jaw"])
    with c3:
        width = st.number_input("Package Width (mm)", 20.0, 400.0, 180.0)
        height = st.number_input("Package Height (mm)", 20.0, 450.0, 240.0)
        com_off = st.slider("COM Offset (mm)", 0.0, 50.0, 8.0, 1.0)

    if st.button("🚀 Calculate Optimal Grasp Force", use_container_width=True):
        payload = {
            "mass_kg": mass, "friction_coefficient": friction, "packaging_material": mat,
            "arm_acceleration_mps2": accel, "yield_crush_force_n": yield_f, "gripper_type": gripper,
            "width_mm": width, "height_mm": height, "com_offset_mm": com_off
        }
        res = predictor.predict_grasp(payload)
        
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Optimal Grip Force", f"{res['optimal_grip_force_n']:.2f} N")
        m2.metric("Min Coulomb Limit", f"{res['coulomb_min_force_n']:.2f} N")
        m3.metric("Slip Safety Margin", f"+{res['slip_margin_pct']:.1f}%")
        m4.metric("Deformation Risk", f"{res['deformation_risk_pct']:.1f}%")

        st.success(res["recommended_action"])

# Tab 2: Tactile Telemetry
with tabs[1]:
    st.subheader("Dynamic Acceleration vs Required Grip Force Curve")
    sim = simulate_trajectory_what_if(mass, friction, yield_f)
    sim_df = pd.DataFrame(sim["trajectory_simulations"])
    fig = px.line(sim_df, x="acceleration_mps2", y="required_grip_force_n", markers=True, title="Normal Grip Force Required as Arm Accelerates (m/s²)")
    fig.add_hline(y=yield_f, line_dash="dash", line_color="red", annotation_text="Package Crush Yield Limit")
    st.plotly_chart(fig, use_container_width=True)

# Tab 3: SKU Catalog
with tabs[2]:
    st.subheader("Master SKU Packaging Catalog")
    st.dataframe(pd.DataFrame(get_all_skus()), use_container_width=True)

# Tab 4: Fleet Status
with tabs[3]:
    st.subheader("Active Fulfillment Robotic Cells")
    st.dataframe(pd.DataFrame(get_fleet_telemetry()), use_container_width=True)

# Tab 5: Benchmark
with tabs[4]:
    st.subheader("Machine Learning Model Zoo Benchmark")
    bench_path = Path("models/model_benchmark.json")
    if bench_path.exists():
        with open(bench_path) as f:
            data = json.load(f)
        b_df = pd.DataFrame(data["models"]).T.reset_index().rename(columns={"index": "Model Architecture"})
        st.dataframe(b_df, use_container_width=True)
