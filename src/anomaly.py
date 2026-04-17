import pandas as pd
import sqlite3
import os
from sklearn.ensemble import IsolationForest

import sys
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from src.logger import get_logger

logger = get_logger("AnomalyDetector")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "incentive_system.db")

class AnomalyDetector:
    def __init__(self, contamination=0.05):
        # contamination is the proportion of outliers in the data set
        self.model = IsolationForest(contamination=contamination, random_state=42)

    def detect_anomalies(self, df):
        logger.info("Running Isolation Forest for anomaly detection...")
        
        # Features to check for anomalies
        features = ['total_sales', 'performance_ratio', 'payout']
        
        # Fallback if payout wasn't generated
        for f in features:
            if f not in df.columns:
                df[f] = 0.0
                
        # Fill missing values
        X = df[features].fillna(0)
        
        # Fit model
        self.model.fit(X)
        
        # Ensure scores are positive where higher means more anomalous (for easier interpretation)
        # Isolation forest core score ranges from -1 to 1, where lower is more anomalous
        scores = self.model.decision_function(X)
        
        df['anomaly_score'] = -scores  # inverted so higher score = more anomalous
        predictions = self.model.predict(X)
        
        # Predict returns 1 for inliers, -1 for outliers
        df['anomaly_flag'] = [1 if p == -1 else 0 for p in predictions]
        
        anomalies_count = df['anomaly_flag'].sum()
        logger.info(f"Anomaly detection complete. Flagged {anomalies_count} records as anomalies.")
        
        return df

def run_anomaly_detection():
    with sqlite3.connect(DB_PATH) as conn:
        try:
            df = pd.read_sql_query("SELECT * FROM payout_data", conn)
        except Exception:
            logger.error("payout_data table not found. Please run payout_engine.py first.")
            return None
            
    detector = AnomalyDetector()
    processed_df = detector.detect_anomalies(df)
    
    with sqlite3.connect(DB_PATH) as conn:
        processed_df.to_sql("final_analytical_dataset", conn, if_exists="replace", index=False)
        logger.info("Successfully persisted final analytical dataset with anomaly flags.")
        
    return processed_df

if __name__ == "__main__":
    run_anomaly_detection()
