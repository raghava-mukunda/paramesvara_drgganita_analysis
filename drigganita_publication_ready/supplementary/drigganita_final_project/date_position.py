"""One-date Jupiter/Saturn positions: JPL, Kepler, and historical Dṛggaṇita.

Dṛggaṇita is independently initialized from its Kali-epoch dhruvas and
historical revolution/day constants. JPL and Kepler longitudes are converted
to the same adopted J2000 sidereal comparison frame using the declared
ayanamsa offset in historical_constants.json.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from astropy.time import Time

from ephemeris.horizons import query_horizons_jd
from ephemeris.kepler import geocentric_kepler_jd
from drigganita.historical_model import true_longitude, CONSTANTS

PLANETS=("Jupiter","Saturn")
AYANAMSA_J2000_DEG=float(CONSTANTS["metadata"]["comparison_ayanamsa_j2000_deg"])

def wrap360(x):
    return np.asarray(x,dtype=float)%360.0

def wrap180(x):
    return (np.asarray(x,dtype=float)+180.0)%360.0-180.0

def calculate(planet,date_text,radial_method):
    t=Time(date_text,format="iso",scale="utc")
    jd=float(t.jd)
    jpl=query_horizons_jd(planet,[jd])
    jpl_tropical=float(jpl.loc[0,"jpl_lon_deg"])
    k_tropical=float(geocentric_kepler_jd(planet,[jd])[0][0])
    # The historical model is calculated without modern ephemeris inputs.
    dg_sidereal=float(true_longitude(planet,jd,radial_method=radial_method))
    # Fixed J2000 sidereal conversion for the modern models.
    jpl_sidereal=float(wrap360(jpl_tropical-AYANAMSA_J2000_DEG))
    kepler_sidereal=float(wrap360(k_tropical-AYANAMSA_J2000_DEG))
    return {
        "planet":planet,"date_utc":date_text,"jd_utc":jd,
        "jpl_tropical_j2000_deg":jpl_tropical,
        "kepler_tropical_j2000_deg":k_tropical,
        "jpl_sidereal_comparison_deg":jpl_sidereal,
        "kepler_sidereal_comparison_deg":kepler_sidereal,
        "drigganita_sidereal_deg":dg_sidereal,
        "kepler_minus_jpl_deg":float(wrap180(kepler_sidereal-jpl_sidereal)),
        "drigganita_minus_jpl_deg":float(wrap180(dg_sidereal-jpl_sidereal)),
        "ahargana_days":float(jd-CONSTANTS["metadata"]["epoch_jd"]),
        "radial_method":radial_method,
        "coordinate_note":f"Modern JPL/Kepler longitudes shifted by {AYANAMSA_J2000_DEG} degree fixed J2000 Lahiri comparison offset; this is not a source-derived Dṛggaṇita constant.",
        "historical_model_note":"Dṛggaṇita mean positions from Kali epoch dhruvas and source revolution/day counts; no modern Kepler/JPL values enter its calculation."
    }

def make_figure(rows,date_text,out):
    fig,axes=plt.subplots(1,2,figsize=(12,6),subplot_kw={"projection":"polar"},constrained_layout=True)
    colors={"JPL":"tab:blue","Kepler":"tab:orange","Dṛggaṇita":"tab:green"}
    for ax,row in zip(axes,rows):
        ax.set_theta_zero_location("E")
        ax.set_theta_direction(1)
        ax.set_ylim(0,1.35)
        ax.set_yticks([])
        ax.set_title(row["planet"],pad=18)
        vals=[
            ("JPL",row["jpl_sidereal_comparison_deg"]),
            ("Kepler",row["kepler_sidereal_comparison_deg"]),
            ("Dṛggaṇita",row["drigganita_sidereal_deg"]),
        ]
        for label,lon in vals:
            theta=np.deg2rad(lon)
            ax.scatter(theta,1.0,s=110,label=label,color=colors[label],edgecolor="black",zorder=4)
            ax.text(theta,1.17,f"{label}\n{lon:.3f}°",ha="center",va="center",fontsize=8)
        ax.set_xticks(np.deg2rad(np.arange(0,360,30)))
        ax.set_xticklabels([f"{x}°" for x in range(0,360,30)],fontsize=8)
        ax.grid(True,alpha=.35)
        ax.text(.5,-.16,
            f"Kepler − JPL: {row['kepler_minus_jpl_deg']:+.4f}°\n"
            f"Dṛggaṇita − JPL: {row['drigganita_minus_jpl_deg']:+.4f}°",
            transform=ax.transAxes,ha="center",va="top",fontsize=9,
            bbox={"boxstyle":"round","facecolor":"white","alpha":.9})
    handles,labels=axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc="upper center",ncol=3)
    fig.suptitle(f"Jupiter and Saturn — geocentric ecliptic longitudes\n{date_text} UTC | Dṛggaṇita initialized at Kali epoch",y=1.05)
    out.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(out,dpi=220,bbox_inches="tight")
    plt.close(fig)

def main():
    p=argparse.ArgumentParser(description="Historical Kali-epoch Dṛggaṇita vs Kepler vs JPL position plot")
    p.add_argument("--date",required=True,help="UTC date, e.g. 2026-12-04")
    p.add_argument("--radial-method",choices=["approx","sqrt"],default="approx")
    p.add_argument("--output-dir",default="outputs/date_positions")
    a=p.parse_args()
    # Astropy accepts ISO dates including astronomical negative years when supplied explicitly.
    date_text=a.date
    rows=[calculate(pl,date_text,a.radial_method) for pl in PLANETS]
    out=Path(a.output_dir); out.mkdir(parents=True,exist_ok=True)
    stem=date_text.replace(":","-").replace(" ","_")
    pd.DataFrame(rows).to_csv(out/f"positions_{stem}.csv",index=False)
    (out/f"positions_{stem}.json").write_text(json.dumps(rows,indent=2),encoding="utf-8")
    make_figure(rows,date_text,out/f"positions_{stem}.png")
    print("Historical Dṛggaṇita prediction (independent of modern inputs)")
    for r in rows:
        print(f"{r['planet']}: DG={r['drigganita_sidereal_deg']:.6f}°, "
              f"JPL={r['jpl_sidereal_comparison_deg']:.6f}°, "
              f"DG-JPL={r['drigganita_minus_jpl_deg']:+.6f}°")
    print(f"Saved image and data to {out.resolve()}")
    print("Frame note: JPL/Kepler are shifted by fixed J2000 Lahiri ayanamsa for comparison.")
if __name__=="__main__": main()
