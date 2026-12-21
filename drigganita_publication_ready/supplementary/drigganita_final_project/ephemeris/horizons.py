"""Geometric geocentric ecliptic vectors from JPL Horizons."""
import time
import numpy as np
import pandas as pd
from astroquery.jplhorizons import Horizons
from config import PLANET_IDS


def query_horizons(planet, dates, batch_size=10):
    jd = pd.to_datetime(dates, utc=True).to_julian_date().to_numpy(dtype=float)
    frames = []
    for start in range(0, len(jd), batch_size):
        batch = jd[start:start + batch_size]
        last_error = None
        for attempt in range(4):
            try:
                table = Horizons(
                    id=PLANET_IDS[planet], location="500@399", epochs=batch.tolist()
                ).vectors(refplane="ecliptic", aberrations="geometric")
                frames.append(table.to_pandas())
                break
            except Exception as exc:
                last_error = exc
                if attempt == 3:
                    raise RuntimeError(f"Horizons query failed for batch starting at JD {batch[0]}") from last_error
                time.sleep(2 ** attempt)
        time.sleep(0.25)

    raw = pd.concat(frames, ignore_index=True)
    x = np.asarray(raw["x"], dtype=float)
    y = np.asarray(raw["y"], dtype=float)
    z = np.asarray(raw["z"], dtype=float)
    return pd.DataFrame({
        "jd": np.asarray(raw["datetime_jd"], dtype=float),
        "jpl_x_au": x, "jpl_y_au": y, "jpl_z_au": z,
        "jpl_lon_deg": np.rad2deg(np.arctan2(y, x)) % 360.0,
        "jpl_lat_deg": np.rad2deg(np.arctan2(z, np.hypot(x, y))),
        "jpl_distance_au": np.sqrt(x*x + y*y + z*z),
    })


def query_horizons_jd(planet, julian_dates, batch_size=10):
    """Query geometric geocentric ecliptic vectors at explicit Julian Dates.

    Unlike the date-string helper, this supports ancient BCE epochs without
    passing them through pandas' restricted timestamp range.
    """
    jd = np.asarray(julian_dates, dtype=float).reshape(-1)
    frames = []
    for start in range(0, len(jd), batch_size):
        batch = jd[start:start + batch_size]
        last_error = None
        for attempt in range(4):
            try:
                table = Horizons(
                    id=PLANET_IDS[planet], location="500@399",
                    epochs=batch.tolist()
                ).vectors(refplane="ecliptic", aberrations="geometric")
                frames.append(table.to_pandas())
                break
            except Exception as exc:
                last_error = exc
                if attempt == 3:
                    raise RuntimeError(
                        f"Horizons query failed for {planet} at JD {batch[0]}"
                    ) from last_error
                time.sleep(2 ** attempt)
        time.sleep(0.25)
    raw = pd.concat(frames, ignore_index=True)
    x=np.asarray(raw["x"],dtype=float); y=np.asarray(raw["y"],dtype=float); z=np.asarray(raw["z"],dtype=float)
    return pd.DataFrame({
        "jd":np.asarray(raw["datetime_jd"],dtype=float),
        "jpl_x_au":x,"jpl_y_au":y,"jpl_z_au":z,
        "jpl_lon_deg":np.rad2deg(np.arctan2(y,x))%360.0,
        "jpl_lat_deg":np.rad2deg(np.arctan2(z,np.hypot(x,y))),
        "jpl_distance_au":np.sqrt(x*x+y*y+z*z),
    })
