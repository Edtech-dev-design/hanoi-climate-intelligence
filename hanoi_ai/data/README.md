# Dữ liệu mở — zones.json

Chỉnh file `zones.json` hoặc dùng tab **Thêm / quản lý** trong app.

## Thêm vùng bằng Python

```python
from hanoi_ai import ZoneRegistry

reg = ZoneRegistry()
reg.add_zone({
    "id": "XX-MY-01",
    "name": "Tên vùng",
    "district": "Tây Hồ",
    "zone_type": "green_corridor",
    "green_coverage_pct": 25,
    "heat_risk": "trung bình",
    "area_ha": 40,
    "notes": "Mô tả",
    "development": {
        "priority": "mở rộng xanh",
        "allowed": ["cây ven đường"],
        "avoid": ["mái tôn"],
        "cooling": ["mái xanh"]
    }
})
```

## Loại vùng (`zone_type`)

| Mã | Ý nghĩa |
|----|---------|
| `green_anchor` | Vùng xanh lõi — bảo vệ |
| `green_corridor` | Hành lang xanh |
| `heat_hotspot` | Điểm nóng — phủ xanh khẩn |
| `development_cool` | Khu mới — xây theo quy tắc mát |
