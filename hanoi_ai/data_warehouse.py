import json
import os
from pathlib import Path
from typing import Dict, Any

DATA_DIR = Path(__file__).parent / "data"
WAREHOUSE_DIR = DATA_DIR / "warehouse"
AGGREGATE_FILE = WAREHOUSE_DIR / "district_aggregates.json"

class HanoiDataWarehouse:
    """Bộ truy vấn dữ liệu lớn khí hậu Hà Nội (5 năm lịch sử)"""
    
    def __init__(self):
        self.aggregates = {}
        self._ensure_data()
        self.load()
        
    def _ensure_data(self):
        """Kiểm tra và tự động kích hoạt ETL pipeline nếu chưa có dữ liệu"""
        if not os.path.exists(AGGREGATE_FILE):
            print("Warehouse aggregates not found. Triggering ETL data pipeline...")
            from hanoi_ai.etl import run_etl_pipeline
            run_etl_pipeline()
            
    def load(self):
        with open(AGGREGATE_FILE, "r", encoding="utf-8") as f:
            self.aggregates = json.load(f)
            
    def get_district_stats(self, district: str) -> Dict[str, Any]:
        """Trả về thống kê dữ liệu lớn 5 năm của một quận"""
        return self.aggregates.get(district, {
            "avg_pm25": 42.0,
            "max_pm25": 65.0,
            "min_pm25": 20.0,
            "avg_uhi": 2.5,
            "max_uhi": 3.8,
            "avg_green": 15.0,
            "avg_concrete": 60.0,
            "avg_traffic": 50.0
        })
        
    def get_all_aggregates(self) -> Dict[str, Dict[str, Any]]:
        return self.aggregates

# Global instance
warehouse = HanoiDataWarehouse()
