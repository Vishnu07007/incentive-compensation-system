import pandas as pd
import sqlite3
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from src.logger import get_logger

logger = get_logger("DataLoader")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "incentive_system.db")

def load_csv_to_db():
    logger.info("Starting data loading process...")
    
    # Check if files exist
    sales_file = os.path.join(DATA_DIR, "sales_data.csv")
    emp_file = os.path.join(DATA_DIR, "employee_data.csv")
    rules_file = os.path.join(DATA_DIR, "incentive_rules.csv")
    
    for f in [sales_file, emp_file, rules_file]:
        if not os.path.exists(f):
            logger.error(f"File not found: {f}. Please run generate_dataset.py first.")
            return False

    with sqlite3.connect(DB_PATH) as conn:
        # Load Sales Data
        logger.info("Loading sales_data...")
        sales_df = pd.read_csv(sales_file)
        # Type enforcement
        sales_df['sales_amount'] = pd.to_numeric(sales_df['sales_amount'], errors='coerce')
        sales_df['target'] = pd.to_numeric(sales_df['target'], errors='coerce')
        sales_df.dropna(inplace=True) # Data validation check - drop nulls
        sales_df.to_sql("sales_data", conn, if_exists="replace", index=False)
        
        # Load Employee Data
        logger.info("Loading employee_data...")
        emp_df = pd.read_csv(emp_file)
        emp_df.to_sql("employee_data", conn, if_exists="replace", index=False)
        
        # Load Incentive Rules
        logger.info("Loading incentive_rules...")
        rules_df = pd.read_csv(rules_file)
        rules_df.to_sql("incentive_rules", conn, if_exists="replace", index=False)
        
        logger.info("All data loaded into SQLite successfully.")
    
    return True

if __name__ == "__main__":
    load_csv_to_db()
