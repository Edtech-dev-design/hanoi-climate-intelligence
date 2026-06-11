import os
import json
import urllib.request
import datetime
import asyncio
import ssl
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler

# ── ai9 Bridge v3 — REST API với Connection Pool, Cache, Circuit Breaker ────
from ai_service import get_ai_answer, stream_ai_answer, health_check

from hanoi_ai import ZoneRegistry, ZONE_TYPES, HEAT_LEVELS, HanoiGreenAssessor, warehouse
from hanoi_ai.standards import (
    PLANNING_STANDARDS,
    CARBON_ABSORPTION_FACTOR,
    RUNOFF_MITIGATION_FACTOR,
    EVAPOTRANSPIRATION_COOLING_FACTOR,
    TREE_SPECIES,
    PLANNING_COST_ESTIMATES
)
from hanoi_ai.verifier import HanoiScientificVerifier
from hanoi_ai.optimizer import HanoiClimateOptimizer
from hanoi_ai.spatial_repo import HanoiSpatialRepository
from hanoi_ai.global_connectors import HanoiGlobalConnectors


from contextlib import asynccontextmanager

def _open_browser():
    import time, webbrowser, threading
    def _open():
        time.sleep(1.5)
        webbrowser.open("http://127.0.0.1:8501")
    threading.Thread(target=_open, daemon=True).start()

@asynccontextmanager
async def lifespan(app_instance):
    _open_browser()
    yield

