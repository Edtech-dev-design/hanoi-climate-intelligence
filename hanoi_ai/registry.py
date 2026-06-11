"""
Mã mở tra cứu & quản lý vùng quy hoạch xanh Hà Nội.
Dữ liệu: hanoi_ai/data/zones.json — chỉnh file JSON hoặc dùng API bên dưới.
"""

import json
from copy import deepcopy
from pathlib import Path
from typing import Any

import pandas as pd

DATA_FILE = Path(__file__).parent / "data" / "zones.json"

ZONE_TYPES = {
    "green_anchor": "Vùng xanh lõi (bảo vệ)",
    "green_corridor": "Hành lang xanh",
    "heat_hotspot": "Điểm nóng (ưu tiên phủ xanh)",
    "development_cool": "Khu phát triển — phải xây mát",
}

HEAT_LEVELS = ["thấp", "trung bình", "cao", "rất cao"]


DISTRICT_COORDINATES = {
    "Hoàn Kiếm": (21.0285, 105.8542),
    "Ba Đình": (21.0360, 105.8285),
    "Đống Đa": (21.0180, 105.8290),
    "Hai Bà Trưng": (21.0125, 105.8480),
    "Tây Hồ": (21.0680, 105.8150),
    "Cầu Giấy": (21.0300, 105.7950),
    "Thanh Xuân": (21.0020, 105.8120),
    "Hoàng Mai": (20.9750, 105.8450),
    "Long Biên": (21.0350, 105.8900),
    "Hà Đông": (20.9700, 105.7750),
    "Nam Từ Liêm": (21.0150, 105.7650),
    "Bắc Từ Liêm": (21.0550, 105.7600),
    "Gia Lâm": (21.0100, 105.9400),
    "Đông Anh": (21.1350, 105.8400),
    "Sóc Sơn": (21.2580, 105.8150),
}


class ZoneRegistry:
    """Đọc / ghi / tra cứu vùng từ JSON."""

    def __init__(self, path: Path | None = None):
        self.path = path or DATA_FILE
        self._data = self._load()

    def _load(self) -> dict:
        with open(self.path, encoding="utf-8") as f:
            return json.load(f)

    def reload(self):
        self._data = self._load()

    def save(self):
        with open(self.path, encoding="utf-8", mode="w") as f:
            json.dump(self._data, f, ensure_ascii=False, indent=2)

    @property
    def zones(self) -> list[dict]:
        return self._data.get("zones", [])

    @property
    def districts(self) -> dict:
        return self._data.get("districts", {})

    def district_names(self) -> list[str]:
        return list(self.districts.keys())

    def get_zone(self, zone_id: str) -> dict | None:
        for z in self.zones:
            if z.get("id") == zone_id:
                return deepcopy(z)
        return None

    def search(
        self,
        district: str | None = None,
        zone_type: str | None = None,
        heat_risk: str | None = None,
        min_green: float | None = None,
        max_green: float | None = None,
        keyword: str | None = None,
    ) -> list[dict]:
        results = []
        kw = (keyword or "").lower().strip()
        for z in self.zones:
            if district and z.get("district") != district:
                continue
            if zone_type and z.get("zone_type") != zone_type:
                continue
            if heat_risk and z.get("heat_risk") != heat_risk:
                continue
            g = z.get("green_coverage_pct", 0)
            if min_green is not None and g < min_green:
                continue
            if max_green is not None and g > max_green:
                continue
            if kw:
                blob = f"{z.get('id','')} {z.get('name','')} {z.get('district','')} {z.get('notes','')}".lower()
                if kw not in blob:
                    continue
            results.append(deepcopy(z))
        return results

    def green_zones(self, min_green: float = 25) -> list[dict]:
        return self.search(min_green=min_green)

    def heat_hotspots(self) -> list[dict]:
        return [
            z for z in self.zones
            if z.get("heat_risk") in ("cao", "rất cao")
            or z.get("zone_type") == "heat_hotspot"
        ]

    def development_zones(self) -> list[dict]:
        return self.search(zone_type="development_cool") + self.search(zone_type="heat_hotspot")

    def add_zone(self, zone: dict) -> dict:
        required = ["id", "name", "district", "zone_type", "green_coverage_pct", "heat_risk"]
        for key in required:
            if key not in zone:
                raise ValueError(f"Thiếu trường bắt buộc: {key}")
        if self.get_zone(zone["id"]):
            raise ValueError(f"ID đã tồn tại: {zone['id']}")
        zone.setdefault("development", {
            "priority": "xây mát",
            "allowed": [],
            "avoid": [],
            "cooling": [],
        })
        zone.setdefault("notes", "")
        zone.setdefault("area_ha", 0)
        self._data["zones"].append(zone)
        self.save()
        return zone

    def update_zone(self, zone_id: str, updates: dict) -> dict | None:
        for i, z in enumerate(self._data["zones"]):
            if z.get("id") == zone_id:
                self._data["zones"][i] = {**z, **updates, "id": zone_id}
                self.save()
                return deepcopy(self._data["zones"][i])
        return None

    def delete_zone(self, zone_id: str) -> bool:
        before = len(self._data["zones"])
        self._data["zones"] = [z for z in self._data["zones"] if z.get("id") != zone_id]
        if len(self._data["zones"]) < before:
            self.save()
            return True
        return False

    def to_dataframe(self, zones: list[dict] | None = None) -> pd.DataFrame:
        rows = zones if zones is not None else self.zones
        df_rows = []
        for i, z in enumerate(rows):
            dist = z.get("district")
            coords = DISTRICT_COORDINATES.get(dist, (21.0285, 105.8542))
            # Tạo độ lệch nhỏ để tránh các nút đè lên nhau
            lat_offset = ((i * 17) % 31 - 15) * 0.0006
            lon_offset = ((i * 23) % 31 - 15) * 0.0006
            df_rows.append({
                "Mã": z.get("id"),
                "Tên vùng": z.get("name"),
                "Quận": dist,
                "Loại": ZONE_TYPES.get(z.get("zone_type"), z.get("zone_type")),
                "Cây xanh (%)": z.get("green_coverage_pct"),
                "Nhiệt đảo": z.get("heat_risk"),
                "Diện tích (ha)": z.get("area_ha"),
                "Vĩ độ": coords[0] + lat_offset,
                "Kinh độ": coords[1] + lon_offset,
            })
        return pd.DataFrame(df_rows)

    def development_guide(self, zone: dict) -> dict:
        """Hướng dẫn xây dựng chống nóng cho một vùng."""
        dev = zone.get("development", {})
        heat = zone.get("heat_risk", "cao")
        green = zone.get("green_coverage_pct", 0)
        rules = []

        if heat in ("cao", "rất cao"):
            rules.append("Ưu tiên giảm nhiệt trước khi tăng mật độ xây dựng.")
        if green < 20:
            rules.append(f"Cần tăng che phủ từ {green}% lên ít nhất 25–30% cây xanh.")
        if green >= 25:
            rules.append("Giữ và bảo vệ cây hiện có — không cắt giảm để xây thêm.")

        rules.append("Ưu tiên mái xanh / sơn phản quang thay mái tôn.")
        rules.append("Mặt đường màu sáng, có cây 2 hàng ven đường chính.")
        rules.append("Hạn chế bãi đỗ và sân bê tông trên mặt — dùng thoáng thấm.")

        return {
            "priority": dev.get("priority", "—"),
            "allowed": dev.get("allowed", []),
            "avoid": dev.get("avoid", []),
            "cooling": dev.get("cooling", []),
            "general_rules": rules,
        }
