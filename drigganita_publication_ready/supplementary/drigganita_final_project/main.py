"""Monthly JPL / Kepler / independent Kali-epoch Dṛggaṇita comparison."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from astropy.time import Time

from config import RunConfig
from ephemeris.horizons import query_horizons
from ephemeris.kepler import geocentric_kepler
from drigganita.historical_model import true_longitude, CONSTANTS

AYANAMSA=float(CONSTANTS["metadata"]["comparison_ayanamsa_j2000_deg"])

def wrap180(x):
    return (np.asarray(x,dtype=float)+180.0)%360.0-180.0

def unwrap_branch(x):
    return np.rad2deg(np.unwrap(np.deg2rad(np.asarray(x,dtype=float))))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--planet",choices=["Jupiter","Saturn"],default="Jupiter")
    p.add_argument("--skip-jpl",action="store_true")
    p.add_argument("--radial-method",choices=["approx","sqrt"],default="approx")
    a=p.parse_args()
    cfg=RunConfig()
    dates=list(pd.date_range(cfg.start_date,cfg.end_date,freq=cfg.cadence,tz="UTC"))
    end=pd.Timestamp(cfg.end_date,tz="UTC")
    if dates[-1]!=end: dates.append(end)
    jd=Time(dates,scale="utc").jd
    out=Path(cfg.output_dir); out.mkdir(parents=True,exist_ok=True)
    stem=a.planet.lower()
    jp=out/f"{stem}_jpl.csv"
    jpl=pd.read_csv(jp) if a.skip_jpl and jp.exists() else query_horizons(a.planet,dates)
    if not (a.skip_jpl and jp.exists()): jpl.to_csv(jp,index=False)
    k_lon,k_lat=geocentric_kepler(a.planet,dates)
    # Independent historical model: only Kali epoch, dhruva, historical rates,
    # source apogee and Hirose/Sarma equation parameters enter this calculation.
    d_lon=true_longitude(a.planet,jd,radial_method=a.radial_method)
    jpl_sid=(jpl["jpl_lon_deg"].to_numpy()-AYANAMSA)%360.0
    k_sid=(k_lon-AYANAMSA)%360.0
    result=pd.DataFrame({
        "date_utc":dates,"jd":jd,"ahargana_days":jd-CONSTANTS["metadata"]["epoch_jd"],
        "jpl_sidereal_comparison_deg":jpl_sid,
        "kepler_sidereal_comparison_deg":k_sid,
        "drigganita_sidereal_deg":d_lon,
        "kepler_error_deg":wrap180(k_sid-jpl_sid),
        "drigganita_error_deg":wrap180(d_lon-jpl_sid),
    })
    result.to_csv(out/f"{stem}_comparison.csv",index=False)
    # Continuous curves to avoid false 0/360 jumps.
    ref=unwrap_branch(jpl_sid)
    kplot=unwrap_branch(k_sid); dplot=unwrap_branch(d_lon)
    kplot+=360*round((ref[0]-kplot[0])/360)
    dplot+=360*round((ref[0]-dplot[0])/360)
    plt.figure(figsize=(12,5))
    plt.plot(dates,ref,label="JPL Horizons (sidereal comparison frame)",lw=2)
    plt.plot(dates,kplot,label="Kepler (fixed J2000 elements)")
    plt.plot(dates,dplot,label="Dṛggaṇita (Kali epoch + dhruvas)")
    plt.xlabel("Date UTC");plt.ylabel("Geocentric ecliptic longitude (deg)")
    plt.title(f"{a.planet}: three-model longitude comparison")
    plt.grid(alpha=.3);plt.legend();plt.tight_layout()
    plt.savefig(out/f"{stem}_longitude.png",dpi=200);plt.close()
    plt.figure(figsize=(12,4))
    plt.plot(dates,result.kepler_error_deg,label="Kepler − JPL")
    plt.plot(dates,result.drigganita_error_deg,label="Dṛggaṇita − JPL")
    plt.axhline(0,color="black",lw=.8)
    plt.xlabel("Date UTC");plt.ylabel("Wrapped longitude residual (deg)")
    plt.title(f"{a.planet}: longitude residuals against JPL")
    plt.grid(alpha=.3);plt.legend();plt.tight_layout()
    plt.savefig(out/f"{stem}_error.png",dpi=200);plt.close()
    for label,col in [("Kepler","kepler_error_deg"),("Dṛggaṇita","drigganita_error_deg")]:
        e=result[col].to_numpy()
        print(f"{label}: MAE={np.mean(abs(e)):.6f}°, RMSE={np.sqrt(np.mean(e*e)):.6f}°, max={np.max(abs(e)):.6f}°")
    print(f"Saved outputs: {out.resolve()}")
    print(f"Coordinate comparison offset: Lahiri J2000 {AYANAMSA:.7f}° (explicit convention, not source constant)")
if __name__=="__main__": main()
