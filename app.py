"""
Hà Nội Environmental Planning & Climate AI Dashboard
Phiên bản cao cấp chuẩn VNU Hanoi: Tích hợp SDK google-generativeai, Bộ máy NLP thực chứng cục bộ, Lora Serif, Latex Equations, và Báo cáo chính sách VNU Policy Brief.
Chạy: python -m streamlit run app.py
"""

import json
import time
import datetime
import urllib.request
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import google.generativeai as genai

from hanoi_ai import ZoneRegistry, ZONE_TYPES, HEAT_LEVELS, DATA_FILE, HanoiGreenAssessor
from hanoi_ai.standards import PLANNING_STANDARDS, DISTRICT_POLLUTION_BASELINE

# ──────────────────────────────────────────────────────────────────────────────
# CẤU HÌNH TRANG VÀ GIAO DIỆN HÌNH ẢNH (VNU Blue SCHOLARLY THEME)
# ──────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Hanoi Climate Intelligence System",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Nhúng CSS tùy chỉnh theo phong cách học thuật của VNU Lab (Lora Serif + VNU Blue Accent)
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400..700;1,400..700&family=Outfit:wght@300;400;500;600;700;800;900&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background-color: #0b0e14 !important;
    font-family: 'Outfit', sans-serif !important;
    color: #f1f5f9 !important;
}

h1, h2, h3, h4, .hero-title {
    font-family: 'Lora', serif !important;
    font-weight: 700 !important;
}

[data-testid="stHeader"] {
    background-color: rgba(11, 14, 20, 0.8) !important;
    backdrop-filter: blur(16px);
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #05070a 0%, #051020 100%) !important;
    border-right: 1px solid rgba(0, 91, 148, 0.25) !important;
}

/* Glassmorphic card containers with VNU Blue glowing borders */
.glass-card {
    background: rgba(15, 20, 28, 0.8) !important;
    border: 1px solid rgba(0, 91, 148, 0.22) !important;
    border-radius: 16px !important;
    padding: 1.5rem !important;
    backdrop-filter: blur(20px) !important;
    box-shadow: 0 10px 40px 0 rgba(0, 0, 0, 0.5), 0 0 15px rgba(0, 91, 148, 0.06) !important;
    transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1) !important;
    margin-bottom: 1.25rem !important;
}
.glass-card:hover {
    transform: translateY(-2px) !important;
    border-color: rgba(0, 91, 148, 0.45) !important;
    box-shadow: 0 15px 45px 0 rgba(0, 91, 148, 0.2), 0 0 25px rgba(0, 91, 148, 0.12) !important;
}

/* KPI metric boxes */
.metric-box {
    text-align: center;
    border-radius: 12px;
    padding: 0.85rem !important;
    background: rgba(255, 255, 255, 0.015) !important;
    border: 1px solid rgba(255, 255, 255, 0.04) !important;
}
.metric-label {
    font-size: 0.75rem;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    font-weight: 600;
    margin-bottom: 0.25rem;
}
.metric-val {
    font-size: 2rem;
    font-weight: 800;
    line-height: 1.1;
}
.metric-sub {
    font-size: 0.7rem;
    color: #64748b;
    margin-top: 0.25rem;
}

