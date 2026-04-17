import pandas as pd
import sqlite3
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from src.logger import get_logger

logger = get_logger("PayoutEngine")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "incentive_system.db")

class PayoutEngine:
    def __init__(self):
        self.rules_df = self._load_rules()
        
    def _load_rules(self):
        with sqlite3.connect(DB_PATH) as conn:
            query = "SELECT * FROM incentive_rules"
            return pd.read_sql_query(query, conn)
            
    def calculate_bonus_percentage(self, role, performance_ratio):
        # Config-driven parameters applied directly from DB rule engine
        role_rules = self.rules_df[self.rules_df['role'] == role]
        for _, rule in role_rules.iterrows():
            if rule['threshold_min'] <= performance_ratio < rule['threshold_max']:
                return rule['bonus_percentage']
        return 0.0

    def calculate_payout(self, df, custom_rules=None):
        """
        Calculates the payouts for a given dataframe representing the analytical dataset.
        Supports custom_rules override for what-if simulation scenarios.
        """
        logger.info("Applying business logic for payout calculations...")
        payouts = []
        
        # Override rules locally if simulated
        rules_to_use = custom_rules if custom_rules is not None else self.rules_df
        
        for _, row in df.iterrows():
            perf_ratio = row['performance_ratio']
            role = row['role']
            total_sales = row['total_sales']
            
            bonus_pct = 0.0
            
            if custom_rules is not None:
                # Custom simulation logic
                role_rules = rules_to_use[rules_to_use['role'] == role]
                for _, rule in role_rules.iterrows():
                    if rule['threshold_min'] <= perf_ratio < rule['threshold_max']:
                        bonus_pct = rule['bonus_percentage']
                        break
            else:
                bonus_pct = self.calculate_bonus_percentage(role, perf_ratio)
            
            # Simple assumption: bonus is paid as a percentage of total sales 
            # (or target - business rules can vary, here it's purely % of target or sales)
            # Let's say payout is bonus_percentage * total_target as base, or % of base salary.
            # We will use % of total_sales to make it higher value.
            payout_amount = total_sales * bonus_pct
            payouts.append(round(payout_amount, 2))
            
        df['bonus_percentage'] = [self.calculate_bonus_percentage(r, p) for r, p in zip(df['role'], df['performance_ratio'])]
        df['payout'] = payouts
        return df

def run_payout_engine():
    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql_query("SELECT * FROM analytical_dataset", conn)
        
    engine = PayoutEngine()
    processed_df = engine.calculate_payout(df)
    
    with sqlite3.connect(DB_PATH) as conn:
        processed_df.to_sql("payout_data", conn, if_exists="replace", index=False)
        logger.info(f"Successfully calculated payouts for {len(processed_df)} records.")
        
    return processed_df

if __name__ == "__main__":
    run_payout_engine()
