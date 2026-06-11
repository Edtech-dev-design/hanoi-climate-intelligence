import streamlit as st
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import plotly.graph_objects as go
import plotly.express as px
import json

# ==========================================
# 1. BỘ NÃO AI QUY HOẠCH ĐÔ THỊ HÀ NỘI
# ==========================================

class HanoiUrbanPlanningAI:
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
        
        # Các quận huyện Hà Nội
        self.districts = [
            "Ba Đình", "Hoàn Kiếm", "Hai Bà Trưng", "Đống Đa", "Tây Hồ",
            "Cầu Giấy", "Thanh Xuân", "Hoàng Mai", "Long Biên", "Hà Đông",
            "Nam Từ Liêm", "Bắc Từ Liêm", "Sóc Sơn", "Đông Anh", "Gia Lâm",
            "Mê Linh", "Phúc Thọ", "Thạch Thất", "Quốc Oai", "Chương Mỹ",
            "Thanh Oai", "Thường Tín", "Phú Xuyên", "Ứng Hòa", "Mỹ Đức"
        ]
        
        # Loại hình quy hoạch
        self.planning_types = [
            "Khu dân cư mới", "Khu thương mại", "Khu công nghiệp", 
            "Khu công nghệ cao", "Khu dịch vụ", "Khu giáo dục",
            "Khu y tế", "Khu văn hóa", "Khu thể thao", "Khu hỗn hợp"
        ]
    
    def generate_training_data(self, n_samples=1000):
        """Tạo dữ liệu huấn luyện mẫu cho quy hoạch Hà Nội"""
        np.random.seed(42)
        
        data = []
        for _ in range(n_samples):
            # Chọn quận huyện ngẫu nhiên
            district_idx = np.random.randint(0, len(self.districts))
            
            # Các yếu tố đầu vào
            population_density = np.random.uniform(500, 15000)  # người/km²
            current_development = np.random.uniform(0, 100)  # % phát triển hiện tại
            transport_access = np.random.uniform(0, 100)  # % tiếp cận giao thông
            land_price = np.random.uniform(10, 200)  # triệu/m²
            distance_to_center = np.random.uniform(0, 50)  # km đến trung tâm
            infrastructure_score = np.random.uniform(0, 100)  # điểm hạ tầng
            environmental_score = np.random.uniform(0, 100)  # điểm môi trường
            population_growth = np.random.uniform(-2, 10)  # tăng dân số/năm
            housing_demand = np.random.uniform(0, 100)  # nhu cầu nhà ở
            commercial_demand = np.random.uniform(0, 100)  # nhu cầu thương mại
            
            # Tính toán điểm quy hoạch (target)
            # Công thức phức tạp dựa trên nhiều yếu tố
            planning_score = (
                (population_density / 15000) * 20 +
                (transport_access / 100) * 15 +
                (infrastructure_score / 100) * 15 +
                (environmental_score / 100) * 10 +
                (housing_demand / 100) * 15 +
                (commercial_demand / 100) * 15 +
                (100 - distance_to_center / 50) * 10
            )
            
            # Thêm nhiễu ngẫu nhiên
            planning_score += np.random.normal(0, 5)
            planning_score = max(0, min(100, planning_score))
            
            data.append({
                'district': self.districts[district_idx],
                'population_density': population_density,
                'current_development': current_development,
                'transport_access': transport_access,
                'land_price': land_price,
                'distance_to_center': distance_to_center,
                'infrastructure_score': infrastructure_score,
                'environmental_score': environmental_score,
                'population_growth': population_growth,
                'housing_demand': housing_demand,
                'commercial_demand': commercial_demand,
                'planning_score': planning_score
            })
        
        return pd.DataFrame(data)
    
    def train(self, data):
        """Huấn luyện mô hình AI"""
        # Chuẩn bị features
        feature_columns = [
            'population_density', 'current_development', 'transport_access',
            'land_price', 'distance_to_center', 'infrastructure_score',
            'environmental_score', 'population_growth', 'housing_demand',
            'commercial_demand'
        ]
        
        X = data[feature_columns]
        y = data['planning_score']
        
        # Chuẩn hóa dữ liệu
        X_scaled = self.scaler.fit_transform(X)
        
        # Huấn luyện mô hình
        self.model.fit(X_scaled, y)
        self.is_trained = True
        
        return self.model.score(X_scaled, y)
    
    def predict(self, input_data):
        """Dự đoán điểm quy hoạch"""
        if not self.is_trained:
            return None
        
        # Chuẩn bị input
        features = np.array([[
            input_data['population_density'],
            input_data['current_development'],
            input_data['transport_access'],
            input_data['land_price'],
            input_data['distance_to_center'],
            input_data['infrastructure_score'],
            input_data['environmental_score'],
            input_data['population_growth'],
            input_data['housing_demand'],
            input_data['commercial_demand']
        ]])
        
        # Chuẩn hóa và dự đoán
        features_scaled = self.scaler.transform(features)
        prediction = self.model.predict(features_scaled)[0]
        
        return max(0, min(100, prediction))
    
    def get_recommendation(self, score, input_data):
        """Đưa ra khuyến nghị dựa trên điểm quy hoạch"""
        if score >= 80:
            return "🟢 RẤT PHÙ HỢP - Nên ưu tiên phát triển khu vực này"
        elif score >= 60:
            return "🟡 PHÙ HỢP - Có thể phát triển với kế hoạch chi tiết"
        elif score >= 40:
            return "🟠 CẦN XÉT XÉT - Cần đánh giá thêm các yếu tố khác"
        else:
            return "🔴 KHÔNG PHÙ HỢP - Không nên phát triển trong giai đoạn này"

