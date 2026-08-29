# 🦾 RoboGrip AI — Intelligent Warehouse Robotic Gripper Tactile Force Platform

[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Framework](https://img.shields.io/badge/Framework-Flask%20%7C%20Streamlit-orange.svg)](https://flask.palletsprojects.com/)
[![Model Accuracy](https://img.shields.io/badge/R%C2%B2%20Score-99.75%25-brightgreen.svg)](models/model_benchmark.json)
[![Inference Latency](https://img.shields.io/badge/Latency-%3C0.03ms-cyan.svg)](src/predict.py)

---

## 📌 Executive Summary

**RoboGrip AI** is an industrial-grade robotic manipulation intelligence platform designed for high-throughput automated fulfillment centers (e-commerce warehouses, sorting hubs, and palletizing cells).

It provides real-time **Optimal Normal Grip Force Prediction ($N$)**, **Dynamic Slip Prevention**, **Package Deformation Guardrails**, and **50Hz Closed-Loop Tactile Sensor Adaptation** across diverse packaging types (cardboard boxes, delicate glassware, egg cartons, shrink-wrapped multipacks, and flexible polybags).

---

## 🏗️ System Architecture

```text
RoboGrip-AI-Platform/
│
├── 📁 src/                             # Core Python Robotics Intelligence Engines
│   ├── 📄 preprocessor.py              # Physics Coulomb & Non-Linear Feature Engineering
│   ├── 📄 models.py                    # Model Zoo (Gradient Boosting, Random Forest, MLP, Ridge)
│   ├── 📄 predict.py                   # Grip Force Inference & Attribution Pipeline
│   ├── 📄 tactile_stream.py            # High-Frequency 50Hz Tactile Normal/Shear Simulator
│   ├── 📄 sku_manager.py               # SKU Packaging Fragility Catalog
│   ├── 📄 fleet_manager.py             # Robotic Fleet Telemetry (UR10e, KUKA, Fanuc, ABB)
│   ├── 📄 auth.py                      # Role-Based Auth (Supervisor, Operator, Packaging Admin)
│   ├── 📄 explainability.py            # What-If Trajectory & Acceleration Simulator
│   ├── 📄 dataset.py                   # 3,000-Sample Warehouse Grasp Dataset Generator
│   └── 📄 utils.py                     # Formatting & Physics Math Helpers
│
├── 📁 templates/                       # State-of-the-Art Frontend
│   └── 📄 index.html                   # Single-Page Web Command Center (7 Modules)
│
├── 📁 models/                          # Trained Machine Learning Artifacts
│   ├── 📄 best_grip_pipeline.joblib    # Pre-Trained MLP / GBDT Pipeline (R² = 0.9975)
│   └── 📄 model_benchmark.json         # Model Zoo Comparative Metrics
│
├── 📁 data/                            # Datasets
│   └── 📄 warehouse_grasp_dataset.csv  # 3,000 High-Fidelity Grasp Samples
│
├── 📁 tests/                           # Automated Test Suite
│   └── 📄 test_roborip_system.py       # 8/8 Automated Tests (100% Pass)
│
├── 📄 api.py                           # Full REST API Server (Port 5000)
├── 📄 app.py                           # Streamlit Engineering Dashboard (Port 8501)
├── 📄 train.py                         # Model Zoo Benchmark & Training Orchestrator
├── 📄 cli.py                           # Command-Line Grip Force Evaluator
│
├── 📄 deploy_git_push.bat              # 1-Click Git Repository Initializer & GitHub Uploader
├── 📄 README.md                        # Documentation
├── 📄 requirements.txt                 # Dependencies
├── 📄 render.yaml                      # 1-Click Render.com Deployment Spec
├── 📄 Procfile                         # Cloud Process Specification
├── 📄 Dockerfile                       # Containerized Deployment Specification
└── 📄 .gitignore                       # Git Ignored Patterns
```

---

## 🔬 Physics Formulation

The minimum required grip force $F_{\text{normal, min}}$ for robotic grasping under 3D kinematic acceleration $\vec{a} = (a_x, a_y, a_z + g)$ is computed via:

$$F_{\text{normal, min}} = \frac{m \sqrt{(g + a_z)^2 + a_x^2 + a_y^2}}{2 \cdot \mu_{\text{static}} \cdot \sin(\theta_{\text{grasp}})}$$

---

## ⚡ Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Train / Benchmark the Model Zoo
```bash
python train.py
```

### 3. Launch Web Command Center
```bash
python api.py
```
Open: [**http://localhost:5000**](http://localhost:5000)

### 4. Launch Streamlit Engineering Dashboard
```bash
streamlit run app.py --server.port 8501
```
Open: [**http://localhost:8501**](http://localhost:8501)

### 5. Run Command-Line Tool
```bash
python cli.py --mass 1.45 --friction 0.52 --accel 2.4 --material corrugated_cardboard
```

### 6. Run Automated Verification Tests
```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

---

## 🔐 Default Authorized Roles & Credentials

| Role | Username | Default Password | Access Level |
| :--- | :--- | :--- | :--- |
| **👑 Robotics Supervisor** | `admin` | `admin123` | Full Engineering & User Provisioning |
| **🤖 Arm Operator** | `operator` | `operator123` | Arm Telemetry & Grip Calculations |
| **📦 Packaging Admin** | `packaging_admin` | `packaging123` | SKU Catalog & Fragility Ratings |
