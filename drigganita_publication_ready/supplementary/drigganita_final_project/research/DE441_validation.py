"""Multi-epoch geometric longitude comparison against JPL Horizons.

Run only after reviewing the coordinate/epoch caveats in SOURCE_CRITICAL_REPORT.md.
The Horizons service is queried live; raw vectors and metadata are retained.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd
from astroquery.jplhorizons import Horizons
from drigganita.historical_model import true_longitude, KALI_EPOCH_JD
from config import PLANET_IDS


def query(planet: str, jd: np.ndarray) -> pd.DataFrame:
    frames=[]
    for j in jd:
        tab=Horizons(id=PLANET_IDS[planet], location="500@399", epochs=float(j)).vectors(
            refplane="ecliptic", aberrations="geometric")
        raw=tab.to_pandas()
        frames.append(raw)
    d=pd.concat(frames,ignore_index=True)
    x=d.x.to_numpy(float); y=d.y.to_numpy(float); z=d.z.to_numpy(float)
    return pd.DataFrame({
        "jd":d.datetime_jd.to_numpy(float),
        "x_au":x,"y_au":y,"z_au":z,
        "jpl_geometric_ecliptic_lon_deg":np.rad2deg(np.arctan2(y,x))%360,
        "jpl_lat_deg":np.rad2deg(np.arctan2(z,np.hypot(x,y))),
        "distance_au":np.sqrt(x*x+y*y+z*z),
    })


def wrap(x): return (np.asarray(x)+180.0)%360.0-180.0


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--start-jd",type=float,default=KALI_EPOCH_JD)
    ap.add_argument("--end-jd",type=float,default=2461400.5)
    ap.add_argument("--step-days",type=float,default=365.25*25)
    ap.add_argument("--fixed-zero-deg",type=float,default=23.8530555,
                    help="Explicit fixed J2000 comparison offset; not a DG source parameter")
    ap.add_argument("--out",default="outputs/research/horizons_multi_epoch")
    args=ap.parse_args()
    jd=np.arange(args.start_jd,args.end_jd+0.5*args.step_days,args.step_days)
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    summary={"reference":"JPL Horizons geometric geocentric vectors; ecliptic reference plane",
             "comparison_offset_deg":args.fixed_zero_deg,
             "warning":"Historical model still provisional: ahargana/calendar mapping and full true-longitude source audit must be resolved before interpreting residuals.",
             "planets":{}}
    for p in ("Jupiter","Saturn"):
        ref=query(p,jd)
        dg=np.asarray(true_longitude(p,ref.jd.to_numpy()),float)
        ref["dg_provisional_lon_deg"]=dg
        ref["jpl_fixed_sidereal_comparison_deg"]=(ref.jpl_geometric_ecliptic_lon_deg-args.fixed_zero_deg)%360
        ref["residual_deg"]=wrap(dg-ref.jpl_fixed_sidereal_comparison_deg)
        ref.to_csv(out/f"{p.lower()}_residuals.csv",index=False)
        summary["planets"][p]={
            "n":len(ref),"mean_residual_deg":float(ref.residual_deg.mean()),
            "median_abs_residual_deg":float(np.median(np.abs(ref.residual_deg))),
            "rms_residual_deg":float(np.sqrt(np.mean(ref.residual_deg**2))),
            "max_abs_residual_deg":float(np.max(np.abs(ref.residual_deg))),
        }
    (out/"summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2))

if __name__=="__main__": main()