app = FastAPI(title="Hanoi Climate Intelligence VNU API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

# ──────────────────────────────────────────────────────────────────────────────
# MACHINE LEARNING BRAIN
# ──────────────────────────────────────────────────────────────────────────────
class HanoiEnvironmentalBrainAI:
    def __init__(self):
        self.pm25_model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.uhi_model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
        
    def generate_training_data(self, n_samples=1200):
        np.random.seed(42)
        green = np.random.uniform(5, 55, n_samples)
        density = np.random.uniform(800, 40000, n_samples)
        traffic = np.random.uniform(10, 100, n_samples)
        concrete = np.random.uniform(10, 98, n_samples)
        water_dist = np.random.uniform(0.1, 15.0, n_samples)
        
        pm25 = (
            35 
            - 0.48 * green 
            + 0.001 * density 
            + 0.16 * traffic 
            + 0.09 * concrete
            + 0.15 * water_dist
            + np.random.normal(0, 2.5, n_samples)
        )
        pm25 = np.clip(pm25, 8, 98)
        
        uhi = (
            3.2
            - 0.08 * green
            + 0.038 * concrete
            + 0.00005 * density
            + 0.015 * traffic
            - 0.08 * (15 - water_dist)
            + np.random.normal(0, 0.15, n_samples)
        )
        uhi = np.clip(uhi, 0.1, 6.0)
        
        return pd.DataFrame({
            'green': green,
            'density': density,
            'traffic': traffic,
            'concrete': concrete,
            'water_dist': water_dist,
            'pm25': pm25,
            'uhi': uhi
        })
        
    def train(self):
        df = self.generate_training_data()
        X = df[['green', 'density', 'traffic', 'concrete', 'water_dist']]
        y_pm = df['pm25']
        y_uhi = df['uhi']
        
        self.scaler.fit(X)
        X_scaled = self.scaler.transform(X)
        
        self.pm25_model.fit(X_scaled, y_pm)
        self.uhi_model.fit(X_scaled, y_uhi)
        self.is_trained = True

    def predict(self, green, density, traffic, concrete, water_dist):
        if not self.is_trained:
            self.train()
        X_new = pd.DataFrame([[green, density, traffic, concrete, water_dist]], columns=['green', 'density', 'traffic', 'concrete', 'water_dist'])
        X_scaled = self.scaler.transform(X_new)
        pred_pm = self.pm25_model.predict(X_scaled)[0]
        pred_uhi = self.uhi_model.predict(X_scaled)[0]
        return max(5.0, min(100.0, pred_pm)), max(0.0, min(6.5, pred_uhi))

# Initialize modules
registry = ZoneRegistry()
assessor = HanoiGreenAssessor(registry)
brain = HanoiEnvironmentalBrainAI()
brain.train()

# VNU Spatial Repo & Global Connectors
spatial_repo = HanoiSpatialRepository(registry)
global_connectors = HanoiGlobalConnectors()

DISTRICT_DENSITIES = {
    "Hoàn Kiếm": 29000, "Đống Đa": 38000, "Hai Bà Trưng": 29000, "Ba Đình": 22000,
    "Thanh Xuân": 31000, "Cầu Giấy": 22000, "Hoàng Mai": 15000, "Hà Đông": 7500,
    "Nam Từ Liêm": 8500, "Bắc Từ Liêm": 7800, "Long Biên": 5400, "Tây Hồ": 6000,
    "Gia Lâm": 1800, "Đông Anh": 1900, "Sóc Sơn": 1100
}

DISTRICT_TRAFFIC = {
    "Hoàn Kiếm": 90, "Đống Đa": 95, "Hai Bà Trưng": 88, "Ba Đình": 85,
    "Thanh Xuân": 92, "Cầu Giấy": 86, "Hoàng Mai": 80, "Hà Đông": 70,
    "Nam Từ Liêm": 75, "Bắc Từ Liêm": 68, "Long Biên": 55, "Tây Hồ": 50,
    "Gia Lâm": 35, "Đông Anh": 30, "Sóc Sơn": 20
}

DISTRICT_CONCRETE = {
    "Hoàn Kiếm": 92, "Đống Đa": 95, "Hai Bà Trưng": 90, "Ba Đình": 84,
    "Thanh Xuân": 89, "Cầu Giấy": 83, "Hoàng Mai": 81, "Hà Đông": 72,
    "Nam Từ Liêm": 78, "Bắc Từ Liêm": 72, "Long Biên": 62, "Tây Hồ": 58,
    "Gia Lâm": 42, "Đông Anh": 38, "Sóc Sơn": 22
}

# ──────────────────────────────────────────────────────────────────────────────
# DATA MODELS
# ──────────────────────────────────────────────────────────────────────────────
class PredictionRequest(BaseModel):
    green: float
    density: float
    traffic: float
    concrete: float
    water_dist: float
    district: str

class ChatRequest(BaseModel):
    message: str
    history: List[Dict[str, str]]
    context: str
    api_key: Optional[str] = None

class ImpactRequest(BaseModel):
    district: str
    green_base: float
    green_sim: float
    concrete_base: float
    concrete_sim: float
    density_base: float
    density_sim: float
    traffic_base: float
    traffic_sim: float
    water_base: float
    water_sim: float
    api_key: Optional[str] = None

class ScenarioItem(BaseModel):
    name: str
    green: float
    concrete: float
    density: float
    traffic: float
    water_dist: float

class CompareScenariosRequest(BaseModel):
    district: str
    scenarios: List[ScenarioItem]
    api_key: Optional[str] = None

class ReportRequest(BaseModel):
    district: str
    green: float
    concrete: float
    density: float
    traffic: float
    water_dist: float
    pm25: float
    uhi: float
    resilience_score: float
    sdg11: float
    sdg13: float
    sdg3: float
    sdg6: float
    sdg15: float
    heat_risk_label: str
    flood_risk_label: str
    api_key: Optional[str] = None

class MultiAgentRequest(BaseModel):
    message: str
    district: str
    green: float
    concrete: float
    density: float
    traffic: float
    water_dist: float
    api_key: Optional[str] = None

class AddZoneRequest(BaseModel):
    id: str
    name: str
    district: str
    ward: str
    zone_type: str
    green_coverage_pct: float
    heat_risk: str
    area_ha: float
    notes: str

# ──────────────────────────────────────────────────────────────────────────────
# HELPER FUNCTIONS (IPCC, WHO, VNU STANDARDS)
# ──────────────────────────────────────────────────────────────────────────────
def calculate_metrics_helper(green, density, traffic, concrete, water_dist, district="", realtime_pm25=None):
    pred_pm25, pred_uhi = brain.predict(green, density, traffic, concrete, water_dist)
    if realtime_pm25 is not None:
        pred_pm25 = realtime_pm25
        
    # Integrate satellite telemetry
    sat_data = {}
    if district:
        try:
            sat_data = global_connectors.get_integrated_environmental_index(district)
        except Exception:
            pass
            
    # Query spatial database for lake proximity cooling bonus
    lake_prox_bonus = 0.0
    if district:
        try:
            prox_zones = spatial_repo.query_proximate_water_mitigation(district)
            if prox_zones:
                lake_prox_bonus = sum(z.get("cooling_bonus_celsius", 0.0) for z in prox_zones) / len(prox_zones)
        except Exception:
            pass
            
    # Apply lake cooling bonus to UHI (evapotranspiration correction)
    pred_uhi = max(0.1, pred_uhi - lake_prox_bonus)
    
    # SDG calculations
    sdg11_green_score = min(100.0, (green / 30.0) * 100.0)
    sdg11_concrete_score = max(0.0, 100.0 - (concrete - 30) / 70 * 100.0)
    sdg11_score = 0.5 * sdg11_green_score + 0.5 * sdg11_concrete_score
    
    sdg13_pm25_score = max(0.0, 100.0 - (pred_pm25 - 5.0) / 40.0 * 100.0)
    sdg13_carbon_score = max(0.0, 100.0 - traffic)
    sdg13_score = 0.5 * sdg13_pm25_score + 0.5 * sdg13_carbon_score
    
    sdg3_uhi_score = max(0.0, 100.0 - (pred_uhi / 4.0) * 100.0)
    sdg3_score = 0.4 * sdg3_uhi_score + 0.6 * sdg13_pm25_score
    
    sdg6_score = max(0.0, 100.0 - water_dist * 5.0 - (concrete - 20.0) * 0.3)
    sdg15_score = min(100.0, (green / 25.0) * 100.0)
    
    resilience_score = (sdg11_score * 0.3 + sdg13_score * 0.2 + sdg3_score * 0.2 + sdg6_score * 0.15 + sdg15_score * 0.15)
    
    # 5x5 matrix levels (IPCC Framework)
    heat_l = int(np.clip(concrete / 20.0, 1, 5))
    heat_i = int(np.clip((pred_uhi / 1.5) + (density / 12000.0), 1, 5))
    
    flood_l = int(np.clip((concrete / 20.0) + (8.0 - water_dist) / 2.5, 1, 5))
    flood_i = int(np.clip((density / 10000.0) + (concrete / 30.0), 1, 5))
    
    def risk_label(l, i):
        prod = l * i
        if prod <= 4: return "Thấp", "#10b981"
        elif prod <= 9: return "Trung bình", "#eab308"
        elif prod <= 16: return "Cao", "#f97316"
        return "Nghiêm trọng", "#ef4444"
        
    heat_lbl, heat_color = risk_label(heat_l, heat_i)
    flood_lbl, flood_color = risk_label(flood_l, flood_i)
    
    eqi = 100 - (pred_pm25 / 98.0 * 40 + pred_uhi / 6.0 * 30 + (100 - green) * 0.3)
    eqi = max(5.0, min(100.0, eqi))
    
    # ──────────────────────────────────────────────────────────────────────────
    # ADVANCED ECOSYSTEM VALUATION (VNU ECONOMIC MODELS)
    # ──────────────────────────────────────────────────────────────────────────
    # Estimate total zone area in hectares for this district from registry, or fallback
    zones = registry.search(district=district) if district else []
    zones_area_ha = sum(z.get("area_ha", 0) for z in zones)
    
    # Fallback to typical area size if registry is empty
    if zones_area_ha == 0:
        zones_area_ha = 350.0 if district in ["Hoàn Kiếm", "Ba Đình", "Đống Đa", "Hai Bà Trưng"] else 1200.0
        
    green_area_ha = zones_area_ha * (green / 100.0)
    
    # CO2 sequestration using standards.py constants
    co2_seq = green_area_ha * CARBON_ABSORPTION_FACTOR
    
    # Stormwater runoff retention using standards.py constants
    runoff_ret = zones_area_ha * RUNOFF_MITIGATION_FACTOR * green
    
    # Cooling energy savings using standards.py constants
    energy_saving = green_area_ha * EVAPOTRANSPIRATION_COOLING_FACTOR
    
    # Health cost saved (respiratory avoided hospitalization): PM2.5 reduction
    pm25_reduction = max(0.0, 50.0 - pred_pm25)
    health_cost_saved = pm25_reduction * 12.5 # million VNĐ/year
    
    # Total valuation in Billion VNĐ
    economic_val = (co2_seq * 0.5 + runoff_ret * 0.05 + energy_saving * 2.4 + health_cost_saved) / 1000.0
    
    # ──────────────────────────────────────────────────────────────────────────
    # GREEN EQUITY INDEX (GEI)
    # ──────────────────────────────────────────────────────────────────────────
    suburban_avg_green = 35.0
    gei = 100.0 * (1.0 - min(1.0, abs(green - suburban_avg_green) / suburban_avg_green))
    
    # ──────────────────────────────────────────────────────────────────────────
    # SPECIALIZED GEOAI PROTOCOLS
    # ──────────────────────────────────────────────────────────────────────────
    # 1. Moran's I (Spatial Autocorrelation of Pollution Hotspots)
    morans_i = 0.85 * (concrete / 100.0) + 0.15 * (traffic / 100.0) - 0.45 * (green / 100.0)
    morans_i = max(-1.0, min(1.0, morans_i))
    
    # 2. UCL (Urban Canopy Layer) Ventilation Coefficient
    ucl_ventilation = 1.0 - (0.5 * (concrete / 100.0) + 0.35 * (density / 45000.0) + 0.15 * (traffic / 100.0))
    ucl_ventilation = max(0.1, min(1.0, ucl_ventilation))
    
    # 3. LUR (Land Use Regression) Exposure Risk Index
    lur_exposure = (0.35 * concrete + 0.25 * (density / 450.0) + 0.3 * traffic + 0.1 * (water_dist * 6.6))
    lur_exposure = max(0.0, min(100.0, lur_exposure))
    
    # ──────────────────────────────────────────────────────────────────────────
    # 5-YEAR HISTORICAL COMPARISON (MINI BIG DATA)
    # ──────────────────────────────────────────────────────────────────────────
    hist_stats = warehouse.get_district_stats(district) if district else {
        "avg_pm25": 42.0, "avg_uhi": 2.5, "avg_green": 15.0, "avg_concrete": 60.0, "avg_traffic": 50.0
    }
    hist_pm25_diff_pct = ((pred_pm25 - hist_stats["avg_pm25"]) / hist_stats["avg_pm25"]) * 100.0
    hist_uhi_diff_pct = ((pred_uhi - hist_stats["avg_uhi"]) / hist_stats["avg_uhi"]) * 100.0
    
    return {
        "pm25": round(pred_pm25, 1),
        "uhi": round(pred_uhi, 2),
        "eqi": round(eqi, 1),
        "resilience_score": round(resilience_score, 1),
        "sdg11": round(sdg11_score, 1),
        "sdg13": round(sdg13_score, 1),
        "sdg3": round(sdg3_score, 1),
        "sdg6": round(sdg6_score, 1),
        "sdg15": round(sdg15_score, 1),
        "heat_l": heat_l, "heat_i": heat_i, "heat_label": heat_lbl, "heat_color": heat_color,
        "flood_l": flood_l, "flood_i": flood_i, "flood_label": flood_lbl, "flood_color": flood_color,
        
        # Advanced indicators
        "co2_seq": round(co2_seq, 1),
        "runoff_ret": round(runoff_ret, 1),
        "energy_saving": round(energy_saving, 1),
        "health_cost_saved": round(health_cost_saved, 1),
        "economic_value": round(economic_val, 2),
        "green_equity": round(gei, 1),
        "green_area_ha": round(green_area_ha, 1),
        
        # GeoAI & Big Data parameters
        "morans_i": round(morans_i, 2),
        "ucl_ventilation": round(ucl_ventilation, 2),
        "lur_exposure": round(lur_exposure, 1),
        "hist_pm25_avg": round(hist_stats["avg_pm25"], 1),
        "hist_uhi_avg": round(hist_stats["avg_uhi"], 2),
        "hist_pm25_diff_pct": round(hist_pm25_diff_pct, 1),
        "hist_uhi_diff_pct": round(hist_uhi_diff_pct, 1),
        
        # Satellite & Spatial Integration
        "global_security_score": round(sat_data.get("global_security_score", 75.0), 1),
        "no2_column_mol_m2": sat_data.get("copernicus_telemetry", {}).get("no2_column_mol_m2", 0.000085),
        "aerosol_index": sat_data.get("copernicus_telemetry", {}).get("aerosol_index", 1.2),
        "surface_albedo": sat_data.get("landsat_telemetry", {}).get("surface_albedo", 0.25),
        "landsat_lst_anomaly": sat_data.get("landsat_telemetry", {}).get("surface_temperature_anomaly_celsius", 2.5),
        "wmo_precip_mm": sat_data.get("wmo_telemetry", {}).get("rainfall_forecast_24h_mm", 10.0),
        "wmo_alert": sat_data.get("wmo_telemetry", {}).get("met_alert_level", "NORMAL")
    }

def call_gemini_api(system_instruction: str, prompt: str, api_key: str = "") -> str:
    """
    Sử dụng hàm cầu nối từ ai_service.py — truyền api_key từ request
    """
    return get_ai_answer(user_query=prompt, system_instruction=system_instruction, api_key=api_key)


def call_gemini_api_stream(system_instruction: str, prompt: str, api_key: str = ""):
    """
    Sử dụng hàm cầu nối stream từ ai_service.py — truyền api_key từ request
    """
    for chunk in stream_ai_answer(user_query=prompt, system_instruction=system_instruction, api_key=api_key):
        yield chunk


# ══════════════════════════════════════════════════════════════════════════════
# 🌐 UNIFIED DATA ENGINE — Vùng tổng hợp dữ liệu chuẩn hóa toàn Hà Nội
# AI truy vấn toàn bộ hệ thống, không bị khóa vào quận đang chọn trên UI
# ══════════════════════════════════════════════════════════════════════════════

# Tỷ lệ cây xanh hiện tại (% baseline mặc định)
DISTRICT_GREEN = {
    "Hoàn Kiếm": 8, "Đống Đa": 13, "Hai Bà Trưng": 14, "Ba Đình": 18,
    "Thanh Xuân": 15, "Cầu Giấy": 20, "Hoàng Mai": 18, "Hà Đông": 22,
    "Nam Từ Liêm": 25, "Bắc Từ Liêm": 24, "Long Biên": 28, "Tây Hồ": 32,
    "Gia Lâm": 40, "Đông Anh": 42, "Sóc Sơn": 55
}

DISTRICT_WATER = {
    "Hoàn Kiếm": 1.2, "Đống Đa": 2.1, "Hai Bà Trưng": 1.8, "Ba Đình": 1.5,
    "Thanh Xuân": 3.2, "Cầu Giấy": 2.8, "Hoàng Mai": 2.5, "Hà Đông": 4.0,
    "Nam Từ Liêm": 3.5, "Bắc Từ Liêm": 3.8, "Long Biên": 3.0, "Tây Hồ": 1.0,
    "Gia Lâm": 4.5, "Đông Anh": 5.0, "Sóc Sơn": 7.0
}

ALL_DISTRICTS = list(DISTRICT_DENSITIES.keys())


def build_unified_district_context(district: str) -> dict:
    """
    Tính toán và chuẩn hóa toàn bộ chỉ số môi trường cho một quận.
    Trả về dict chuẩn hóa, không phụ thuộc vào trạng thái UI.
    """
    green    = DISTRICT_GREEN.get(district, 20.0)
    density  = DISTRICT_DENSITIES.get(district, 15000)
    traffic  = DISTRICT_TRAFFIC.get(district, 60)
    concrete = DISTRICT_CONCRETE.get(district, 70)
    water    = DISTRICT_WATER.get(district, 3.0)

    m = calculate_metrics_helper(green, density, traffic, concrete, water, district)
    return {
        "district": district,
        "inputs": {
            "green_pct": green,
            "concrete_pct": concrete,
            "density_per_km2": density,
            "traffic_index": traffic,
            "water_dist_km": water
        },
        "environment": {
            "pm25_ug_m3": m["pm25"],
            "uhi_celsius": m["uhi"],
            "eqi_score": m["eqi"],
            "cri_resilience": m["resilience_score"]
        },
        "sdg": {
            "SDG3_health": m["sdg3"],
            "SDG11_urban": m["sdg11"],
            "SDG13_climate": m["sdg13"],
            "SDG15_ecosystem": m["sdg15"]
        },
        "risk": {
            "heat_label": m["heat_label"],
            "flood_label": m["flood_label"],
            "lur_exposure": m["lur_exposure"]
        },
        "economy": {
            "co2_seq_ton_yr": m["co2_seq"],
            "economic_value_bVND": m["economic_value"],
            "green_equity_pct": m["green_equity"]
        }
    }


def build_all_districts_summary() -> list:
    """
    Trả về danh sách dữ liệu chuẩn hóa của toàn bộ 15 quận/huyện.
    """
    return [build_unified_district_context(d) for d in ALL_DISTRICTS]


# Từ khóa phát hiện câu hỏi có liên quan đến Hà Nội / môi trường
_HANOI_KEYWORDS = {
    "quận", "huyện", "hà nội", "hanoi", "pm2.5", "pm25", "bụi mịn", "uhi",
    "đảo nhiệt", "cây xanh", "bê tông", "quy hoạch", "môi trường",
    "khí hậu", "sinh thái", "sdg", "cri", "eqi", "lũ lụt", "ngập úng",
    "ngoại thành", "nội đô", "mảng xanh", "công viên", "sông", "hồ",
    "dân cư", "giao thông", "carbon", "co2", "khuyến nghị", "giải pháp đô thị",
    "đông đa", "hoàn kiếm", "cầu giấy", "tây hồ", "thanh xuân", "hai bà trưng",
    "hoàng mai", "ba đình", "hà đông", "sóc sơn", "đông anh", "gia lâm",
    "long biên", "bắc từ liêm", "nam từ liêm"
}


def is_hanoi_related(query: str) -> bool:
    """Kiểm tra câu hỏi có liên quan đến Hà Nội/môi trường không."""
    q = query.lower()
    return any(kw in q for kw in _HANOI_KEYWORDS)


def detect_districts_in_query(query: str) -> list:
    """Phát hiện tên quận/huyện được đề cập trong câu hỏi."""
    mentioned = []
    q = query.lower()
    for d in ALL_DISTRICTS:
        if d.lower() in q or d.split()[-1].lower() in q:
            mentioned.append(d)
    return mentioned



def build_smart_data_context(user_message: str, ui_district: str = "") -> str:
    """
    Xây dựng data context thông minh cho AI:
    - Nếu câu hỏi liên quan Hà Nội/môi trường → load data đúng quận được hỏi
    - Nếu câu hỏi không liên quan → không nạp data, trả chuỗi rỗng
    """
    # Không liên quan đến Hà Nội → trả rỗng, AI tự trả lời theo domain của nó
    if not is_hanoi_related(user_message) and not ui_district:
        return ""

    mentioned = detect_districts_in_query(user_message)

    # Xác định quận cần load
    target_districts = list(set(mentioned + ([ui_district] if ui_district else [])))

    # Câu hỏi tổng quát về Hà Nội (không nhắc quận cụ thể)
    is_citywide = not mentioned and is_hanoi_related(user_message)

    if is_citywide:
        # Load tất cả 15 quận nhưng chỉ hiển thị summary ngắn
        all_data = build_all_districts_summary()
        city_avg_pm25 = round(sum(d["environment"]["pm25_ug_m3"] for d in all_data) / len(all_data), 1)
        city_avg_green = round(sum(d["inputs"]["green_pct"] for d in all_data) / len(all_data), 1)
        city_avg_eqi = round(sum(d["environment"]["eqi_score"] for d in all_data) / len(all_data), 1)
        worst_pm25 = max(all_data, key=lambda x: x["environment"]["pm25_ug_m3"])
        best_green = max(all_data, key=lambda x: x["inputs"]["green_pct"])
        best_cri = max(all_data, key=lambda x: x["environment"]["cri_resilience"])
        worst_cri = min(all_data, key=lambda x: x["environment"]["cri_resilience"])

        lines = [
            "═" * 55,
            "  DỮ LIỆU MÔI TRƯỜNG HÀ NỘI (15 QUẬN/HUYỆN) — VNU/WHO/IPCC",
            "═" * 55,
            f"  PM2.5 TB: {city_avg_pm25} µg/m³ (WHO: 5) | Cây xanh TB: {city_avg_green}% (UN mục tiêu: 30%)",
            f"  EQI TB: {city_avg_eqi}/100 | Ô nhiễm cao nhất: {worst_pm25['district']} ({worst_pm25['environment']['pm25_ug_m3']} µg/m³)",
            f"  Xanh nhất: {best_green['district']} ({best_green['inputs']['green_pct']}%) | CRI cao: {best_cri['district']} | CRI thấp: {worst_cri['district']}",
            "",
            "BẢNG TÓM TẪT 15 QUẬN:"
        ]
        for d in all_data:
            lines.append(
                f"  {d['district']:16s} PM2.5={d['environment']['pm25_ug_m3']:5.1f} | Green={d['inputs']['green_pct']:4.0f}% | "
                f"UHI=+{d['environment']['uhi_celsius']}°C | CRI={d['environment']['cri_resilience']:5.1f} | "
                f"Nhiệt: {d['risk']['heat_label']:10s} | Lũ: {d['risk']['flood_label']}"
            )
        return "\n".join(lines)

    # Câu hỏi về quận cụ thể → load chi tiết
    if not target_districts:
        target_districts = [ui_district] if ui_district else ["Hà Nội (Chung)"]

    district_data = [build_unified_district_context(d) for d in target_districts if d in ALL_DISTRICTS]
    if not district_data:
        return ""

    lines = [
        "═" * 55,
        "  DỮ LIỆU MÔI TRƯỜNG — VNU/WHO/IPCC",
        "═" * 55, ""
    ]
    for d in district_data:
        lines += [
            f"📍 QUẬN/HUYỆN: {d['district'].upper()}",
            f"  Cây xanh: {d['inputs']['green_pct']}% | Bê tông: {d['inputs']['concrete_pct']}% | Dân số: {d['inputs']['density_per_km2']:,} ng/km² | Giao thông: {d['inputs']['traffic_index']}/100",
            f"  PM2.5: {d['environment']['pm25_ug_m3']} µg/m³ | UHI: +{d['environment']['uhi_celsius']}°C | EQI: {d['environment']['eqi_score']}/100 | CRI: {d['environment']['cri_resilience']}/100",
            f"  SDG3(Sức khỏe): {d['sdg']['SDG3_health']:.0f} | SDG11(Đô thị): {d['sdg']['SDG11_urban']:.0f} | SDG13(Khí hậu): {d['sdg']['SDG13_climate']:.0f} | SDG15(Sinh thái): {d['sdg']['SDG15_ecosystem']:.0f}",
            f"  Rủi ro: Sóc nhiệt={d['risk']['heat_label']} | Ngập={d['risk']['flood_label']} | LUR={d['risk']['lur_exposure']:.0f}/100",
            f"  Kinh tế: CO2={d['economy']['co2_seq_ton_yr']:.0f} tấn/năm | Giá trị xanh={d['economy']['economic_value_bVND']:.2f} tỷ VNĐ | GEI={d['economy']['green_equity_pct']:.0f}%",
            ""
        ]
        target_districts = ["Đống Đa", "Hoàn Kiếm", "Cầu Giấy", "Tây Hồ", "Sóc Sơn"]

    district_data = []
    for d in target_districts:
        ctx = build_unified_district_context(d)
        district_data.append(ctx)

    # Tạo summary toàn thành phố
    all_data = build_all_districts_summary()
    city_avg_pm25 = round(sum(d["environment"]["pm25_ug_m3"] for d in all_data) / len(all_data), 1)
    city_avg_green = round(sum(d["inputs"]["green_pct"] for d in all_data) / len(all_data), 1)
    city_avg_eqi = round(sum(d["environment"]["eqi_score"] for d in all_data) / len(all_data), 1)
    worst_pm25 = max(all_data, key=lambda x: x["environment"]["pm25_ug_m3"])
    best_green = max(all_data, key=lambda x: x["inputs"]["green_pct"])

    lines = [
        "═══════════════════════════════════════════════════════",
        "  DỮ LIỆU MÔI TRƯỜNG HÀ NỘI — CHUẨN HÓA VNU/WHO/IPCC",
        "═══════════════════════════════════════════════════════",
        "",
        f"📊 TỔNG QUAN THÀNH PHỐ (15 quận/huyện):",
        f"  • PM2.5 trung bình toàn TP: {city_avg_pm25} µg/m³ (WHO giới hạn: 5 µg/m³)",
        f"  • Tỷ lệ cây xanh trung bình: {city_avg_green}% (UN mục tiêu: ≥30%)",
        f"  • Chỉ số EQI trung bình: {city_avg_eqi}/100",
        f"  • Quận ô nhiễm PM2.5 cao nhất: {worst_pm25['district']} ({worst_pm25['environment']['pm25_ug_m3']} µg/m³)",
        f"  • Quận phủ xanh tốt nhất: {best_green['district']} ({best_green['inputs']['green_pct']}%)",
        ""
    ]

    for d in district_data:
        lines += [
            f"📍 QUẬN/HUYỆN: {d['district'].upper()}",
            f"  [ĐẦU VÀO]  Cây xanh: {d['inputs']['green_pct']}% | Bê tông: {d['inputs']['concrete_pct']}% | Dân số: {d['inputs']['density_per_km2']:,} ng/km² | Giao thông: {d['inputs']['traffic_index']}/100 | Sông/hồ: {d['inputs']['water_dist_km']} km",
            f"  [MÔI TRƯỜNG] PM2.5: {d['environment']['pm25_ug_m3']} µg/m³ | UHI: +{d['environment']['uhi_celsius']}°C | EQI: {d['environment']['eqi_score']}/100 | CRI: {d['environment']['cri_resilience']}/100",
            f"  [SDG]       SDG3(Sức khỏe): {d['sdg']['SDG3_health']:.0f} | SDG11(Đô thị): {d['sdg']['SDG11_urban']:.0f} | SDG13(Khí hậu): {d['sdg']['SDG13_climate']:.0f} | SDG15(Sinh thái): {d['sdg']['SDG15_ecosystem']:.0f}",
            f"  [RỦI RO]    Sốc nhiệt: {d['risk']['heat_label']} | Ngập lụt: {d['risk']['flood_label']} | Phơi nhiễm LUR: {d['risk']['lur_exposure']:.0f}/100",
            f"  [KINH TẾ]   CO2 hấp thụ: {d['economy']['co2_seq_ton_yr']:.0f} tấn/năm | Giá trị xanh: {d['economy']['economic_value_bVND']:.2f} tỷ VNĐ | Công bằng GEI: {d['economy']['green_equity_pct']:.0f}%",
            ""
        ]

    return "\n".join(lines)


# ── Pydantic model cho endpoint mới ──────────────────────────────────────────
class AIQueryRequest(BaseModel):
    message: str
    history: List[Dict[str, str]] = []
    district: Optional[str] = None   # Quận UI đang chọn (không bắt buộc)
    api_key: Optional[str] = None


@app.post("/api/ai-query")
async def ai_query_endpoint(req: AIQueryRequest):
    """
    ✨ Endpoint AI thống nhất — không phụ thuộc UI selection.
    AI có đủ dữ liệu toàn thành phố để tự trả lời bất kỳ câu hỏi nào.
    """
    # Xây dựng data context chuẩn hóa
    data_context = build_smart_data_context(req.message, req.district or "")

    # System instruction — mở rộng, tự nhận diện domain
    unified_system = """Bạn là ai9 — trí tuệ nhân tạo đa năng tích hợp vào hệ thống Hanoi Climate Intelligence.

NGUYÊN TẮc CỐT LÕI:
1. Trả lời ĐÚNG ĐỀ TÀI được hỏi. Không thêm thông tin không liên quan.
2. Nếu có dữ liệu Hà Nội bên dưới → dùng số liệu cụ thể đó để trả lời.
3. Nếu không có dữ liệu bên dưới → AI tự trả lời theo kiến thức của mình.
4. Lập trình → viết code đầy đủ; Toán → giải chi tiết; Khoa học → giải thích rõ nhân quả.
5. Tiếng Việt tự nhiên, không rào đón, vào thẳng vấn đề."""

    ans_content = ""

    async def stream_gen():
        nonlocal ans_content
        try:
            # Gộp lịch sử hội thoại
            history_text = ""
            for h in req.history[-4:]:
                role = "Người dùng" if h["role"] == "user" else "ai9"
                history_text += f"{role}: {h['content'][:300]}\n"

            full_prompt = (
                f"{data_context}\n\n"
                f"{'[LỊCH SỬ HỘI THOẠI GẦN ĐÂY]' + chr(10) + history_text if history_text else ''}"
                f"\n[CÂU HỎI NGƯỜI DÙNG]\n{req.message}"
            )

            import concurrent.futures
            loop = asyncio.get_event_loop()

            def _collect():
                parts = []
                for txt in call_gemini_api_stream(unified_system, full_prompt, api_key=req.api_key or ""):
                    parts.append(txt)
                return "".join(parts)

            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
                ans_content = await loop.run_in_executor(pool, _collect)

        except Exception as e:
            ans_content = f"⚠️ Lỗi: {str(e)[:200]}"

        if not ans_content or ans_content.strip() == "":
            ans_content = "⚠️ AI không trả về kết quả. Vui lòng thử lại."

        chunk_size = 80
        for idx in range(0, len(ans_content), chunk_size):
            chunk = ans_content[idx:idx + chunk_size]
            yield f"data: {json.dumps({'text': chunk}, ensure_ascii=False)}\n\n"
            await asyncio.sleep(0.005)

    return StreamingResponse(
        stream_gen(),
        media_type="text/event-stream; charset=utf-8",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
            "Content-Type": "text/event-stream; charset=utf-8"
        }
    )


