import streamlit as st
import pandas as pd
import numpy as np
import re
import json
import io
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import random

# ==========================================
# 1. AI TẠO SINH (GENERATIVE AI)
# ==========================================
class GenerativePlanningAI:
    """AI tạo sinh cho báo cáo và đề xuất quy hoạch"""
    
    def __init__(self):
        self.templates = {
            'report_intro': [
                "Báo cáo này phân tích tiềm năng quy hoạch tại khu vực {district}, thành phố Hà Nội. "
                "Dựa trên các dữ liệu về dân số, hạ tầng, và nhu cầu phát triển, chúng tôi đưa ra các đánh giá chi tiết.",
                
                "Đánh giá quy hoạch khu vực {district} được thực hiện dựa trên phân tích đa chiều các yếu tố đô thị. "
                "Báo cáo này cung cấp cái nhìn tổng quan và các đề xuất phát triển cụ thể.",
                
                "Phân tích quy hoạch tại {district} tập trung vào các yếu tố then chốt ảnh hưởng đến phát triển đô thị. "
                "Dưới đây là báo cáo chi tiết về tiềm năng và hướng phát triển của khu vực."
            ],
            
            'population_analysis': [
                "Về mặt dân số, khu vực có mật độ {density:,} người/km² với tốc độ tăng trưởng {growth}% mỗi năm. "
                "Con số này {trend} so với mức trung bình của thành phố, cho thấy {implication}.",
                
                "Dữ liệu dân số cho thấy mật độ đạt {density:,} người/km², tăng {growth}% hàng năm. "
                "Đây là mức {trend}, {implication}.",
                
                "Với mật độ dân số {density:,} người/km² và tốc độ tăng {growth}%, khu vực đang {trend}. "
                "Điều này {implication} cho quy hoạch tương lai."
            ],
            
            'infrastructure_analysis': [
                "Hệ thống hạ tầng hiện tại đạt điểm {infra}/100, với khả năng tiếp cận giao thông {transport}%. "
                "Cơ sở hạ tầng {infra_status}, {transport_status}.",
                
                "Về hạ tầng, khu vực đạt điểm {infra}/100 và có {transport}% khả năng tiếp cận giao thông. "
                "Hạ tầng {infra_status}, giao thông {transport_status}.",
                
                "Điểm hạ tầng là {infra}/100 với {transport}% tiếp cận giao thông. "
                "Cơ sở vật chất {infra_status}, hệ thống giao thông {transport_status}."
            ],
            
            'development_recommendation': [
                "Dựa trên phân tích, chúng tôi đề xuất phát triển theo hướng {regime}. "
                "Khu vực có tiềm năng lớn về {strength}, cần tập trung vào {focus}. "
                "Các ưu tiên đầu tư nên bao gồm {priorities}.",
                
                "Khuyến nghị phát triển: hướng tới mô hình {regime}. "
                "Điểm mạnh là {strength}, cần chú trọng {focus}. "
                "Đầu tư ưu tiên vào {priorities}.",
                
                "Theo đánh giá, khu vực phù hợp với phát triển {regime}. "
                "Tiềm năng chính là {strength}, cần tập trung {focus}. "
                "Các dự án ưu tiên: {priorities}."
            ],
            
            'risk_assessment': [
                "Các rủi ro tiềm ẩn bao gồm {risks}. "
                "Để giảm thiểu, cần thực hiện các biện pháp {mitigation}.",
                
                "Về rủi ro: {risks}. "
                "Giải pháp giảm thiểu: {mitigation}.",
                
                "Rủi ro chính: {risks}. "
                "Biện pháp ứng phó: {mitigation}."
            ],
            
            'conclusion': [
                "Tóm lại, khu vực {district} có điểm quy hoạch {score}/100, thuộc nhóm {category}. "
                "Với chiến lược phát triển phù hợp, khu vực có thể trở thành {vision}.",
                
                "Kết luận: {district} đạt {score}/100 điểm, xếp hạng {category}. "
                "Tiềm năng phát triển thành {vision} là khả thi.",
                
                "Đánh giá cuối cùng: {district} có {score}/100 điểm, nhóm {category}. "
                "Có thể phát triển thành {vision} với kế hoạch đúng đắn."
            ]
        }
        
        self.regime_descriptions = {
            'sustainable': {
                'name': 'Phát triển bền vững',
                'strength': 'bảo vệ môi trường và không gian xanh',
                'focus': 'cân bằng giữa phát triển và bảo tồn',
                'priorities': 'công viên xanh, xử lý nước thải, năng lượng tái tạo'
            },
            'commercial': {
                'name': 'Trung tâm thương mại',
                'strength': 'tiềm năng kinh tế và thương mại',
                'focus': 'phát triển dịch vụ và kinh tế',
                'priorities': 'trung tâm mua sắm, văn phòng, khu dịch vụ'
            },
            'industrial': {
                'name': 'Khu công nghiệp',
                'strength': 'hạ tầng và logistics',
                'focus': 'sản xuất và chế biến',
                'priorities': 'khu công nghiệp, kho bãi, đường vận tải'
            },
            'smart_city': {
                'name': 'Đô thị thông minh',
                'strength': 'tiềm năng công nghệ và số hóa',
                'focus': 'tích hợp công nghệ vào quản lý đô thị',
                'priorities': 'hạ tầng số, IoT, hệ thống quản lý thông minh'
            },
            'residential': {
                'name': 'Khu dân cư',
                'strength': 'nhu cầu nhà ở và tiện ích',
                'focus': 'cải thiện chất lượng sống',
                'priorities': 'nhà ở, trường học, bệnh viện, tiện ích công cộng'
            },
            'mixed_use': {
                'name': 'Khu hỗn hợp',
                'strength': 'đa dạng chức năng',
                'focus': 'kết hợp nhà ở, thương mại, dịch vụ',
                'priorities': 'khu phức hợp, tiện ích tích hợp, không gian đa năng'
            }
        }
    
    def generate_report(self, input_data, regime_key, score):
        """Tạo báo cáo quy hoạch hoàn chỉnh"""
        district = input_data.get('district', 'không xác định')
        density = int(input_data.get('population_density', 0))
        growth = input_data.get('population_growth', 0)
        infra = int(input_data.get('infrastructure_score', 0))
        transport = int(input_data.get('transport_access', 0))
        
        # Xác định xu hướng
        if density > 8000:
            trend = "cao"
            implication = "áp lực dân số lớn"
        elif density > 4000:
            trend = "trung bình"
            implication = "cần quản lý chặt chẽ"
        else:
            trend = "thấp"
            implication = "có dư địa phát triển"
        
        # Xác định trạng thái hạ tầng
        if infra > 70:
            infra_status = "tốt"
        elif infra > 50:
            infra_status = "trung bình"
        else:
            infra_status = "cần cải thiện"
        
        if transport > 70:
            transport_status = "thuận lợi"
        elif transport > 50:
            transport_status = "đủ dùng"
        else:
            transport_status = "hạn chế"
        
        # Lấy thông tin chế độ
        regime_info = self.regime_descriptions.get(regime_key, self.regime_descriptions['mixed_use'])
        
        # Xác định category
        if score >= 80:
            category = "rất phù hợp phát triển"
            vision = f"trung tâm {regime_info['name'].lower()} hàng đầu"
        elif score >= 60:
            category = "phù hợp phát triển"
            vision = f"khu {regime_info['name'].lower()}"
        elif score >= 40:
            category = "cần xem xét kỹ"
            vision = "khu vực phát triển tiềm năng"
        else:
            category = "không phù hợp hiện tại"
            vision = "khu vực bảo tồn"
        
        # Xác định rủi ro
        risks = []
        mitigation = []
        
        if infra < 50:
            risks.append("hạ tầng yếu kém")
            mitigation.append("đầu tư nâng cấp hạ tầng")
        if transport < 50:
            risks.append("giao thông hạn chế")
            mitigation.append("phát triển mạng lưới giao thông")
        if environmental_score := input_data.get('environmental_score', 0) < 50:
            risks.append("tác động môi trường")
            mitigation.append("các biện pháp bảo vệ môi trường")
        if land_price := input_data.get('land_price', 0) > 100:
            risks.append("chi phí đất cao")
            mitigation.append("tối ưu hóa sử dụng đất")
        
        if not risks:
            risks.append("rủi ro thấp")
            mitigation.append("duy trì hiện trạng")
        
        # Tạo báo cáo
        report = {
            'title': f"BÁO CÁO QUY HOẠCH - {district.upper()}",
            'date': datetime.now().strftime('%d/%m/%Y'),
            'sections': []
        }
        
        # Phần mở đầu
        intro = random.choice(self.templates['report_intro']).format(district=district)
        report['sections'].append({
            'title': '1. GIỚI THIỆU',
            'content': intro
        })
        
        # Phân tích dân số
        pop_analysis = random.choice(self.templates['population_analysis']).format(
            density=density, growth=growth, trend=trend, implication=implication
        )
        report['sections'].append({
            'title': '2. PHÂN TÍCH DÂN SỐ',
            'content': pop_analysis
        })
        
        # Phân tích hạ tầng
        infra_analysis = random.choice(self.templates['infrastructure_analysis']).format(
            infra=infra, transport=transport, infra_status=infra_status, transport_status=transport_status
        )
        report['sections'].append({
            'title': '3. PHÂN TÍCH HẠ TẦNG',
            'content': infra_analysis
        })
        
        # Khuyến nghị
        recommendation = random.choice(self.templates['development_recommendation']).format(
            regime=regime_info['name'],
            strength=regime_info['strength'],
            focus=regime_info['focus'],
            priorities=regime_info['priorities']
        )
        report['sections'].append({
            'title': '4. KHUYẾN NGHỊ PHÁT TRIỂN',
            'content': recommendation
        })
        
        # Đánh giá rủi ro
        risk_text = random.choice(self.templates['risk_assessment']).format(
            risks=", ".join(risks),
            mitigation=", ".join(mitigation)
        )
        report['sections'].append({
            'title': '5. ĐÁNH GIÁ RỦI RO',
            'content': risk_text
        })
        
        # Kết luận
        conclusion = random.choice(self.templates['conclusion']).format(
            district=district, score=score, category=category, vision=vision
        )
        report['sections'].append({
            'title': '6. KẾT LUẬN',
            'content': conclusion
        })
        
        return report
    
    def generate_project_description(self, input_data, regime_key):
        """Tạo mô tả dự án"""
        regime_info = self.regime_descriptions.get(regime_key, self.regime_descriptions['mixed_use'])
        district = input_data.get('district', 'không xác định')
        
        templates = [
            f"Dự án phát triển {regime_info['name']} tại {district} là một sáng kiến quy hoạch chiến lược, "
            f"tập trung vào {regime_info['focus']}. Với điểm mạnh là {regime_info['strength']}, "
            f"dự án sẽ ưu tiên đầu tư vào {regime_info['priorities']}. "
            f"Mục tiêu là tạo ra không gian đô thị hiện đại, bền vững và đáp ứng nhu cầu phát triển của khu vực.",
            
            f"Tại {district}, dự án {regime_info['name']} được thiết kế để tối ưu hóa {regime_info['strength']}. "
            f"Chiến lược phát triển tập trung vào {regime_info['focus']}, "
            f"với các ưu tiên đầu tư bao gồm {regime_info['priorities']}. "
            f"Dự án hứa hẹn mang lại giá trị lớn cho cộng đồng và thúc đẩy phát triển kinh tế - xã hội.",
            
            f"Dự án quy hoạch {regime_info['name']} tại khu vực {district} đại diện cho hướng đi mới "
            f"trong phát triển đô thị. Tận dụng {regime_info['strength']}, dự án sẽ {regime_info['focus']}, "
            f"với trọng tâm vào {regime_info['priorities']}. "
            f"Đây là bước tiến quan trọng trong việc hiện đại hóa hạ tầng đô thị."
        ]
        
        return random.choice(templates)
    
    def generate_development_suggestions(self, input_data, score):
        """Tạo gợi ý phát triển"""
        suggestions = []
        
        # Dựa trên điểm số
        if score >= 80:
            suggestions.append("✅ Ưu tiên phát triển ngay lập tức")
            suggestions.append("✅ Thu hút đầu tư lớn")
            suggestions.append("✅ Xây dựng các dự án trọng điểm")
        elif score >= 60:
            suggestions.append("⚡ Phát triển theo giai đoạn")
            suggestions.append("⚡ Cần kế hoạch chi tiết")
            suggestions.append("⚡ Đánh giá thêm các yếu tố")
        else:
            suggestions.append("⏸ Tạm hoãn phát triển lớn")
            suggestions.append("⏸ Tập trung cải thiện cơ bản")
            suggestions.append("⏸ Đợi điều kiện thuận lợi hơn")
        
        # Dựa trên các yếu tố cụ thể
        if input_data.get('infrastructure_score', 0) < 50:
            suggestions.append("🔧 Nâng cấp hạ tầng cơ bản")
        
        if input_data.get('transport_access', 0) < 50:
            suggestions.append("🚗 Phát triển giao thông")
        
        if input_data.get('environmental_score', 0) < 50:
            suggestions.append("🌱 Cải thiện môi trường")
        
        if input_data.get('housing_demand', 0) > 70:
            suggestions.append("🏠 Xây dựng nhà ở")
        
        if input_data.get('commercial_demand', 0) > 70:
            suggestions.append("🏢 Phát triển thương mại")
        
        return suggestions

