"""
Khung tham chiếu quy chuẩn quy hoạch xanh đô thị Việt Nam.
Căn cứ: Luật Quy hoạch 2024, QCVN môi trường, hướng dẫn đô thị xanh Bộ Xây dựng.
"""

PLANNING_STANDARDS = {
    "park_area_per_capita": {
        "id": "TC-01",
        "name": "Diện tích công viên cây xanh bình quân",
        "unit": "m²/người",
        "min": 7.0,
        "target": 10.0,
        "ideal": 15.0,
        "legal_ref": "Tiêu chí quy hoạch đô thị — mức tối thiểu 7 m²/người",
    },
    "green_coverage": {
        "id": "TC-02",
        "name": "Tỷ lệ che phủ cây xanh đô thị",
        "unit": "%",
        "min": 20.0,
        "target": 30.0,
        "ideal": 40.0,
        "legal_ref": "Định hướng đô thị xanh — tăng che phủ xanh lõi đô thị",
    },
    "aqi_good_days": {
        "id": "TC-03",
        "name": "Tỷ lệ ngày AQI tốt/khá (≤100)",
        "unit": "%",
        "min": 50.0,
        "target": 70.0,
        "ideal": 85.0,
        "legal_ref": "QCVN 05:2023/BTNMT — chất lượng không khí",
    },
    "pm25_annual": {
        "id": "TC-04",
        "name": "Nồng độ PM2.5 trung bình năm",
        "unit": "µg/m³",
        "min": None,
        "target": 25.0,
        "ideal": 15.0,
        "max": 50.0,
        "legal_ref": "WHO 2021 / QCVN — mục tiêu giảm ô nhiễm bụi mịn",
        "lower_is_better": True,
    },
    "green_transport_share": {
        "id": "TC-05",
        "name": "Tỷ trọng giao thông xanh (PTCC + xe đạp/đi bộ)",
        "unit": "%",
        "min": 25.0,
        "target": 40.0,
        "ideal": 55.0,
        "legal_ref": "Quy hoạch GTĐT xanh — giảm phát thải giao thông",
    },
    "stormwater_retention": {
        "id": "TC-06",
        "name": "Khả năng thoát nước / giữ nước bề mặt",
        "unit": "điểm",
        "min": 50.0,
        "target": 70.0,
        "ideal": 85.0,
        "legal_ref": "Quy hoạch chống ngập — thích ứng biến đổi khí hậu",
    },
    "tree_density": {
        "id": "TC-07",
        "name": "Mật độ cây xanh (cây/km đường)",
        "unit": "cây/km",
        "min": 80.0,
        "target": 120.0,
        "ideal": 180.0,
        "legal_ref": "Hướng dẫn trồng cây đô thị — tăng màn che nhiệt đảo",
    },
    "carbon_mitigation": {
        "id": "TC-08",
        "name": "Tiềm năng hấp thụ carbon đô thị",
        "unit": "điểm",
        "min": 40.0,
        "target": 65.0,
        "ideal": 80.0,
        "legal_ref": "Cam kết Net Zero đô thị — giảm phát thải KNK",
    },
}