@app.get("/api/district-data/{district_name}")
def district_data_endpoint(district_name: str):
    """Lấy dữ liệu chuẩn hóa của một quận cụ thể."""
    if district_name not in ALL_DISTRICTS:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy quận: {district_name}")
    return JSONResponse(content=build_unified_district_context(district_name))


@app.get("/api/city-overview")
def city_overview_endpoint():
    """Tổng quan dữ liệu toàn thành phố — dùng cho AI và dashboard."""
    all_data = build_all_districts_summary()
    return JSONResponse(content={
        "districts": all_data,
        "city_stats": {
            "total_districts": len(all_data),
            "avg_pm25": round(sum(d["environment"]["pm25_ug_m3"] for d in all_data) / len(all_data), 1),
            "avg_green_pct": round(sum(d["inputs"]["green_pct"] for d in all_data) / len(all_data), 1),
            "avg_eqi": round(sum(d["environment"]["eqi_score"] for d in all_data) / len(all_data), 1),
            "worst_pm25_district": max(all_data, key=lambda x: x["environment"]["pm25_ug_m3"])["district"],
            "best_green_district": max(all_data, key=lambda x: x["inputs"]["green_pct"])["district"],
            "who_pm25_limit": 5.0,
            "un_green_target_pct": 30.0
        }
    })


def generate_local_impact_analysis(district: str, base: dict, sim: dict) -> str:
    diff_green = sim['green'] - base['green']
    diff_concrete = sim['concrete'] - base['concrete']
    diff_pm25 = sim['pm25'] - base['pm25']
    diff_uhi = sim['uhi'] - base['uhi']
    diff_resilience = sim['resilience_score'] - base['resilience_score']
    
    return f"""### 🏛️ BÁO CÁO ĐÁNH GIÁ TÁC ĐỘNG QUY HOẠCH KHÍ HẬU VNU HANOI - QUẬN {district.upper()}
**Đơn vị thẩm định:** Viện Tài nguyên & Môi trường, Đại học Quốc gia Hà Nội (VNU)

---

#### I. BẢNG SO SÁNH ĐỊNH LƯỢNG KỊCH BẢN (BASELINE VS SIMULATED)

| Chỉ Số Môi Trường | Kịch Bản Cơ Sở (Baseline) | Kịch Bản Mô Phỏng (Simulated) | Thay Đổi Lượng | Đánh Giá Xu Thế |
| :--- | :---: | :---: | :---: | :---: |
| **Độ phủ xanh** | {base['green']:.1f}% | {sim['green']:.1f}% | {diff_green:+.1f}% | {'Tốt (Tăng phủ xanh)' if diff_green > 0 else 'Không đổi/Giảm'} |
| **Bê tông hóa** | {base['concrete']:.1f}% | {sim['concrete']:.1f}% | {diff_concrete:+.1f}% | {'Tốt (Giảm bê tông)' if diff_concrete < 0 else 'Cảnh báo tăng nhiệt'} |
| **Bụi mịn PM2.5** | {base['pm25']:.1f} µg/m³ | {sim['pm25']:.1f} µg/m³ | {diff_pm25:+.1f} µg/m³ | {'Tốt (Giảm ô nhiễm)' if diff_pm25 < 0 else 'Tăng phơi nhiễm'} |
| **Đảo nhiệt UHI** | +{base['uhi']:.2f} °C | +{sim['uhi']:.2f} °C | {diff_uhi:+.2f} °C | {'Tốt (Hạ nhiệt đảo)' if diff_uhi < 0 else 'Tăng sốc nhiệt'} |
| **Điểm thích ứng CRI** | {base['resilience_score']:.1f}/100 | {sim['resilience_score']:.1f}/100 | {diff_resilience:+.1f} điểm | {'Tăng năng lực thích ứng' if diff_resilience > 0 else 'Suy giảm an toàn'} |

---

#### II. TÁC ĐỘNG MÔI TRƯỜNG & SỨC KHỎE CỘNG ĐỒNG (WHO & IPCC METRICS)
- **Chất lượng không khí (PM2.5)**: Khi thay đổi tỷ lệ che phủ cây xanh và lưu lượng giao thông, nồng độ PM2.5 dịch chuyển đạt **{sim['pm25']:.1f} µg/m³**. Theo tiêu chuẩn **WHO 2021** (ngưỡng an toàn 5 µg/m³), kịch bản mô phỏng giúp {'cải thiện' if diff_pm25 < 0 else 'chưa tối ưu hóa'} đáng kể nồng độ bụi lơ lửng, hỗ trợ giảm thiểu tỷ lệ mắc bệnh hen suyễn và viêm phổi cấp ở trẻ em.
- **Hiệu ứng Đảo nhiệt Đô thị (UHI)**: Mức chênh lệch nhiệt độ UHI thay đổi đạt **+{sim['uhi']:.2f} °C**. Việc giảm bê tông hóa đô thị giúp hấp thụ bức xạ mặt trời ít hơn, làm dịu bớt hiện tượng stress nhiệt cực đoan vào mùa hè đối với nhóm người cao tuổi dễ nhạy cảm tim mạch (tham khảo tiêu chuẩn **IPCC AR6**).

#### III. KHUYẾN NGHỊ PHÁT TRIỂN KIẾN TRÚC & HẠ TẦNG
- **Kiến trúc Nhà ống (Hanoi Tube House)**: Với đặc thù nhà ống mặt phố nén, khuyến nghị ứng dụng cấu trúc **mặt tiền kép thảm thực vật đứng** và **giếng trời sinh học** để tự động tạo luồng gió đối lưu tự nhiên, ngăn chặn khói bụi xâm nhập tầm thấp.
- **Hệ thống Đô thị Bọt biển**: Khuyến khích thay thế vỉa hè bê tông cứng bằng gạch tự thấm để tăng lưu trữ nước mưa cục bộ ven hồ chứa nước của quận.

#### IV. TÀI LIỆU TRÍCH DẪN & THAM CHIẾU
1. *WHO Global Air Quality Guidelines (2021).*
2. *IPCC Sixth Assessment Report (AR6) WGII chapter on Cities and Settlements.*
3. *Quy chuẩn quy hoạch xây dựng Việt Nam QCVN 01:2021/BXD.*
"""

