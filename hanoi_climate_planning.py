import streamlit as st
import pandas as pd
import numpy as np
import random
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler

# ==========================================
# 1. TIÊU CHUẨN QUỐC TẾ BIẾN ĐỔI KHÍ HẬU
# ==========================================
CLIMATE_STANDARDS = {
    'IPCC': {
        'name': 'IPCC AR6 Standards',
        'temperature_limit': 1.5,
        'carbon_neutral_year': 2050,
        'description': 'Khung tham chiếu IPCC lần thứ 6 - Giới hạn tăng nhiệt 1.5°C'
    },
    'UN_Habitat': {
        'name': 'UN-Habitat Urban Planning',
        'green_space_ratio': 0.3,
        'sustainable_transport': 0.5,
        'description': 'Tiêu chuẩn quy hoạch đô thị bền vững của UN-Habitat'
    },
    'SDG_11': {
        'name': 'SDG 11 - Sustainable Cities',
        'indicators': ['Không gian xanh', 'Giao thông bền vững', 'Quản lý rủi ro', 'Chất lượng không khí'],
        'description': 'Mục tiêu phát triển bền vững số 11 về đô thị và cộng đồng'
    }
}

# ==========================================
# 2. AI QUY HOẠCH KHÍ HẬU
# ==========================================
class ClimatePlanningAI:
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=200, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
        
        # Chỉ số khí hậu theo tiêu chuẩn quốc tế
        self.climate_indicators = {
            'carbon_footprint': {'weight': 20, 'target': 'low', 'name': 'Dấu chân Carbon'},
            'green_space_coverage': {'weight': 15, 'target': 'high', 'name': 'Che phủ xanh'},
            'renewable_energy': {'weight': 15, 'target': 'high', 'name': 'Năng lượng tái tạo'},
            'flood_resilience': {'weight': 15, 'target': 'high', 'name': 'Thích ứng ngập lụt'},
            'heat_island_mitigation': {'weight': 10, 'target': 'high', 'name': 'Giảm nhiệt đảo'},
            'air_quality': {'weight': 10, 'target': 'high', 'name': 'Chất lượng không khí'},
            'waste_management': {'weight': 10, 'target': 'high', 'name': 'Quản lý rác thải'},
            'water_efficiency': {'weight': 5, 'target': 'high', 'name': 'Hiệu quả nước'}
        }
        
        self.districts = [
            "Ba Đình", "Hoàn Kiếm", "Hai Bà Trưng", "Đống Đa", "Tây Hồ",
            "Cầu Giấy", "Thanh Xuân", "Hoàng Mai", "Long Biên", "Hà Đông",
            "Nam Từ Liêm", "Bắc Từ Liêm", "Sóc Sơn", "Đông Anh", "Gia Lâm",
            "Mê Linh", "Phúc Thọ", "Thạch Thất", "Quốc Oai", "Chương Mỹ",
            "Thanh Oai", "Thường Tín", "Phú Xuyên", "Ứng Hòa", "Mỹ Đức"
        ]
        
        # Dữ liệu cơ sở khí hậu
        self.climate_baselines = {
            "Hoàn Kiếm": {"carbon": 85, "green_space": 15, "flood_risk": 70, "heat_island": 90},
            "Hai Bà Trưng": {"carbon": 80, "green_space": 18, "flood_risk": 65, "heat_island": 85},
            "Đống Đa": {"carbon": 82, "green_space": 16, "flood_risk": 68, "heat_island": 87},
            "Ba Đình": {"carbon": 75, "green_space": 25, "flood_risk": 60, "heat_island": 80},
            "Hoàng Mai": {"carbon": 88, "green_space": 12, "flood_risk": 75, "heat_island": 92},
            "Thanh Xuân": {"carbon": 78, "green_space": 20, "flood_risk": 62, "heat_island": 83},
            "Long Biên": {"carbon": 83, "green_space": 14, "flood_risk": 72, "heat_island": 88},
            "Cầu Giấy": {"carbon": 72, "green_space": 28, "flood_risk": 55, "heat_island": 78},
            "Tây Hồ": {"carbon": 65, "green_space": 35, "flood_risk": 50, "heat_island": 70},
            "Nam Từ Liêm": {"carbon": 70, "green_space": 30, "flood_risk": 58, "heat_island": 75},
            "Bắc Từ Liêm": {"carbon": 68, "green_space": 32, "flood_risk": 56, "heat_island": 73},
            "Hà Đông": {"carbon": 74, "green_space": 26, "flood_risk": 59, "heat_island": 79},
            "Sóc Sơn": {"carbon": 55, "green_space": 45, "flood_risk": 45, "heat_island": 60},
            "Đông Anh": {"carbon": 58, "green_space": 42, "flood_risk": 48, "heat_island": 62},
            "Gia Lâm": {"carbon": 62, "green_space": 38, "flood_risk": 52, "heat_island": 65}
        }
    
    def generate_climate_data(self, n_samples=1000):
        np.random.seed(42)
        data = []
        for _ in range(n_samples):
            district = np.random.choice(self.districts)
            baseline = self.climate_baselines.get(district, {"carbon": 70, "green_space": 25, "flood_risk": 60, "heat_island": 75})
            
            row = {
                'district': district,
                'carbon_footprint': np.random.uniform(30, 100),
                'green_space_coverage': np.random.uniform(5, 50),
                'renewable_energy': np.random.uniform(0, 40),
                'flood_resilience': np.random.uniform(20, 90),
                'heat_island_mitigation': np.random.uniform(20, 90),
                'air_quality': np.random.uniform(30, 100),
                'waste_management': np.random.uniform(30, 90),
                'water_efficiency': np.random.uniform(40, 95),
                'climate_score': np.random.uniform(0, 100)
            }
            data.append(row)
        return pd.DataFrame(data)
    
    def train(self, data):
        feature_columns = [
            'carbon_footprint', 'green_space_coverage', 'renewable_energy',
            'flood_resilience', 'heat_island_mitigation', 'air_quality',
            'waste_management', 'water_efficiency'
        ]
        X = data[feature_columns]
        y = data['climate_score']
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled, y)
        self.is_trained = True
        return self.model.score(X_scaled, y)
    
    def calculate_climate_score(self, input_data):
        score = 0
        total_weight = sum(ind['weight'] for ind in self.climate_indicators.values())
        
        for indicator, config in self.climate_indicators.items():
            if indicator in input_data:
                value = input_data[indicator]
                weight = config['weight']
                
                if config['target'] == 'low':
                    normalized = max(0, 100 - value)
                else:
                    normalized = min(100, value)
                
                score += (normalized / 100) * weight
        
        return (score / total_weight) * 100 if total_weight > 0 else 0
    
    def assess_compliance(self, score):
        if score >= 90:
            return {'level': 'Tuân thủ hoàn toàn', 'standards': 'IPCC + UN-Habitat + SDG 11', 'color': '#4CAF50'}
        elif score >= 75:
            return {'level': 'Tuân thủ tốt', 'standards': 'IPCC + SDG 11', 'color': '#8BC34A'}
        elif score >= 60:
            return {'level': 'Tuân thủ cơ bản', 'standards': 'SDG 11', 'color': '#FFC107'}
        elif score >= 40:
            return {'level': 'Cần cải thiện', 'standards': 'Một phần SDG 11', 'color': '#FF9800'}
        else:
            return {'level': 'Chưa tuân thủ', 'standards': 'Cần hành động ngay', 'color': '#F44336'}