# Mức ô nhiễm cơ sở theo quận Hà Nội (ước tính từ báo cáo môi trường đô thị)
DISTRICT_POLLUTION_BASELINE = {
    "Hoàn Kiếm": {"pm25": 48, "aqi": 145, "green_deficit": 0.85},
    "Hai Bà Trưng": {"pm25": 45, "aqi": 138, "green_deficit": 0.80},
    "Đống Đa": {"pm25": 46, "aqi": 140, "green_deficit": 0.82},
    "Ba Đình": {"pm25": 42, "aqi": 130, "green_deficit": 0.70},
    "Hoàng Mai": {"pm25": 52, "aqi": 155, "green_deficit": 0.90},
    "Thanh Xuân": {"pm25": 44, "aqi": 135, "green_deficit": 0.78},
    "Long Biên": {"pm25": 50, "aqi": 150, "green_deficit": 0.88},
    "Cầu Giấy": {"pm25": 40, "aqi": 125, "green_deficit": 0.65},
    "Tây Hồ": {"pm25": 35, "aqi": 110, "green_deficit": 0.45},
    "Nam Từ Liêm": {"pm25": 38, "aqi": 118, "green_deficit": 0.55},
    "Bắc Từ Liêm": {"pm25": 36, "aqi": 115, "green_deficit": 0.50},
    "Hà Đông": {"pm25": 41, "aqi": 128, "green_deficit": 0.68},
    "Sóc Sơn": {"pm25": 32, "aqi": 100, "green_deficit": 0.40},
    "Đông Anh": {"pm25": 34, "aqi": 105, "green_deficit": 0.42},
    "Gia Lâm": {"pm25": 37, "aqi": 112, "green_deficit": 0.48},
}
DEFAULT_POLLUTION = {"pm25": 42, "aqi": 130, "green_deficit": 0.75}

# ──────────────────────────────────────────────────────────────────────────────
# CÁC HẰNG SỐ VÀ HỆ SỐ SINH THÁI HỌC (ECO-SCIENCE COEFFICIENTS)
# ──────────────────────────────────────────────────────────────────────────────
# Lượng CO2 hấp thụ bình quân năm trên 1 ha che phủ cây xanh đô thị hoàn toàn (tấn CO2/ha/năm)
CARBON_ABSORPTION_FACTOR = 25.0

# Trữ lượng carbon tích lũy bình quân trên 1 ha che phủ cây xanh đô thị (tấn Carbon/ha)
CARBON_STORAGE_FACTOR = 120.0

# Lượng Oxy sinh ra bình quân năm trên 1 ha che phủ cây xanh đô thị hoàn toàn (tấn O2/ha/năm)
OXYGEN_PRODUCTION_FACTOR = 30.0

# Khả năng trữ/thấm nước mưa hiệu quả tăng thêm từ việc phủ xanh (m3 nước giữ lại/ha/năm cho mỗi 1% phủ xanh tăng thêm)
# Chênh lệch hệ số dòng chảy tràn giữa bê tông (0.90) và đất phủ cây xanh (0.15) với lượng mưa trung bình năm Hà Nội ~1600mm
RUNOFF_MITIGATION_FACTOR = 120.0  # m3/ha/năm cho mỗi % xanh

# Nhiệt lượng giảm bớt từ sự bốc thoát hơi nước của thực vật trên 1 ha che phủ xanh (MWh điện năng làm mát tương đương/ha/năm)
EVAPOTRANSPIRATION_COOLING_FACTOR = 753.6  # MWh/ha/năm cho 100% che phủ