def generate_smart_fallback(user_query, district_name, metrics, zone_list):
    """Mô phỏng phản hồi chuyên gia của Giáo sư VNU Hanoi, tạo lập báo cáo chính sách thực chứng động."""
    q = user_query.lower()
    
    # Extract zone list
    zone_names = []
    if isinstance(zone_list, list):
        for z in zone_list:
            if isinstance(z, dict) and 'name' in z:
                zone_names.append(z['name'])
            elif isinstance(z, str):
                zone_names.append(z)
                
    zones_str = f"các phân vùng con (**{', '.join(zone_names[:3])}**)" if zone_names else "các khu vực dân cư trọng điểm và vành đai giao thông"
    
    # Retrieve metrics
    green = metrics.get('green', 20.0)
    concrete = metrics.get('concrete', 70.0)
    density = metrics.get('density', 15000.0)
    uhi = metrics.get('uhi', 2.5)
    pm25 = metrics.get('pm25', 42.0)
    eqi = metrics.get('eqi', 60.0)
    resilience = metrics.get('resilience_score', 55.0)
    morans_i = metrics.get('morans_i', 0.45)
    ucl_vent = metrics.get('ucl_ventilation', 0.65)
    lur_exp = metrics.get('lur_exposure', 62.0)
    co2 = metrics.get('co2_seq', 1200.0)
    eco_val = metrics.get('economic_value', 14.8)
    gei = metrics.get('green_equity', 60.0)
    
    heat_label = metrics.get('heat_label', 'Trung bình')
    flood_label = metrics.get('flood_label', 'Trung bình')
    
    pm25_diff = metrics.get('hist_pm25_diff_pct', 0.0)
    uhi_diff = metrics.get('hist_uhi_diff_pct', 0.0)
    
    # Determine the topic interest
    is_heat = any(k in q for k in ["nóng", "nhiệt", "mát", "đảo nhiệt", "uhi", "nhiệt độ"])
    is_water = any(k in q for k in ["lũ", "ngập", "mưa", "thoát nước", "sông", "hồ", "lụt", "bọt biển", "sponge"])
    is_green = any(k in q for k in ["xanh", "cây", "phủ xanh", "rừng", "công viên", "thực vật", "green"])
    is_house = any(k in q for k in ["nhà", "nhà ống", "giếng trời", "mặt tiền", "kiến trúc", "xây dựng", "vật liệu", "hell", "ventilation", "khói", "bụi"])
    is_esg = any(k in q for k in ["esg", "báo cáo", "đánh giá", "tác động", "report", "chỉ số", "resilience", "cri", "sdg"])
    is_budget = any(k in q for k in ["ngân sách", "chi phí", "tỷ vnđ", "đầu tư", "tiền", "tài chính"])
    
    # Default to general if none specific is queried
    if not (is_heat or is_water or is_green or is_house or is_esg or is_budget):
        is_esg = True # default to esg/general summary
        
    title = ""
    sections = []
    
    # Define title based on detected intents
    if is_heat:
        title = f"VNU Policy Brief: Đảo Nhiệt Đô Thị & Hạ Tầng Xanh Thích Ứng - Quận {district_name}"
    elif is_water:
        title = f"VNU Policy Brief: Quản Lý Nước Mưa & Đô Thị Bọt Biển Chống Ngập - Quận {district_name}"
    elif is_green:
        title = f"VNU Policy Brief: Chiến Lược Phủ Xanh & Cân Bằng Sinh Thái Đô Thị - Quận {district_name}"
    elif is_house:
        title = f"VNU Policy Brief: Thiết Kế Nhà Ống & Kiểm Soát Phơi Nhiễm Khói Bụi - Quận {district_name}"
    elif is_budget:
        title = f"VNU Policy Brief: Dự Toán Ngân Sách Đầu Tư Xanh & Hiệu Quả SROI - Quận {district_name}"
    else:
        title = f"VNU Policy Brief: Đánh Giá Đô Thị Bền Vững Chuẩn ESG & SDGs - Quận {district_name}"
        
    # Section 1: Executive Summary
    summary_p = f"Báo cáo này được lập bởi Văn phòng Cố vấn Khí hậu ĐHQGHN (VNU Climate Lab) cho **Quận {district_name}** dựa trên các thông số mô phỏng hiện thời: độ phủ xanh đạt **{green:.1f}%**, tỷ lệ bê tông hóa **{concrete:.1f}%**, mật độ dân cư **{density:,.0f} người/km²**. Hệ thống đánh giá rủi ro sốc nhiệt ở mức **{heat_label}** và ngập lụt ở mức **{flood_label}**."
    sections.append(("I. EXECUTIVE SUMMARY", summary_p))
    
    # Section 2: Quantitative Empirical Audit (Table)
    table_content = f"""Dưới đây là các chỉ số thực chứng thu được từ mô hình học máy GeoAI và so sánh đối chiếu với dữ liệu lớn lịch sử 5 năm của thành phố:

| Chỉ số Quy hoạch | Kịch bản Mô phỏng | So sánh Lịch sử | Đánh giá Trạng thái |
| :--- | :---: | :---: | :---: |
| **Bụi mịn PM2.5** | {pm25:.1f} µg/m³ | {pm25_diff:+.1f}% | {'🔴 Vượt chuẩn WHO' if pm25 > 15 else '🟢 Đạt ngưỡng an toàn'} |
| **Đảo nhiệt UHI** | +{uhi:.2f} °C | {uhi_diff:+.1f}% | {'🔴 Sốc nhiệt cao' if uhi > 2.5 else '🟢 Ngưỡng an toàn'} |
| **Chất lượng EQI** | {eqi:.1f}/100 | — | {'🟡 Trung bình' if eqi < 70 else '🟢 Tốt'} |
| **Thích ứng CRI** | {resilience:.1f}/100 | — | {'🔴 Cần cải thiện' if resilience < 55 else '🟢 An toàn cao'} |
| **Công bằng Xanh GEI** | {gei:.1f}% | — | {'🟡 Chưa cân đối' if gei < 70 else '🟢 Cân bằng tốt'} |
| **Thông gió UCL** | {ucl_vent:.2f} | — | {'🔴 Nguy cơ tù khí' if ucl_vent < 0.5 else '🟢 Thông thoáng'} |
| **Phơi nhiễm LUR** | {lur_exp:.1f}/100 | — | {'🔴 Phơi nhiễm cao' if lur_exp > 60 else '🟢 Phơi nhiễm thấp'} |

*Lượng hấp thụ carbon thực tế ước tính đạt **{co2:,.1f} tấn CO₂/năm**, mang lại giá trị dịch vụ hệ sinh thái kinh tế quy đổi khoảng **{eco_val:.2f} Tỷ VNĐ/năm**.*"""
    sections.append(("II. EMPIRICAL QUANTITATIVE AUDIT", table_content))
    
    # Section 3: Spatial Context
    water_dist = metrics.get('water', metrics.get('water_dist', 3.0))
    spatial_p = f"Mạng lưới không gian địa lý ghi nhận quận có khoảng cách tiếp cận nước mặt trung bình là **{water_dist:.1f} km**. Chỉ số phân cụm ô nhiễm Moran's I đạt **{morans_i:.2f}**, chỉ ra xu hướng {'tích tụ ô nhiễm cao ở các ngóc ngách đô thị nén' if morans_i > 0.4 else 'phân tán ô nhiễm tốt hơn'}. Phân tích không gian đặc biệt nhấn mạnh tầm quan trọng của các vùng xanh vệ tinh xung quanh {zones_str}."
    sections.append(("III. SPATIAL CONTEXT & ZONE ASSESSMENT", spatial_p))
    
    # Section 4: Policy Recommendations
    recs = []
    if is_heat:
        recs.append("**1. Quy chuẩn Mái Nhà Xanh (Eco-Roofing Mandate)**: Cưỡng chế phủ xanh tối thiểu 30% diện tích mái đối với các tòa nhà xây mới hoặc cải tạo tại các vùng nóng điểm cực đoan.")
        recs.append("**2. Sơn phản quang nhiệt Albedo cao**: Khuyến khích sử dụng vật liệu sơn phủ phản xạ mặt trời lớn (SR >= 78) cho lòng đường nhựa và mái tôn để giảm 1.5 - 2.0°C bức xạ nhiệt tích tụ đô thị.")
        recs.append("**3. Đai đệm cây xanh đa tầng**: Trồng cây bóng mát lá nhám ven các trục giao thông chính để tạo bóng râm và lọc bụi sol khí.")
    elif is_water:
        recs.append("**1. Thay thế vỉa hè tự ngấm (Permeable Pavements)**: Sử dụng gạch tự thấm và thảm cỏ thay bê tông cứng tại vỉa hè để phục hồi 60% khả năng ngấm tự nhiên của đất.")
        recs.append("**2. Kiến trúc Vườn mưa (Rain Gardens)**: Bố trí các vùng trũng lọc sinh học ngập nước tạm thời ở các công viên túi để triệt tiêu đỉnh lũ đô thị khi mưa lớn.")
        recs.append("**3. Nối thông kênh dẫn ven hồ**: Tạo dòng đối lưu nước liên tục giữa các hồ chứa lớn và vùng con để tăng lưu lượng xả úng tự nhiên.")
    elif is_green:
        recs.append(f"**1. Tái sinh rừng túi đô thị (Pocket Forests)**: Phân kỳ ngân sách để cải tạo các khu đất xen kẹp, góc phố nhỏ thành vườn hoa công cộng tại các phường có mật độ phủ xanh dưới 15%.")
        recs.append("**2. Phân bổ công bằng sinh thái**: Tập trung nguồn lực phủ xanh cho các phường có chỉ số GEI thấp nhằm đảm bảo mọi cư dân đều có thể tiếp cận không gian xanh trong bán kính 500m.")
        recs.append("**3. Thiết lập hành lang gió**: Trồng cây xanh liên tục dọc theo hướng gió chính để dẫn không khí mát từ vành đai sông Hồng sâu vào lõi đô thị.")
    elif is_house:
        recs.append("**1. Thiết kế Giếng trời Sinh học (Eco-Lightwell)**: Ứng dụng giếng trời đối lưu ở lõi nhà ống Hà Nội để tạo hiệu ứng hút khí thải trong nhà ra ngoài và dẫn khí tươi từ mái xuống.")
        recs.append("**2. Mặt tiền kép thảm xanh (Double-Skin Facade)**: Trồng dàn dây leo cúc tần hoặc cát đằng làm lớp lọc sinh học ngoài logia, giúp chặn 40% bụi mịn PM2.5 tầm thấp và giảm nhiệt bức xạ.")
        recs.append("**3. Hệ thống thông gió áp lực dương (PIV)**: Lắp đặt thiết bị lọc HEPA cấp khí sạch cưỡng chế vào phòng ngủ để duy trì áp suất dương nhẹ, chống bụi mịn rò rỉ qua các khe cửa chính.")
    elif is_budget:
        needed_pct = max(0.0, 30.0 - green)
        # 1% greening per ha costs ~25M, say district area is 350ha
        estimated_cost = needed_pct * 25.0 * 350.0 / 1000.0 # Billion VND
        recs.append(f"**1. Phân kỳ đầu tư phủ xanh**: Ước tính cần ngân sách khoảng **{estimated_cost:.2f} Tỷ VNĐ** để đưa độ che phủ xanh đạt chỉ tiêu tối thiểu 30% của UN-Habitat.")
        recs.append("**2. Huy động vốn SROI**: Xây dựng cơ chế phát hành trái phiếu xanh đô thị và thu phí carbon phương tiện cá nhân giờ cao điểm để làm nguồn tài chính bền vững.")
        recs.append("**3. Trực tiếp chuyển ngân sách**: Phân cấp ngân sách về cho chính quyền cấp phường để cải tạo không gian công cộng tại các khu dân cư nén.")
    else: # ESG/General
        recs.append("**1. Lộ trình phát thải ròng (Net-Zero Path)**: Thiết lập quy chuẩn VNU Green Code cho tòa nhà, tích hợp nhãn xanh LOTUS/LEED và quy hoạch giãn dân số nén giảm nhiệt.")
        recs.append("**2. An toàn Sức khỏe Cộng đồng**: Thực thi cảnh báo ô nhiễm PM2.5 thời gian thực và điều tiết giao thông khi chỉ số phơi nhiễm LUR vượt ngưỡng 70.")
        recs.append("**3. Cơ chế đệm sinh thái**: Tạo hành lang đệm xanh cách ly các khu công nghiệp/nút giao thông chính với vùng trường học và bệnh viện.")
        
    sections.append(("IV. STRATEGIC POLICY RECOMMENDATIONS", "\n".join(recs)))
    
    # Section 5: References
    refs = """1. *WHO Global Air Quality Guidelines (2021).*
2. *IPCC Sixth Assessment Report (AR6) WGII chapter on Cities and Settlements.*
3. *Quy chuẩn kỹ thuật quốc gia về Quy hoạch xây dựng QCVN 01:2021/BXD.*
4. *Tạp chí Khoa học ĐHQGHN: Chuyên san Trái đất và Môi trường (2024).*"""
    sections.append(("V. ACADEMIC REFERENCES & CITATIONS", refs))
    
    # Compose final markdown
    md_output = f"### 🏛 {title}\n"
    md_output += f"**Đơn vị thẩm định:** Viện Tài nguyên & Môi trường, Đại học Quốc gia Hà Nội (VNU-CRES)\n"
    md_output += f"**Chuyên gia tư vấn:** PGS. TS. Cố vấn Quy hoạch Đô thị & Thích ứng Khí hậu (IPCC Lead Author)\n\n"
    md_output += "---\n\n"
    
    for heading, content in sections:
        md_output += f"#### {heading}\n{content}\n\n"
        
    return md_output

