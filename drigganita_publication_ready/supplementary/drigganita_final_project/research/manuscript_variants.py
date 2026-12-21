"""Source-critical equation-table variants transcribed from Hirose (2021)."""
from __future__ import annotations

# Entries are integer arcminutes. These are only the numerically distinct
# readings explicitly reported for Jupiter/Saturn in Hirose Tables 10 and 12.
# Coordinates are anomaly degrees; values replace the printed-edition entry.
VARIANTS = {
    "Jupiter": {
        "slow": {42: {"edition": 215, "manuscripts_CDE": 227}},
        "fast_capricorn": {},
        "fast_cancer": {},
    },
    "Saturn": {
        "slow": {},
        "fast_capricorn": {
            78: {"edition": 325, "manuscripts_CDE": 315},
            84: {"edition": 332, "manuscripts_CDE": 312},
        },
        "fast_cancer": {},
    },
}


def table_with_reading(planet: str, reading: str = "edition") -> dict:
    """Return the published integer table with reported C/D/E alternatives applied."""
    from drigganita.historical.equations import HIROSE_TABLES, TABLE_ANOMALIES
    if planet not in VARIANTS:
        raise ValueError(f"Unsupported planet: {planet}")
    if reading not in {"edition", "manuscripts_CDE"}:
        raise ValueError("reading must be 'edition' or 'manuscripts_CDE'")
    result = {k: list(v) for k, v in HIROSE_TABLES[planet].items()}
    for series, entries in VARIANTS[planet].items():
        for anomaly, values in entries.items():
            idx = TABLE_ANOMALIES.index(anomaly)
            result[series][idx] = values[reading]
    return result


def variant_differences(planet: str) -> list[dict]:
    rows = []
    for series, entries in VARIANTS[planet].items():
        for anomaly, values in entries.items():
            rows.append({
                "planet": planet,
                "series": series,
                "anomaly_deg": anomaly,
                "edition_arcmin": values["edition"],
                "manuscripts_CDE_arcmin": values["manuscripts_CDE"],
                "delta_arcmin": values["manuscripts_CDE"] - values["edition"],
            })
    return rows
