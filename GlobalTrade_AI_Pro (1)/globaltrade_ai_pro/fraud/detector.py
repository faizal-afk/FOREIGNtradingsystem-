"""Loads the trained models and scores one transaction."""
import json
import os

import joblib
import numpy as np

from .train import (FEATURES, MANUAL_REVIEW_THRESHOLD, MODEL_DIR, W_AUTOENCODER,
                    W_DNN, train, transform)

MODEL_FILE = os.path.join(MODEL_DIR, "fraud_models.joblib")
METRICS_FILE = os.path.join(MODEL_DIR, "metrics.json")


def action_for(risk):
    """Proposed action table (see README)."""
    if risk < 30:
        return "Order processing"
    if risk < 55:
        return "Additional verification"
    if risk < 80:
        return "Admin manual review"
    return "Order hold + enhanced verification"


def level_for(risk):
    if risk < 30:
        return "Low"
    if risk < 55:
        return "Medium"
    if risk < 80:
        return "High"
    return "Critical"


def explain(amount, quantity, age, freq):
    """Human readable reasons (rule-based, only for the admin to read)."""
    reasons = []
    if quantity >= 8:
        reasons.append(f"Unusually high quantity ({int(quantity)} units in one order)")
    if amount >= 200000:
        reasons.append(f"Very high order value (Rs {int(amount):,})")
    if age < 7:
        reasons.append(f"Very new account ({int(age)} days old)")
    elif age < 30:
        reasons.append(f"Recent account ({int(age)} days old)")
    if freq >= 3:
        reasons.append(f"High order frequency ({int(freq)} other orders in last 24h)")
    return reasons or ["No single strong red flag; pattern looks normal"]


class FraudDetector:
    def __init__(self):
        self.bundle = None
        self.metrics = {}
        self.load()

    def load(self):
        if not os.path.exists(MODEL_FILE):
            train(verbose=False)
        self.bundle = joblib.load(MODEL_FILE)
        if os.path.exists(METRICS_FILE):
            with open(METRICS_FILE) as f:
                self.metrics = json.load(f)

    def retrain(self):
        train(verbose=False)
        self.load()

    def predict(self, amount, quantity, account_age_days, orders_last_24h):
        b = self.bundle
        x = b["scaler"].transform(transform([[amount, quantity, account_age_days, orders_last_24h]]))

        # Step 2: Autoencoder -> reconstruction error -> anomaly score (0..1)
        err = float(np.mean((b["autoencoder"].predict(x) - x) ** 2))
        anomaly = float(np.clip(err / (3 * b["ae_ref"]), 0, 1))

        # Step 3: DNN classifier -> suspicious probability (0..1)
        dnn = float(b["dnn"].predict_proba(x)[0, 1])

        # Step 4: combine -> risk score 0..100
        risk = int(round(100 * (W_AUTOENCODER * anomaly + W_DNN * dnn)))
        risk = max(0, min(100, risk))
        return {
            "anomaly_score": round(anomaly, 3),
            "dnn_score": round(dnn, 3),
            "risk_score": risk,
            "level": level_for(risk),
            "action": action_for(risk),
            "needs_review": risk >= MANUAL_REVIEW_THRESHOLD,
            "reasons": explain(amount, quantity, account_age_days, orders_last_24h),
        }