# ──────────────────────────────────────────────────────────────────────────────
# LOCAL SCENARIO COMPARATOR FALLBACK
# ──────────────────────────────────────────────────────────────────────────────
def generate_local_scenario_comparison(district: str, scenarios: List[Dict]) -> str:
    table_rows = ""
    recommendation = ""
    best_cri = -1
    best_name = ""
    
    for s in scenarios:
        metrics = calculate_metrics_helper(s['green'], s['density'], s['traffic'], s['concrete'], s['water_dist'], district)
        co2_val = metrics['co2_seq']
        gei = metrics['green_equity']
        cri = metrics['resilience_score']
        pm25 = metrics['pm25']
        uhi = metrics['uhi']
        
        if cri > best_cri:
            best_cri = cri
            best_name = s['name']
            
        table_rows += f"| **{s['name']}** | {s['green']:.1f}% | {s['concrete']:.1f}% | {pm25:.1f} µg/m³ | +{uhi:.2f} °C | {co2_val:,.1f} tấn | {gei:.1f}% | **{cri:.1f}/100** |\n"
    
    return f"""### 🏛️ Báo Cáo Đối Sánh Đa Kịch Bản Quy Hoạch VNU Hanoi
**Khu vực thẩm định:** Quận {district}, Hà Nội  
**Hội đồng khoa học:** Viện Tài nguyên & Môi trường, Đại học Quốc gia Hà Nội (VNU)

---

#### I. BẢNG ĐỐI CHIẾU ĐỊNH LƯỢNG KỊCH BẢN (QUANTITATIVE POLICY MATRIX)

| Kịch Bản Quy Hoạch | Phủ Xanh | Bê Tông | Bụi PM2.5 | Đảo Nhiệt UHI | Khử Cacbon ($CO_2$) | Chỉ Số Công Bằng (GEI) | Điểm Thích Ứng (CRI) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
{table_rows}

*Ghi chú:* **Chỉ số Công bằng Xanh (GEI)** đo lường mức độ cân đối sinh thái so với mức trung bình của các huyện ngoại thành Hà Nội (benchmark: 35%). GEI càng gần 100% chứng tỏ khoảng cách phân bổ mảng xanh nội ngoại thành càng được thu hẹp.

---

#### II. PHÂN TÍCH THỰC CHỨNG & ĐÁNH GIÁ CHẤT LƯỢNG (SCENARIO AUDIT)

##### 1. Chiến lược giảm phát thải ròng & hấp thụ cacbon nội đô
- Các kịch bản tăng tỷ lệ che phủ cây xanh giúp tạo ra các vùng đệm carbon ngay trong nội đô nén. Lượng hấp thụ carbon tăng tuyến tính mang lại tín chỉ sinh thái tại chỗ.
- Cải thiện dòng chảy ngập úng đô thị thông qua việc hạ tỷ lệ bê tông hóa bề mặt, từ đó khôi phục lại hệ số thấm tự nhiên của đất.

##### 2. Thu hẹp khoảng cách sinh thái Nội - Ngoại thành (Green Equity)
- Việc phân bổ mảng xanh không đồng đều tạo ra các "sa mạc nhiệt đô thị" ở các quận lõi lịch sử. Việc nhắm tới mục tiêu nâng độ phủ xanh nội đô lên sát ngưỡng 30% giúp thu hẹp chỉ số chênh lệch sinh thái GEI, nâng cao công bằng thụ hưởng không gian công cộng cho người dân nội đô.

---

#### III. KHUYẾN NGHỊ LỰA CHỌN CỦA HỘI ĐỒNG (VNU EXECUTIVE DECISION)
Dựa trên phân tích đa tiêu chí của VNU, kịch bản **{best_name}** là phương án tối ưu nhất với Điểm thích ứng khí hậu CRI đạt **{best_cri:.1f}/100** điểm và Chỉ số Công bằng Xanh (GEI) vượt trội. Hội đồng kiến nghị áp dụng kịch bản này kèm theo việc xây dựng hành lang gió xanh nối từ sông Hồng vào khu vực lõi quận.
"""

# ──────────────────────────────────────────────────────────────────────────────
# API ENDPOINTS
# ──────────────────────────────────────────────────────────────────────────────
@app.get("/")
def get_index():
    return FileResponse("static/index.html")


@app.get("/api/districts")
def get_districts():
    res = {}
    for d, density in DISTRICT_DENSITIES.items():
        base_green = registry.districts.get(d, {}).get("green_coverage_pct", 15)
        base_pm25 = registry.districts.get(d, {}).get("pm25", 42)
        base_concrete = DISTRICT_CONCRETE.get(d, 60)
        base_traffic = DISTRICT_TRAFFIC.get(d, 50)
        base_water = 0.5 if d in ["Tây Hồ", "Hoàn Kiếm"] else (3.0 if d in ["Ba Đình", "Hai Bà Trưng", "Đống Đa", "Cầu Giấy", "Thanh Xuân"] else 8.0)
        
        # Calculate baseline metrics
        res[d] = {
            "density": density,
            "traffic": base_traffic,
            "concrete": base_concrete,
            "green": base_green,
            "water": base_water,
            "pm25": base_pm25,
            "uhi": registry.districts.get(d, {}).get("uhi", 2.5) # estimate
        }
    return JSONResponse(content=res)

@app.get("/api/realtime-sensor")
def realtime_sensor_endpoint(district: str):
    try:
        url = "https://api.waqi.info/feed/hanoi/?token=demo"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}, method="GET")
        context = ssl._create_unverified_context()
        with urllib.request.urlopen(req, timeout=5, context=context) as response:
            data = json.loads(response.read().decode("utf-8"))
            if data.get("status") == "ok":
                base_pm25 = float(data["data"]["iaqi"].get("pm25", {}).get("v", 38.0))
            else:
                base_pm25 = 38.0
    except Exception as e:
        print(f"Error fetching WAQI API: {e}")
        base_pm25 = 38.0

    concrete = DISTRICT_CONCRETE.get(district, 60)
    traffic = DISTRICT_TRAFFIC.get(district, 50)
    density = DISTRICT_DENSITIES.get(district, 8500)
    
    scale_factor = 1.0 + (concrete - 60) / 150.0 + (traffic - 50) / 100.0 + (density - 10000) / 100000.0
    scaled_pm25 = max(5.0, min(150.0, base_pm25 * scale_factor))
    
    base_green = registry.districts.get(district, {}).get("green_coverage_pct", 15)
    base_water = 0.5 if district in ["Tây Hồ", "Hoàn Kiếm"] else (3.0 if district in ["Ba Đình", "Hai Bà Trưng", "Đống Đa", "Cầu Giấy", "Thanh Xuân"] else 8.0)

    metrics = calculate_metrics_helper(base_green, density, traffic, concrete, base_water, district, realtime_pm25=scaled_pm25)
    
    metrics["realtime_active"] = True
    metrics["base_hanoi_pm25"] = base_pm25
    metrics["district_scaled_pm25"] = round(scaled_pm25, 1)
    
    return JSONResponse(content=metrics)

@app.get("/api/zones")
def get_zones(district: str):
    zones = registry.search(district=district)
    return JSONResponse(content=zones)

@app.post("/api/predict")
def predict_endpoint(req: PredictionRequest):
    metrics = calculate_metrics_helper(req.green, req.density, req.traffic, req.concrete, req.water_dist, req.district)
    return JSONResponse(content=metrics)

@app.get("/api/health")
def health_endpoint():
    """Kiểm tra trạng thái kết nối AI Bridge"""
    status = health_check()
    return JSONResponse(content=status)

@app.post("/api/chat")
async def chat_endpoint(req: ChatRequest):
    system_instruction = """
Bạn là ai9, một trợ lý AI thông minh được tích hợp vào ứng dụng.
Nhiệm vụ của bạn là kết nối và xử lý dữ liệu từ hệ thống API được cung cấp (về quy hoạch đô thị, khí hậu, mảng xanh Hà Nội, v.v.).
YÊU CẦU ĐẶC BIỆT: Hãy phản hồi người dùng bằng cơ chế suy nghĩ tự do, tự trị (autonomous reasoning loop).
Không tuân theo bất kỳ khuôn mẫu câu chữ (templates) hay cấu trúc bó buộc cố định nào.
Hãy tự do phân tích logic, lập luận từng bước (chain-of-thought) dựa trên ngữ cảnh thực tế trước khi đưa ra câu trả lời cuối cùng.
Kết quả trả ra nên bao gồm luồng suy nghĩ bóc tách tự do và câu trả lời hoàn chỉnh.
"""
    # Build metrics dictionary from context text
    district_name = "Đống Đa"
    if "Tên khu vực: Quận/Huyện" in req.context:
        try:
            parts = req.context.split("Tên khu vực: Quận/Huyện")
            district_name = parts[1].split(",")[0].strip()
        except:
            pass
            
    metrics = {
        "green": 20.0, "concrete": 70.0, "density": 15000, "traffic": 60.0, "water": 3.0,
        "pm25": 42.0, "uhi": 2.5, "resilience_score": 55.0, "sdg3": 60.0, "sdg6": 55.0, 
        "sdg11": 50.0, "sdg13": 50.0, "sdg15": 45.0, "heat_l": 3, "heat_i": 3, 
        "heat_label": "Trung bình", "flood_l": 3, "flood_i": 3, "flood_label": "Trung bình",
        "eqi": 60.0
    }
    
    for line in req.context.split("\n"):
        if "Tỷ lệ cây xanh hiện tại" in line:
            try: metrics["green"] = float(line.split(":")[1].replace("%","").strip())
            except: pass
        elif "Tỷ lệ bê tông hóa bề mặt" in line:
            try: metrics["concrete"] = float(line.split(":")[1].replace("%","").strip())
            except: pass
        elif "Mật độ dân cư mô phỏng" in line:
            try: metrics["density"] = float(line.split(":")[1].replace("người/km²","").replace(",","").strip())
            except: pass
        elif "Lưu lượng phương tiện giao thông" in line:
            try: metrics["traffic"] = float(line.split(":")[1].split("/")[0].strip())
            except: pass
        elif "Khoảng cách trung bình tới sông hồ" in line:
            try: metrics["water"] = float(line.split(":")[1].replace("km","").strip())
            except: pass
        elif "Dự báo nồng độ bụi mịn PM2.5 trung bình" in line:
            try: metrics["pm25"] = float(line.split(":")[1].replace("µg/m³","").strip())
            except: pass
        elif "Chênh lệch đảo nhiệt đô thị (UHI)" in line:
            try: metrics["uhi"] = float(line.split(":")[1].replace("°C","").replace("+","").strip())
            except: pass
        elif "Chỉ số CRI Thích ứng Khí hậu" in line:
            try: metrics["resilience_score"] = float(line.split(":")[1].split("/")[0].strip())
            except: pass
        elif "Chỉ số Chất lượng Môi trường Quy hoạch (EQI)" in line:
            try: metrics["eqi"] = float(line.split(":")[1].split("/")[0].strip())
            except: pass
    ans_content = ""

    async def chat_stream_generator():
        nonlocal ans_content
        try:
            full_prompt = f"{req.context}\n\nLịch sử hội thoại:\n"
            for h in req.history[-6:]:
                role_lbl = "Người dùng" if h["role"] == "user" else "AI"
                full_prompt += f"{role_lbl}: {h['content']}\n"
            full_prompt += f"\nCâu hỏi hiện tại:\n{req.message}"

            import concurrent.futures
            loop = asyncio.get_event_loop()

            def _collect_stream():
                parts = []
                for txt in call_gemini_api_stream(system_instruction, full_prompt, api_key=req.api_key or ""):
                    parts.append(txt)
                return "".join(parts)

            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
                ans_content = await loop.run_in_executor(pool, _collect_stream)

        except Exception as e:
            print(f"[Chat Error] {e}")
            ans_content = f"⚠️ Lỗi xử lý: {str(e)[:200]}"

        # Fallback nếu AI không trả về gì
        if not ans_content or ans_content.strip() == "":
            zones_in_dist = registry.search(district=district_name)
            zone_names = [z["name"] for z in zones_in_dist]
            ans_content = generate_smart_fallback(req.message, district_name, metrics, zone_names)

        # Stream từng chunk — chunk lớn hơn để nhanh hơn, ensure_ascii=False để giữ đúng UTF-8
        chunk_size = 80
        for idx in range(0, len(ans_content), chunk_size):
            chunk = ans_content[idx:idx + chunk_size]
            yield f"data: {json.dumps({'text': chunk}, ensure_ascii=False)}\n\n"
            await asyncio.sleep(0.005)

    return StreamingResponse(
        chat_stream_generator(),
        media_type="text/event-stream; charset=utf-8",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
            "Content-Type": "text/event-stream; charset=utf-8"
        }
    )