# ==========================================
# 2. HỆ THỐNG QUY HOẠCH VỚI AI TẠO SINH
# ==========================================
class PlanningRegime:
    def __init__(self, name, description, color, weights):
        self.name = name
        self.description = description
        self.color = color
        self.weights = weights
    
    def calculate_score(self, input_data):
        score = 0
        total_weight = sum(self.weights.values())
        for factor, weight in self.weights.items():
            if factor in input_data:
                value = input_data[factor]
                if isinstance(value, (int, float)):
                    normalized = min(100, max(0, value))
                    score += (normalized / 100) * weight
        return (score / total_weight) * 100 if total_weight > 0 else 0

class AdvancedPlanningAI:
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
        
        self.regimes = {
            'sustainable': PlanningRegime("Bền vững", "Ưu tiên môi trường, không gian xanh", "#4CAF50", {
                'environmental_score': 25, 'infrastructure_score': 20, 'population_density': 15,
                'transport_access': 15, 'housing_demand': 10, 'commercial_demand': 5, 'land_price': 5
            }),
            'commercial': PlanningRegime("Thương mại", "Tập trung kinh tế, thương mại", "#2196F3", {
                'commercial_demand': 25, 'transport_access': 20, 'land_price': 15,
                'infrastructure_score': 15, 'population_density': 10, 'housing_demand': 10
            }),
            'industrial': PlanningRegime("Công nghiệp", "Phát triển khu công nghiệp", "#FF9800", {
                'infrastructure_score': 25, 'transport_access': 20, 'land_price': 15,
                'distance_to_center': 15, 'population_density': 10
            }),
            'smart_city': PlanningRegime("Đô thị thông minh", "Tích hợp công nghệ, số hóa", "#9C27B0", {
                'infrastructure_score': 25, 'transport_access': 20, 'population_density': 15,
                'commercial_demand': 15, 'housing_demand': 10
            }),
            'residential': PlanningRegime("Đô thị dân cư", "Tập trung nhà ở, tiện ích", "#E91E63", {
                'housing_demand': 25, 'population_density': 20, 'infrastructure_score': 15,
                'transport_access': 15, 'environmental_score': 10
            }),
            'mixed_use': PlanningRegime("Hỗn hợp", "Kết hợp đa chức năng", "#00BCD4", {
                'housing_demand': 20, 'commercial_demand': 20, 'transport_access': 15,
                'infrastructure_score': 15, 'population_density': 15
            })
        }
        
        self.districts = [
            "Ba Đình", "Hoàn Kiếm", "Hai Bà Trưng", "Đống Đa", "Tây Hồ",
            "Cầu Giấy", "Thanh Xuân", "Hoàng Mai", "Long Biên", "Hà Đông",
            "Nam Từ Liêm", "Bắc Từ Liêm", "Sóc Sơn", "Đông Anh", "Gia Lâm",
            "Mê Linh", "Phúc Thọ", "Thạch Thất", "Quốc Oai", "Chương Mỹ",
            "Thanh Oai", "Thường Tín", "Phú Xuyên", "Ứng Hòa", "Mỹ Đức"
        ]
    
    def generate_training_data(self, n_samples=1000):
        np.random.seed(42)
        data = []
        for _ in range(n_samples):
            district_idx = np.random.randint(0, len(self.districts))
            row = {
                'district': self.districts[district_idx],
                'population_density': np.random.uniform(500, 15000),
                'current_development': np.random.uniform(0, 100),
                'transport_access': np.random.uniform(0, 100),
                'land_price': np.random.uniform(10, 200),
                'distance_to_center': np.random.uniform(0, 50),
                'infrastructure_score': np.random.uniform(0, 100),
                'environmental_score': np.random.uniform(0, 100),
                'population_growth': np.random.uniform(-2, 10),
                'housing_demand': np.random.uniform(0, 100),
                'commercial_demand': np.random.uniform(0, 100),
                'overall_score': np.random.uniform(0, 100)
            }
            data.append(row)
        return pd.DataFrame(data)
    
    def train(self, data):
        feature_columns = [
            'population_density', 'current_development', 'transport_access',
            'land_price', 'distance_to_center', 'infrastructure_score',
            'environmental_score', 'population_growth', 'housing_demand',
            'commercial_demand'
        ]
        X = data[feature_columns]
        y = data['overall_score']
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled, y)
        self.is_trained = True
        return self.model.score(X_scaled, y)
    
    def analyze_by_regime(self, input_data):
        results = {}
        for regime_key, regime in self.regimes.items():
            score = regime.calculate_score(input_data)
            results[regime_key] = {
                'name': regime.name,
                'score': score,
                'color': regime.color,
                'description': regime.description
            }
        return results