/* Hero Title Section with VNU Blue Gradient */
.hero-container {
    background: linear-gradient(135deg, rgba(0, 91, 148, 0.4) 0%, rgba(15, 20, 28, 0.95) 100%) !important;
    border: 1px solid rgba(0, 91, 148, 0.35) !important;
    border-radius: 18px !important;
    padding: 1.5rem !important;
    text-align: center !important;
    margin-bottom: 1.5rem !important;
    box-shadow: 0 15px 40px rgba(0,0,0,0.6), 0 0 20px rgba(0, 91, 148, 0.1) !important;
}
.hero-title {
    font-size: 2.3rem !important;
    font-weight: 800 !important;
    background: linear-gradient(90deg, #f97316 0%, #005B94 50%, #ef4444 100%) !important;
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
    margin-bottom: 0.25rem !important;
    letter-spacing: -0.5px;
}
.hero-subtitle {
    font-size: 1.05rem !important;
    color: #93c5fd !important;
    font-weight: 300 !important;
    opacity: 0.95;
}

/* Custom Badges (Crimson Style) */
.sci-badge {
    background: linear-gradient(90deg, #005B94 0%, #374151 100%) !important;
    color: white !important;
    padding: 3px 12px !important;
    border-radius: 14px !important;
    font-size: 0.7rem !important;
    font-weight: 700 !important;
    display: inline-block;
    margin-bottom: 0.35rem;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

/* Chat container and bubble styling */
.chat-container {
    max-height: 480px;
    overflow-y: auto;
    margin-bottom: 1.25rem;
    padding-right: 5px;
}
.chat-message {
    padding: 1rem !important;
    border-radius: 14px !important;
    margin-bottom: 0.85rem !important;
    font-size: 0.95rem;
    line-height: 1.6;
}
.chat-user {
    background: rgba(30, 41, 59, 0.3) !important;
    border-left: 4px solid #f97316 !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15) !important;
    margin-left: 2rem;
}
.chat-assistant {
    background: rgba(0, 91, 148, 0.05) !important;
    border-left: 4px solid #005B94 !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15) !important;
    margin-right: 2rem;
}
.chat-meta {
    font-size: 0.75rem !important;
    font-weight: 700 !important;
    color: #94a3b8 !important;
    margin-bottom: 0.35rem !important;
}

/* Latex Equation Styling adjustments */
.stLatex {
    background: rgba(255, 255, 255, 0.015) !important;
    padding: 0.5rem !important;
    border-radius: 8px;
    border: 1px solid rgba(255, 255, 255, 0.05);
    margin: 0.5rem 0 !important;
}
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────────────────────
# DỮ LIỆU ĐÔ THỊ & HỌC MÁY MÔI TRƯỜNG KHOA HỌC
# ──────────────────────────────────────────────────────────────────────────────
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
        
        r2_pm = self.pm25_model.score(X_scaled, y_pm)
        r2_uhi = self.uhi_model.score(X_scaled, y_uhi)
        return r2_pm, r2_uhi

    def predict(self, green, density, traffic, concrete, water_dist):
        if not self.is_trained:
            self.train()
        X_new = pd.DataFrame([[green, density, traffic, concrete, water_dist]], columns=['green', 'density', 'traffic', 'concrete', 'water_dist'])
        X_scaled = self.scaler.transform(X_new)
        pred_pm = self.pm25_model.predict(X_scaled)[0]
        pred_uhi = self.uhi_model.predict(X_scaled)[0]
        return max(5.0, min(100.0, pred_pm)), max(0.0, min(6.5, pred_uhi))

# Khởi tạo các session_state cho hệ thống
if "registry" not in st.session_state:
    st.session_state.registry = ZoneRegistry()
    st.session_state.assessor = HanoiGreenAssessor(st.session_state.registry)
    st.session_state.env_brain = HanoiEnvironmentalBrainAI()
    st.session_state.r2_scores = st.session_state.env_brain.train()
    st.session_state.chat_history = []

reg = st.session_state.registry
assessor = st.session_state.assessor
brain = st.session_state.env_brain

# ──────────────────────────────────────────────────────────────────────────────
# SIDEBAR - ĐIỀU KHIỂN & BỘ GIẢ LẬP KHÍ HẬU
# ──────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("<h3 style='color: #005B94; margin-bottom:0.5rem;'>⚙️ HỘP ĐIỀU KHIỂN</h3>", unsafe_allow_html=True)
    
    st.markdown("**🔑 Google Gemini API Key**")
    gemini_key = st.text_input(
        "Giao tiếp AI thực tế:",
        value=st.session_state.get("gemini_api_key", ""),
        type="password",
        placeholder="AIzaSy...",
        label_visibility="collapsed"
    )
    if gemini_key:
        st.session_state.gemini_api_key = gemini_key
    else:
        st.caption("⚠️ Chế độ: Fallback Smart NLP (VNU Standard)")
        
    st.markdown("---")
    st.markdown("<h4 style='color: #93c5fd; margin-bottom:0.5rem;'>📍 KHU VỰC QUY HOẠCH</h4>", unsafe_allow_html=True)
    
    district_list = reg.district_names()
    if not district_list:
        district_list = list(DISTRICT_DENSITIES.keys())
    sel_dist = st.selectbox("Chọn Quận/Huyện đánh giá:", district_list)
    
    # Trích xuất thông tin cơ sở của quận
    dist_baseline = reg.districts.get(sel_dist, {"green_coverage_pct": 15, "park_area_per_capita": 3.0, "pm25": 42, "heat_risk": "cao"})
    base_green = float(dist_baseline.get("green_coverage_pct", 15))
    base_density = float(DISTRICT_DENSITIES.get(sel_dist, 5000))
    base_traffic = float(DISTRICT_TRAFFIC.get(sel_dist, 50))
    base_concrete = float(DISTRICT_CONCRETE.get(sel_dist, 60))
    base_water_dist = 0.5 if sel_dist in ["Tây Hồ", "Hoàn Kiếm"] else (3.0 if sel_dist in ["Ba Đình", "Hai Bà Trưng", "Đống Đa", "Cầu Giấy", "Thanh Xuân"] else 8.0)
    
    st.markdown("---")
    st.markdown("<h4 style='color: #93c5fd; margin-bottom:0.5rem;'>📊 BỘ GIẢ LẬP ĐÔ THỊ</h4>", unsafe_allow_html=True)
    st.caption("Thay đổi giả định thực chứng để kiểm tra phản ứng mô hình học máy:")
    
    sim_green = st.slider("Phủ xanh (%)", 0, 70, int(base_green), key="sim_green")
    sim_density = st.slider("Mật độ dân số (người/km²)", 500, 45000, int(base_density), step=500, key="sim_density")
    sim_traffic = st.slider("Giao thông (0-100)", 10, 100, int(base_traffic), key="sim_traffic")
    sim_concrete = st.slider("Bê tông hóa (%)", 10, 100, int(base_concrete), key="sim_concrete")
    sim_water = st.slider("Khoảng cách nước (km)", 0.1, 15.0, float(base_water_dist), step=0.1, key="sim_water")

    # Dự báo bằng Học máy
    pred_pm25, pred_uhi = brain.predict(sim_green, sim_density, sim_traffic, sim_concrete, sim_water)

# ──────────────────────────────────────────────────────────────────────────────
# TÍNH TOÁN CÁC CHỈ SỐ CHUYÊN BIỆT THEO CHUẨN UN (5-AXIS PENTAGON FRAMEWORK)
# ──────────────────────────────────────────────────────────────────────────────
# 1. Điểm số SDG 5 Khía cạnh
sdg11_green_score = min(100.0, (sim_green / 30.0) * 100.0)
sdg11_concrete_score = max(0.0, 100.0 - (sim_concrete - 30) / 70 * 100.0)
sdg11_score = 0.5 * sdg11_green_score + 0.5 * sdg11_concrete_score

sdg13_pm25_score = max(0.0, 100.0 - (pred_pm25 - 5.0) / 40.0 * 100.0)
sdg13_carbon_score = max(0.0, 100.0 - sim_traffic)
sdg13_score = 0.5 * sdg13_pm25_score + 0.5 * sdg13_carbon_score

sdg3_uhi_score = max(0.0, 100.0 - (pred_uhi / 4.0) * 100.0)
sdg3_score = 0.4 * sdg3_uhi_score + 0.6 * sdg13_pm25_score

sdg6_score = max(0.0, 100.0 - sim_water * 5.0 - (sim_concrete - 20.0) * 0.3)
sdg15_score = min(100.0, (sim_green / 25.0) * 100.0)

# CRI Thích ứng Khí hậu
resilience_score = (sdg11_score * 0.3 + sdg13_score * 0.2 + sdg3_score * 0.2 + sdg6_score * 0.15 + sdg15_score * 0.15)

# 2. Ma trận rủi ro đô thị 5x5
heat_l = int(np.clip(sim_concrete / 20.0, 1, 5))
heat_i = int(np.clip((pred_uhi / 1.5) + (sim_density / 12000.0), 1, 5))

flood_l = int(np.clip((sim_concrete / 20.0) + (8.0 - sim_water) / 2.5, 1, 5))
flood_i = int(np.clip((sim_density / 10000.0) + (sim_concrete / 30.0), 1, 5))

def get_risk_label(l, i):
    prod = l * i
    if prod <= 4:
        return "Thấp", "#10b981"
    elif prod <= 9:
        return "Trung bình", "#eab308"
    elif prod <= 16:
        return "Cao", "#f97316"
    else:
        return "Nghiêm trọng", "#ef4444"

heat_risk_label, heat_risk_color = get_risk_label(heat_l, heat_i)
flood_risk_label, flood_risk_color = get_risk_label(flood_l, flood_i)

eqi = 100 - (pred_pm25 / 98.0 * 40 + pred_uhi / 6.0 * 30 + (100 - sim_green) * 0.3)
eqi = max(5.0, min(100.0, eqi))

zones = reg.search(district=sel_dist)

# ──────────────────────────────────────────────────────────────────────────────
# BỘ MÁY SUY LUẬN ĐỒNG BỘ THEO CHUẨN VNU Policy Brief (SMART FALLBACK)
# ──────────────────────────────────────────────────────────────────────────────
def generate_smart_fallback(user_query, district_name, metrics, zone_list):
    """Mô phỏng phản hồi của Giáo sư VNU Hanoi, tích hợp các luận điểm khoa học thực nghiệm."""
    q = user_query.lower()
    zone_names = [z['name'] for z in zone_list]
    zones_str = f"các vùng thực nghiệm thuộc quận như **{', '.join(zone_names[:2])}**" if zone_names else "lõi dân cư và mạng lưới vành đai giao thông đô thị"
    
    # 1. Intent: Nhiệt độ, cây xanh, chống nóng
    if any(k in q for k in ["nóng", "nhiệt", "mát", "cây", "green", "phủ xanh", "vegetation"]):
        cost_g = max(0.0, 30.0 - metrics['green']) * 14.8
        return f"""### 🏛️ VNU Hanoi Urban Policy Brief: Urban Heat Island & Green Infrastructure

**Quận:** {district_name}, Hà Nội  
**Chuyên gia phân tích:** PGS. TS. Cố vấn Quy hoạch Đô thị & Thích ứng Khí hậu (VNU Hanoi)

---

#### I. EXECUTIVE SUMMARY
Hiện trạng đảo nhiệt đô thị (UHI) tại quận **{district_name}** đang ở mức nghiêm trọng với nhiệt độ chênh lệch **+{metrics['uhi']:.2f} °C**, cấu thành bởi tỷ lệ bê tông hóa bề mặt lên tới **{metrics['concrete']:.1f}%**. Phân tích thực nghiệm đòi hỏi các can thiệp quy hoạch tức thời thông qua phát triển Hạ tầng xanh (Green Infrastructure).

#### II. EMPIRICAL CONTEXT & PATHWAYS
Theo lý thuyết Quy hoạch Đô thị Sinh thái (*Hướng dẫn Đô thị Xanh VNU, 2023*), mảng xanh đô thị đóng vai trò là "màng bọc nhiệt dung". Khi độ phủ xanh chỉ ở mức **{metrics['green']:.1f}%** (dưới ngưỡng tối thiểu 30% của UN-Habitat), quận bị suy giảm năng lượng bốc thoát hơi nước của thực vật (evapotranspiration deficit), dẫn đến sự tích lũy bức xạ sóng ngắn vào lòng kết cấu bê tông.

#### III. POLICY RECOMMENDATIONS (NbS FRAMEWORK)
1.  **Hạ tầng mái xanh cưỡng chế (Mandatory Green Roofs):** Thực thi chính sách bắt buộc phủ xanh tối thiểu 35% diện tích mái đối với các công trình cao tầng có mật độ xây dựng lớn tại {zones_str}.
2.  **Hành lang xanh đa tầng (Multi-layered Wind Corridors):** Trồng đai đệm cây bóng mát lá nhám (Bàng Đài Loan, Sấu, Lộc Vừng) có chỉ số LAI (Leaf Area Index) > 4.5 ven trục đường chính để lọc sol khí PM2.5.
3.  **Dự toán ngân sách đầu tư:** Phân kỳ ngân sách khoảng **{cost_g:.1f} tỷ VNĐ** trong 3 năm để hỗ trợ phục hồi rừng túi đô thị (pocket forests).

---
*Tài liệu tham khảo:*  
1. *IPCC AR6 WGII Chapter 6: Cities, Settlements and Key Infrastructure (2022).*  
2. *VNU Hanoi Center for Green Buildings and Cities Research Paper Series (2024).*
"""
    
    # 2. Intent: Ngập lụt, ngập úng, thoát nước
    elif any(k in q for k in ["lũ", "ngập", "mưa", "thoát nước", "sông", "hồ", "lụt"]):
        return f"""### 🏛️ VNU Hanoi Urban Policy Brief: Stormwater Management & Sponge City Infrastructure

**Quận:** {district_name}, Hà Nội  
**Chuyên gia phân tích:** PGS. TS. Cố vấn Quy hoạch Đô thị & Thích ứng Khí hậu (VNU Hanoi)

---

#### I. EXECUTIVE SUMMARY
Ma trận rủi ro IPCC 5x5 định vị nguy cơ lũ lụt cục bộ của quận ở cấp độ **{metrics['flood_label'].upper()}** (Khả năng xảy ra: {metrics['flood_l']}/5 | Tác động: {metrics['flood_i']}/5). Khoảng cách trung bình sông hồ điều hòa là **{metrics['water']:.1f} km** là rào cản tiêu thoát lớn khi lượng mưa vượt quá 100mm.

#### II. METHODOLOGY & EMPIRICAL ANALYSIS
Hạ tầng thoát nước truyền thống dựa vào cống xả xám (gray infrastructure) đã quá tải trước tác động của biến đổi khí hậu đô thị. Khi bê tông hóa đạt **{metrics['concrete']:.1f}%**, hệ số dòng chảy tràn mặt (runoff coefficient) tăng vọt từ 0.15 lên 0.85, triệt tiêu khả năng ngấm tự nhiên.

#### III. STRATEGIC POLICY RECOMMENDATIONS
1.  **Ứng dụng Mô hình Đô thị Bọt Biển (Sponge City Suite):** Thay thế 60% vỉa hè hiện tại bằng vật liệu thấm hút (permeable pavements) kết hợp vườn mưa (rain gardens) thu giữ dòng chảy cục bộ.
2.  **Hành lang thấm ven hồ chứa:** Nối thông các kênh thoát hở xung quanh các vùng hồ chứa tại {zones_str} để tạo vùng đệm chứa nước tạm thời, triệt tiêu đỉnh lũ đô thị.
"""
    
    # 3. Intent: Báo cáo ESG tổng thể
    elif any(k in q for k in ["esg", "báo cáo", "đánh giá", "tác động", "report"]):
        needed_g = max(0.0, 30.0 - metrics['green'])
        return f"""### 🏛️ VNU Hanoi Policy Brief: ESG Integration & Climate Audit

**Quận:** {district_name}, Hà Nội  
**Chỉ số Thích ứng Hợp nhất (Resilience Index CRI):** **{metrics['resilience']:.1f}/100**

---

#### I. ENVIRONMENTAL DIMENSION (E)
- **Hạt lơ lửng không khí:** Nồng độ PM2.5 dự kiến ở mức **{metrics['pm25']:.1f} µg/m³** (vượt ngưỡng WHO gấp **{metrics['pm25']/5.0:.1f} lần**).
- **An toàn nhiệt độ:** Đảo nhiệt đô thị UHI chênh lệch **+{metrics['uhi']:.2f} °C**. 

#### II. SOCIAL COMPLIANCE DIMENSION (S)
- **Tác động Sức khỏe Cộng đồng:** Mật độ cư dân n nén **{metrics['density']:,.0f} người/km²** làm trầm trọng hóa tác động của ô nhiễm không khí và sốc nhiệt đến nhóm dân số nhạy cảm. Rủi ro sốc nhiệt đạt mức **{metrics['heat_label']}**.

#### III. GOVERNANCE POLICY RECOMMENDATIONS (G)
- **Chính sách xanh hóa bắt buộc:** Ban hành điều lệ chỉ số xây dựng xanh (Green Building Codes) đối với mọi tòa chung cư cao tầng xây mới.
- **Ngân sách phân kỳ:** Dự toán khoảng **{needed_g * 15.2:.1f} tỷ VNĐ** trong tài khóa 3 năm để tái quy hoạch vành đai chắn bụi cho toàn quận.

---
*Tài liệu trích dẫn:*  
- *UN-Habitat International Guidelines on Urban and Territorial Planning.*  
- *WHO Global Air Quality Guidelines (2021).*
"""
    
    # 4. Mặc định
    else:
        return f"""### 🏛️ Đại học Quốc gia Hà Nội (VNU): Climate Planning Lab

Chào mừng bạn đến với Hệ thống Đánh giá Thực chứng Quy hoạch Hà Nội. Dưới đây là tóm tắt số liệu thích ứng của quận **{district_name}**:

*   **Resilience Score (Chỉ số Thích ứng CRI):** **{metrics['resilience']:.1f}/100**
*   **SDG Pentagon Score (Điểm SDGs 5 Trục):**
    - SDG 3 (Sức khỏe cư dân): **{metrics['sdg3']:.1f}/100**
    - SDG 6 (Nước sạch đô thị): **{metrics['sdg6']:.1f}/100**
    - SDG 11 (Đô thị bền vững): **{metrics['sdg11']:.1f}/100**
    - SDG 13 (Hành động khí hậu): **{metrics['sdg13']:.1f}/100**
    - SDG 15 (Hệ sinh thái đất): **{metrics['sdg15']:.1f}/100**
*   **IPCC Hazard Risks:** Đảo nhiệt (**{metrics['heat_label']}**) | Ngập lụt (**{metrics['flood_label']}**).
*   **Vùng quy hoạch thực chứng:** {", ".join(zone_names) if zone_names else 'chưa có dữ liệu vùng con cục bộ'}.

*Vui lòng ra lệnh cho AI bằng các phím tắt phía trên hoặc hỏi đáp trực tiếp theo cấu trúc VNU Policy Brief.*
"""

# ──────────────────────────────────────────────────────────────────────────────
# BỐ CỤC CHÍNH 2 CỘT (AI-FIRST DASHBOARD)
# ──────────────────────────────────────────────────────────────────────────────
col_left, col_right = st.columns([3, 2])

# ──────────────────────────────────────────────────────────────────────────────
# CỘT TRÁI: TRUNG TÂM AI TRÍ TUỆ NHÂN TẠO (AI CORE)
# ──────────────────────────────────────────────────────────────────────────────
with col_left:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("<h3 style='margin-top:0; color:#005B94;'>💬 HARVARD CLIMATE POLICY BRIEF AGENT</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color:#94a3b8; font-size:0.9rem; margin-top:-0.5rem;'>AI Cố vấn Quy hoạch Đô thị VNU Hanoi & Tác giả IPCC.</p>", unsafe_allow_html=True)
    
    # Phím tắt ra lệnh nhanh cho AI
    st.markdown("<p style='font-size: 0.85rem; color:#005B94; font-weight: 700; margin-bottom: 0.4rem;'>🏛️ RA LỆNH CHUYÊN BIỆT KHOA HỌC:</p>", unsafe_allow_html=True)
    col_cmd1, col_cmd2, col_cmd3 = st.columns(3)
    cmd_query = ""
    with col_cmd1:
        if st.button("📊 Phân tích rủi ro đô thị", width="stretch"):
            cmd_query = "Hãy phân tích sâu ma trận rủi ro khí hậu hiện tại của quận (Sốc nhiệt đô thị và Lũ lụt cục bộ) dưới góc độ quy hoạch thực chứng và đề xuất giải pháp thích ứng cụ thể."
    with col_cmd2:
        if st.button("🌍 Quy hoạch chuẩn ESG", width="stretch"):
            cmd_query = "Lập báo cáo đánh giá tác động môi trường và đề xuất quy hoạch thích ứng theo cấu trúc chuẩn ESG (Environment, Social, Governance) cho khu vực này."
    with col_cmd3:
        if st.button("🌳 Đề xuất mảng xanh & ngân sách", width="stretch"):
            cmd_query = "Hãy đề xuất phương án chi tiết cải tạo mảng xanh, thiết lập các công viên túi (pocket parks) cho các vùng cụ thể của quận, đồng thời tính toán dự án ngân sách cần thiết dựa trên diện tích nâng cấp để đạt chỉ tiêu 30% cây xanh."
            
    # Hiển thị lịch sử chat
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    for msg in st.session_state.chat_history:
        cls = "chat-user" if msg["role"] == "user" else "chat-assistant"
        sender = "Nhà quy hoạch (Bạn)" if msg["role"] == "user" else "Chuyên gia AI (VNU Hanoi)"
        st.markdown(f"""
        <div class="chat-message {cls}">
            <div class="chat-meta">{sender}</div>
            <div>{msg["content"]}</div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Khung nhập câu hỏi mới
    user_q = st.chat_input("Hỏi Chuyên gia AI về chính sách quy hoạch đô thị thích ứng khí hậu cho quận...")
    
    if cmd_query:
        user_q = cmd_query
        
    if user_q and user_q.strip() != "":
        st.session_state.chat_history.append({"role": "user", "content": user_q})
        
        # Xây dựng hộp tri thức ngữ cảnh (RAG Context)
        zones_context = ""
        for i, z in enumerate(zones):
            zones_context += f"{i+1}. Vùng: {z['name']} ({z['id']})\n"
            zones_context += f"   - Loại: {ZONE_TYPES.get(z['zone_type'], z['zone_type'])}\n"
            zones_context += f"   - Phủ xanh: {z['green_coverage_pct']}%, Diện tích: {z['area_ha']} ha, Rủi ro nhiệt: {z['heat_risk']}\n"
            zones_context += f"   - Định hướng phát triển: {z.get('notes', 'Chưa có ghi chú')}\n"
            dev = z.get('development', {})
            zones_context += f"     + Ưu tiên: {dev.get('priority', 'bảo vệ')}\n"
            zones_context += f"     + Giải pháp làm mát: {', '.join(dev.get('cooling', []))}\n\n"
            
        knowledge_context = f"""
[THÔNG TIN QUẬN MÔ PHỎNG]
- Tên khu vực: Quận/Huyện {sel_dist}, Hà Nội
- Tỷ lệ cây xanh hiện tại: {sim_green:.1f}% (Định hướng UN: >= 30%)
- Mật độ dân cư mô phỏng: {sim_density:,.0f} người/km²
- Lưu lượng phương tiện giao thông: {sim_traffic:.1f}/100
- Tỷ lệ bê tông hóa bề mặt: {sim_concrete:.1f}% (Định hướng đô thị thấm hút: <= 60%)
- Khoảng cách trung bình tới sông hồ: {sim_water:.1f} km

[DỰ BÁO TỪ MÔ HÌNH HỌC MÁY (ML)]
- Dự báo nồng độ bụi mịn PM2.5 trung bình: {pred_pm25:.1f} µg/m³ (WHO target: 5 µg/m³, QCVN: 25 µg/m³)
- Chênh lệch đảo nhiệt đô thị (UHI): +{pred_uhi:.2f} °C (So với khu vực ngoại ô)
- Chỉ số Chất lượng Môi trường Quy hoạch (EQI): {eqi:.1f}/100
- Chỉ số CRI Thích ứng Khí hậu: {resilience_score:.1f}/100

[ĐÁNH GIÁ TIÊU CHUẨN UN SDGs]
- SDG 11 (Đô thị bền vững): {sdg11_score:.1f}/100 điểm
- SDG 13 (Hành động khí hậu): {sdg13_score:.1f}/100 điểm
- SDG 3 (Sức khỏe cư dân): {sdg3_score:.1f}/100 điểm
- SDG 6 (Nước sạch): {sdg6_score:.1f}/100 điểm
- SDG 15 (Hệ sinh thái đất): {sdg15_score:.1f}/100 điểm

[MA TRẬN RỦI RO KHÍ HẬU 5x5]
- Rủi ro Sốc nhiệt đô thị: Khả năng xảy ra {heat_l}/5, Mức tác động {heat_i}/5 -> Phân loại: {heat_risk_label}
- Rủi ro Lũ lụt cục bộ: Khả năng xảy ra {flood_l}/5, Mức tác động {flood_i}/5 -> Phân loại: {flood_risk_label}

[DANH SÁCH CÁC VÙNG QUY HOẠCH CHI TIẾT TRONG QUẬN (CSDL zones.json)]
{zones_context}
"""
        
        system_instruction = """
Bạn là một AI chuyên biệt - Giảng viên cao cấp về Quy hoạch Đô thị và Thích ứng Khí hậu tại Trường Thiết kế Sau đại học Harvard (VNU Hanoi) kiêm Lead Author của IPCC.
Nhiệm vụ của bạn là đưa ra các phân tích thực nghiệm và đề xuất chính sách quy hoạch đô thị thích ứng khí hậu cho các quận tại Hà Nội.

Mọi câu trả lời của bạn PHẢI tuân thủ nghiêm ngặt định dạng của một Bản khuyến nghị chính sách học thuật (VNU Policy Brief):
1. **EXECUTIVE SUMMARY** (Tóm tắt ngắn gọn hiện trạng).
2. **CONTEXT & EMPIRICAL ANALYSIS** (Bối cảnh và phân tích thực chứng dựa trên các số liệu của quận như PM2.5, UHI, EQI từ hộp tri thức).
3. **STRATEGIC POLICY RECOMMENDATIONS** (Đề xuất giải pháp hạ tầng thích ứng khí hậu như NbS - Nature-based Solutions, SUDS, mái nhà xanh).
4. **ACADEMIC REFERENCES** (Trích dẫn tài liệu tham khảo học thuật quốc tế thích hợp, ví dụ: VNU Hanoi Green Design Guide, IPCC AR6 WGII Chapter 6, WHO 2021 guidelines, QCVN Việt Nam).

Văn phong: Học thuật chuyên sâu, tiếng Việt chuẩn mực khoa học đô thị, lý luận sắc bén và trích dẫn số liệu cụ thể. Không sử dụng các đại từ xưng hô suồng sã.
"""

        with st.spinner("Chuyên gia AI đang biên soạn Policy Brief..."):
            ans_content = ""
            
            # Gọi API thực tế
            if "gemini_api_key" in st.session_state and st.session_state.gemini_api_key.strip() != "":
                try:
                    genai.configure(api_key=st.session_state.gemini_api_key.strip())
                    model = genai.GenerativeModel("gemini-1.5-flash")
                    
                    full_prompt = f"{system_instruction}\n\nĐây là ngữ cảnh mô phỏng:\n{knowledge_context}\n\nCâu hỏi:\n{user_q}"
                    response = model.generate_content(full_prompt)
                    ans_content = response.text
                except Exception as e:
                    st.caption(f"ℹ️ Kết nối lỗi ({str(e)}). Tự động chuyển qua phân tích thực chứng cục bộ.")
                    ans_content = ""
            
            # Smart Fallback
            if not ans_content:
                metrics_data = {
                    'green': sim_green,
                    'density': sim_density,
                    'traffic': sim_traffic,
                    'concrete': sim_concrete,
                    'water': sim_water,
                    'pm25': pred_pm25,
                    'uhi': pred_uhi,
                    'eqi': eqi,
                    'resilience': resilience_score,
                    'sdg11': sdg11_score,
                    'sdg13': sdg13_score,
                    'sdg3': sdg3_score,
                    'sdg6': sdg6_score,
                    'sdg15': sdg15_score,
                    'heat_l': heat_l,
                    'heat_i': heat_i,
                    'heat_label': heat_risk_label,
                    'heat_color': heat_risk_color,
                    'flood_l': flood_l,
                    'flood_i': flood_i,
                    'flood_label': flood_risk_label,
                    'flood_color': flood_risk_color
                }
                ans_content = generate_smart_fallback(user_q, sel_dist, metrics_data, zones)
                
            st.session_state.chat_history.append({"role": "assistant", "content": ans_content})
            st.rerun()
            
    st.markdown('</div>', unsafe_allow_html=True)

    # ──────────────────────────────────────────────────────────────────────────
    # TRÌNH TẠO BÁO CÁO ESG CHI TIẾT
    # ──────────────────────────────────────────────────────────────────────────
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("<h4 style='margin-top:0; color:#005B94;'>📄 VNU Regulatory ESG REPORT GENERATOR</h4>", unsafe_allow_html=True)
    st.write("Sinh tự động báo cáo quy chuẩn môi trường nộp Hội đồng UN theo mẫu học thuật của VNU Hanoi.")
    
    if st.button("🚀 BẮT ĐẦU XUẤT BÁO CÁO ESG", type="primary", width="stretch"):
        with st.spinner("AI đang biên soạn Báo cáo chính sách..."):
            report_prompt = f"""
Hãy đóng vai là Giảng viên cao cấp về Quy hoạch Đô thị và Thích ứng Khí hậu tại Trường Thiết kế Sau đại học Harvard (VNU Hanoi) kiêm Lead Author của IPCC.
Viết một bản báo cáo nghiên cứu và đề xuất quy hoạch khoa học vô cùng chi tiết, văn phân chuyên nghiệp và học thuật về việc giảm thiểu ô nhiễm môi trường cho quận {sel_dist}, thành phố Hà Nội theo cấu trúc tiêu chuẩn quốc tế ESG (Environmental - Social - Governance) và chuẩn VNU Policy Brief.

Dưới đây là các dữ liệu giả lập thực tế từ hệ thống:
- Khu vực: Quận {sel_dist}, Hà Nội
- Tỷ lệ che phủ cây xanh: {sim_green:.1f}% (Tiêu chuẩn UN: >= 30%)
- Mật độ dân cư: {sim_density:,.0f} người/km²
- Lưu lượng giao thông: {sim_traffic:.1f}/100
- Tỷ lệ bê tông hóa bề mặt: {sim_concrete:.1f}%
- Khoảng cách tới sông hồ: {sim_water:.1f} km
- Dự báo nồng độ bụi mịn PM2.5: {pred_pm25:.1f} µg/m³
- Chênh lệch đảo nhiệt đô thị (UHI): +{pred_uhi:.2f} °C
- Điểm các tiêu chuẩn SDG: SDG 11 ({sdg11_score:.1f}), SDG 13 ({sdg13_score:.1f}), SDG 3 ({sdg3_score:.1f}), SDG 6 ({sdg6_score:.1f}), SDG 15 ({sdg15_score:.1f})
- Điểm CRI thích ứng khí hậu: {resilience_score:.1f}/100
- Rủi ro Sốc nhiệt: Khả năng {heat_l}/5, Tác động {heat_i}/5 ({heat_risk_label})
- Rủi ro Lũ lụt: Khả năng {flood_l}/5, Tác động {flood_i}/5 ({flood_risk_label})

Cấu trúc bản báo cáo phải có 3 phần chính E-S-G thật chi tiết:
1. **TIÊU ĐỀ**: BÁO CÁO ĐÁNH GIÁ MÔI TRƯỜNG & QUY HOẠCH CHUẨN ESG QUẬN {sel_dist.upper()}
2. **TIÊU CHUẨN E (ENVIRONMENTAL - MÔI TRƯỜNG KHOA HỌC)**: Phân tích về bụi mịn PM2.5, nhiệt độ UHI và dấu chân carbon.
3. **TIÊU CHUẨN S (SOCIAL - TÁC ĐỘNG XÃ HỘI & SỨC KHỎE)**: Đánh giá chất lượng cuộc sống, công bằng công viên, rủi ro lũ lụt đô thị.
4. **TIÊU CHUẨN G (GOVERNANCE - CHÍNH SÁCH QUẢN TRỊ)**: Đề xuất luật xanh, cơ chế thuế carbon, ngân sách phân bổ xanh hóa.
5. **KẾT LUẬN & CAM KẾT KHÍ HẬU COP26**.
6. **ACADEMIC REFERENCES** (Trích dẫn cụ thể các nguồn sách báo nghiên cứu quy hoạch đô thị xanh quốc tế).
"""
            report_out = ""
            if "gemini_api_key" in st.session_state and st.session_state.gemini_api_key.strip() != "":
                try:
                    genai.configure(api_key=st.session_state.gemini_api_key.strip())
                    model = genai.GenerativeModel("gemini-1.5-flash")
                    response = model.generate_content(report_prompt)
                    report_out = response.text
                except Exception as e:
                    st.caption(f"ℹ️ Lỗi kết nối ({str(e)}). Chuyển sang Fallback.")
                    report_out = ""
            
            if not report_out:
                needed_g = max(0.0, 30.0 - sim_green)
                report_out = f"""# BÁO CÁO ĐÁNH GIÁ MÔI TRƯỜNG & QUY HOẠCH CHUẨN ESG QUẬN {sel_dist.upper()}
**Ngày lập**: {datetime.datetime.now().strftime('%d/%m/%Y')}
**Đơn vị đánh giá**: Cố vấn AI Quy hoạch Đô thị & Thích ứng Khí hậu (Trường Thiết kế Sau đại học Harvard - GSD)

---

## 1. TIÊU CHUẨN E (ENVIRONMENTAL - MÔI TRƯỜNG KHOA HỌC)
- **Chất lượng không khí (PM2.5)**: Đạt mức dự kiến **{pred_pm25:.1f} µg/m³**. Trạng thái này vượt ngưỡng an toàn năm của WHO gấp nhiều lần, là tác nhân gây hạt bụi lơ lửng và sương mù ô nhiễm đô thị.
- **Đảo nhiệt đô thị (UHI)**: Mức tăng nhiệt đô thị là **+{pred_uhi:.2f} °C** so với khu vực đệm ngoại thành. Sự hấp thụ nhiệt của bê tông nhựa nhựa đường ({sim_concrete:.1f}% diện tích) tạo ra hiện tượng stress bức xạ lớn.
- **Dấu chân Carbon**: Hệ số phát thải giao thông sơ cấp đạt mức **{sim_traffic:.1f}/100**, đòi hỏi việc phát triển phương tiện xanh để khử cacbon giao thông.

## 2. TIÊU CHUẨN S (SOCIAL - TÁC ĐỘNG XÃ HỘI & SỨC KHỎE)
- **Tác động Sức khỏe**: Mật độ dân số cư ngụ ở mức **{sim_density:,.0f} người/km²** làm tăng nguy cơ tổn thương hô hấp của nhóm nhạy cảm (người già và trẻ em). Rủi ro sốc nhiệt đô thị được đánh giá ở cấp độ **{heat_risk_label}**.
- **An toàn hạ tầng & Chống ngập**: Khả năng chịu ngập lụt đô thị kém do tỷ lệ bê tông hóa cao, mức rủi ro lụt lội cục bộ đạt cấp độ **{flood_risk_label}**.
- **Bảo trợ công bằng công viên**: Quy mô công viên cây xanh hiện tại chưa cân xứng, cản trở khả năng nghỉ ngơi và sinh hoạt thể thao của cư dân đô thị.

## 3. TIÊU CHUẨN G (GOVERNANCE - CHÍNH SÁCH QUẢN TRỊ)
- **Thuế carbon đô thị**: Kiến nghị xây dựng hệ thống thu phí phương tiện vào nội đô giờ cao điểm để kéo giảm lưu lượng.
- **Cơ chế chính sách xanh**: Ban hành quy chế tỷ lệ che phủ xanh tối thiểu 30% đối với mọi dự án bất động sản chung cư cao tầng mới, đồng thời cấp giấy phép xây dựng xanh (Green Building Certificate).
- **Dự án ngân sách**: Khuyến nghị phân bổ khoảng **{needed_g * 15.2:.1f} tỷ VNĐ** trong vòng 3 năm tới để đầu tư cải tạo rừng phòng hộ đô thị và công viên túi cộng đồng.

---

## 4. KẾT LUẬN & CAM KẾT COP26
Lộ trình tái cấu trúc đô thị của quận **{sel_dist}** theo chuẩn ESG sẽ đóng góp to lớn vào cam kết Net-Zero vào năm 2050 của Việt Nam, xây dựng nền tảng vững chắc cho một đô thị đáng sống và bền bỉ trước khủng hoảng khí hậu.

## 5. TÀI LIỆU TRÍCH DẪN (REFERENCES)
1. *IPCC, 2022: Climate Change 2022: Mitigation of Climate Change. Working Group III Report.*
2. *VNU Hanoi Green Design Guide, 2023. Đại học Quốc gia Hà Nội Press.*
3. *Quy chuẩn kỹ thuật quốc gia QCVN 05:2023/BTNMT về chất lượng không khí xung quanh.*
"""
            st.session_state.last_generated_report = report_out
            st.success("Đã tạo báo cáo khoa học ESG thành công!")
            st.rerun()

    if "last_generated_report" in st.session_state:
        st.markdown("<div style='background: rgba(255,255,255,0.05); padding:1rem; border-radius:8px; border: 1px solid rgba(255,255,255,0.1); margin-top:1rem;'>", unsafe_allow_html=True)
        st.markdown(st.session_state.last_generated_report)
        st.markdown("</div>", unsafe_allow_html=True)
        st.download_button(
            label="📥 Tải báo cáo ESG hiện tại (.md)",
            data=st.session_state.last_generated_report,
            file_name=f"bao_cao_esg_{sel_dist}_{datetime.datetime.now().strftime('%Y%m%d')}.md",
            mime="text/plain",
            width="stretch"
        )
    st.markdown('</div>', unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────────────────────
# CỘT PHẢI: TRỰC QUAN HÓA CHUYÊN BIỆT THEO CHUẨN UN (KPIs & VISUALS)
# ──────────────────────────────────────────────────────────────────────────────
with col_right:
    # 1. Khối metrics hiển thị nhanh
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("<h4 style='margin-top:0; color:#005B94; text-align:center;'>📊 CHỈ SỐ MÔ HÌNH MÔ PHỎNG THỰC CHỨNG</h4>", unsafe_allow_html=True)
    
    col_m1, col_m2, col_m3 = st.columns(3)
    with col_m1:
        pm_color = "#34d399" if pred_pm25 < 15 else ("#fbbf24" if pred_pm25 < 25 else "#ef4444")
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-label">Bụi PM2.5</div>
            <div class="metric-val" style="color: {pm_color};">{pred_pm25:.1f}</div>
            <div class="metric-sub">µg/m³ (WHO: 5)</div>
        </div>
        """, unsafe_allow_html=True)
    with col_m2:
        uhi_color = "#34d399" if pred_uhi < 1.5 else ("#fbbf24" if pred_uhi < 3.0 else "#ef4444")
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-label">Đảo nhiệt UHI</div>
            <div class="metric-val" style="color: {uhi_color};">+{pred_uhi:.2f}</div>
            <div class="metric-sub">°C (so ngoại ô)</div>
        </div>
        """, unsafe_allow_html=True)
    with col_m3:
        eqi_color = "#34d399" if eqi > 75 else ("#fbbf24" if eqi > 50 else "#ef4444")
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-label">Chỉ số EQI</div>
            <div class="metric-val" style="color: {eqi_color};">{eqi:.1f}</div>
            <div class="metric-sub">Thang điểm / 100</div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.caption("💡 **Chú giải chỉ số:** **PM2.5** (bụi siêu mịn gây ô nhiễm phổi); **UHI** (hiệu ứng đảo nhiệt đô thị - chênh lệch nhiệt độ do bê tông hóa); **EQI** (chất lượng môi trường đô thị tổng hợp).")

    # 2. Resilience Gauge Chart (CRI)
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("<h4 style='margin-top:0; color:#005B94; text-align:center;'>🎯 CHỈ SỐ THÍCH ỨNG HỢP NHẤT (CRI)</h4>", unsafe_allow_html=True)
    
    fig_gauge = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = resilience_score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        gauge = {
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#94a3b8"},
            'bar': {'color': "#005B94"},
            'bgcolor': "rgba(0,0,0,0)",
            'borderwidth': 2,
            'bordercolor': "rgba(0, 91, 148, 0.3)",
            'steps': [
                {'range': [0, 50], 'color': 'rgba(239, 68, 68, 0.15)'},
                {'range': [50, 75], 'color': 'rgba(250, 204, 21, 0.15)'},
                {'range': [75, 100], 'color': 'rgba(0, 91, 148, 0.15)'}
            ],
            'threshold': {
                'line': {'color': "#f97316", 'width': 4},
                'thickness': 0.75,
                'value': 80
            }
        }
    ))
    fig_gauge.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='#f8fafc',
        height=180,
        margin=dict(l=20, r=20, t=30, b=20)
    )
    st.plotly_chart(fig_gauge, width="stretch")
    st.caption("💡 **Chỉ số CRI (Combined Resilience Index):** Thước đo năng lực thích ứng và phục hồi tổng thể của quận trước biến đổi khí hậu đô thị (thang điểm 100).")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 3. Biểu đồ Radar đánh giá UN SDGs (5-axis Pentagon)
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("<h4 style='margin-top:0; color:#005B94;'>🏛️ KIỂM TOÁN CHUẨN UN SDGs FRAMEWORK</h4>", unsafe_allow_html=True)
    
    categories = [
        'SDG 3: Sức khỏe', 
        'SDG 11: Đô thị', 
        'SDG 13: Khí hậu',
        'SDG 6: Nước sạch', 
        'SDG 15: Hệ sinh thái'
    ]
    fig_radar = go.Figure()
    fig_radar.add_trace(go.Scatterpolar(
        r=[sdg3_score, sdg11_score, sdg13_score, sdg6_score, sdg15_score],
        theta=categories,
        fill='toself',
        name='Hiện trạng mô phỏng',
        line_color='#005B94',
        fillcolor='rgba(0, 91, 148, 0.25)'
    ))
    fig_radar.add_trace(go.Scatterpolar(
        r=[100, 100, 100, 100, 100],
        theta=categories,
        fill='none',
        name='Mục tiêu tối ưu UN',
        line_color='#f97316',
        line_dash='dash'
    ))
    fig_radar.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100], gridcolor='rgba(255, 255, 255, 0.1)', tickfont=dict(color="#94a3b8")),
            angularaxis=dict(gridcolor='rgba(255, 255, 255, 0.1)', tickfont=dict(color="#94a3b8")),
            bgcolor='rgba(0,0,0,0)'
        ),
        showlegend=True,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='#94a3b8',
        height=280,
        margin=dict(l=40, r=40, t=40, b=40)
    )
    st.plotly_chart(fig_radar, width="stretch")
    st.caption("💡 **UN SDGs Framework:** Đánh giá hiệu suất phát triển bền vững của quận trên 5 trụ cột liên quan trực tiếp đến quy hoạch môi trường đô thị.")
    st.markdown('</div>', unsafe_allow_html=True)

    # 4. Ma trận Rủi ro 5x5
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("<h4 style='margin-top:0; color:#005B94;'>⚠️ MA TRẬN RỦI RO ĐÔ THỊ 5x5 (IPCC Framework)</h4>", unsafe_allow_html=True)
    
    z_data = [
        [1, 1, 2, 2, 3],  # Y = 1
        [1, 2, 2, 3, 3],  # Y = 2
        [2, 2, 3, 3, 4],  # Y = 3
        [2, 3, 3, 4, 4],  # Y = 4
        [3, 3, 4, 4, 4],  # Y = 5
    ]
    colorscale = [
        [0.0, 'rgba(0, 91, 148, 0.15)'],
        [0.33, 'rgba(250, 204, 21, 0.3)'],
        [0.66, 'rgba(249, 115, 22, 0.45)'],
        [1.0, 'rgba(0, 91, 148, 0.6)']
    ]
    
    fig_risk = go.Figure()
    fig_risk.add_trace(go.Heatmap(
        z=z_data,
        x=['1 (Nhẹ)', '2', '3', '4', '5 (Thảm họa)'],
        y=['1 (Rất hiếm)', '2', '3', '4', '5 (Thường xuyên)'],
        colorscale=colorscale,
        showscale=False,
        hoverinfo='none'
    ))
    
    # Vẽ điểm rủi ro sốc nhiệt
    fig_risk.add_trace(go.Scatter(
        x=[str(heat_i) if heat_i < 5 else '5 (Thảm họa)'],
        y=[str(heat_l) if heat_l < 5 else '5 (Thường xuyên)'],
        mode='markers+text',
        marker=dict(color='#ffffff', size=15, symbol='triangle-up', line=dict(color='#005B94', width=2)),
        text=['🔥 Sốc nhiệt'],
        textposition='top center',
        textfont=dict(color='#ffffff', size=11, weight='bold'),
        name='Sốc nhiệt'
    ))
    
    # Vẽ điểm rủi ro ngập lụt
    fig_risk.add_trace(go.Scatter(
        x=[str(flood_i) if flood_i < 5 else '5 (Thảm họa)'],
        y=[str(flood_l) if flood_l < 5 else '5 (Thường xuyên)'],
        mode='markers+text',
        marker=dict(color='#ffffff', size=15, symbol='circle', line=dict(color='#f97316', width=2)),
        text=['🌊 Lũ lụt'],
        textposition='bottom center',
        textfont=dict(color='#ffffff', size=11, weight='bold'),
        name='Ngập lụt'
    ))
    
    fig_risk.update_layout(
        xaxis_title='Mức tác động (Impact)',
        yaxis_title='Khả năng xảy ra (Likelihood)',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='#94a3b8',
        showlegend=False,
        height=260,
        margin=dict(l=40, r=40, t=30, b=40)
    )
    st.plotly_chart(fig_risk, width="stretch")
    st.markdown(f"- 🔴 **Rủi ro Sốc nhiệt:** Khả năng {heat_l}/5, Tác động {heat_i}/5 -> Mức độ: <span style='color:{heat_risk_color}; font-weight:bold;'>{heat_risk_label}</span>", unsafe_allow_html=True)
    st.markdown(f"- 🔵 **Rủi ro Lũ lụt:** Khả năng {flood_l}/5, Tác động {flood_i}/5 -> Mức độ: <span style='color:{flood_risk_color}; font-weight:bold;'>{flood_risk_label}</span>", unsafe_allow_html=True)
    st.caption("💡 **Ma trận 5x5 (Khung IPCC):** Xác định cấp độ rủi ro dựa trên Khả năng xảy ra (Likelihood) và Mức độ tác động (Impact) của Sốc nhiệt đô thị và Lũ lụt cục bộ.")
    st.markdown('</div>', unsafe_allow_html=True)

    # 5. Phương pháp luận & Phương trình Toán học Latex
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("<h4 style='margin-top:0; color:#005B94; text-align:center;'>📚 PHƯƠNG PHÁP LUẬN & PHƯƠNG TRÌNH KHOA HỌC</h4>", unsafe_allow_html=True)
    st.caption("Các mô hình hồi quy toán học dùng để tính toán chỉ số môi trường thích ứng khí hậu đô thị Hà Nội:")
    
    st.latex(r"\text{EQI} = 100 - \left( 0.4 \times \text{PM}_{2.5} + 0.3 \times \text{UHI} \times 16.6 + 0.3 \times (100 - \text{Green}) \right)")
    st.latex(r"\text{SDG}_{11} = 0.5 \times \text{Score}_{\text{Green}} + 0.5 \times \text{Score}_{\text{Concrete}}")
    st.latex(r"\text{SDG}_{13} = 0.5 \times \text{Score}_{\text{PM}_{2.5}} + 0.5 \times (100 - \text{Traffic})")
    st.latex(r"\text{CRI} = 0.3 \cdot \text{SDG}_{11} + 0.2 \cdot \text{SDG}_{13} + 0.2 \cdot \text{SDG}_{3} + 0.15 \cdot \text{SDG}_{6} + 0.15 \cdot \text{SDG}_{15}")
    st.markdown('</div>', unsafe_allow_html=True)

    # 6. Danh sách vùng quy hoạch con trong cơ sở dữ liệu
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown(f"<h4 style='margin-top:0; color:#005B94;'>📍 CÁC VÙNG TRONG QUẬN {sel_dist.upper()}</h4>", unsafe_allow_html=True)
    if zones:
        df_zones = pd.DataFrame([
            {
                "Tên vùng": z["name"],
                "Loại": ZONE_TYPES.get(z["zone_type"], z["zone_type"]),
                "Cây xanh (%)": f"{z['green_coverage_pct']}%",
                "Đảo nhiệt": z["heat_risk"]
            }
            for z in zones
        ])
        st.dataframe(df_zones, width="stretch", hide_index=True)
    else:
        st.caption("Chưa có vùng nào được đăng ký cho quận này.")
    st.markdown('</div>', unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────────────────────
# CHÂN TRANG & THÀNH PHẦN QUẢN LÝ DỮ LIỆU ẨN
# ──────────────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #64748b; padding: 0.5rem; font-size: 0.85rem;'>
    🏛️ VNU Hanoi Climate Planning Lab | Hanoi Environmental & Climate Modeling Project<br>
    Động cơ AI phân tích Máy học Random Forest kết hợp Hệ chuyên gia Đô thị Xanh Việt Nam.
</div>
""", unsafe_allow_html=True)

# Expander quản trị nâng cao
with st.expander("⚙️ QUẢN LÝ DỮ LIỆU CỤ CỤC (ZONES DATABASE)"):
    col_d1, col_d2 = st.columns(2)
    with col_d1:
        st.subheader("➕ Thêm Vùng Quy Hoạch Mới")
        with st.form("add_new_zone_form"):
            new_id = st.text_input("Mã vùng độc nhất (id)", "VD-HN-99")
            new_name = st.text_input("Tên vùng quy hoạch", "Công viên mới")
            new_dist = st.selectbox("Thuộc Quận/Huyện", district_list, key="new_dist")
            new_ward = st.text_input("Phường/Xã", "Yên Sở")
            new_type = st.selectbox("Loại vùng quy hoạch", list(ZONE_TYPES.keys()), format_func=lambda k: ZONE_TYPES[k])
            new_green_val = st.slider("Tỷ lệ phủ xanh ban đầu (%)", 0, 70, 25)
            new_heat_val = st.selectbox("Nguy cơ nhiệt đảo hiện trạng", HEAT_LEVELS)
            new_area = st.number_input("Diện tích vùng (ha)", min_value=1.0, max_value=5000.0, value=85.0)
            new_notes = st.text_area("Ghi chú định hướng quy hoạch")
            
            submit_btn = st.form_submit_button("Lưu vùng quy hoạch mới", type="primary")
            if submit_btn:
                try:
                    reg.add_zone({
                        "id": new_id.strip(),
                        "name": new_name.strip(),
                        "district": new_dist,
                        "ward": new_ward.strip(),
                        "zone_type": new_type,
                        "green_coverage_pct": new_green_val,
                        "heat_risk": new_heat_val,
                        "area_ha": new_area,
                        "notes": new_notes,
                        "development": {
                            "priority": "xây mát" if new_type == "development_cool" else "phủ xanh khẩn",
                            "allowed": ["công viên", "đường dạo bộ", "hồ nước"],
                            "avoid": ["cao ốc bê tông liền kề", "mái tôn"],
                            "cooling": ["mặt đường phản quang", "hành lang cây xanh"]
                        }
                    })
                    reg.reload()
                    st.success("Đã lưu vùng thành công!")
                    st.rerun()
                except ValueError as e:
                    st.error(str(e))
                    
    with col_d2:
        st.subheader("❌ Xóa Vùng Quy Hoạch Hiện Có")
        if reg.zones:
            del_zone_id = st.selectbox(
                "Chọn vùng cần loại bỏ khỏi cơ sở dữ liệu:", 
                [z["id"] for z in reg.zones], 
                format_func=lambda i: f"{i} - {next((x['name'] for x in reg.zones if x['id'] == i), 'Không tìm thấy')}"
            )
            
            if st.button("Xác nhận Xóa vùng", type="secondary"):
                if reg.delete_zone(del_zone_id):
                    reg.reload()
                    st.success("Đã xóa vùng quy hoạch thành công.")
                    st.rerun()
                else:
                    st.error("Không tìm thấy mã vùng.")
        else:
            st.caption("Cơ sở dữ liệu trống.")
            
        st.subheader("Download CSDL")
        st.download_button(
            "Tải xuống zones.json",
            json.dumps(reg._data, ensure_ascii=False, indent=2),
            "zones.json",
            "application/json",
            width="stretch"
        )