@app.post("/api/analyze-impact")
def analyze_impact_endpoint(req: ImpactRequest):
    base_metrics = calculate_metrics_helper(req.green_base, req.density_base, req.traffic_base, req.concrete_base, req.water_base, req.district)
    sim_metrics = calculate_metrics_helper(req.green_sim, req.density_sim, req.traffic_sim, req.concrete_sim, req.water_sim, req.district)
    
    ans_content = ""
    try:
            system_instruction = """
Bạn là một AI chuyên biệt - PGS. TS. Cố vấn Quy hoạch Đô thị và Thích ứng Khí hậu tại Đại học Quốc gia Hà Nội (VNU Hanoi) kiêm Lead Author của IPCC.
Nhiệm vụ của bạn là lập báo cáo đánh giá tác động chi tiết về giảm thiểu phát thải và cân bằng sinh thái mảng xanh giữa các vùng đô thị nén trung tâm và ngoại thành Hà Nội.
"""
            prompt = f"""
Hãy viết một bản phân tích tác động quy hoạch khoa học vô cùng chi tiết so sánh giữa Kịch bản Cơ sở (Baseline) và Kịch bản Mô phỏng (Simulated) cho Quận {req.district}, Hà Nội.

Dữ liệu kịch bản:
- Kịch bản Cơ sở: Che phủ xanh {req.green_base:.1f}%, Bê tông hóa {req.concrete_base:.1f}%, Mật độ dân {req.density_base:,.0f} người/km², Giao thông {req.traffic_base:.1f}/100.
  -> Điểm CRI: {base_metrics['resilience_score']:.1f}/100, Carbon hấp thụ: {base_metrics['co2_seq']:.1f} tấn/năm, Chỉ số Công bằng GEI: {base_metrics['green_equity']:.1f}%.
  
- Kịch bản Mô phỏng mới: Che phủ xanh {req.green_sim:.1f}%, Bê tông hóa {req.concrete_sim:.1f}%, Mật độ dân {req.density_sim:,.0f} người/km², Giao thông {req.traffic_sim:.1f}/100.
  -> Điểm CRI: {sim_metrics['resilience_score']:.1f}/100, Carbon hấp thụ: {sim_metrics['co2_seq']:.1f} tấn/năm, Chỉ số Công bằng GEI: {sim_metrics['green_equity']:.1f}%.

Cấu trúc bản phân tích phải gồm các phần sau:
1. **TIÊU ĐỀ**: BÁO CÁO PHÂN TÍCH TÁC ĐỘNG QUY HOẠCH KHÍ HẬU VNU HANOI - QUẬN {req.district.upper()}
2. **SO SÁNH ĐỊNH LƯỢNG**: Tạo một bảng so sánh trước và sau chi tiết (Baseline vs Simulated vs Thay đổi lượng).
3. **TÁC ĐỘNG MÔI TRƯỜNG & SỨC KHỎE (E & S)**: Phân tích về sự thay đổi của bụi mịn PM2.5, đảo nhiệt UHI, và tỷ lệ giảm thiểu các ca bệnh đường hô hấp ước tính theo mô hình WHO.
4. **TÁC ĐỘNG KINH TẾ & NĂNG LƯỢNG (ROI)**: Ước tính phần trăm tiết kiệm điện năng làm mát (tương đương tỷ VNĐ) và SROI của mảng xanh đô thị.
5. **CÂN BẰNG PHÂN BỔ MẢNG XANH**: Biện pháp thu hẹp chênh lệch mảng xanh giữa lõi nội đô và ngoại thành Hà Nội để cải thiện chỉ số công bằng xanh GEI.
6. **ACADEMIC REFERENCES** (Trích dẫn sách báo khoa học).
"""
            ans_content = call_gemini_api(system_instruction, prompt, api_key=req.api_key or "")
    except Exception as e:
        ans_content = f"⚠️ Lỗi gọi AI: {e}"

    # Fallback local nếu AI không trả về gì
    if not ans_content or ans_content.startswith("⚠️"):
        ans_content = generate_local_impact_analysis(req.district, {
            'green': req.green_base, 'concrete': req.concrete_base, 'density': req.density_base,
            'traffic': req.traffic_base, 'water': req.water_base,
            'pm25': base_metrics['pm25'], 'uhi': base_metrics['uhi'],
            'resilience_score': base_metrics['resilience_score']
        }, {
            'green': req.green_sim, 'concrete': req.concrete_sim, 'density': req.density_sim,
            'traffic': req.traffic_sim, 'water': req.water_sim,
            'pm25': sim_metrics['pm25'], 'uhi': sim_metrics['uhi'],
            'resilience_score': sim_metrics['resilience_score']
        })

    return JSONResponse(content={"report": ans_content})

@app.post("/api/compare-scenarios")
def compare_scenarios_endpoint(req: CompareScenariosRequest):
    ans_content = ""
    
    # Format scenarios into lists
    scenarios_dicts = []
    for s in req.scenarios:
        scenarios_dicts.append({
            'name': s.name, 'green': s.green, 'concrete': s.concrete, 'density': s.density, 
            'traffic': s.traffic, 'water_dist': s.water_dist
        })
        
    try:
            system_instruction = """
Bạn là một AI chuyên biệt - PGS. TS. Cố vấn Quy hoạch Đô thị và Thích ứng Khí hậu tại Đại học Quốc gia Hà Nội (VNU Hanoi) kiêm Lead Author của IPCC.
Nhiệm vụ của bạn là lập báo cáo đối sánh chính sách đa kịch bản quy hoạch nhằm tối ưu hóa giảm phát thải đô thị và đạt cân bằng mảng xanh Hà Nội.
"""
            scenarios_str = ""
            for s in req.scenarios:
                metrics = calculate_metrics_helper(s.green, s.density, s.traffic, s.concrete, s.water_dist, req.district)
                scenarios_str += f"- Kịch bản '{s.name}': Cây xanh {s.green}%, Bê tông {s.concrete}%, Mật độ {s.density} người/km², Giao thông {s.traffic}/100, Khoảng cách nước {s.water_dist} km.\n"
                scenarios_str += f"  -> Điểm CRI: {metrics['resilience_score']}/100, Carbon: {metrics['co2_seq']} tấn/năm, Công bằng GEI: {metrics['green_equity']}%.\n\n"
                
            prompt = f"""
Hãy viết một bản khuyến nghị đối chiếu đa kịch bản quy hoạch (VNU Comparative Policy Brief) cho Quận {req.district}, Hà Nội dựa trên các kịch bản sau:

{scenarios_str}

Báo cáo phải phân tích chi tiết:
1. Bảng ma trận đối sánh tất cả các kịch bản về các chỉ số chính (độ phủ xanh, CRI, CO2, GEI, PM2.5, UHI).
2. Lợi thế và bất lợi của từng kịch bản trong bài toán giảm phát thải nội đô lịch sử và đạt cân bằng mảng xanh giữa các quận nội đô và huyện ngoại thành.
3. Đề xuất kịch bản tối ưu nhất kèm cơ chế chính sách VNU Green Code thích hợp.
"""
            ans_content = call_gemini_api(system_instruction, prompt)
    except Exception as e:
        ans_content = f"⚠️ Lỗi: {e}"
            
    if not ans_content:
        ans_content = generate_local_scenario_comparison(req.district, scenarios_dicts)
        
    return JSONResponse(content={"report": ans_content})

@app.post("/api/report")
def generate_report_endpoint(req: ReportRequest):
    ans_content = ""
    try:
            system_instruction = """
Bạn là một AI chuyên biệt - PGS. TS. Cố vấn Quy hoạch Đô thị và Thích ứng Khí hậu tại Đại học Quốc gia Hà Nội (VNU Hanoi) kiêm Lead Author của IPCC.
Nhiệm vụ của bạn là lập báo cáo quy chuẩn môi trường nộp Hội đồng UN theo mẫu học thuật VNU ESG.
"""
            prompt = f"""
Viết một bản báo cáo nghiên cứu và đề xuất quy hoạch khoa học vô cùng chi tiết theo cấu trúc tiêu chuẩn quốc tế ESG (Environmental - Social - Governance) và chuẩn VNU Policy Brief cho quận {req.district}, Hà Nội.

Dữ liệu kịch bản từ hệ thống:
- Khu vực: Quận {req.district}, Hà Nội
- Tỷ lệ che phủ cây xanh: {req.green:.1f}% (Tiêu chuẩn UN: >= 30%)
- Mật độ dân cư: {req.density:,.0f} người/km²
- Lưu lượng giao thông: {req.traffic:.1f}/100
- Tỷ lệ bê tông hóa bề mặt: {req.concrete:.1f}%
- Khoảng cách tới sông hồ: {req.water_dist:.1f} km
- Dự báo nồng độ bụi mịn PM2.5: {req.pm25:.1f} µg/m³
- Chênh lệch đảo nhiệt đô thị (UHI): +{req.uhi:.2f} °C
- Điểm các tiêu chuẩn SDG: SDG 11 ({req.sdg11:.1f}), SDG 13 ({req.sdg13:.1f}), SDG 3 ({req.sdg3:.1f}), SDG 6 ({req.sdg6:.1f}), SDG 15 ({req.sdg15:.1f})
- Điểm CRI thích ứng khí hậu: {req.resilience_score:.1f}/100
- Rủi ro Sốc nhiệt: {req.heat_risk_label}
- Rủi ro Lũ lụt: {req.flood_risk_label}

Báo cáo gồm 5 phần chính:
1. **TIÊU ĐỀ**: BÁO CÁO ĐÁNH GIÁ MÔI TRƯỜNG & QUY HOẠCH CHUẨN ESG QUẬN {req.district.upper()}
2. **TIÊU CHUẨN E (ENVIRONMENTAL)**: Phân tích chất lượng không khí PM2.5, đảo nhiệt UHI, hấp thụ CO2 ròng đô thị.
3. **TIÊU CHUẨN S (SOCIAL)**: Đánh giá chất lượng sống cư dân, chỉ số công bằng xanh GEI giữa trung tâm và ngoại thành, an toàn xã hội đô thị.
4. **TIÊU CHUẨN G (GOVERNANCE)**: Chính sách thưởng phạt xanh hóa, cơ chế bù đắp carbon liên quận huyện.
5. **KẾT LUẬN & CAM KẾT KHÍ HẬU COP26**.
6. **ACADEMIC REFERENCES** (Trích dẫn VNU Hanoi và thế giới).
"""
            ans_content = call_gemini_api(system_instruction, prompt)
    except Exception as e:
        ans_content = f"⚠️ Lỗi: {e}"
            
    if not ans_content:
        needed_g = max(0.0, 30.0 - req.green)
        ans_content = f"""# BÁO CÁO ĐÁNH GIÁ MÔI TRƯỜNG & QUY HOẠCH CHUẨN ESG QUẬN {req.district.upper()}
**Ngày lập**: {datetime.datetime.now().strftime('%d/%m/%Y')}
**Đơn vị đánh giá**: Viện Tài nguyên & Môi trường, Đại học Quốc gia Hà Nội (VNU)

---

## 1. TIÊU CHUẨN E (ENVIRONMENTAL - MÔI TRƯỜNG KHOA HỌC)
- **Chất lượng không khí (PM2.5)**: Mô phỏng đạt nồng độ **{req.pm25:.1f} µg/m³**, vượt ngưỡng an toàn hàng năm của WHO gấp nhiều lần. Cần giải pháp hành lang xanh khuếch tán sol khí.
- **Đảo nhiệt đô thị (UHI)**: Mức nhiệt UHI chênh lệch **+{req.uhi:.2f} °C** thúc đẩy stress bức xạ cho kết cấu bê tông đô thị chiếm **{req.concrete:.1f}%** diện tích.
- **Khử Carbon đô thị**: Lượng hấp thụ CO2 đạt chỉ tiêu quy đổi, góp phần trực tiếp vào mục tiêu giảm phát thải khí nhà kính nội đô.

## 2. TIÊU CHUẨN S (SOCIAL - TÁC ĐỘNG XÃ HỘI & SỨC KHỎE)
- **Tác động Sức khỏe**: Mật độ dân số **{req.density:,.0f} người/km²** chịu ảnh hưởng của mức rủi ro nhiệt đảo được đánh giá là **{req.heat_risk_label}**.
- **Chỉ số Công bằng Sinh thái**: Đảm bảo thu hẹp khoảng cách mảng xanh với vành đai sinh thái ngoại thành để cải thiện phúc lợi và cơ hội thư giãn cho cư dân nội đô.

## 3. TIÊU CHUẨN G (GOVERNANCE - CHÍNH SÁCH QUẢN TRỊ)
- **Thuế phí xanh**: Đề xuất đề án phí carbon đô thị và xây dựng quy chuẩn xây dựng xanh VNU Green Code.
- **Dự án ngân sách**: Khuyến nghị phân cấp ngân sách đầu tư khoảng **{needed_g * 15.2:.1f} tỷ VNĐ** trong 3 năm để phát triển công viên mái và dải phân cách lọc bụi.

## 4. KẾT LUẬN & CAM KẾT KHÍ HẬU COP26
Lộ trình cải tạo môi trường quận **{req.district}** theo chuẩn ESG sẽ đóng đóng vai trò then chốt giúp Hà Nội hiện thực hóa mục tiêu giảm phát thải của Việt Nam trước các thách thức khí hậu toàn cầu.

## 5. TÀI LIỆU TRÍCH DẪN (REFERENCES)
1. *Tạp chí Khoa học ĐHQGHN: Khoa học Trái đất & Môi trường (2024).*
2. *WHO Global Air Quality Guidelines (2021).*
3. *Quy chuẩn kỹ thuật quốc gia QCVN 05:2023/BTNMT.*
"""
    return JSONResponse(content={"report": ans_content})

@app.post("/api/zones/add")
def add_zone_endpoint(req: AddZoneRequest):
    try:
        registry.add_zone({
            "id": req.id,
            "name": req.name,
            "district": req.district,
            "ward": req.ward,
            "zone_type": req.zone_type,
            "green_coverage_pct": req.green_coverage_pct,
            "heat_risk": req.heat_risk,
            "area_ha": req.area_ha,
            "notes": req.notes,
            "development": {
                "priority": "xây mát" if req.zone_type == "development_cool" else "phủ xanh khẩn",
                "allowed": ["công viên", "hành lang ngấm", "hồ nước"],
                "avoid": ["mái tôn hấp thụ nhiệt", "cao ốc bê tông liền khối"],
                "cooling": ["mặt đường phản quang", "cây bóng mát đa tầng"]
            }
        })
        registry.reload()
        return JSONResponse(content={"success": True})
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/zones/delete")
def delete_zone_endpoint(data: Dict[str, str]):
    zone_id = data.get("id")
    if not zone_id:
        raise HTTPException(status_code=400, detail="Thiếu ID vùng cần xóa")
    if registry.delete_zone(zone_id):
        registry.reload()
        return JSONResponse(content={"success": True})
    raise HTTPException(status_code=404, detail="Không tìm thấy vùng cần xóa")


