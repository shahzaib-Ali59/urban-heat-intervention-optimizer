"""
Urban Heat Intervention Optimizer - Phoenix, AZ
Builds the final validated dataset + intervention cost/benefit model,
and exports it as JSON for the interactive demo.

Data provenance:
- tcm_mean, persist_mean: OBSERVED (FortyGuard Temperature API, Aug 20-21 2026)
- elevation_m: OBSERVED (FortyGuard Environmental Parameters API)
- building_pct, green_pct, road_pct: DERIVED (OpenStreetMap footprints, computed offline)
- tcm_demeaned (heat anomaly): DERIVED (day-of-collection mean subtracted, to control
  for the fact that Aug 20 and Aug 21 were different-intensity heat days)
- Greening intervention benefit: MODELED (from our own validated LOOCV regression,
  R^2=0.608, n=29: coefficient on green_pct = -0.00442 C per 1% cover)
- Cool roof / shade structure benefit: ASSUMED (order-of-magnitude estimates from
  general urban heat mitigation literature; NOT derived from our own regression,
  since building_pct/road_pct showed unstable correlations in our data)
- All costs: ASSUMED (illustrative unit costs; real costs would come from municipal
  procurement data, out of scope for this pilot)
"""

import json

# ---- Final validated dataset (n=29, from FortyGuard API + OSM, collected across the project) ----
raw_data = [
    {"location": "Downtown Core", "day": "Aug20", "tcm_mean": 34.902, "persist_mean": 16.75, "building_pct": 21.617047, "green_pct": 4.090143, "road_pct": 37.194979, "elevation_m": 344.0, "lat": 33.4484, "lon": -112.0740},
    {"location": "Encanto Park", "day": "Aug20", "tcm_mean": 34.956, "persist_mean": 16.00, "building_pct": 9.108801, "green_pct": 43.224818, "road_pct": 25.282051, "elevation_m": 333.0, "lat": 33.4720, "lon": -112.0885},
    {"location": "South Mountain", "day": "Aug20", "tcm_mean": 34.579, "persist_mean": 17.15, "building_pct": 11.559088, "green_pct": 0.069000, "road_pct": 22.713063, "elevation_m": 354.0, "lat": 33.3800, "lon": -112.0700},
    {"location": "Arcadia", "day": "Aug20", "tcm_mean": 34.515, "persist_mean": 16.00, "building_pct": 22.160745, "green_pct": 0.884785, "road_pct": 27.087976, "elevation_m": 376.0, "lat": 33.5000, "lon": -111.9950},
    {"location": "Sky Harbor", "day": "Aug20", "tcm_mean": 34.768, "persist_mean": 16.94, "building_pct": 7.815095, "green_pct": 7.405763, "road_pct": 12.705712, "elevation_m": 343.0, "lat": 33.4340, "lon": -112.0080},
    {"location": "Camelback East", "day": "Aug20", "tcm_mean": 34.839, "persist_mean": 16.04, "building_pct": 22.281792, "green_pct": 0.000000, "road_pct": 29.580831, "elevation_m": 355.0, "lat": 33.5090, "lon": -112.0350},
    {"location": "Maryvale", "day": "Aug20", "tcm_mean": 34.924, "persist_mean": 16.17, "building_pct": 22.155453, "green_pct": 0.010862, "road_pct": 21.359237, "elevation_m": 332.0, "lat": 33.4770, "lon": -112.1670},
    {"location": "Papago Park", "day": "Aug20", "tcm_mean": 34.007, "persist_mean": 16.00, "building_pct": 1.121347, "green_pct": 98.896758, "road_pct": 18.825543, "elevation_m": 394.0, "lat": 33.4610, "lon": -111.9470},
    {"location": "Ahwatukee", "day": "Aug20", "tcm_mean": 34.77, "persist_mean": 18.00, "building_pct": 21.7, "green_pct": 0.0, "road_pct": 11.1, "elevation_m": 388.0, "lat": 33.3400, "lon": -111.9800},
    {"location": "Laveen", "day": "Aug20", "tcm_mean": 34.70, "persist_mean": 16.70, "building_pct": 17.8, "green_pct": 2.8, "road_pct": 14.5, "elevation_m": 309.0, "lat": 33.3890, "lon": -112.1680},
    {"location": "Sunnyslope", "day": "Aug20", "tcm_mean": 34.66, "persist_mean": 17.00, "building_pct": 22.2, "green_pct": 0.3, "road_pct": 23.7, "elevation_m": 376.0, "lat": 33.5580, "lon": -112.0730},
    {"location": "Deer Valley", "day": "Aug20", "tcm_mean": 34.30, "persist_mean": 17.00, "building_pct": 7.8, "green_pct": 0.0, "road_pct": 8.6, "elevation_m": 445.0, "lat": 33.6800, "lon": -112.0730},
    {"location": "Glendale", "day": "Aug20", "tcm_mean": 34.60, "persist_mean": 16.00, "building_pct": 16.7, "green_pct": 1.9, "road_pct": 24.7, "elevation_m": 350.0, "lat": 33.5387, "lon": -112.1859},
    {"location": "Peoria", "day": "Aug20", "tcm_mean": 35.01, "persist_mean": 16.00, "building_pct": 13.0, "green_pct": 1.4, "road_pct": 30.9, "elevation_m": 348.0, "lat": 33.5806, "lon": -112.2374},
    {"location": "Chandler", "day": "Aug20", "tcm_mean": 35.13, "persist_mean": 16.00, "building_pct": 18.8, "green_pct": 5.0, "road_pct": 34.0, "elevation_m": 370.0, "lat": 33.3062, "lon": -111.8413},
    {"location": "Mesa", "day": "Aug20", "tcm_mean": 34.85, "persist_mean": 18.00, "building_pct": 22.7, "green_pct": 2.0, "road_pct": 33.4, "elevation_m": 379.0, "lat": 33.4152, "lon": -111.8315},
    {"location": "Tempe/ASU", "day": "Aug20", "tcm_mean": 34.14, "persist_mean": 16.22, "building_pct": 22.7, "green_pct": 6.2, "road_pct": 33.2, "elevation_m": 360.0, "lat": 33.4242, "lon": -111.9281},
    {"location": "Scottsdale Old Town", "day": "Aug20", "tcm_mean": 33.93, "persist_mean": 16.00, "building_pct": 26.6, "green_pct": 7.2, "road_pct": 46.9, "elevation_m": 387.0, "lat": 33.4942, "lon": -111.9261},
    {"location": "West Valley Industrial", "day": "Aug20", "tcm_mean": 34.80, "persist_mean": 17.00, "building_pct": 12.9, "green_pct": 2.2, "road_pct": 11.2, "elevation_m": 311.0, "lat": 33.4550, "lon": -112.2450},
    {"location": "Cave Creek", "day": "Aug21", "tcm_mean": 35.53, "persist_mean": 21.44, "building_pct": 7.8, "green_pct": 5.2, "road_pct": 12.7, "elevation_m": 653.0, "lat": 33.8333, "lon": -111.9500},
    {"location": "Fountain Hills", "day": "Aug21", "tcm_mean": 37.11, "persist_mean": 24.00, "building_pct": 2.0, "green_pct": 0.4, "road_pct": 14.5, "elevation_m": 490.0, "lat": 33.6117, "lon": -111.7175},
    {"location": "Litchfield Park", "day": "Aug21", "tcm_mean": 37.89, "persist_mean": 24.00, "building_pct": 17.2, "green_pct": 6.9, "road_pct": 25.9, "elevation_m": 315.0, "lat": 33.4928, "lon": -112.3585},
    {"location": "Tolleson", "day": "Aug21", "tcm_mean": 37.75, "persist_mean": 24.00, "building_pct": 16.8, "green_pct": 0.8, "road_pct": 19.0, "elevation_m": 310.0, "lat": 33.4500, "lon": -112.2589},
    {"location": "Avondale", "day": "Aug21", "tcm_mean": 37.73, "persist_mean": 24.00, "building_pct": 17.4, "green_pct": 1.5, "road_pct": 21.7, "elevation_m": 297.0, "lat": 33.4356, "lon": -112.3496},
    {"location": "Goodyear", "day": "Aug21", "tcm_mean": 37.68, "persist_mean": 24.00, "building_pct": 20.8, "green_pct": 0.5, "road_pct": 23.6, "elevation_m": 295.0, "lat": 33.4353, "lon": -112.3576},
    {"location": "Paradise Valley", "day": "Aug21", "tcm_mean": 37.35, "persist_mean": 24.00, "building_pct": 9.8, "green_pct": 1.3, "road_pct": 15.0, "elevation_m": 414.0, "lat": 33.5312, "lon": -111.9647},
    {"location": "Guadalupe", "day": "Aug21", "tcm_mean": 37.76, "persist_mean": 24.00, "building_pct": 15.8, "green_pct": 2.9, "road_pct": 32.2, "elevation_m": 373.0, "lat": 33.3706, "lon": -111.9578},
    {"location": "Anthem", "day": "Aug21", "tcm_mean": 36.62, "persist_mean": 24.00, "building_pct": 11.0, "green_pct": 2.7, "road_pct": 15.3, "elevation_m": 565.0, "lat": 33.8656, "lon": -112.1503},
    {"location": "Gilbert", "day": "Aug21", "tcm_mean": 36.98, "persist_mean": 24.00, "building_pct": 16.8, "green_pct": 4.5, "road_pct": 25.6, "elevation_m": 377.0, "lat": 33.3528, "lon": -111.7890},
]