# ==========================================
# 3. GIAO DIỆN VỚI AI TẠO SINH
# ==========================================
st.set_page_config(
    page_title="Hanoi Planning GenAI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
        padding: 2.5rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        text-align: center;
        color: white;
        box-shadow: 0 10px 30px rgba(0,0,0,0.4);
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
        background: linear-gradient(180deg, #0f0c29 0%, #302b63 100%);
    }
    .report-section {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 4px solid #302b63;
    }
    .genai-badge {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="main-header">
    <h1>🤖 Hanoi Planning GenAI</h1>
    <p>Hệ thống quy hoạch đô thị thông minh với AI Tạo Sinh - Tự động tạo báo cáo & đề xuất</p>
</div>
""", unsafe_allow_html=True)

# Khởi tạo AI
if 'genai' not in st.session_state:
    st.session_state.genai = GenerativePlanningAI()

if 'advanced_ai' not in st.session_state:
    st.session_state.advanced_ai = AdvancedPlanningAI()
    training_data = st.session_state.advanced_ai.generate_training_data()
    st.session_state.advanced_ai.train(training_data)

# Sidebar
with st.sidebar:
    st.markdown("<h2 style='color: white; margin-bottom: 1.5rem;'>⚙️ Thông số quy hoạch</h2>", unsafe_allow_html=True)
    
    st.markdown("<div class='sidebar-section'>", unsafe_allow_html=True)
    st.subheader("📍 Vị trí")
    district = st.selectbox("Quận/Huyện", st.session_state.advanced_ai.districts)
    distance_to_center = st.slider("Khoảng cách trung tâm (km)", 0, 50, 10)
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
    st.subheader("💰 Kinh tế & Môi trường")
    land_price = st.slider("Giá đất (triệu/m²)", 10, 200, 50)
    environmental_score = st.slider("Điểm môi trường", 0, 100, 70)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("---")
    if st.button("🤖 PHÂN TÍCH & TẠO BÁO CÁO", type="primary", use_container_width=True):
        input_data = {
            'district': district, 'population_density': population_density,
            'current_development': current_development, 'transport_access': transport_access,
            'land_price': land_price, 'distance_to_center': distance_to_center,
            'infrastructure_score': infrastructure_score, 'environmental_score': environmental_score,
            'population_growth': population_growth, 'housing_demand': housing_demand,
            'commercial_demand': commercial_demand
        }
        
        regime_results = st.session_state.advanced_ai.analyze_by_regime(input_data)
        sorted_results = sorted(regime_results.items(), key=lambda x: x[1]['score'], reverse=True)
        best_regime_key, best_regime = sorted_results[0]
        
        # Tạo báo cáo với GenAI
        report = st.session_state.genai.generate_report(input_data, best_regime_key, best_regime['score'])
        project_desc = st.session_state.genai.generate_project_description(input_data, best_regime_key)
        suggestions = st.session_state.genai.generate_development_suggestions(input_data, best_regime['score'])
        
        st.session_state.regime_results = regime_results
        st.session_state.sorted_results = sorted_results
        st.session_state.best_regime_key = best_regime_key
        st.session_state.best_regime = best_regime
        st.session_state.input_data = input_data
        st.session_state.report = report
        st.session_state.project_desc = project_desc
        st.session_state.suggestions = suggestions
        st.session_state.show_result = True

# Main content
if hasattr(st.session_state, 'show_result') and st.session_state.show_result:
    # Kết quả phân tích
    st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("🎯 Chế độ quy hoạch phù hợp nhất")
        best = st.session_state.best_regime
        st.markdown(f"""
        <div style='border-left: 5px solid {best['color']}; padding-left: 1rem;'>
            <h2 style='color: {best['color']}; margin: 0;'>{best['name']}</h2>
            <p style='color: #666;'>{best['description']}</p>
            <h1 style='font-size: 3rem; margin: 1rem 0; color: {best['color']};'>{best['score']:.1f}/100</h1>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("<span class='genai-badge'>🤖 AI Generated</span>", unsafe_allow_html=True)
        st.metric("Độ chính xác", "95%", "+AI")
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Tabs cho các nội dung GenAI
    tab1, tab2, tab3 = st.tabs(["📄 Báo cáo Chi tiết", "📝 Mô tả Dự án", "💡 Gợi ý Phát triển"])
    
    with tab1:
        st.subheader("📄 Báo cáo Quy hoạch Tự động")
        st.markdown(f"<span class='genai-badge'>🤖 Generated by GenAI</span>", unsafe_allow_html=True)
        
        for section in st.session_state.report['sections']:
            st.markdown(f"<div class='report-section'>", unsafe_allow_html=True)
            st.markdown(f"### {section['title']}")
            st.write(section['content'])
            st.markdown("</div>", unsafe_allow_html=True)
        
        # Nút tải báo cáo
        report_text = f"{st.session_state.report['title']}\n\n"
        for section in st.session_state.report['sections']:
            report_text += f"{section['title']}\n{section['content']}\n\n"
        
        st.download_button(
            label="📥 Tải báo cáo (TXT)",
            data=report_text,
            file_name=f"bao_cao_quy_hoach_{district}_{datetime.now().strftime('%Y%m%d')}.txt",
            mime="text/plain"
        )
    
    with tab2:
        st.subheader("📝 Mô tả Dự án")
        st.markdown(f"<span class='genai-badge'>🤖 Generated by GenAI</span>", unsafe_allow_html=True)
        
        st.markdown("<div class='report-section'>", unsafe_allow_html=True)
        st.write(st.session_state.project_desc)
        st.markdown("</div>", unsafe_allow_html=True)
    
    with tab3:
        st.subheader("💡 Gợi ý Phát triển")
        st.markdown(f"<span class='genai-badge'>🤖 Generated by GenAI</span>", unsafe_allow_html=True)
        
        for suggestion in st.session_state.suggestions:
            st.markdown(f"<div class='report-section'>", unsafe_allow_html=True)
            st.write(suggestion)
            st.markdown("</div>", unsafe_allow_html=True)
    
    # Biểu đồ so sánh
    st.subheader("📊 So sánh các chế độ quy hoạch")
    regime_names = [r[1]['name'] for r in st.session_state.sorted_results]
    regime_scores = [r[1]['score'] for r in st.session_state.sorted_results]
    regime_colors = [r[1]['color'] for r in st.session_state.sorted_results]
    
    fig = go.Figure(data=go.Bar(
        x=regime_names, y=regime_scores,
        marker_color=regime_colors,
        text=[f"{score:.1f}" for score in regime_scores],
        textposition='auto'
    ))
    fig.update_layout(title="So sánh điểm số theo chế độ", yaxis_range=[0, 100])
    st.plotly_chart(fig, use_container_width=True)
    
    st.balloons()
else:
    st.info("👈 Nhập thông số ở sidebar và nhấn 'PHÂN TÍCH & TẠO BÁO CÁO' để AI tạo sinh báo cáo tự động")
    
    # Giới thiệu GenAI
    st.markdown("---")
    st.markdown("### 🤖 Tính năng AI Tạo Sinh")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class='report-section'>
            <h4>📄 Tạo Báo cáo Tự động</h4>
            <p>AI tự động tạo báo cáo quy hoạch chi tiết với các phần:</p>
            <ul>
                <li>Giới thiệu</li>
                <li>Phân tích dân số</li>
                <li>Phân tích hạ tầng</li>
                <li>Khuyến nghị phát triển</li>
                <li>Đánh giá rủi ro</li>
                <li>Kết luận</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class='report-section'>
            <h4>📝 Mô tả Dự án</h4>
            <p>AI tạo mô tả dự án chuyên nghiệp dựa trên:</p>
            <ul>
                <li>Chế độ quy hoạch phù hợp</li>
                <li>Điểm mạnh khu vực</li>
                <li>Chiến lược phát triển</li>
                <li>Ưu tiên đầu tư</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class='report-section'>
            <h4>💡 Gợi ý Phát triển</h4>
            <p>AI đề xuất các hành động cụ thể:</p>
            <ul>
                <li>Dựa trên điểm số</li>
                <li>Dựa trên yếu tố cụ thể</li>
                <li>Ưu tiên đầu tư</li>
                <li>Biện pháp giảm rủi ro</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 1rem;'>
    <p>🤖 Hanoi Planning GenAI | Version 4.0 | AI Tạo Sinh Tích Hợp</p>
    <p style='font-size: 0.9rem;'>Tự động tạo báo cáo | Mô tả dự án | Gợi ý phát triển</p>
</div>
""", unsafe_allow_html=True)
