"""Đánh giá nhanh theo quận — dùng dữ liệu từ registry."""

from dataclasses import dataclass

import pandas as pd

from hanoi_ai.registry import ZoneRegistry
from hanoi_ai.standards import PLANNING_STANDARDS

HANOI_CITY_TARGETS = {
    "green_coverage_pct": 30,
    "park_area_per_capita": 7,
    "pm25": 25,
}

CRITERIA = [
    ("green_coverage_pct", "green_coverage", "Tỷ lệ cây xanh", "%", False),
    ("pm25", "pm25_annual", "PM2.5", "µg/m³", True),
]


def _clamp(v, lo=0, hi=100):
    return max(lo, min(hi, v))


def _score_value(value, std_key, lower_is_better=False):
    std = PLANNING_STANDARDS[std_key]
    if lower_is_better:
        cap, ideal = std.get("max", 50), std["ideal"]
        if value <= ideal:
            return 100
        if value >= cap:
            return 0
        return _clamp(100 * (cap - value) / (cap - ideal))
    minimum, target, ideal = std["min"], std["target"], std["ideal"]
    if value >= ideal:
        return 100
    if value <= minimum:
        return 0
    if value >= target:
        return 70 + 30 * (value - target) / (ideal - target)
    return 70 * (value - minimum) / (target - minimum)


@dataclass
class CriterionResult:
    name: str
    value: float
    unit: str
    score: float
    target: float
    status: str


class HanoiGreenAssessor:
    def __init__(self, registry: ZoneRegistry | None = None):
        self.registry = registry or ZoneRegistry()

    @property
    def districts(self) -> list[str]:
        return self.registry.district_names()

    def profile(self, district: str) -> dict:
        d = self.registry.districts.get(district, {})
        zones = self.registry.search(district=district)
        avg_green = sum(z["green_coverage_pct"] for z in zones) / len(zones) if zones else d.get("green_coverage_pct", 15)
        return {
            "district": district,
            "green_coverage_pct": d.get("green_coverage_pct", avg_green),
            "park_area_per_capita": d.get("park_area_per_capita", 4),
            "pm25": d.get("pm25", 42),
            "heat_risk": d.get("heat_risk", "cao"),
        }

    def assess_district(self, district: str) -> dict:
        p = self.profile(district)
        criteria = []
        for field, std_key, label, unit, lb in CRITERIA:
            val = float(p.get(field, 0))
            sc = _score_value(val, std_key, lb)
            std = PLANNING_STANDARDS[std_key]
            criteria.append(CriterionResult(label, val, unit, round(sc, 1), std["target"],
                                          "Đạt" if sc >= 70 else "Gần đạt" if sc >= 45 else "Chưa đạt"))
        overall = sum(c.score for c in criteria) / len(criteria)
        ranks = self._rank_districts()
        rank = ranks.get(district, 99)
        return {
            "district": district,
            "overall_score": round(overall, 1),
            "city_rank": rank,
            "city_total": len(ranks),
            "heat_risk": p.get("heat_risk"),
            "criteria": criteria,
            "zone_count": len(self.registry.search(district=district)),
        }

    def _rank_districts(self) -> dict:
        scores = {}
        for d in self.districts:
            scores[d] = self.assess_district(d)["overall_score"]
        ordered = sorted(scores, key=scores.get, reverse=True)
        return {d: i + 1 for i, d in enumerate(ordered)}

    def rank_all_districts(self) -> pd.DataFrame:
        rows = []
        for d in self.districts:
            p = self.profile(d)
            r = self.assess_district(d)
            rows.append({
                "Quận": d, "Điểm": r["overall_score"],
                "Cây xanh (%)": p["green_coverage_pct"],
                "PM2.5": p["pm25"], "Nhiệt đảo": p["heat_risk"],
                "Số vùng tra cứu": r["zone_count"],
            })
        return pd.DataFrame(rows).sort_values("Điểm", ascending=False).reset_index(drop=True)
