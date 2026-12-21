from __future__ import annotations
import argparse, json
from pathlib import Path
from .equations import (
    EquationParameters, sexagesimal_parameter, compare_with_hirose,
)

PARAMS = {
    "Jupiter": (
        EquationParameters(sexagesimal_parameter(114,17), -311.0),
        EquationParameters(50.0, 1031.0),
    ),
    "Saturn": (
        EquationParameters(sexagesimal_parameter(84,13), -1586.0),
        EquationParameters(sexagesimal_parameter(90,13), 300.0),
    ),
}

def main():
    p=argparse.ArgumentParser(description="Validate Jupiter/Saturn Dṛggaṇita equation tables")
    p.add_argument("--planet", choices=["Jupiter","Saturn","both"], default="both")
    p.add_argument("--radial-method", choices=["sqrt","approx"], default="approx")
    p.add_argument("--output", default="outputs/historical_table_validation.json")
    a=p.parse_args()
    planets=["Jupiter","Saturn"] if a.planet=="both" else [a.planet]
    result={}
    for planet in planets:
        slow,fast=PARAMS[planet]
        result[planet]=compare_with_hirose(planet,slow,fast,a.radial_method)
        print(f"\n{planet} — {a.radial_method} radial distance")
        for col,vals in result[planet].items():
            print(f"  {col:16s}: exact {vals['exact_match_count']}/15; "
                  f"max |difference| {vals['max_abs_difference_arcmin']} arcmin")
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(f"\nDetailed comparison saved: {out}")

if __name__=="__main__": main()