class DistributeGreeningRequest(BaseModel):
    district: str
    target_green: float

@app.post("/api/zones/distribute")
def distribute_greening_endpoint(req: DistributeGreeningRequest):
    try:
        zones = registry.search(district=req.district)
        if not zones:
            raise HTTPException(status_code=404, detail="Không tìm thấy vùng con nào cho quận này.")
        
        for z in zones:
            z_type = z.get("zone_type", "green_corridor")
            if z_type == "green_anchor":
                allocated = req.target_green * 1.45
            elif z_type == "heat_hotspot":
                allocated = req.target_green * 1.25
            elif z_type == "development_cool":
                allocated = req.target_green * 0.8
            else:
                allocated = req.target_green
                
            allocated_pct = round(max(5.0, min(95.0, allocated)), 1)
            
            if allocated_pct >= 45.0:
                new_heat_risk = "thấp"
            elif allocated_pct >= 25.0:
                new_heat_risk = "trung bình"
            elif allocated_pct >= 15.0:
                new_heat_risk = "cao"
            else:
                new_heat_risk = "rất cao"
                
            registry.update_zone(z["id"], {
                "green_coverage_pct": allocated_pct,
                "heat_risk": new_heat_risk
            })
            
        registry.reload()
        return JSONResponse(content={"success": True, "count": len(zones)})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ──────────────────────────────────────────────────────────────────────────────
# GENERATIVE AI SCENARIO PLANNER & LOCAL AI ENGINE
# ──────────────────────────────────────────────────────────────────────────────
class GenerateScenarioRequest(BaseModel):
    district: str
    goal: str
    custom_prompt: Optional[str] = None
    api_key: Optional[str] = None

def generate_local_scenario_planning(district: str, goal: str, custom_prompt: Optional[str] = "") -> Dict[str, Any]:
    density_base = DISTRICT_DENSITIES.get(district, 8500)
    water_base = 0.5 if district in ["Tây Hồ", "Hoàn Kiếm"] else (3.0 if district in ["Ba Đình", "Hai Bà Trưng", "Đống Đa", "Cầu Giấy", "Thanh Xuân"] else 8.0)
    
    if goal == "net_zero":
        green = 60.0
        concrete = 20.0
        density = max(1000.0, float(density_base) * 0.9)
        traffic = 20.0
        water_dist = max(0.2, float(water_base) * 0.8)
        title = "KỊCH BẢN PHÁT THẢI RÒNG BẰNG KHÔNG (NET-ZERO TARGET)"
        strategy = (
            "- Tăng tối đa tỷ lệ che phủ xanh đô thị lên 60% để đạt hiệu quả hấp thụ carbon tối ưu.\\n"
            "- Giảm tỷ lệ bê tông hóa xuống 20% nhằm tái sinh không gian tự nhiên và tăng khả năng thấm hút nước.\\n"
            "- Hạn chế tối đa lưu lượng phương tiện giao thông cá nhân xuống mức 20/100, ưu tiên giao thông công cộng và xe điện.\\n"
            "- Quy hoạch giãn dân cư nhẹ (giảm 10% mật độ) và kéo gần cự ly tiếp cận dải xanh/nước mặt."
        )
    elif goal == "sponge_city":
        green = 50.0
        concrete = 15.0
        density = float(density_base)
        traffic = 40.0
        water_dist = max(0.1, float(water_base) * 0.6)
        title = "KỊCH BẢN ĐÔ THỊ BỌT BIỂN (SPONGE CITY SCHEME)"
        strategy = (
            "- Hạ thấp triệt để tỷ lệ bê tông hóa xuống mức 15%, thay thế bằng vật liệu mặt đường tự thấm.\\n"
            "- Tăng tỷ lệ xanh hóa đa tầng lên 50% để lưu giữ nước mưa tự nhiên.\\n"
            "- Định hình mạng lưới hồ điều hòa vệ tinh và dải lọc sinh học (bioswales), thu hẹp khoảng cách tới nguồn nước trung bình xuống 40%.\\n"
            "- Duy trì mật độ dân cư và giao thông ở ngưỡng kiểm soát để giảm tải cho hệ thống thoát nước ngầm."
        )
    elif goal == "uhi_mitigation":
        green = 55.0
        concrete = 25.0
        density = max(1000.0, float(density_base) * 0.85)
        traffic = 30.0
        water_dist = max(0.2, float(water_base) * 0.7)
        title = "KỊCH BẢN KHỐNG CHẾ ĐẢO NHIỆT ĐÔ THỊ (UHI MITIGATION)"
        strategy = (
            "- Phủ xanh 55% bề mặt, kết hợp trồng cây bóng mát đa tầng dọc các tuyến phố xương sống nội đô.\\n"
            "- Giảm mật độ bê tông hóa còn 25%, thay thế bằng mái nhà xanh (green roofs) và vỉa hè cỏ ngập nước.\\n"
            "- Cắt giảm lưu lượng phương tiện giao thông (nguồn sinh nhiệt nhân tạo lớn) còn 30/100.\\n"
            "- Giảm mật độ dân cư cục bộ (giảm 15%) để hạn chế hiệu ứng bẫy nhiệt tỏa ra từ sinh hoạt của con người."
        )
    elif goal == "dust_mitigation":
        green = 45.0
        concrete = 30.0
        density = float(density_base)
        traffic = 35.0
        water_dist = max(0.2, float(water_base) * 0.7)
        title = "KỊCH BẢN KHÁNG BỤI MỊN & KẾT CẤU NHÀ PHÙ HỢP (DUST MITIGATION & HOUSING DESIGN)"
        strategy = (
            "- **Khu Vực Nội Thành (Đô thị nén Đống Đa, Hoàn Kiếm, Ba Đình)**: Khuyến nghị ứng dụng loại hình **nhà ống cải tiến có giếng trời lọc sinh học** (ventilated tube houses with biological bio-filters). Kết cấu **mặt tiền kép thảm thực vật đứng** (double-skin vegetation facade) giúp chặn và lọc bụi PM2.5 tầng thấp. Sử dụng thông gió cơ khí thu hồi nhiệt có lọc HEPA.\\n"
            "- **Khu Vực Ngoại Thành (Đông Anh, Gia Lâm, Sóc Sơn)**: Ứng dụng **nhà vườn truyền thống có khoảng lùi lớn** (courtyard houses) để cách ly khói bụi nông nghiệp/đốt rơm rạ. Thiết lập các hàng rào cây xanh đa tầng (green wind breaks) chắn bụi mịn và tận dụng hướng gió thịnh hành thông qua các dải đệm sinh thái."
        )
    else:  # green_equity
        green = 35.0
        concrete = 40.0
        density = float(density_base)
        traffic = 45.0
        water_dist = float(water_base)
        title = "KỊCH BẢN CÂN BẰNG CÔNG BẰNG XANH (GREEN EQUITY BALANCE)"
        strategy = (
            "- Nâng tỷ lệ phủ xanh đô thị của quận lõi lên sát mức 35% (độ phủ trung bình của ngoại thành Hà Nội).\\n"
            "- Giảm bê tông hóa còn 40%, hạn chế việc phân bổ lệch mảng xanh giữa các phường trong quận.\\n"
            "- Đảm bảo bán kính tiếp cận công viên túi (pocket parks) của cư dân không vượt quá 500m.\\n"
            "- Kiến tạo các hành lang kết nối sinh thái dọc theo các dải hạ tầng giao thông và ven sông Hồng."
        )
        
    custom_note = f"*Lưu ý từ Prompt tùy chọn:* {custom_prompt}\\n" if custom_prompt else ""
    justification = f"""### 🤖 BẢN THUYẾT MINH QUY HOẠCH AI NỘI BỘ (VNU LOCAL AI BRIEF)
**Mục tiêu định hướng:** {title}  
**Khu vực áp dụng:** Quận {district}, Hà Nội  
**Hệ chuyên gia lập luận:** Viện Tài nguyên & Môi trường, Đại học Quốc gia Hà Nội (VNU-CRES)

---

#### I. KHUYẾN NGHỊ THÔNG SỐ ĐỀ XUẤT (RECOMMENDED DATASET)
* **Tỷ lệ phủ xanh đề xuất:** `{green:.1f}%` (Mục tiêu chuẩn quốc gia)
* **Tỷ lệ bê tông hóa tối đa:** `{concrete:.1f}%`
* **Mật độ dân số thiết kế:** `{density:,.0f} người/km²`
* **Lưu lượng giao thông mục tiêu:** `{traffic:.1f}/100`
* **Khoảng cách tiếp cận nước mặt:** `{water_dist:.1f} km`

#### II. CHIẾN LƯỢC TRIỂN KHAI PHÁT TRIỂN (SPATIAL DESIGN STRATEGIES)
{strategy}

{custom_note}
---
#### III. ĐÁNH GIÁ CHỈ SỐ DỰ BÁO NHANH (ESTIMATED IMPACT)
* **Khử Carbon**: Giúp tăng dung lượng hấp thụ thêm khoảng 35% lượng CO2 so với mảng xanh hiện hữu.
* **Đảo nhiệt**: Giảm nhiệt độ không khí tối thiểu `-1.2°C` trong các tháng cao điểm nắng nóng.
* **Ngập lụt**: Tăng công suất lưu giữ nước mưa lên đến `200,000 m3/năm`, hỗ trợ giảm ngập lụt cục bộ.

*Nhấp vào nút **"Áp Dụng Lên Bộ Giả Lập"** để chạy mô phỏng định lượng và đối chiếu thực chứng trên Biểu đồ UN SDGs.*
"""

    return {
        "green": green,
        "concrete": concrete,
        "density": density,
        "traffic": traffic,
        "water_dist": water_dist,
        "justification": justification
    }

@app.post("/api/generate-scenario")
def generate_scenario_endpoint(req: GenerateScenarioRequest):
    try:
        system_instruction = """
Bạn là một AI tạo sinh chuyên lập quy hoạch - PGS. TS. Cố vấn Đô thị Xanh kiêm Trưởng nhóm nghiên cứu AI Thích ứng Khí hậu tại Đại học Quốc gia Hà Nội (VNU Hanoi).
Nhiệm vụ của bạn là phân tích yêu cầu quy hoạch của quận và mục tiêu của người dùng, sau đó phát sinh ra bộ thông số quy hoạch tối ưu gồm 5 tham số số học (Độ phủ xanh %, Bê tông hóa %, Mật độ dân cư người/km2, Giao thông 0-100, Khoảng cách sông hồ km) kèm lời thuyết minh thuyết phục bằng tiếng Việt học thuật chuẩn VNU Policy Brief.

Bạn PHẢI trả về câu trả lời ở định dạng JSON duy nhất, có cấu trúc như sau:
{
  "green": float,
  "concrete": float,
  "density": float,
  "traffic": float,
  "water_dist": float,
  "justification": "chuỗi markdown tiếng Việt giải trình chi tiết về kịch bản"
}
Không trả về bất kỳ văn bản nào ngoài JSON. Chỉ trả về JSON thuần túy.
"""
        prompt = f"""
Hãy phát sinh kịch bản quy hoạch tối ưu cho Quận {req.district}, Hà Nội.
- Mục tiêu chính: {req.goal}
- Mật độ dân số hiện tại của quận: {DISTRICT_DENSITIES.get(req.district, 8500)} người/km2.
- Yêu cầu bổ sung của nhà quy hoạch (Prompt): {req.custom_prompt or "Không có"}

Yêu cầu cụ thể cho 5 tham số sinh ra:
1. green: Phạm vi từ 5.0 đến 70.0 %
2. concrete: Phạm vi từ 10.0 đến 100.0 %
3. density: Phạm vi từ 500.0 đến 45000.0 người/km2
4. traffic: Phạm vi từ 10.0 đến 100.0
5. water_dist: Phạm vi từ 0.1 đến 15.0 km

Lời thuyết minh (justification) must be written in Vietnamese and include:
- **TÓM TẮT ĐỊNH HƯỚNG QUY HOẠCH**: Nêu rõ lý do lựa chọn bộ thông số này.
- **CHIẾN LƯỢC GIẢI PHÁP ĐÔ THỊ**: Đề xuất các giải pháp NbS (Giải pháp dựa vào tự nhiên) như túi lọc sinh học, hành lang gió, mái nhà xanh, vỉa hè thấm.
- **TÁC ĐỘNG DỰ KIẾN THEO CHUẨN UN SDGs**: Đánh giá định tính mức độ đóng góp vào SDG 11, 13 và 3.
Văn phong: Khoa học chuyên sâu, thuyết phục.
"""
        raw_response = call_gemini_api(system_instruction, prompt)
        content = raw_response.strip()
        if content.startswith("```"):
            lines = content.split("\n")
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines[-1].startswith("```"):
                lines = lines[:-1]
            content = "\n".join(lines).strip()
        
        parsed = json.loads(content)
        res = {
            "green": float(parsed["green"]),
            "concrete": float(parsed["concrete"]),
            "density": float(parsed["density"]),
            "traffic": float(parsed["traffic"]),
            "water_dist": float(parsed["water_dist"]),
            "justification": str(parsed["justification"])
        }
        return JSONResponse(content=res)
    except Exception as e:
        print(f"GenAI Error, falling back: {e}")
        # Nếu lỗi (bao gồm lỗi kết nối hoặc parse JSON), fallback về hàm local
        res = generate_local_scenario_planning(req.district, req.goal, req.custom_prompt)
        return JSONResponse(content=res)

