# GlobalTrade AI Pro

AI-powered international marketplace with deep-learning fraud detection
(Autoencoder + DNN classifier → 0–100 risk score → admin manual review).

## Run it

```bash
python -m venv venv
venv\Scripts\activate          # Windows   (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

First run automatically: creates the SQLite database, adds demo products/users/orders,
and trains the two neural networks (takes a few seconds, saved in `models/`).

## Demo logins

| Role  | Username | Password |
|-------|----------|----------|
| Admin | admin    | admin123 |
| User  | demo     | demo123  |

## Try the fraud check

1. Login as `demo` → add 1–2 headphones → checkout → **low risk, order approved**.
2. Register a brand-new account → add 10 of any product → checkout →
   **high risk, held for manual review**.
3. Login as `admin` → **Flagged** → open a transaction → see reasons → Approve / Reject.

## How the fraud pipeline works

1. Order placed → backend collects: **amount, quantity, account age, orders in last 24h**.
2. **Autoencoder** (4→8→2→8→4) is trained only on normal orders. Big reconstruction error → anomaly score.
3. **DNN classifier** (4→32→16→1) is trained on normal + suspicious examples → suspicious probability.
4. **Risk score** = 100 × (0.4 × anomaly + 0.6 × DNN).
5. Action: risk ≥ 55 → order held, admin approves/rejects; decision is saved in the database.

| Risk score | System action |
|---|---|
| 0–29 | Order processing |
| 30–54 | Additional verification (proposed; current app approves these) |
| 55–79 | Admin manual review |
| 80–100 | Order hold + enhanced verification |

## Project structure

```
app.py            Flask routes (shop, cart, checkout, admin)
database.py       SQLite schema
seed.py           Demo users, products, sample transactions
recommender.py    TF-IDF + cosine similarity recommendations
fraud/train.py    Synthetic data + trains Autoencoder and DNN
fraud/detector.py Loads models, scores a transaction, explains reasons
templates/        HTML pages (shop + admin)
static/css/       Styling
models/           Saved models + metrics (created on first run)
```

## Important notes (be honest in interviews)

- Models are trained on **synthetic demo data**. The accuracy numbers only show the pipeline works.
  For a real-world fraud claim, train and evaluate on a real labelled dataset.
- The networks are built with scikit-learn `MLPRegressor` / `MLPClassifier` (real feed-forward neural networks).
  You can swap them for TensorFlow/Keras with the same inputs/outputs if you want.
- Not implemented yet (future work): OTP / email verification, device and location change detection,
  rate limiting, failed-payment monitoring, real payment gateway.
- Set a real `SECRET_KEY` environment variable before any real deployment; change the demo passwords.

## Retrain manually

```bash
python -m fraud.train
```