# ==========================================
# 3. AI TẠO SINH BÁO CÁO KHÍ HẬU
# ==========================================
class ClimateReportGenerator:
    def __init__(self):
        self.templates = {
            'executive_summary': [
                "Báo cáo đánh giá thích ứng biến đổi khí hậu khu vực {district} theo tiêu chuẩn quốc tế IPCC, UN-Habitat và SDG 11. "
                "Điểm thích ứng khí hậu: {score}/100 - {compliance}.",
                
                "Đánh giá khí hậu {district} dựa trên khung tham chiếu quốc tế. "
                "Điểm số {score}/100 cho thấy {compliance}."
            ],
            'carbon_analysis': [
                "Dấu chân carbon hiện tại: {carbon}/100. "
                "Để đạt Net Zero 2050 theo Thỏa thuận Paris, cần {action}.",
                
                "Chỉ số carbon đạt {carbon}/100. "
                "Theo lộ trình IPCC, cần {action}."
            ],
            'adaptation_recommendations': [
                "Khuyến nghị thích ứng: {recommendations}. "
                "Ưu tiên theo tiêu chuẩn quốc tế: {priorities}.",
                
                "Biện pháp thích ứng: {recommendations}. "
                "Tuân thủ SDG 11: {priorities}."
            ]
        }
    
    def generate_report(self, input_data, score, compliance):
        district = input_data.get('district', 'không xác định')
        carbon = input_data.get('carbon_footprint', 0)
        
        # Xác định hành động
        if carbon > 70:
            action = "giảm 45% phát thải vào 2030"
        elif carbon > 50:
            action = "giảm 30% phát thải vào 2030"
        else:
            action = "duy trì và cải thiện thêm"
        
        # Khuyến nghị
        recommendations = [
            "tăng không gian xanh lên 30%",
            "phát triển năng lượng tái tạo",
            "cải thiện hệ thống thoát nước",
            "giảm nhiệt đảo đô thị"
        ]
        
        priorities = [
            "giảm phát thải carbon",
            "thích ứng với biến đổi khí hậu",
            "tăng cường khả năng chống chịu"
        ]
        
        report = {
            'title': f"BÁO CÁO KHÍ HẬU - {district.upper()}",
            'date': datetime.now().strftime('%d/%m/%Y'),
            'sections': []
        }
        
        # Tóm tắt
        summary = random.choice(self.templates['executive_summary']).format(
            district=district, score=score, compliance=compliance['level']
        )
        report['sections'].append({'title': 'Tóm tắt điều hành', 'content': summary})
        
        # Phân tích carbon
        carbon_text = random.choice(self.templates['carbon_analysis']).format(
            carbon=carbon, action=action
        )
        report['sections'].append({'title': 'Phân tích Carbon', 'content': carbon_text})
        
        # Khuyến nghị
        rec_text = random.choice(self.templates['adaptation_recommendations']).format(
            recommendations=", ".join(recommendations),
            priorities=", ".join(priorities)
        )
        report['sections'].append({'title': 'Khuyến nghị thích ứng', 'content': rec_text})
        
        return report

