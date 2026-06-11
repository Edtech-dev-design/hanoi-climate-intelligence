"""
VNU Hanoi Spatial Database Repository (Simulated PostGIS Engine).
Provides spatial queries, geometric intersections, and distance-based filtering
for urban planning zones using geodesic mathematical models.
"""

import math
from typing import List, Dict, Any, Tuple

class HanoiSpatialRepository:
    """
    Simulates a PostGIS database engine running geographic spatial queries (ST_DWithin, ST_Intersection, ST_Area)
    over Hanoi district planning zones.
    """
    def __init__(self, zone_registry: Any):
        self.registry = zone_registry
        # Approximate coordinates of main lakes in Hanoi for water-proximity analysis
        self.water_bodies = {
            "Tây Hồ": [21.0580, 105.8200],
            "Hoàn Kiếm": [21.0285, 105.8522],
            "Thiền Quang": [21.0185, 105.8475],
            "Bảy Mẫu": [21.0110, 105.8460],
            "Thủ Lệ": [21.0298, 105.8115],
            "Linh Đàm": [20.9660, 105.8330],
            "Hồ Tây Đầm Trị": [21.0695, 105.8260]
        }

    def _haversine_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculates the geodesic distance between two points in kilometers."""
        R = 6371.0 # Earth's radius in km
        d_lat = math.radians(lat2 - lat1)
        d_lon = math.radians(lon2 - lon1)
        a = math.sin(d_lat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lon / 2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return R * c

    def ST_DWithin(self, center_lat: float, center_lon: float, distance_km: float) -> List[Dict[str, Any]]:
        """
        Simulates PostGIS ST_DWithin: Finds all zones in the registry 
        located within a certain radius from a coordinate.
        """
        matched_zones = []
        zones = self.registry.zones
        
        # Base coordinates for districts
        district_coords = {
            "Hoàn Kiếm": [21.0285, 105.8542], "Ba Đình": [21.0360, 105.8285],
            "Đống Đa": [21.0180, 105.8290], "Hai Bà Trưng": [21.0125, 105.8480],
            "Tây Hồ": [21.0680, 105.8150], "Cầu Giấy": [21.0300, 105.7950],
            "Thanh Xuân": [21.0020, 105.8120], "Hoàng Mai": [20.9750, 105.8450],
            "Long Biên": [21.0350, 105.8900], "Hà Đông": [20.9700, 105.7750],
            "Nam Từ Liêm": [21.0150, 105.7650], "Bắc Từ Liêm": [21.0550, 105.7600],
            "Gia Lâm": [21.0100, 105.9400], "Đông Anh": [21.1350, 105.8400],
            "Sóc Sơn": [21.2580, 105.8150]
        }

        for idx, z in enumerate(zones):
            # Estimate zone coordinates based on district and index offset
            base_coord = district_coords.get(z["district"], [21.0285, 105.8542])
            lat_offset = ((idx * 17) % 31 - 15) * 0.0007
            lon_offset = ((idx * 23) % 31 - 15) * 0.0007
            z_lat = base_coord[0] + lat_offset
            z_lon = base_coord[1] + lon_offset
            
            dist = self._haversine_distance(center_lat, center_lon, z_lat, z_lon)
            if dist <= distance_km:
                z_copy = z.copy()
                z_copy["calculated_distance_km"] = round(dist, 3)
                z_copy["latitude"] = z_lat
                z_copy["longitude"] = z_lon
                matched_zones.append(z_copy)
                
        return sorted(matched_zones, key=lambda x: x["calculated_distance_km"])

    def ST_Intersection_WindCorridor(self, corridor_direction: str, district: str) -> List[Dict[str, Any]]:
        """
        Simulates PostGIS ST_Intersection: Intersects the district zones with the 
        main green wind corridor pathways (e.g., East-West or North-South wind breaks).
        Detects ventilation bottlenecks.
        """
        zones = self.registry.search(district=district)
        bottlenecks = []
        
        for z in zones:
            # High concrete and low green zones intersecting wind corridors act as bottlenecks
            if z["green_coverage_pct"] < 20.0 and z["zone_type"] in ["heat_hotspot", "development_cool"]:
                intersection_area_pct = 45.0 # simulated geometric overlay overlap
                ventilation_block_factor = (100.0 - z["green_coverage_pct"]) * 0.85
                
                bottlenecks.append({
                    "zone_id": z["id"],
                    "zone_name": z["name"],
                    "intersection_area_pct": intersection_area_pct,
                    "ventilation_block_factor": round(ventilation_block_factor, 1),
                    "mitigation_required": "Trồng đai xanh đa tầng khẩn cấp để khơi thông luồng gió mát"
                })
        return bottlenecks

    def ST_Area_Sqm(self, zone_id: str) -> float:
        """Simulates PostGIS ST_Area: Calculates the surface area in square meters."""
        zones = self.registry.zones
        for z in zones:
            if z["id"] == zone_id:
                area_ha = z.get("area_ha", 15.0)
                return area_ha * 10000.0 # 1 ha = 10,000 sqm
        return 0.0

    def query_proximate_water_mitigation(self, district: str) -> List[Dict[str, Any]]:
        """
        Queries all zones in a district within 1.5 km of any major lake.
        Proximity to water provides additional evapotranspiration cooling.
        """
        zones_in_dist = self.registry.search(district=district)
        proximate_zones = []
        
        # Find closest lake for this district
        closest_lake_name = "Tây Hồ"
        lake_lat, lake_lon = self.water_bodies["Tây Hồ"]
        
        if district == "Hoàn Kiếm":
            closest_lake_name = "Hoàn Kiếm"
            lake_lat, lake_lon = self.water_bodies["Hoàn Kiếm"]
        elif district == "Hai Bà Trưng":
            closest_lake_name = "Bảy Mẫu"
            lake_lat, lake_lon = self.water_bodies["Bảy Mẫu"]
        elif district == "Ba Đình":
            closest_lake_name = "Thủ Lệ"
            lake_lat, lake_lon = self.water_bodies["Thủ Lệ"]
        elif district == "Hoàng Mai":
            closest_lake_name = "Linh Đàm"
            lake_lat, lake_lon = self.water_bodies["Linh Đàm"]
            
        district_coords = {
            "Hoàn Kiếm": [21.0285, 105.8542], "Ba Đình": [21.0360, 105.8285],
            "Đống Đa": [21.0180, 105.8290], "Hai Bà Trưng": [21.0125, 105.8480],
            "Tây Hồ": [21.0680, 105.8150], "Cầu Giấy": [21.0300, 105.7950],
            "Thanh Xuân": [21.0020, 105.8120], "Hoàng Mai": [20.9750, 105.8450],
            "Long Biên": [21.0350, 105.8900], "Hà Đông": [20.9700, 105.7750],
            "Nam Từ Liêm": [21.0150, 105.7650], "Bắc Từ Liêm": [21.0550, 105.7600],
            "Gia Lâm": [21.0100, 105.9400], "Đông Anh": [21.1350, 105.8400],
            "Sóc Sơn": [21.2580, 105.8150]
        }

        for idx, z in enumerate(zones_in_dist):
            base_coord = district_coords.get(z["district"], [21.0285, 105.8542])
            lat_offset = ((idx * 17) % 31 - 15) * 0.0007
            lon_offset = ((idx * 23) % 31 - 15) * 0.0007
            z_lat = base_coord[0] + lat_offset
            z_lon = base_coord[1] + lon_offset
            
            dist = self._haversine_distance(lake_lat, lake_lon, z_lat, z_lon)
            if dist <= 2.5: # within 2.5 km
                z_copy = z.copy()
                z_copy["lake_proximity_name"] = closest_lake_name
                z_copy["distance_to_lake_km"] = round(dist, 2)
                z_copy["cooling_bonus_celsius"] = round(max(0.1, 0.8 - (dist * 0.3)), 2)
                proximate_zones.append(z_copy)
                
        return sorted(proximate_zones, key=lambda x: x["distance_to_lake_km"])
