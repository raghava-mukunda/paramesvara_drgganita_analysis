from dataclasses import dataclass
from datetime import date

@dataclass(frozen=True)
class RunConfig:
    start_date: date = date(2020, 1, 1)
    end_date: date = date(2030, 1, 1)
    cadence: str = "1MS"
    output_dir: str = "outputs"

PLANET_IDS = {"Earth": "399", "Jupiter": "599", "Saturn": "699"}
J2000_JD = 2451545.0
