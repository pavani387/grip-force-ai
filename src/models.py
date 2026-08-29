"""
Machine Learning Model Zoo for Grip Force Regression.
Includes Gradient Boosting, Random Forest, Multi-Layer Perceptron (MLP), Extra Trees, Ridge, and SVR.
"""
from pathlib import Path
from typing import Dict
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesRegressor, GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVR

from src.preprocessor import CATEGORICAL_FEATURES, NUMERIC_FEATURES, RoboticPhysicsFeatureEngineer

MODELS_DIR = Path(__file__).parent.parent / "models"


def build_preprocessor() -> ColumnTransformer:
    num_transformer = Pipeline([("scaler", StandardScaler())])
    cat_transformer = Pipeline([("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False))])

    return ColumnTransformer(
        transformers=[
            ("num", num_transformer, NUMERIC_FEATURES),
            ("cat", cat_transformer, CATEGORICAL_FEATURES)
        ]
    )


def get_model_zoo() -> Dict[str, Pipeline]:
    zoo = {}

    models = {
        "GradientBoostingRegressor": GradientBoostingRegressor(n_estimators=150, learning_rate=0.08, max_depth=5, random_state=42),
        "RandomForestRegressor": RandomForestRegressor(n_estimators=120, max_depth=12, min_samples_split=4, n_jobs=-1, random_state=42),
        "ExtraTreesRegressor": ExtraTreesRegressor(n_estimators=120, max_depth=12, n_jobs=-1, random_state=42),
        "MLPRegressor": MLPRegressor(hidden_layer_sizes=(64, 32), max_iter=300, random_state=42),
        "RidgeRegressor": Ridge(alpha=1.5),
        "SupportVectorRegressor": SVR(C=10.0, epsilon=0.1)
    }

    for name, model in models.items():
        pipe = Pipeline([
            ("feature_engineer", RoboticPhysicsFeatureEngineer()),
            ("preprocessor", build_preprocessor()),
            ("regressor", model)
        ])
        zoo[name] = pipe

    return zoo
