"""
Automated Model Zoo Training & Benchmark Orchestrator for RoboGrip AI.
Trains 6 regression models, evaluates R2, RMSE, MAE, and inference latency,
and exports the best model pipeline to models/best_grip_pipeline.joblib.
"""
import json
import time
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

from src.dataset import get_or_create_grasp_dataset
from src.models import MODELS_DIR, get_model_zoo


def run_training_pipeline():
    print("[*] Generating / Loading Warehouse Grasp Dataset (3,000 samples)...")
    df = get_or_create_grasp_dataset()

    X = df.drop(columns=["optimal_grip_force_n", "sample_id", "slip_probability_pct", "deformation_risk_pct", "is_safe_grasp"])
    y = df["optimal_grip_force_n"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    print(f"[*] Train shape: {X_train.shape}, Test shape: {X_test.shape}")

    zoo = get_model_zoo()
    results = {}
    best_name = None
    best_r2 = -1.0
    best_pipe = None

    print("[*] Benchmarking Model Zoo across 6 regression architectures...")

    for name, pipe in zoo.items():
        t0 = time.perf_counter()
        pipe.fit(X_train, y_train)
        fit_time = round(time.perf_counter() - t0, 3)

        t_inf = time.perf_counter()
        y_pred = pipe.predict(X_test)
        latency_ms = round(((time.perf_counter() - t_inf) / len(X_test)) * 1000.0, 3)

        r2 = round(r2_score(y_test, y_pred), 4)
        rmse = round(float(np.sqrt(mean_squared_error(y_test, y_pred))), 4)
        mae = round(mean_absolute_error(y_test, y_pred), 4)

        results[name] = {
            "r2_score": r2,
            "rmse_n": rmse,
            "mae_n": mae,
            "fit_time_sec": fit_time,
            "inference_latency_ms": latency_ms
        }
        print(f" -> {name:28s} | R2: {r2:.4f} | RMSE: {rmse:.4f} N | MAE: {mae:.4f} N | Latency: {latency_ms:.3f} ms")

        if r2 > best_r2:
            best_r2 = r2
            best_name = name
            best_pipe = pipe

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    best_model_path = MODELS_DIR / "best_grip_pipeline.joblib"
    joblib.dump(best_pipe, best_model_path)
    print(f"[*] Best Model Selected: {best_name} (R2 = {best_r2:.4f}) -> Saved to {best_model_path}")

    benchmark_path = MODELS_DIR / "model_benchmark.json"
    benchmark_data = {
        "best_model_name": best_name,
        "best_r2_score": best_r2,
        "dataset_samples": len(df),
        "models": results
    }
    with open(benchmark_path, "w", encoding="utf-8") as f:
        json.dump(benchmark_data, f, indent=2)
    print(f"[*] Benchmark metrics saved to {benchmark_path}")


if __name__ == "__main__":
    run_training_pipeline()
