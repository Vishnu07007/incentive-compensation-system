# 💸 AI-Powered Incentive Compensation System

## 📌 Problem Statement
Managing incentive compensation across thousands of employees in enterprise environments (like Novartis, American Express, or major tech firms) is extremely complex. Data is often scattered, business rules change frequently, and manual processing leads to payout errors or undetected anomalies.

The **AI-Powered Incentive Compensation System** solves this by providing an end-to-end data pipeline, dynamic business rule engine, and a machine-learning anomaly detection module, all surfaced via a real-time interactive Streamlit analytics platform. 

## 🏗️ Architecture
1. **Data Layer**: High-volume realistic synthetic sales, employee, and incentive rule datasets.
2. **ETL Pipeline**: Uses `pandas` and SQLite to load, clean, join, and aggregate massive transactional data into a pristine analytical dataset.
3. **Business Logic Engine**: A Python-based rule engine that dynamically calculates multi-tier bonus percentages based on customizable performance thresholds and role types.
4. **Machine Learning Module**: Uses `scikit-learn` Isolation Forest to proactively detect anomalies in payouts (e.g., suspicious sales spikes or rule misapplications).
5. **UI Layer**: A Streamlit application rendering enterprise-grade dashboards, employee teardowns, and real-time What-If simulations.

## 🚀 Tech Stack
- **Language**: Python 3.10+
- **Data Engineering**: Pandas, SQLite, SQLAlchemy
- **Machine Learning**: Scikit-Learn (Isolation Forest)
- **App/UI**: Streamlit, Plotly
- **System Design**: Modular Object-Oriented patterns, centralized logging

## ✨ Key Features
- **📊 Executive Dashboard**: High-level KPIs, region-wise performance charts, and total financial impact tracking.
- **👤 Employee Analysis Role**: Deep dive into individual representative targets, actuals, payout, and monthly trends.
- **🚨 ML Anomaly Detection**: Automatically flags unusual payouts or excessive commission earnings using Isolation Forest anomaly scoring.
- **⚡ What-If Simulation**: Dynamically alter bonus percentages for specific tiers and instantly see the simulated impact on the company's bottom line.
- **Advanced Logging & Modularity**: Production-grade project setup simulating a real internal tool footprint.

---

## ⚙️ How to Run Locally

### 1. Set Up Environment
```bash
# Navigate to the project directory
cd incentive_system

# Create a virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On MacOS/Linux
# venv\Scripts\activate   # On Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Execute Data Pipeline
Run the following scripts in order to generate data, load DB, and process machine learning:
```bash
# 1. Generate Datasets (10k+ rows)
python src/generate_dataset.py

# 2. Load into SQLite Database
python src/data_loader.py

# 3. Transform and Aggregate
python src/transform.py

# 4. Run Payout Rules Engine
python src/payout_engine.py

# 5. Detect Anomalies with ML
python src/anomaly.py
```

### 3. Launch Streamlit UI
```bash
streamlit run app.py
```

## 📸 Screenshots (Placeholders)
*Executive Dashboard displaying multi-million dollar generated sales vs total incentive payouts.*
![Dashboard](https://via.placeholder.com/800x400?text=Executive+Dashboard+UI)

*What-If Simulation allowing Business Ops to adjust payouts dynamically.*
![Simulation](https://via.placeholder.com/800x400?text=What-If+Simulation+UI)