# ──────────────────────────────────────────────────────────────────────────────
# DANH MỤC LOÀI CÂY ĐÔ THỊ HÀ NỘI & HIỆU SUẤT KHÍ HẬU (TREE SPECIES DATABASE)
# ──────────────────────────────────────────────────────────────────────────────
TREE_SPECIES = [
    {
        "name": "Sao Đen",
        "scientific_name": "Hopea odorata",
        "type": "Cây thân gỗ lớn, thường xanh",
        "carbon_capacity": "Rất cao",
        "dust_filtering": "Rất tốt (lá nhám, giữ bụi PM2.5 tốt)",
        "shade_area": "Rộng (tán hình tháp cao)",
        "wind_resistance": "Tốt (rễ cọc sâu, ít đổ gãy)",
        "optimal_site": "Vành đai xanh, trục giao thông hướng nắng",
        "unit_cost_million": 1.8,
        "desc": "Loài cây bản địa truyền thống của Hà Nội, thân thẳng tắp, chịu hạn tốt và có khả năng lọc bụi mịn ưu việt."
    },
    {
        "name": "Lim Xẹt (Muồng Kim Phượng)",
        "scientific_name": "Peltophorum pterocarpum",
        "type": "Cây thân gỗ trung bình",
        "carbon_capacity": "Cao",
        "dust_filtering": "Khá tốt (lá nhỏ kép lông chim)",
        "shade_area": "Rộng (tán tri tròn xòe rộng)",
        "wind_resistance": "Trung bình (cần cắt tỉa mùa bão)",
        "optimal_site": "Công viên túi, vỉa hè đường phố rộng",
        "unit_cost_million": 1.4,
        "desc": "Hoa vàng rực rỡ, tán dày tạo độ râm mát cực lớn giúp giảm bức xạ mặt trời trực tiếp xuống vỉa hè."
    },
    {
        "name": "Bàng Đài Loan",
        "scientific_name": "Terminalia mantaly",
        "type": "Cây thân gỗ nhỏ đến trung bình",
        "carbon_capacity": "Trung bình",
        "dust_filtering": "Trung bình (lá nhỏ rụng theo mùa)",
        "shade_area": "Vừa (tán phân tầng ngang đẹp mắt)",
        "wind_resistance": "Khá tốt",
        "optimal_site": "Khu đô thị mới, dải phân cách trục đường",
        "unit_cost_million": 1.1,
        "desc": "Kiến trúc tán phân tầng ngang độc đáo, tạo cảnh quan hiện đại và thoát nước bề mặt tốt."
    },
    {
        "name": "Lộc Vừng",
        "scientific_name": "Barringtonia acutangula",
        "type": "Cây gỗ nhỏ thường xanh",
        "carbon_capacity": "Trung bình",
        "dust_filtering": "Khá tốt (lá to, xum xuê)",
        "shade_area": "Trung bình (tán tròn dày)",
        "wind_resistance": "Rất tốt (chịu ngập úng tốt)",
        "optimal_site": "Ven hồ điều hòa, vùng đất trũng ngập nước",
        "unit_cost_million": 2.2,
        "desc": "Có khả năng sinh trưởng tuyệt vời ven nước, chịu được ngập úng mùa lũ Hà Nội và tạo cảnh quan thơ mộng."
    },
    {
        "name": "Xà Cừ",
        "scientific_name": "Khaya senegalensis",
        "type": "Cây thân gỗ đại thụ",
        "carbon_capacity": "Cực kỳ cao (lưu trữ carbon sinh khối lớn nhất)",
        "dust_filtering": "Tốt (tán lá rậm rạp)",
        "shade_area": "Rất rộng (tán vòm khổng lồ)",
        "wind_resistance": "Trung bình (dễ bật rễ nếu trồng vỉa hè hẹp)",
        "optimal_site": "Công viên lớn, vành đai sinh thái sông Hồng",
        "unit_cost_million": 2.5,
        "desc": "Lá phổi khổng lồ hấp thụ carbon vượt trội, tạo bóng râm mát lạnh nhưng đòi hỏi không gian đất sâu rộng để phát triển bộ rễ."
    }
]

# ──────────────────────────────────────────────────────────────────────────────
# ĐỊNH MỨC CHI PHÍ QUY HOẠCH XANH CẢI TẠO ĐÔ THỊ ƯỚC TÍNH (triệu VNĐ / ha)
# ──────────────────────────────────────────────────────────────────────────────
PLANNING_COST_ESTIMATES = {
    "green_coverage_increase_1pct_per_ha": 25.0,  # 25 triệu VNĐ/ha cho mỗi 1% xanh tăng thêm
    "concrete_reduction_1pct_per_ha": 85.0,       # 85 triệu VNĐ/ha cho mỗi 1% bê tông giảm bớt
    "traffic_reduction_1pct_per_ha": 45.0,        # 45 triệu VNĐ/ha cho mỗi 1% lưu lượng giao thông cắt giảm/phân luồng
}