# ---- Compute day-demeaned heat anomaly (controls for the two collection days having different overall intensity) ----
by_day = {}
for row in raw_data:
    by_day.setdefault(row["day"], []).append(row["tcm_mean"])
day_means = {d: sum(v) / len(v) for d, v in by_day.items()}

for row in raw_data:
    row["tcm_anomaly"] = round(row["tcm_mean"] - day_means[row["day"]], 3)
    # Flag persistence data quality: Aug21 was saturated at/near the 24h ceiling
    row["persist_reliable"] = (row["day"] == "Aug20")

# ---- Validated model coefficients (from LOOCV, n=29, R^2=0.608, MAE=0.250C) ----
GREEN_COEF = -0.00442   # C per 1 percentage-point of green cover (MODELED, from our regression)
ELEV_COEF = -0.00540    # C per meter of elevation (MODELED, not actionable - can't change terrain)

# ---- Intervention definitions ----
# Each location gets a candidate project for each intervention type; optimizer picks
# the best combination of (location, intervention) pairs within budget.

def greening_benefit_cost(row):
    """Trees + pocket green space. Benefit is MODELED from our own regression."""
    achievable_increase = min(15.0, 100.0 - row["green_pct"])  # documented assumption: max +15pp per project
    benefit_c = round(abs(GREEN_COEF) * achievable_increase, 4)  # MODELED
    cost = round(20000 * achievable_increase, -2)  # ASSUMED: $20k per percentage-point of cover added
    return benefit_c, cost

