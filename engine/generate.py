"""Synthetic KSP crime dataset generator — Datathon 2026 (Karnataka State Police).

Generates a realistic-but-fully-synthetic FIR-level dataset for Karnataka with
seasonal, weekly, hour-of-day and geographic structure, then emits:
  - crimes.json  : compact record set consumed by both prototypes
  - stats.json   : precomputed aggregates + simple seasonal forecast

Free-tools-only: Python stdlib. Deterministic via fixed seed.
All names/places below are used generically; every record is synthetic.
"""

import json
import math
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(2026)

# district: (weight, lat, lon, urban_factor)
DISTRICTS = {
    "Bengaluru City":   (30, 12.972, 77.594, 1.00),
    "Mysuru":           (8,  12.296, 76.639, 0.75),
    "Mangaluru":        (6,  12.914, 74.856, 0.72),
    "Hubballi-Dharwad": (6,  15.364, 75.124, 0.70),
    "Belagavi":         (5,  15.850, 74.497, 0.62),
    "Kalaburagi":       (5,  17.329, 76.834, 0.55),
    "Shivamogga":       (4,  13.930, 75.560, 0.52),
    "Tumakuru":         (4,  13.340, 77.101, 0.55),
    "Ballari":          (4,  15.139, 76.921, 0.50),
    "Davangere":        (4,  14.464, 75.921, 0.50),
    "Udupi":            (3,  13.341, 74.742, 0.55),
    "Hassan":           (3,  13.005, 76.096, 0.45),
    "Vijayapura":       (3,  16.830, 75.710, 0.45),
    "Raichur":          (3,  16.207, 77.355, 0.40),
    "Chitradurga":      (2,  14.226, 76.400, 0.40),
    "Kolar":            (2,  13.137, 78.130, 0.45),
}

# type: (base share, urban_bias, night_bias, trend/yr, season peak month)
CRIME_TYPES = {
    "Theft":                 (18, 1.3, 0.4, +0.04, 11),
    "Vehicle Theft":         (12, 1.5, 0.7, +0.06, 12),
    "Chain Snatching":       (6,  1.6, 0.2, -0.08, 3),
    "Burglary":              (9,  1.1, 0.8, -0.02, 6),
    "Cybercrime & Fraud":    (14, 1.4, 0.3, +0.22, 1),
    "Assault":               (10, 0.9, 0.5, +0.01, 5),
    "Robbery":               (4,  1.2, 0.7, -0.05, 8),
    "Crimes Against Women":  (8,  1.0, 0.4, +0.03, 7),
    "Missing Persons":       (6,  0.9, 0.2, +0.00, 4),
    "Narcotics":             (5,  1.3, 0.6, +0.10, 9),
    "Rioting/Affray":        (3,  0.8, 0.3, -0.03, 2),
    "Murder":                (2,  0.7, 0.6, -0.01, 5),
    "Road Rage/Traffic":     (3,  1.4, 0.4, +0.05, 10),
}

STATUS = ["Under Investigation", "Chargesheeted", "Convicted", "Closed (B-Report)", "Transferred"]
STATUS_W = [38, 28, 12, 17, 5]

START = datetime(2024, 7, 1)
MONTHS = 24
N = 12000

dist_names = list(DISTRICTS)
dist_w = [DISTRICTS[d][0] for d in dist_names]
type_names = list(CRIME_TYPES)


def month_weight(ct, m_abs):
    base, _, _, trend, peak = CRIME_TYPES[ct]
    year_frac = m_abs / 12
    seasonal = 1 + 0.25 * math.cos((m_abs % 12 - (peak - 1)) / 12 * 2 * math.pi)
    return base * (1 + trend) ** year_frac * seasonal


