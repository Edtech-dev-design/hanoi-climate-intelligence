"""
Specialized Climate Planning Optimizer Module (VNU Hanoi Hybrid Engine).
Combines high-performance Python mathematical optimization with C++ binding templates
for large-scale microclimate grid calculations.
"""

import numpy as np
from typing import Dict, Any, List, Tuple
from hanoi_ai.standards import PLANNING_STANDARDS, PLANNING_COST_ESTIMATES

# List of districts categorized by regional urban structure
CORE_DISTRICTS = ["Hoàn Kiếm", "Đống Đa", "Hai Bà Trưng", "Ba Đình", "Thanh Xuân", "Cầu Giấy"]
TRANSITION_DISTRICTS = ["Hoàng Mai", "Hà Đông", "Nam Từ Liêm", "Bắc Từ Liêm", "Tây Hồ", "Long Biên"]
SUBURBAN_DISTRICTS = ["Gia Lâm", "Đông Anh", "Sóc Sơn"]

class HanoiClimateOptimizer:
    """
    Python-based mathematical planning optimizer for Hanoi districts.
    Can be dynamically bound to the C++ shared library if compiled.
    """
    def __init__(self):
        self.cpp_available = False
        # Try loading compiled C++ module if exists (graceful degradation)
        try:
            import os
            # On Windows, register compiler and run directories in DLL search path
            if hasattr(os, "add_dll_directory"):
                msys_path = r"C:\msys64\ucrt64\bin"
                if os.path.exists(msys_path):
                    try:
                        os.add_dll_directory(msys_path)
                    except Exception:
                        pass
                try:
                    os.add_dll_directory(os.getcwd())
                except Exception:
                    pass
            import hanoi_climate_opt_cpp
            self.cpp_module = hanoi_climate_opt_cpp
            self.cpp_available = True
        except ImportError:
            self.cpp_module = None

    def get_zone_type(self, district: str) -> str:
        """Determines the zone type based on the district name."""
        if district in CORE_DISTRICTS:
            return "core"
        elif district in SUBURBAN_DISTRICTS:
            return "suburban"
        else:
            return "transition"

    def predict_metrics(self, green: float, concrete: float, density: float, traffic: float, water_dist: float) -> Tuple[float, float]:
        """Calculates PM2.5 and UHI using baseline brain math."""
        if self.cpp_available and self.cpp_module:
            p = self.cpp_module.DistrictParams(green, concrete, density, traffic, water_dist)
            return self.cpp_module.predict_climate_metrics(p)
            
        # Python implementation fallback
        pm25 = 35.0 - 0.48 * green + 0.001 * density + 0.16 * traffic + 0.09 * concrete + 0.15 * water_dist
        pm25 = max(5.0, min(100.0, pm25))
        
        uhi = 3.2 - 0.08 * green + 0.038 * concrete + 0.00005 * density + 0.015 * traffic - 0.08 * (15.0 - water_dist)
        uhi = max(0.1, min(6.5, uhi))
        return pm25, uhi

    def optimize_district_parameters(
        self, 
        district: str,
        base_green: float,
        base_concrete: float,
        base_density: float,
        base_traffic: float,
        base_water: float,
        target: str = "health"
    ) -> Dict[str, Any]:
        """
        Runs a regional multi-objective optimization to find optimal green, 
        concrete, and traffic levels. Calls the C++ engine if available, 
        otherwise falls back to the local Python regional optimizer.
        """
        zone_type = self.get_zone_type(district)
        
        # If C++ module is loaded, execute the fast C++ solver
        if self.cpp_available and self.cpp_module:
            try:
                res = self.cpp_module.optimize_district_regional(
                    zone_type,
                    target,
                    base_green,
                    base_concrete,
                    base_density,
                    base_traffic,
                    base_water
                )
                res["engine"] = "Động cơ C++ Hybrid (Pybind11 - Tốc độ cao)"
                res["zone_type"] = zone_type
                return res
            except Exception as e:
                print(f"Failed to call C++ optimizer function: {e}. Falling back to Python solver.")

        # Python Regional Fallback Implementation
        max_green = 55.0
        cost_multiplier_concrete = 1.0
        target_pm25 = 10.0
        target_uhi = 1.2
        
        if zone_type == "core":
            max_green = 40.0
            cost_multiplier_concrete = 2.0
            target_pm25 = 15.0
            target_uhi = 1.8
        elif zone_type == "suburban":
            max_green = 75.0
            cost_multiplier_concrete = 0.8
            target_pm25 = 5.0
            target_uhi = 0.5
            
        if target == "net_zero":
            target_pm25 = min(target_pm25, 8.0)
            target_uhi = min(target_uhi, 0.6)
            w_pm25, w_uhi, w_cost = 1.0, 15.0, 0.04
        elif target == "sponge_city":
            target_pm25 = min(target_pm25, 12.0)
            target_uhi = min(target_uhi, 1.0)
            w_pm25, w_uhi, w_cost = 0.6, 6.0, 0.08
        else: # Health-based
            w_pm25, w_uhi, w_cost = 2.0, 12.0, 0.06

        best_score = float('inf')
        best_config = {}

        # Search space boundaries
        green_range = np.arange(base_green, max_green + 0.1, 1.0)
        concrete_range = np.arange(10.0, base_concrete + 0.1, 1.0)
        traffic_range = np.arange(10.0, base_traffic + 0.1, 1.0)

        for g in green_range:
            for c in concrete_range:
                for t in traffic_range:
                    pm25, uhi = self.predict_metrics(g, c, base_density, t, base_water)
                    
                    # Calculate implementation costs in Billion VND
                    green_cost = max(0.0, g - base_green) * PLANNING_COST_ESTIMATES["green_coverage_increase_1pct_per_ha"] * 10.0 / 1000.0
                    concrete_cost = max(0.0, base_concrete - c) * PLANNING_COST_ESTIMATES["concrete_reduction_1pct_per_ha"] * cost_multiplier_concrete * 10.0 / 1000.0
                    traffic_cost = max(0.0, base_traffic - t) * PLANNING_COST_ESTIMATES["traffic_reduction_1pct_per_ha"] * 10.0 / 1000.0
                    total_cost = green_cost + concrete_cost + traffic_cost

                    # Objective evaluation function
                    score = (
                        w_pm25 * max(0.0, pm25 - target_pm25)**2 + 
                        w_uhi * max(0.0, uhi - target_uhi)**2 + 
                        w_cost * total_cost
                    )

                    if score < best_score:
                        best_score = score
                        best_config = {
                            "green": round(g, 1),
                            "concrete": round(c, 1),
                            "density": round(base_density, 0),
                            "traffic": round(t, 1),
                            "water_dist": round(base_water, 1),
                            "pm25": round(pm25, 1),
                            "uhi": round(uhi, 2),
                            "estimated_cost_billiard": round(total_cost, 2),
                            "pm25_reduction": round(base_density * 0.0001 + (base_concrete - c) * 0.1, 1),
                            "engine": "Động cơ Fallback Python (Đang tìm trình biên dịch)",
                            "zone_type": zone_type
                        }

        return best_config

    def generate_cpp_makefile_instructions(self) -> str:
        """Returns compiler instructions for pybind11 and visual studio / gcc."""
        return """# HƯỚNG DẪN BIÊN DỊCH C++ HYBRID (VNU CLIMATE OPTIMIZER ENGINE)
# Yêu cầu: Đã cài g++ (GCC) và thư viện pybind11 (pip install pybind11)

# Lệnh biên dịch trên Linux/macOS:
# g++ -O3 -shared -std=c++11 -fPIC $(python3 -m pybind11 --includes) hanoi_ai/optimizer.cpp -o hanoi_climate_opt_cpp.so

# Lệnh biên dịch trên Windows (sử dụng MinGW g++):
# g++ -O3 -shared -std=c++11 -I.venv/include -I/Python/include hanoi_ai/optimizer.cpp -o hanoi_climate_opt_cpp.pyd

# Lệnh biên dịch trên Windows (sử dụng MSVC qua Developer Command Prompt):
# cl /O2 /LD /std:c++11 /I.venv\\include hanoi_ai/optimizer.cpp /link /OUT:hanoi_climate_opt_cpp.pyd
"""