# ==========================================
# 4. GIAO DIỆN QUY HOẠCH KHÍ HẦU
# ==========================================
st.set_page_config(
    page_title="Hanoi Climate Planning",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1b5e20 0%, #2e7d32 50%, #43a047 100%);
        padding: 2.5rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        text-align: center;
        color: white;
        box-shadow: 0 10px 30px rgba(27, 94, 32, 0.4);
    }
    .main-header h1 {
        margin: 0;
        font-size: 2.8rem;
        font-weight: 700;
    }
    .metric-card {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 5px 20px rgba(0,0,0,0.1);
        margin: 1rem 0;
    }
    .sidebar-section {
        background: rgba(255,255,255,0.1);
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        backdrop-filter: blur(10px);
    }
    div[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1b5e20 0%, #2e7d32 100%);
    }
    .report-section {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 4px solid #2e7d32;
    }
    .compliance-badge {
        background: linear-gradient(135deg, #4caf50 0%, #8bc34a 100%);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="main-header">
    <h1>🌍 Hanoi Climate Planning</h1>
    <p>Hệ thống quy hoạch thích ứng biến đổi khí hậu theo tiêu chuẩn quốc tế (IPCC, UN-Habitat, SDG 11)</p>
</div>
""", unsafe_allow_html=True)

# Khởi tạo AI
if 'climate_ai' not in st.session_state:
    st.session_state.climate_ai = ClimatePlanningAI()
    training_data = st.session_state.climate_ai.generate_climate_data()
    st.session_state.climate_ai.train(training_data)

if 'climate_report_gen' not in st.session_state:
    st.session_state.climate_report_gen = ClimateReportGenerator()

# Sidebar
with st.sidebar:
    st.markdown("<h2 style='color: white; margin-bottom: 1.5rem;'>⚙️ Chỉ số Khí hậu</h2>", unsafe_allow_html=True)
    
    st.markdown("<div class='sidebar-section'>", unsafe_allow_html=True)
    st.subheader("📍 Vị trí")
    district = st.selectbox("Quận/Huyện", st.session_state.climate_ai.districts)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='sidebar-section'>", unsafe_allow_html=True)
    st.subheader("🌱 Môi trường")
    carbon_footprint = st.slider("Dấu chân Carbon (điểm, thấp tốt)", 0, 100, 70)
    green_space = st.slider("Che phủ xanh (%)", 0, 100, 25)
    air_quality = st.slider("Chất lượng không khí (%)", 0, 100, 60)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='sidebar-section'>", unsafe_allow_html=True)
    st.subheader("⚡ Năng lượng")
    renewable_energy = st.slider("Năng lượng tái tạo (%)", 0, 100, 15)
    water_efficiency = st.slider("Hiệu quả nước (%)", 0, 100, 70)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='sidebar-section'>", unsafe_allow_html=True)
    st.subheader("🌊 Thích ứng")
    flood_resilience = st.slider("Thích ứng ngập lụt (%)", 0, 100, 60)
    heat_island = st.slider("Giảm nhiệt đảo (%)", 0, 100, 55)
    waste_management = st.slider("Quản lý rác thải (%)", 0, 100, 65)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("---")
    if st.button("🌍 PHÂN TÍCH KHÍ HẦU", type="primary", use_container_width=True):
        input_data = {
            'district': district,
            'carbon_footprint': carbon_footprint,
            'green_space_coverage': green_space,
            'renewable_energy': renewable_energy,
            'flood_resilience': flood_resilience,
            'heat_island_mitigation': heat_island,
            'air_quality': air_quality,
            'waste_management': waste_management,
            'water_efficiency': water_efficiency
        }
        
        score = st.session_state.climate_ai.calculate_climate_score(input_data)
        compliance = st.session_state.climate_ai.assess_compliance(score)
        report = st.session_state.climate_report_gen.generate_report(input_data, score, compliance)
        
        st.session_state.climate_score = score
        st.session_state.climate_compliance = compliance
        st.session_state.climate_report = report
        st.session_state.climate_input = input_data
        st.session_state.show_climate_result = True

# Main content
if hasattr(st.session_state, 'show_climate_result') and st.session_state.show_climate_result:
    # Kết quả
    st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("🎯 Điểm thích ứng khí hậu")
        score = st.session_state.climate_score
        compliance = st.session_state.climate_compliance
        
        st.markdown(f"""
        <div style='border-left: 5px solid {compliance['color']}; padding-left: 1rem;'>
            <h2 style='color: {compliance['color']}; margin: 0;'>{compliance['level']}</h2>
            <p style='color: #666;'>Tuân thủ: {compliance['standards']}</p>
            <h1 style='font-size: 3rem; margin: 1rem 0; color: {compliance['color']};'>{score:.1f}/100</h1>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("<span class='compliance-badge'>🌍 International Standards</span>", unsafe_allow_html=True)
        st.metric("Tiêu chuẩn", "IPCC + SDG 11", "UN-Habitat")
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Báo cáo
    st.subheader("📄 Báo cáo Khí hậu")
    for section in st.session_state.climate_report['sections']:
        st.markdown("<div class='report-section'>", unsafe_allow_html=True)
        st.markdown(f"### {section['title']}")
        st.write(section['content'])
        st.markdown("</div>", unsafe_allow_html=True)
    
    # Biểu đồ chỉ số
    st.subheader("📊 Chi tiết chỉ số")
    indicators = st.session_state.climate_ai.climate_indicators
    indicator_names = [ind['name'] for ind in indicators.values()]
    indicator_values = [
        st.session_state.climate_input.get(key, 0) 
        for key in indicators.keys()
    ]
    
    fig = go.Figure(data=go.Bar(
        x=indicator_names,
        y=indicator_values,
        marker_color=['#4CAF50' if v > 60 else '#FF9800' for v in indicator_values],
        text=[f"{v:.0f}" for v in indicator_values],
        textposition='auto'
    ))
    fig.update_layout(title="Các chỉ số khí hậu", yaxis_range=[0, 100])
    st.plotly_chart(fig, use_container_width=True)
    
    st.balloons()
else:
    st.info("👈 Nhập chỉ số khí hậu ở sidebar và nhấn 'PHÂN TÍCH KHÍ HẦU'")
    
    # Giới thiệu tiêu chuẩn
    st.markdown("---")
    st.subheader("🌍 Tiêu chuẩn Quốc tế")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class='report-section'>
            <h4>📚 IPCC AR6</h4>
            <p>Giới hạn tăng nhiệt 1.5°C</p>
            <p>Net Zero 2050</p>
            <p>Giảm phát thải 45% vào 2030</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class='report-section'>
            <h4>🏙️ UN-Habitat</h4>
            <p>30% không gian xanh</p>
            <p>50% giao thông bền vững</p>
            <p>Quy hoạch đô thị thích ứng</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class='report-section'>
            <h4>🎯 SDG 11</h4>
            <p>Đô thị bền vững</p>
            <p>Quản lý rủi ro thiên tai</p>
            <p>Chất lượng không khí</p>
        </div>
        """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 1rem;'>
    <p>🌍 Hanoi Climate Planning | Version 1.0 | Tiêu chuẩn Quốc tế</p>
    <p style='font-size: 0.9rem;'>IPCC AR6 | UN-Habitat | SDG 11 | Paris Agreement</p>
</div>
""", unsafe_allow_html=True)