records = []
fir_no = 100000
for i in range(N):
    d = random.choices(dist_names, weights=dist_w)[0]
    _, lat0, lon0, urban = DISTRICTS[d]
    m_abs = random.choices(range(MONTHS),
                           weights=[1 + 0.15 * math.sin(m / 6 * math.pi) + m * 0.012 for m in range(MONTHS)])[0]
    tw = [month_weight(ct, m_abs) * (1 + (CRIME_TYPES[ct][1] - 1) * urban) for ct in type_names]
    ct = random.choices(type_names, weights=tw)[0]
    _, _, night_bias, _, _ = CRIME_TYPES[ct]

    day = random.randint(0, 27)
    dow_w = [1, 0.95, 0.95, 1, 1.15, 1.35, 1.25]  # Mon..Sun
    ts = START + timedelta(days=m_abs * 30.44 + day)
    ts += timedelta(days=(random.choices(range(7), weights=dow_w)[0] - ts.weekday()) % 7)
    if random.random() < night_bias:
        hour = random.choice([0, 1, 2, 3, 4, 20, 21, 22, 23, 23])
    else:
        hour = random.choices(range(24), weights=[.3,.2,.2,.2,.3,.5,.8,1.2,1.5,1.4,1.3,1.4,
                                                  1.5,1.3,1.2,1.3,1.5,1.8,2.0,1.9,1.6,1.2,.8,.5])[0]
    ts = ts.replace(hour=hour, minute=random.randint(0, 59))

    spread = 0.35 * (1.25 - urban)
    lat = lat0 + random.gauss(0, spread * 0.3)
    lon = lon0 + random.gauss(0, spread * 0.3)

    status = random.choices(STATUS, weights=STATUS_W)[0]
    days_open = (datetime(2026, 7, 1) - ts).days
    solved = status in ("Chargesheeted", "Convicted")

    fir_no += random.randint(1, 4)
    records.append({
        "fir": f"{d[:3].upper()}/{fir_no}/{ts.year}",
        "dt": ts.strftime("%Y-%m-%d %H:%M"),
        "district": d, "type": ct, "status": status,
        "lat": round(lat, 4), "lon": round(lon, 4),
        "victimAge": random.randint(16, 78),
        "propertyLossL": (round(random.lognormvariate(0.2, 1.1), 2)
                          if ct in ("Theft", "Vehicle Theft", "Burglary", "Robbery",
                                    "Cybercrime & Fraud", "Chain Snatching") else 0),
        "solved": solved,
    })

# drop the incomplete trailing month so trends/MoM aren't distorted
records = [r for r in records if r["dt"] < "2026-07"]
records.sort(key=lambda r: r["dt"])

# ---------------- aggregates ----------------
def ym(r): return r["dt"][:7]

months_list = sorted({ym(r) for r in records})
by_month = {m: 0 for m in months_list}
by_type_month = {ct: {m: 0 for m in months_list} for ct in type_names}
by_district = {d: {"total": 0, "solved": 0, "loss": 0.0} for d in dist_names}
by_hour = [0] * 24
by_dow = [0] * 7
by_type = {ct: 0 for ct in type_names}
for r in records:
    m = ym(r)
    by_month[m] += 1
    by_type_month[r["type"]][m] += 1
    dd = by_district[r["district"]]
    dd["total"] += 1; dd["solved"] += r["solved"]; dd["loss"] += r["propertyLossL"]
    by_hour[datetime.strptime(r["dt"], "%Y-%m-%d %H:%M").hour] += 1
    by_dow[datetime.strptime(r["dt"], "%Y-%m-%d %H:%M").weekday()] += 1
    by_type[r["type"]] += 1

# simple seasonal-naive + trend forecast for next 6 months (overall)
vals = [by_month[m] for m in months_list]
trend = (sum(vals[-6:]) / 6 - sum(vals[-18:-12]) / 6) / 12
forecast = []
for k in range(1, 7):
    seasonal_ref = vals[-12 + (k - 1)] if len(vals) >= 12 else vals[-1]
    forecast.append(round(seasonal_ref + trend * (12 + k)))

solve_rate = round(sum(r["solved"] for r in records) / len(records) * 100, 1)
stats = {
    "generated": "2026-07-11", "n": len(records), "months": months_list,
    "byMonth": by_month, "byTypeMonth": by_type_month,
    "byDistrict": {d: {"total": v["total"], "solveRate": round(v["solved"] / max(v["total"], 1) * 100, 1),
                       "lossL": round(v["loss"], 1)} for d, v in by_district.items()},
    "byHour": by_hour, "byDow": by_dow, "byType": by_type,
    "forecast6m": forecast, "solveRate": solve_rate,
    "districtMeta": {d: {"lat": v[1], "lon": v[2]} for d, v in DISTRICTS.items()},
}

here = Path(__file__).resolve().parent
app_pub = here.parent / "app"
app_pub.mkdir(parents=True, exist_ok=True)
(app_pub / "crimes.json").write_text(json.dumps(records, separators=(",", ":")), encoding="utf-8")
(app_pub / "stats.json").write_text(json.dumps(stats, separators=(",", ":")), encoding="utf-8")
print(f"{len(records)} FIRs -> app/crimes.json ({(app_pub / 'crimes.json').stat().st_size // 1024} KB)")
print(f"stats -> app/stats.json | overall solve rate {solve_rate}% | forecast6m {forecast}")
print("top districts:", sorted(((v['total'], d) for d, v in stats['byDistrict'].items()), reverse=True)[:5])
