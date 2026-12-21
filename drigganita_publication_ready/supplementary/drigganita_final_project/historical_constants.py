"""Small helper to read declared comparison-only constants."""
import json
from pathlib import Path


def load_comparison_offset(path="historical_constants.json"):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    value = data.get("metadata", {}).get("comparison_ayanamsa_j2000_deg")
    if value is None:
        raise ValueError("comparison_ayanamsa_j2000_deg is not declared in historical_constants.json")
    return float(value)
