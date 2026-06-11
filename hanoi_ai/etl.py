import os
import random
import datetime
import json
from pathlib import Path
import pandas as pd
import numpy as np

DATA_DIR = Path(__file__).parent / "data"
WAREHOUSE_DIR = DATA_DIR / "warehouse"
LOGS_FILE = WAREHOUSE_DIR / "historical_logs.csv"
AGGREGATE_FILE = WAREHOUSE_DIR / "district_aggregates.json"

DISTRICTS = [
    "Hoàn Kiếm", "Ba Đình", "Đống Đa", "Hai Bà Trưng", "Tây Hồ", 
    "Cầu Giấy", "Thanh Xuân", "Hoàng Mai", "Long Biên", "Hà Đông", 
    "Nam Từ Liêm", "Bắc Từ Liêm", "Gia Lâm", "Đông Anh", "Sóc Sơn"
]

def generate_raw_bigdata(n_years=5):
    """Giả lập khai thác dữ liệu thô đa nguồn trong 5 năm (Sensor network, IoT traffic, Air stations)"""
    print("Step 1: Harvesting raw data streams from sensors & IoT logs...")
    os.makedirs(WAREHOUSE_DIR, exist_ok=True)
    
    start_date = datetime.date(2021, 1, 1)
    end_date = datetime.date(2025, 12, 31)
    delta = end_date - start_date
    total_days = delta.days + 1
    
    records = []
    
    # Base baselines
    baselines = {
        "Hoàn Kiếm": {"green": 12, "concrete": 75, "density": 29000, "traffic": 70, "pm25": 45.0, "uhi": 3.2},
        "Ba Đình": {"green": 16, "concrete": 65, "density": 22000, "traffic": 60, "pm25": 40.0, "uhi": 2.8},
        "Đống Đa": {"green": 11, "concrete": 82, "density": 38000, "traffic": 75, "pm25": 48.0, "uhi": 3.5},
        "Hai Bà Trưng": {"green": 14, "concrete": 70, "density": 29000, "traffic": 65, "pm25": 44.0, "uhi": 3.0},
        "Tây Hồ": {"green": 24, "concrete": 50, "density": 6000, "traffic": 45, "pm25": 32.0, "uhi": 1.8},
        "Cầu Giấy": {"green": 18, "concrete": 60, "density": 22000, "traffic": 60, "pm25": 38.0, "uhi": 2.6},
        "Thanh Xuân": {"green": 13, "concrete": 75, "density": 31000, "traffic": 70, "pm25": 46.0, "uhi": 3.1},
        "Hoàng Mai": {"green": 22, "concrete": 55, "density": 15000, "traffic": 55, "pm25": 35.0, "uhi": 2.2},
        "Long Biên": {"green": 28, "concrete": 45, "density": 5400, "traffic": 50, "pm25": 30.0, "uhi": 1.5},
        "Hà Đông": {"green": 20, "concrete": 50, "density": 7500, "traffic": 50, "pm25": 33.0, "uhi": 1.7},
        "Nam Từ Liêm": {"green": 17, "concrete": 58, "density": 8500, "traffic": 55, "pm25": 36.0, "uhi": 2.0},
        "Bắc Từ Liêm": {"green": 19, "concrete": 52, "density": 7800, "traffic": 50, "pm25": 34.0, "uhi": 1.9},
        "Gia Lâm": {"green": 32, "concrete": 35, "density": 1200, "traffic": 35, "pm25": 25.0, "uhi": 1.0},
        "Đông Anh": {"green": 35, "concrete": 30, "density": 1500, "traffic": 30, "pm25": 22.0, "uhi": 0.8},
        "Sóc Sơn": {"green": 45, "concrete": 20, "density": 600, "traffic": 25, "pm25": 18.0, "uhi": 0.5}
    }
    
    random.seed(42)
    
    for i in range(total_days):
        current_date = start_date + datetime.timedelta(days=i)
        date_str = current_date.strftime("%Y-%m-%d")
        
        # Seasonal variations (Summer peaks heat, Winter peaks PM2.5)
        month = current_date.month
        seasonal_uhi = 0.8 * np.sin((month - 4) * np.pi / 6)  # peak in June/July
        seasonal_pm25 = 8.0 * np.cos((month - 1) * np.pi / 6)  # peak in Jan/Dec
        
        for district in DISTRICTS:
            base = baselines[district]
            
            # Add normal random fluctuations
            green = max(2.0, base["green"] + random.normalvariate(0, 0.5))
            concrete = max(5.0, base["concrete"] + random.normalvariate(0, 0.8))
            traffic = max(5.0, base["traffic"] + random.normalvariate(0, 3.0))
            density = base["density"]
            
            pm25 = base["pm25"] + seasonal_pm25 + random.normalvariate(0, 2.5)
            pm25 = max(5.0, pm25)
            
            uhi = base["uhi"] + seasonal_uhi + random.normalvariate(0, 0.25)
            uhi = max(0.1, uhi)
            
            # INJECT BIG DATA ANOMALIES (Outliers) to demonstrate ETL cleansing
            # 0.5% chance of crazy sensor values
            if random.random() < 0.005:
                # Type A: Missing values represented by extreme negative numbers
                uhi = -99.0
            elif random.random() < 0.005:
                # Type B: Sensor saturation spikes
                pm25 = 999.0
                
            records.append({
                "date": date_str,
                "district": district,
                "green": round(green, 2),
                "concrete": round(concrete, 2),
                "density": int(density),
                "traffic": round(traffic, 2),
                "pm25": round(pm25, 2),
                "uhi": round(uhi, 2)
            })
            
    df = pd.DataFrame(records)
    print(f"Generated {len(df)} raw entries.")
    return df

