"""Print independent Kali-epoch Dṛggaṇita Jupiter/Saturn positions for a date."""
import argparse
from astropy.time import Time
from drigganita.historical_model import (
    true_longitude, mean_longitude, ahargana, CONSTANTS
)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--date",required=True,help="UTC ISO date, e.g. 2026-12-04")
    p.add_argument("--radial-method",choices=["approx","sqrt"],default="approx")
    a=p.parse_args()
    jd=float(Time(a.date,format="iso",scale="utc").jd)
    print(f"Date: {a.date} UTC")
    print(f"JD: {jd:.8f}")
    print(f"Ahargana from Kali epoch: {float(ahargana(jd)):.6f} civil days")
    print("Independent Dṛggaṇita output (no JPL/Kepler inputs):")
    for planet in ("Jupiter","Saturn"):
        c=true_longitude(planet,jd,radial_method=a.radial_method,return_components=True)
        print(f"\\n{planet}")
        for key in ("mean_longitude_deg","manda_anomaly_initial_deg",
                    "sighra_anomaly_initial_deg","manda_half_correction_deg",
                    "sighra_half_correction_deg","intermediate_longitude_deg",
                    "manda_full_correction_deg","sighra_full_correction_deg",
                    "true_longitude_deg"):
            print(f"  {key:34s} {float(c[key]): .9f}°")
if __name__=="__main__": main()
