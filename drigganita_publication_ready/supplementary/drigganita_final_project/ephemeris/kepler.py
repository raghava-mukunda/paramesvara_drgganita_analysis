"""Fixed-J2000-element, two-body Kepler comparator (not a full ephemeris)."""
import numpy as np
from astropy.time import Time
from astroquery.jplhorizons import Horizons
from config import PLANET_IDS, J2000_JD


def elements_j2000(body):
    table = Horizons(id=PLANET_IDS[body], location="@sun", epochs=J2000_JD).elements()
    row = table[0]

    def get(*names):
        for name in names:
            if name in table.colnames:
                return float(row[name])
        raise KeyError(f"Missing Horizons element column {names}; found {table.colnames}")

    return {
        "a": get("a"), "e": get("e"),
        "inc": np.deg2rad(get("incl")),
        "Omega": np.deg2rad(get("Omega")),
        "w": np.deg2rad(get("w")),
        "M0": np.deg2rad(get(" M", "M")),
        # Horizons osculating mean motion, deg/day -> rad/day.
        "n": np.deg2rad(get("n")),
    }


def solve_kepler(M, e, tol=1e-13):
    M = np.asarray(M, dtype=float)
    E = M.copy()
    for _ in range(100):
        step = (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
        E -= step
        if np.max(np.abs(step)) < tol:
            return E
    raise RuntimeError("Kepler equation solver did not converge")


def heliocentric_xyz(el, jd):
    a, e = el["a"], el["e"]
    M = (el["M0"] + el["n"] * (np.asarray(jd) - J2000_JD) + np.pi) % (2*np.pi) - np.pi
    E = solve_kepler(M, e)
    xp = a * (np.cos(E) - e)
    yp = a * np.sqrt(1.0 - e**2) * np.sin(E)
    O, inc, w = el["Omega"], el["inc"], el["w"]
    x1 = np.cos(w)*xp - np.sin(w)*yp
    y1 = np.sin(w)*xp + np.cos(w)*yp
    x = np.cos(O)*x1 - np.sin(O)*np.cos(inc)*y1
    y = np.sin(O)*x1 + np.cos(O)*np.cos(inc)*y1
    z = np.sin(inc)*y1
    return np.column_stack((x, y, z))


def geocentric_kepler(planet, dates):
    jd = Time(dates, scale="utc").jd
    earth = heliocentric_xyz(elements_j2000("Earth"), jd)
    body = heliocentric_xyz(elements_j2000(planet), jd)
    x, y, z = (body - earth).T
    lon = np.rad2deg(np.arctan2(y, x)) % 360.0
    lat = np.rad2deg(np.arctan2(z, np.hypot(x, y)))
    return lon, lat


def mean_heliocentric_xyz(el, jd):
    """Circular mean-orbit position from J2000 elements (proxy, not true orbit)."""
    jd = np.asarray(jd, dtype=float)
    M = (el["M0"] + el["n"] * (jd - J2000_JD)) % (2*np.pi)
    xp = el["a"] * np.cos(M)
    yp = el["a"] * np.sin(M)
    O, inc, w = el["Omega"], el["inc"], el["w"]
    x1 = np.cos(w)*xp - np.sin(w)*yp
    y1 = np.sin(w)*xp + np.cos(w)*yp
    x = np.cos(O)*x1 - np.sin(O)*np.cos(inc)*y1
    y = np.sin(O)*x1 + np.cos(O)*np.cos(inc)*y1
    z = np.sin(inc)*y1
    return np.column_stack((x, y, z))


def mean_geocentric_proxy(planet, jd):
    """Mean geocentric longitude/latitude from circular J2000 mean-orbit proxies.

    This is used only to feed the Hirose equation demonstrator. It is not a
    transcription of Parameśvara's historical madhyama series.
    """
    earth_el = elements_j2000("Earth")
    planet_el = elements_j2000(planet)
    earth = mean_heliocentric_xyz(earth_el, jd)
    body = mean_heliocentric_xyz(planet_el, jd)
    x, y, z = (body - earth).T
    lon = np.rad2deg(np.arctan2(y, x)) % 360.0
    lat = np.rad2deg(np.arctan2(z, np.hypot(x, y)))
    return lon, lat


def mean_solar_longitude_proxy(jd):
    """Geocentric mean-Sun longitude proxy, derived from Earth's mean orbit."""
    earth_el = elements_j2000("Earth")
    earth = mean_heliocentric_xyz(earth_el, jd)
    x, y, _ = earth.T
    return (np.rad2deg(np.arctan2(-y, -x)) % 360.0)


def slow_apogee_proxy(planet):
    """J2000 longitude of perihelion used only as a provisional slow-apogee proxy."""
    el = elements_j2000(planet)
    return float(np.rad2deg(el["Omega"] + el["w"]) % 360.0)


def geocentric_kepler_jd(planet, julian_dates):
    """Fixed-J2000 two-body Kepler geocentric longitude/latitude at Julian Dates."""
    jd=np.asarray(julian_dates,dtype=float)
    earth=heliocentric_xyz(elements_j2000("Earth"),jd)
    body=heliocentric_xyz(elements_j2000(planet),jd)
    x,y,z=(body-earth).T
    lon=np.rad2deg(np.arctan2(y,x))%360.0
    lat=np.rad2deg(np.arctan2(z,np.hypot(x,y)))
    return lon,lat