def clean_and_process_etl(df_raw: pd.DataFrame):
    """Quy trình ETL xử lý lọc nhiễu, làm sạch dữ liệu dị biệt (Anomaly Cleansing & Transformation)"""
    print("Step 2: Processing ETL data cleansing pipeline...")
    
    # 1. Clean PM2.5 sensor saturation spikes (> 250 µg/m³) -> replace with district average
    pm25_outliers = df_raw["pm25"] > 250.0
    print(f"  - Detected {pm25_outliers.sum()} PM2.5 outlier spikes. Cleansing...")
    
    # 2. Clean UHI negative sensor glitches (< 0.0) -> replace with rolling averages
    uhi_outliers = df_raw["uhi"] < 0.0
    print(f"  - Detected {uhi_outliers.sum()} UHI sensor anomalies. Cleansing...")
    
    # Apply statistical interpolation / baseline replacements
    for district in DISTRICTS:
        dist_mask = df_raw["district"] == district
        
        # Calculate healthy averages (excluding outliers)
        healthy_pm25 = df_raw[dist_mask & (~pm25_outliers)]["pm25"].mean()
        healthy_uhi = df_raw[dist_mask & (~uhi_outliers)]["uhi"].mean()
        
        df_raw.loc[dist_mask & pm25_outliers, "pm25"] = round(healthy_pm25, 2)
        df_raw.loc[dist_mask & uhi_outliers, "uhi"] = round(healthy_uhi, 2)
        
    # 3. Save clean time-series to local Data Warehouse
    print(f"Step 3: Storing cleansed dataset into Local Data Warehouse at {LOGS_FILE}...")
    df_raw.to_csv(LOGS_FILE, index=False)
    
    # 4. Generate 5-year aggregated statistics for GeoAI modeling
    print("Step 4: Creating pre-computed spatial-temporal aggregates...")
    aggregates = {}
    
    for district in DISTRICTS:
        dist_mask = df_raw["district"] == district
        df_dist = df_raw[dist_mask]
        
        aggregates[district] = {
            "avg_pm25": round(float(df_dist["pm25"].mean()), 2),
            "max_pm25": round(float(df_dist["pm25"].max()), 2),
            "min_pm25": round(float(df_dist["pm25"].min()), 2),
            
            "avg_uhi": round(float(df_dist["uhi"].mean()), 2),
            "max_uhi": round(float(df_dist["uhi"].max()), 2),
            
            "avg_green": round(float(df_dist["green"].mean()), 2),
            "avg_concrete": round(float(df_dist["concrete"].mean()), 2),
            "avg_traffic": round(float(df_dist["traffic"].mean()), 2)
        }
        
    with open(AGGREGATE_FILE, "w", encoding="utf-8") as f:
        json.dump(aggregates, f, ensure_ascii=False, indent=2)
        
    print(f"Aggregated statistics written to {AGGREGATE_FILE}")
    print("ETL Data Pipeline completed successfully!")

def run_etl_pipeline():
    df_raw = generate_raw_bigdata()
    clean_and_process_etl(df_raw)

if __name__ == "__main__":
    run_etl_pipeline()
