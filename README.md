# FOREIGNtradingsystem-
# 🌍 GlobalTrade AI Pro
### AI-Powered International Product Trading Platform with Deep Learning Fraud Detection

GlobalTrade AI Pro is an intelligent international product trading platform designed to simplify global product discovery, product recommendations, and transaction security using Artificial Intelligence, Machine Learning, and Deep Learning.

The platform combines an e-commerce experience with an AI-powered fraud detection system that analyses transaction patterns, generates risk scores, and flags suspicious orders for administrator review.

---

## 🚀 Key Features

### 🛒 1. International Product Marketplace
- Browse products from different countries.
- Search and explore international products.
- View product information and pricing.
- Compare products.
- Manage personal watchlists.
- Place and track demo orders.

### 🤖 2. AI Product Recommendation
- Content-based recommendation system.
- TF-IDF feature extraction.
- Cosine Similarity calculation.
- Recommends products based on product descriptions and characteristics.

### 🧠 3. Deep Learning Fraud Detection
An intelligent fraud detection module using two deep learning models:

**Autoencoder**
- Learns normal transaction patterns.
- Identifies unusual transaction behaviour.
- Uses reconstruction error for anomaly detection.

**Deep Neural Network (DNN)**
- Analyses transaction features.
- Classifies normal and suspicious patterns.
- Generates a suspicious-pattern score.

**Combined Risk Assessment**
- Combines anomaly and classification scores.
- Generates a transaction risk score.
- Flags high-risk transactions for manual review.

### 🛡️ 4. Fraud Prevention and Admin Review
- Transaction risk assessment.
- Suspicious order identification.
- Admin fraud intelligence dashboard.
- Manual transaction approval and rejection.
- Transaction monitoring.

### 📊 5. User and Order Management
- User registration and login.
- Order history.
- Product comparison.
- CSV order export.

### 💱 6. Currency Conversion
- International price conversion.
- INR price display.
- Currency conversion API integration with fallback rates.

---

## 🔄 System Workflow

1. User registers and logs into the platform.
2. User browses international products.
3. AI recommendation engine suggests related products.
4. User selects a product and enters the required quantity.
5. User places a demo order.
6. Backend collects transaction information.
7. Autoencoder analyses transaction anomalies.
8. DNN analyses suspicious transaction patterns.
9. Fraud engine calculates a combined risk score.
10. Suspicious orders are sent for administrator review.
11. Admin reviews and approves or rejects flagged orders.

---

## 🏗️ System Architecture

```text
                 USER
                  |
                  v
          FLASK WEB APPLICATION
                  |
          +-------+--------+
          |                |
          v                v
    MARKETPLACE       USER MANAGEMENT
          |                |
          v                v
    RECOMMENDATION     ORDER PROCESSING
       ENGINE               |
          |                 v
          |          TRANSACTION DATA
          |                 |
          |                 v
          |          FRAUD DETECTION
          |                 |
          |        +--------+--------+
          |        |                 |
          |        v                 v
          |    AUTOENCODER       DNN MODEL
          |        |                 |
          |        +--------+--------+
          |                 |
          |                 v
          |           RISK SCORING
          |                 |
          |                 v
          |          ADMIN REVIEW
          |                 |
          +--------> DATABASE
```

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| Machine Learning | Scikit-learn |
| Deep Learning | PyTorch |
| Recommendation | TF-IDF, Cosine Similarity |
| Data Processing | Pandas, NumPy |
| Deployment | Render |
| Version Control | Git, GitHub |

---

## 📂 Project Structure

```text
GlobalTrade_AI_Pro/
│
├── app.py
├── database.py
├── recommender.py
├── seed.py
├── requirements.txt
├── render.yaml
├── README.md
│
├── fraud/
│   └── Fraud detection components
│
├── models/
│   └── Model files
│
├── instance/
│   └── Application database
│
├── static/
│   └── css/
│
└── templates/
    └── HTML templates
```

---

## ⚙️ Installation and Setup

### Prerequisites
- Python 3.10 or later
- PyCharm or VS Code
- Git

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

```bash
cd globaltrade_ai_pro
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate on Windows:

```powershell
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
python -m pip install --upgrade pip
```

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file if required by your application.

```env
SECRET_KEY=your_secret_key
```

Never upload real secrets or API keys to GitHub.

### Step 5: Run the Application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

---

## ☁️ Deployment

The application is configured for deployment using Render.

Deployment workflow:

1. Upload the project to GitHub.
2. Connect the GitHub repository to Render.
3. Configure the project root directory.
4. Install dependencies using `requirements.txt`.
5. Start the Flask application using Gunicorn.
6. Deploy and access the generated public URL.

**Deployment considerations:**
- Configure a secure `SECRET_KEY`.
- Use persistent storage or PostgreSQL for production data.
- Verify model files and dependencies are included in deployment.
- Monitor application logs and resource usage.

---

## 🧪 Fraud Detection – Important Technical Note

The current demonstration model uses synthetic transaction data. Its risk scores are intended to demonstrate the fraud detection workflow and should not be interpreted as validated real-world fraud probabilities.

For real-world deployment, train and evaluate the models using representative labelled transaction data.

Recommended evaluation metrics:
- Precision
- Recall
- F1-Score
- Confusion Matrix
- PR-AUC
- False Positive Rate

---

## 🎯 Project Objectives

- Develop an intelligent international trading platform.
- Integrate AI-based product recommendations.
- Apply deep learning for transaction anomaly detection.
- Identify suspicious transaction patterns.
- Improve transaction monitoring through risk scoring.
- Provide administrators with fraud investigation capabilities.

---

## 🔮 Future Enhancements

- Real-world fraud transaction dataset integration.
- Explainable AI for fraud detection.
- OTP and email verification.
- Device and location anomaly monitoring.
- Advanced transaction behaviour analysis.
- PostgreSQL database migration.
- Improved fraud detection model evaluation.

---

## 👨‍💻 Author

**AI & Machine Learning Project**

Developed as an AI-powered international trading and deep learning fraud detection platform.

---

## ⭐ Support

If you find this project interesting, consider giving the repository a ⭐ on GitHub.
<img width="927" height="490" alt="image" src="https://github.com/user-attachments/assets/1c5fe181-8da2-442f-84b5-fd59a4388149" />
<img width="952" height="449" alt="image" src="https://github.com/user-attachments/assets/b653688c-7cee-4480-967e-4e520fb3e07e" />
<img width="707" height="280" alt="image" src="https://github.com/user-attachments/assets/b39ed0e0-9a57-4219-978a-6ad829bd12d9" /><img width="680" height="318" alt="image" src="https://github.com/user-attachments/assets/477a78b4-90d4-4dcd-a2b8-7a9a702505ab" />
<img width="719" height="413" alt="image" src="https://github.com/user-attachments/assets/7cedff76-24b4-4aee-89d6-2fd7e67e2cde" />



**GlobalTrade AI Pro – Shop Global. Trade Smarter. Detect Fraud.**