# ==========================================
# 2. GIAO DIỆN WEB QUY HOẠCH ĐÔ THỊ
# ==========================================

# Cấu hình trang
st.set_page_config(
    page_title="Hanoi Urban Planning AI",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        padding: 2.5rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        text-align: center;
        color: white;
        box-shadow: 0 10px 30px rgba(30, 60, 114, 0.3);
    }
    .main-header h1 {
        margin: 0;
        font-size: 2.8rem;
        font-weight: 700;
    }
    .main-header p {
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
        font-size: 1.1rem;
    }
    .stButton>button {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        border: none;
        border-radius: 8px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 20px rgba(30, 60, 114, 0.4);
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
        background: linear-gradient(180deg, #1e3c72 0%, #2a5298 100%);
    }
    .info-box {
        background: #e3f2fd;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #2196f3;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>🏙️ Hanoi Urban Planning AI</h1>
    <p>Hệ thống AI thông minh dự đoán và lập kế hoạch quy hoạch xây dựng thành phố Hà Nội</p>
</div>
""", unsafe_allow_html=True)

# Khởi tạo AI model
if 'planning_ai' not in st.session_state:
    st.session_state.planning_ai = HanoiUrbanPlanningAI()
    # Huấn luyện mô hình với dữ liệu mẫu
    training_data = st.session_state.planning_ai.generate_training_data()
    accuracy = st.session_state.planning_ai.train(training_data)
    st.session_state.training_accuracy = accuracy

# Sidebar
with st.sidebar:
    st.markdown("<h2 style='color: white; margin-bottom: 1.5rem;'>⚙️ Thông số quy hoạch</h2>", unsafe_allow_html=True)
    
    st.markdown("<div class='sidebar-section'>", unsafe_allow_html=True)
    st.subheader("📍 Vị trí")
    district = st.selectbox("Quận/Huyện", st.session_state.planning_ai.districts)
    distance_to_center = st.slider("Khoảng cách đến trung tâm (km)", 0, 50, 10)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='sidebar-section'>", unsafe_allow_html=True)
    st.subheader("👥 Dân số")
    population_density = st.slider("Mật độ dân số (người/km²)", 500, 15000, 5000)
    population_growth = st.slider("Tăng dân số (%/năm)", -2, 10, 3)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='sidebar-section'>", unsafe_allow_html=True)
    st.subheader("🚗 Giao thông & Hạ tầng")
    transport_access = st.slider("Tiếp cận giao thông (%)", 0, 100, 70)
    infrastructure_score = st.slider("Điểm hạ tầng", 0, 100, 60)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='sidebar-section'>", unsafe_allow_html=True)
    st.subheader("🏠 Nhu cầu phát triển")
    housing_demand = st.slider("Nhu cầu nhà ở (%)", 0, 100, 65)
    commercial_demand = st.slider("Nhu cầu thương mại (%)", 0, 100, 55)
    current_development = st.slider("Phát triển hiện tại (%)", 0, 100, 40)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='sidebar-section'>", unsafe_allow_html=True)
    st.subheader("💰 Kinh tế")
    land_price = st.slider("Giá đất (triệu/m²)", 10, 200, 50)
    environmental_score = st.slider("Điểm môi trường", 0, 100, 70)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("---")
    if st.button("🚀 PHÂN TÍCH QUY HOẠCH", type="primary", use_container_width=True):
        input_data = {
            'district': district,
            'population_density': population_density,
            'current_development': current_development,
            'transport_access': transport_access,
            'land_price': land_price,
            'distance_to_center': distance_to_center,
            'infrastructure_score': infrastructure_score,
            'environmental_score': environmental_score,
            'population_growth': population_growth,
            'housing_demand': housing_demand,
            'commercial_demand': commercial_demand
        }
        
        prediction = st.session_state.planning_ai.predict(input_data)
        recommendation = st.session_state.planning_ai.get_recommendation(prediction, input_data)
        
        st.session_state.prediction = prediction
        st.session_state.recommendation = recommendation
        st.session_state.input_data = input_data
        st.session_state.show_result = True

# Main content
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    if hasattr(st.session_state, 'show_result') and st.session_state.show_result:
        # Kết quả chính
        st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
        st.markdown("### 🎯 Kết quả phân tích quy hoạch")
        
        # Hiển thị điểm số với màu sắc
        score = st.session_state.prediction
        if score >= 80:
            color = "#4caf50"
        elif score >= 60:
            color = "#ff9800"
        elif score >= 40:
            color = "#ff5722"
        else:
            color = "#f44336"
        
        metric_col1, metric_col2, metric_col3 = st.columns(3)
        with metric_col2:
            st.metric(
                label="Điểm quy hoạch",
                value=f"{score:.1f}/100",
                delta=f"Độ chính xác mô hình: {st.session_state.training_accuracy:.2%}"
            )
        
        st.markdown(f"<h3 style='text-align: center; color: {color}; font-size: 1.5rem;'>{st.session_state.recommendation}</h3>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Chi tiết thông số
        with st.expander("📊 Chi tiết các yếu tố"):
            col_a, col_b = st.columns(2)
            
            with col_a:
                st.subheader("📍 Thông tin vị trí")
                st.write(f"**Quận/Huyện:** {st.session_state.input_data['district']}")
                st.write(f"**Khoảng cách trung tâm:** {st.session_state.input_data['distance_to_center']} km")
                st.write(f"**Giá đất:** {st.session_state.input_data['land_price']} triệu/m²")
                
                st.subheader("👥 Thông tin dân số")
                st.write(f"**Mật độ dân số:** {st.session_state.input_data['population_density']:,} người/km²")
                st.write(f"**Tăng dân số:** {st.session_state.input_data['population_growth']}%/năm")
            
            with col_b:
                st.subheader("🚗 Giao thông & Hạ tầng")
                st.write(f"**Tiếp cận giao thông:** {st.session_state.input_data['transport_access']}%")
                st.write(f"**Điểm hạ tầng:** {st.session_state.input_data['infrastructure_score']}/100")
                
                st.subheader("🏠 Nhu cầu phát triển")
                st.write(f"**Nhu cầu nhà ở:** {st.session_state.input_data['housing_demand']}%")
                st.write(f"**Nhu cầu thương mại:** {st.session_state.input_data['commercial_demand']}%")
                st.write(f"**Phát triển hiện tại:** {st.session_state.input_data['current_development']}%")
        
        # Biểu đồ radar
        with st.expander("📈 Biểu đồ phân tích"):
            categories = ['Dân số', 'Giao thông', 'Hạ tầng', 'Môi trường', 'Nhà ở', 'Thương mại']
            values = [
                st.session_state.input_data['population_density'] / 15000 * 100,
                st.session_state.input_data['transport_access'],
                st.session_state.input_data['infrastructure_score'],
                st.session_state.input_data['environmental_score'],
                st.session_state.input_data['housing_demand'],
                st.session_state.input_data['commercial_demand']
            ]
            
            fig = go.Figure(data=go.Scatterpolar(
                r=values,
                theta=categories,
                fill='toself',
                line_color='#1e3c72',
                fillcolor='rgba(30, 60, 114, 0.3)'
            ))
            
            fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 100]
                    )),
                showlegend=False,
                title="Phân tích các yếu tố quy hoạch"
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        st.balloons()
    else:
        st.markdown("<div class='info-box'>", unsafe_allow_html=True)
        st.info("👈 Nhập thông số quy hoạch ở sidebar và nhấn 'PHÂN TÍCH QUY HOẠCH' để bắt đầu")
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Hiển thị thông tin về hệ thống
        st.markdown("---")
        st.markdown("### 📋 Giới thiệu hệ thống")
        st.markdown("""
        **Hanoi Urban Planning AI** là hệ thống trí tuệ nhân tạo giúp:
        
        - 🎯 **Dự đoán tiềm năng phát triển** của các khu vực tại Hà Nội
        - 📊 **Phân tích đa yếu tố**: dân số, giao thông, hạ tầng, môi trường
        - 💡 **Đưa ra khuyến nghị** quy hoạch dựa trên dữ liệu khoa học
        - 🏙️ **Hỗ trợ ra quyết định** cho các dự án xây dựng và quy hoạch
        
        **Các yếu tố phân tích:**
        - Mật độ dân số và tăng trưởng
        - Hệ thống giao thông và hạ tầng
        - Giá đất và vị trí địa lý
        - Nhu cầu nhà ở và thương mại
        - Tác động môi trường
        """)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 1rem;'>
    <p>🏙️ Hanoi Urban Planning AI | Version 1.0 | Powered by Machine Learning</p>
    <p style='font-size: 0.9rem;'>Hệ thống hỗ trợ quy hoạch đô thị thông minh cho thành phố Hà Nội</p>
</div>
""", unsafe_allow_html=True)