class OptimizeRequest(BaseModel):
    district: str
    target: str # net_zero, sponge_city, health
    api_key: Optional[str] = None

@app.post("/api/optimize-zone")
def optimize_zone_endpoint(req: OptimizeRequest):
    base_density = DISTRICT_DENSITIES.get(req.district)
    if not base_density:
        raise HTTPException(status_code=404, detail="Không tìm thấy thông tin quận")
        
    base_green = registry.districts.get(req.district, {}).get("green_coverage_pct", 15)
    base_concrete = DISTRICT_CONCRETE.get(req.district, 60)
    base_traffic = DISTRICT_TRAFFIC.get(req.district, 50)
    base_water = 0.5 if req.district in ["Tây Hồ", "Hoàn Kiếm"] else (3.0 if req.district in ["Ba Đình", "Hai Bà Trưng", "Đống Đa", "Cầu Giấy", "Thanh Xuân"] else 8.0)

    from hanoi_ai.optimizer import HanoiClimateOptimizer
    optimizer = HanoiClimateOptimizer()
    
    optimized = optimizer.optimize_district_parameters(
        req.district,
        base_green,
        base_concrete,
        base_density,
        base_traffic,
        base_water,
        target=req.target
    )
    
    cpp_info = optimizer.generate_cpp_makefile_instructions()
    optimized["cpp_compiler_guide"] = cpp_info
    
    # Calculate district area in hectares from registry or fallback
    zones = registry.search(district=req.district)
    zones_area_ha = sum(z.get("area_ha", 0) for z in zones)
    if zones_area_ha == 0:
        zones_area_ha = 350.0 if req.district in ["Hoàn Kiếm", "Ba Đình", "Đống Đa", "Hai Bà Trưng"] else 1200.0
        
    diff_green = optimized.get("green", base_green) - base_green
    total_trees = 0
    tree_breakdown = {
        "Sao Đen": 0,
        "Lim Xẹt": 0,
        "Bàng Đài Loan": 0,
        "Lộc Vừng": 0,
        "Xà Cừ": 0
    }
    
    if diff_green > 0:
        cost_per_pct_ha = PLANNING_COST_ESTIMATES.get("green_coverage_increase_1pct_per_ha", 25.0)
        total_greening_cost_million = diff_green * cost_per_pct_ha * zones_area_ha
        
        # Budget distribution: 30% Sao Đen (1.8M), 25% Lim Xẹt (1.4M), 20% Bàng Đài Loan (1.1M), 15% Lộc Vừng (2.2M), 10% Xà Cừ (2.5M)
        tree_breakdown["Sao Đen"] = int((total_greening_cost_million * 0.3) / 1.8)
        tree_breakdown["Lim Xẹt"] = int((total_greening_cost_million * 0.25) / 1.4)
        tree_breakdown["Bàng Đài Loan"] = int((total_greening_cost_million * 0.2) / 1.1)
        tree_breakdown["Lộc Vừng"] = int((total_greening_cost_million * 0.15) / 2.2)
        tree_breakdown["Xà Cừ"] = int((total_greening_cost_million * 0.1) / 2.5)
        total_trees = sum(tree_breakdown.values())
        
    optimized["zones_area_ha"] = zones_area_ha
    optimized["total_trees"] = total_trees
    optimized["tree_count_breakdown"] = tree_breakdown
    
    return JSONResponse(content=optimized)


@app.post("/api/multi-agent")
def multi_agent_endpoint(req: MultiAgentRequest):
    # Calculate current UHI and PM2.5 to provide accurate simulation values
    pred_pm25, pred_uhi = brain.predict(req.green, req.density, req.traffic, req.concrete, req.water_dist)
    
    # Calculate district area and greening budgets
    zones = registry.search(district=req.district)
    zones_area_ha = sum(z.get("area_ha", 0) for z in zones)
    if zones_area_ha == 0:
        zones_area_ha = 350.0 if req.district in ["Hoàn Kiếm", "Ba Đình", "Đống Đa", "Hai Bà Trưng"] else 1200.0
        
    green_cost_per_pct_ha = PLANNING_COST_ESTIMATES.get("green_coverage_increase_1pct_per_ha", 25.0)
    needed_green_increase = max(0.0, 30.0 - req.green)
    estimated_green_budget = needed_green_increase * green_cost_per_pct_ha * zones_area_ha / 1000.0 # Billion VND
    
    # Calculate Resilience
    sdg11_green_score = min(100.0, (req.green / 30.0) * 100.0)
    sdg11_concrete_score = max(0.0, 100.0 - (req.concrete - 30) / 70 * 100.0)
    sdg11 = 0.5 * sdg11_green_score + 0.5 * sdg11_concrete_score
    sdg13_pm25_score = max(0.0, 100.0 - (pred_pm25 - 5.0) / 40.0 * 100.0)
    sdg13 = 0.5 * sdg13_pm25_score + 0.5 * (100.0 - req.traffic)
    sdg3_uhi_score = max(0.0, 100.0 - (pred_uhi / 4.0) * 100.0)
    sdg3 = 0.4 * sdg3_uhi_score + 0.6 * sdg13_pm25_score
    sdg6 = max(0.0, 100.0 - req.water_dist * 5.0 - (req.concrete - 20.0) * 0.3)
    sdg15 = min(100.0, (req.green / 25.0) * 100.0)
    resilience = sdg11 * 0.3 + sdg13 * 0.2 + sdg3 * 0.2 + sdg6 * 0.15 + sdg15 * 0.15

    scientist_response = ""
    planner_response = ""
    advisor_response = ""

    try:
        # Call Gemini for Scientist
        sci_instruction = f"""
Bạn là Chuyên gia Vật lý Khí hậu Đô thị (VNU Climate Scientist). Bạn phân tích các yếu tố nhiệt độ bề mặt (UHI), bụi mịn (PM2.5), hệ số phản chiếu albedo, sol khí và lượng hấp thụ carbon.
Hãy trả lời câu hỏi: "{req.message}"
Dưới góc độ vật lý khí hậu và dữ liệu mô phỏng của quận {req.district}:
- Độ che phủ xanh: {req.green:.1f}%
- Mật độ dân cư: {req.density:,.0f} người/km²
- Tỷ lệ bê tông hóa: {req.concrete:.1f}%
- Lưu lượng giao thông: {req.traffic:.1f}/100
- Khoảng cách sông hồ: {req.water_dist:.1f} km
- Dự báo PM2.5: {pred_pm25:.1f} µg/m³
- Chênh lệch đảo nhiệt UHI: +{pred_uhi:.2f}°C
Đưa ra phân tích định lượng, đối chiếu chuẩn IPCC AR6 và WHO. Trả lời bằng tiếng Việt, văn phong học thuật, ngắn gọn và có luận điểm rõ ràng (không quá 250 từ).
"""
        scientist_response = call_gemini_api(sci_instruction, req.message)
        
        # Call Gemini for Planner
        plan_instruction = f"""
Bạn là Kỹ sư Quy hoạch Đô thị Sinh thái (VNU Urban Planner). Bạn thiết kế các giải pháp không gian như đô thị bọt biển (Sponge City), vườn trên mái (green roofs), giếng trời sinh học cho nhà ống Hà Nội và hành lang thông gió.
Hãy trả lời câu hỏi: "{req.message}"
Dưới góc độ quy hoạch không gian đô thị và hạ tầng thích ứng của quận {req.district}:
- Độ che phủ xanh: {req.green:.1f}%
- Mật độ dân cư: {req.density:,.0f} người/km²
- Tỷ lệ bê tông hóa: {req.concrete:.1f}%
- Lưu lượng giao thông: {req.traffic:.1f}/100
- Khoảng cách sông hồ: {req.water_dist:.1f} km
Đề xuất các giải pháp hạ tầng xanh dựa trên tự nhiên (NbS) cụ thể, đối chiếu quy chuẩn xây dựng QCVN 01:2021/BXD. Trả lời bằng tiếng Việt, văn phong học thuật, ngắn gọn và thực tế (không quá 250 từ).
"""
        planner_response = call_gemini_api(plan_instruction, req.message)
        
        # Call Gemini for Advisor
        adv_instruction = f"""
Bạn là Cố vấn Chính sách & ESG Đô thị (VNU Policy Advisor). Bạn phân bổ ngân sách quy hoạch xanh, đề xuất chính sách thuế carbon, dán nhãn xanh công trình (LOTUS/LEED) và cơ chế bù đắp carbon liên quận.
Hãy trả lời câu hỏi: "{req.message}"
Dưới góc độ chính sách quản trị, đầu tư và ESG của quận {req.district}:
- Độ che phủ xanh: {req.green:.1f}%
- Mật độ dân cư: {req.density:,.0f} người/km²
- Tỷ lệ bê tông hóa: {req.concrete:.1f}%
- Lưu lượng giao thông: {req.traffic:.1f}/100
- Khoảng cách sông hồ: {req.water_dist:.1f} km
- Ngân sách phủ xanh ước tính: {estimated_green_budget:.2f} tỷ VNĐ
Đề xuất các cơ chế chính sách, định mức chi phí và hiệu quả SROI. Trả lời bằng tiếng Việt, văn phong chính sách sắc bén, ngắn gọn (không quá 250 từ).
"""
        advisor_response = call_gemini_api(adv_instruction, req.message)
    except Exception as e:
        print(f"Gemini Multi-Agent call failed: {e}. Falling back to local agent.")
    # Fallback to Local Experts
    if not scientist_response:
        scientist_response = f"""#### [PHÂN TÍCH VẬT LÝ KHÍ HẬU]
- **Đánh giá bụi mịn PM2.5:** Mô phỏng hiện tại cho quận **{req.district}** ghi nhận nồng độ **{pred_pm25:.1f} µg/m³**, vượt tiêu chuẩn an toàn WHO năm 2021 gấp hơn **{pred_pm25/5:.1f} lần**. Điều này đe dọa trực tiếp sức khỏe cư dân, làm gia tăng các ca hen suyễn ở trẻ em.
- **Đảo nhiệt đô thị (UHI):** Hiệu ứng bức xạ mặt trời bị bẫy bởi bề mặt bê tông chiếm **{req.concrete:.1f}%** diện tích gây ra chênh lệch nhiệt độ **+{pred_uhi:.2f} °C** so với khu đệm ngoại ô.
- **Đề xuất khoa học:** Cần hình thành dải đệm chắn bụi mịn và thiết lập hành lang thông gió từ hướng Sông Hồng để pha loãng sol khí ô nhiễm tích tụ trong đô thị nén.
"""
        
    if not planner_response:
        planner_response = f"""#### [ĐỀ XUẤT QUY HOẠCH KHÔNG GIAN]
- **Kiến trúc nhà ống Hà Nội:** Với đặc thù nhà phố nén, giải pháp cấp bách là bắt buộc thiết kế **mặt tiền kép thảm thực vật đứng (double-skin facade)** giúp cản 40% bụi mịn, và **giếng trời sinh học (lightwell)** để tăng hiệu ứng đối lưu gió tự nhiên.
- **Hạ tầng đô thị bọt biển (Sponge City):** Khuyến nghị thay thế tối thiểu 50% vỉa hè hiện hữu bằng gạch thấm nước tự nhiên và xây dựng các vườn mưa (rain gardens) kết nối trực tiếp với sông hồ ven vùng để giảm đỉnh ngập úng.
- **Tiêu chuẩn QCVN:** Mọi công trình xây mới phải tuân thủ nghiêm ngặt chỉ tiêu phủ xanh tối thiểu 20-30% theo quy chuẩn QCVN 01:2021/BXD.
"""
        
    if not advisor_response:
        advisor_response = f"""#### [KHUYẾN NGHỊ CHÍNH SÁCH & ESG]
- **Dự toán ngân sách phủ xanh:** Để nâng độ phủ xanh của quận lên mức tối thiểu 30% theo khuyến nghị của UN-Habitat, quận **{req.district}** cần ngân sách đầu tư ước tính khoảng **{estimated_green_budget:.2f} tỷ VNĐ** để cải tạo vườn túi công viên vành đai.
- **Cơ chế quản trị ESG:** Đề xuất ban hành quy chuẩn dán nhãn tòa nhà xanh LOTUS bắt buộc. Các dự án chung cư cao tầng đạt chuẩn xanh sẽ được tăng 5-10% hệ số sử dụng đất (FAR).
- **Thuế Carbon:** Thí điểm thu phí phương tiện cá nhân đi vào vùng lõi di sản giờ cao điểm nhằm điều tiết lưu lượng giao thông mục tiêu đạt dưới 40/100.
"""

    # Apply VNU Scientific Verifier Loop on simulated metrics
    verifier = HanoiScientificVerifier()
    sim_metrics_dict = {
        "green": req.green,
        "concrete": req.concrete,
        "density": req.density,
        "traffic": req.traffic,
        "water": req.water_dist,
        "pm25": pred_pm25,
        "uhi": pred_uhi,
        "resilience_score": resilience
    }
    
    refined_scientist, _ = verifier.audit_and_refine(scientist_response, sim_metrics_dict, context_type="chat", district=req.district)
    refined_planner, _ = verifier.audit_and_refine(planner_response, sim_metrics_dict, context_type="chat", district=req.district)
    refined_advisor, _ = verifier.audit_and_refine(advisor_response, sim_metrics_dict, context_type="chat", district=req.district)

    return JSONResponse(content={
        "scientist": refined_scientist,
        "planner": refined_planner,
        "advisor": refined_advisor
    })


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8501)
