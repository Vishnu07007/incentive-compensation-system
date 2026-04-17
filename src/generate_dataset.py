import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

# Set seed for reproducibility
np.random.seed(42)
random.seed(42)

# Determine data directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

# Configurations
NUM_EMPLOYEES = 500
NUM_SALES_RECORDS = 10000

REGIONS = ["North", "South", "East", "West", "Central"]
ROLES = ["Sales Representative", "Account Executive", "Regional Manager"]

def generate_employee_data():
    employees = []
    for i in range(1, NUM_EMPLOYEES + 1):
        emp_id = f"EMP{i:04d}"
        role = random.choices(ROLES, weights=[0.6, 0.3, 0.1])[0]
        region = random.choice(REGIONS)
        employees.append({
            "employee_id": emp_id,
            "role": role,
            "region": region
        })
    df = pd.DataFrame(employees)
    df.to_csv(os.path.join(DATA_DIR, "employee_data.csv"), index=False)
    print(f"Generated employee_data.csv with {len(df)} records.")
    return df

def generate_incentive_rules():
    rules = [
        # Sub 80%
        {"role": "Sales Representative", "threshold_min": 0.0, "threshold_max": 0.8, "bonus_percentage": 0.0},
        {"role": "Account Executive", "threshold_min": 0.0, "threshold_max": 0.8, "bonus_percentage": 0.0},
        {"role": "Regional Manager", "threshold_min": 0.0, "threshold_max": 0.9, "bonus_percentage": 0.0},
        # Base Target (80-100% or 90-110%)
        {"role": "Sales Representative", "threshold_min": 0.8, "threshold_max": 1.0, "bonus_percentage": 0.05},
        {"role": "Account Executive", "threshold_min": 0.8, "threshold_max": 1.0, "bonus_percentage": 0.08},
        {"role": "Regional Manager", "threshold_min": 0.9, "threshold_max": 1.1, "bonus_percentage": 0.10},
        # High Target (>100% or >110%)
        {"role": "Sales Representative", "threshold_min": 1.0, "threshold_max": 1.5, "bonus_percentage": 0.10},
        {"role": "Account Executive", "threshold_min": 1.0, "threshold_max": 1.2, "bonus_percentage": 0.12},
        {"role": "Regional Manager", "threshold_min": 1.1, "threshold_max": 999.0, "bonus_percentage": 0.20},
        # Multiplier
        {"role": "Sales Representative", "threshold_min": 1.5, "threshold_max": 999.0, "bonus_percentage": 0.15},
        {"role": "Account Executive", "threshold_min": 1.2, "threshold_max": 999.0, "bonus_percentage": 0.18},
    ]
    df = pd.DataFrame(rules)
    df.to_csv(os.path.join(DATA_DIR, "incentive_rules.csv"), index=False)
    print(f"Generated incentive_rules.csv with {len(df)} records.")
    return df

def generate_sales_data(employees_df):
    sales = []
    
    base_targets = {
        "Sales Representative": 10000,
        "Account Executive": 25000,
        "Regional Manager": 100000
    }
    
    start_date = datetime(2023, 1, 1)
    
    # Pre-calculate employees and their regions/targets
    emp_list = employees_df.to_dict('records')
    
    for _ in range(NUM_SALES_RECORDS):
        emp = random.choice(emp_list)
        emp_id = emp["employee_id"]
        region = emp["region"]
        role = emp["role"]
        
        # Introduce individual variation in target
        monthly_target = base_targets[role] * random.uniform(0.8, 1.2)
        
        # Pick a random date in the year
        random_days = random.randint(0, 364)
        current_date = start_date + timedelta(days=random_days)
        
        # End of quarter multiplier
        is_end_of_quarter = current_date.month in [3, 6, 9, 12] and current_date.day > 20
        amount_multiplier = random.uniform(1.2, 2.0) if is_end_of_quarter else 1.0
        
        avg_sale = monthly_target / 10
        sale_amount = max(50, random.gauss(avg_sale, avg_sale/2)) * amount_multiplier
        
        # Introduce some anomalies (really large sales, or zero sales)
        rand_anomaly = random.random()
        if rand_anomaly < 0.005:  # 0.5% chance
            sale_amount *= random.uniform(5, 10)
        elif rand_anomaly > 0.995: # 0.5% chance
            sale_amount = 0

        sales.append({
            "employee_id": emp_id,
            "region": region,
            "sales_amount": round(sale_amount, 2),
            "target": round(monthly_target / 30, 2), # Daily target roughly
            "date": current_date.strftime("%Y-%m-%d")
        })
                
    df = pd.DataFrame(sales)
    # Sort by date for realism
    df.sort_values(by="date", inplace=True)
    df.to_csv(os.path.join(DATA_DIR, "sales_data.csv"), index=False)
    print(f"Generated sales_data.csv with {len(df)} records.")
    return df

if __name__ == "__main__":
    print("Starting data generation for AI-Powered Incentive Compensation System...")
    emp_df = generate_employee_data()
    rules_df = generate_incentive_rules()
    sales_df = generate_sales_data(emp_df)
    print("Data generation complete!")
