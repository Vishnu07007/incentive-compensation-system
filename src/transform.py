import pandas as pd
import sqlite3
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from src.logger import get_logger

logger = get_logger("Transform")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "incentive_system.db")

def transform_data():
    """
    Transforms raw transactional sales data into a monthly aggregated 
    analytical dataset by applying SQL joins and aggregations.
    """
    logger.info("Transforming and aggregating data via SQLite...")
    
    query = """
    WITH MonthlySales AS (
        SELECT 
            employee_id,
            strftime('%Y-%m', date) as sales_month,
            SUM(sales_amount) as total_sales,
            SUM(target) as total_target
        FROM sales_data
        GROUP BY employee_id, strftime('%Y-%m', date)
    )
    SELECT 
        m.employee_id,
        m.sales_month,
        e.role,
        e.region,
        m.total_sales,
        m.total_target,
        CASE 
            WHEN m.total_target > 0 THEN (m.total_sales / m.total_target) 
            ELSE 0 
        END as performance_ratio
    FROM MonthlySales m
    JOIN employee_data e ON m.employee_id = e.employee_id
    """
    
    try:
        with sqlite3.connect(DB_PATH) as conn:
            df = pd.read_sql_query(query, conn)
            # Save the transformed base dataset to a new table
            df.to_sql("analytical_dataset", conn, if_exists="replace", index=False)
            logger.info(f"Transformation complete. Generated {len(df)} analytical records.")
        return df
    except Exception as e:
        logger.error(f"Error during data transformation: {e}")
        return None

if __name__ == "__main__":
    transform_data()