def cool_roof_benefit_cost(row):
    """Reflective/cool roofs. Benefit is ASSUMED from general literature (order-of-magnitude),
    scaled by how much building coverage exists (more roofs = more opportunity).
    Calibrated to the SAME order of magnitude as our modeled greening effect (~0.02-0.07C),
    so the optimizer picks a winner based on each location's actual profile, not because
    one intervention's assumed numbers are globally larger than another's."""
    benefit_c = round(0.0015 * row["building_pct"], 4)  # ASSUMED
    cost = round(80000 + 2000 * row["building_pct"], -2)  # ASSUMED
    return benefit_c, cost

def shade_structure_benefit_cost(row):
    """Shade structures over pavement/walkways. Benefit is ASSUMED, scaled by road/pavement coverage.
    Same calibration principle as cool roofs above."""
    benefit_c = round(0.0012 * row["road_pct"], 4)  # ASSUMED
    cost = round(50000 + 1000 * row["road_pct"], -2)  # ASSUMED
    return benefit_c, cost

INTERVENTIONS = {
    "greening": {"label": "Trees & Pocket Green Space", "fn": greening_benefit_cost, "provenance": "Modeled"},
    "cool_roof": {"label": "Reflective / Cool Roofs", "fn": cool_roof_benefit_cost, "provenance": "Assumed"},
    "shade": {"label": "Shade Structures", "fn": shade_structure_benefit_cost, "provenance": "Assumed"},
}

candidates = []
for row in raw_data:
    for key, spec in INTERVENTIONS.items():
        benefit_c, cost = spec["fn"](row)
        if benefit_c <= 0 or cost <= 0:
            continue
        candidates.append({
            "location": row["location"],
            "lat": row["lat"], "lon": row["lon"],
            "intervention": key,
            "intervention_label": spec["label"],
            "provenance": spec["provenance"],
            "benefit_c": benefit_c,
            "cost": cost,
            "cost_effectiveness": round(benefit_c / cost * 1_000_000, 4),  # C reduction per $1M
            "current_anomaly_c": row["tcm_anomaly"],
            "elevation_m": row["elevation_m"],
            "green_pct": round(row["green_pct"], 1),
            "building_pct": round(row["building_pct"], 1),
            "road_pct": round(row["road_pct"], 1),
            "persist_hrs": row["persist_mean"],
            "persist_reliable": row["persist_reliable"],
        })

print(f"Built {len(raw_data)} locations, {len(candidates)} intervention candidates.")
print(f"Candidates per location: {len(candidates) / len(raw_data):.1f}")

output = {
    "locations": raw_data,
    "candidates": candidates,
    "model_info": {
        "n": len(raw_data),
        "r2": 0.608,
        "mae_c": 0.250,
        "green_coef": GREEN_COEF,
        "elevation_coef": ELEV_COEF,
        "method": "Linear Regression, Leave-One-Out Cross-Validation, day-controlled (fixed effects)",
    }
}

with open("phoenix_heat_data.json", "w") as f:
    json.dump(output, f, indent=2)

print("Saved phoenix_heat_data.json")
