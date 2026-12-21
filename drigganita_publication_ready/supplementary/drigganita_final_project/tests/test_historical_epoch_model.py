import numpy as np
import pytest

from drigganita.historical_model import (
    KALI_EPOCH_JD, CONSTANTS, ahargana, mean_longitude, true_longitude
)

@pytest.mark.parametrize("planet, expected", [
    ("Jupiter", 357.01666666666665),
    ("Saturn", 4.133333333333333),
    ("Sun", 0.33944444444444444),
])
def test_zero_kali_dhruva_is_initial_mean_longitude(planet, expected):
    assert mean_longitude(planet, KALI_EPOCH_JD) == pytest.approx(expected)

def test_ahargana_zero_at_kali_epoch():
    assert ahargana(KALI_EPOCH_JD) == pytest.approx(0.0)

@pytest.mark.parametrize("planet", ["Jupiter","Saturn"])
def test_historical_true_longitude_is_finite_and_normalized(planet):
    values=true_longitude(planet,np.array([KALI_EPOCH_JD,KALI_EPOCH_JD+1000000]))
    assert values.shape==(2,)
    assert np.all(np.isfinite(values))
    assert np.all((values>=0)&(values<360))

def test_planet_mean_motion_matches_revolution_ratio():
    for planet in ("Jupiter","Saturn"):
        c=CONSTANTS[planet]
        expected=360*c["revolutions"]/c["civil_days"]
        got=(mean_longitude(planet,KALI_EPOCH_JD+1)-mean_longitude(planet,KALI_EPOCH_JD))%360
        corr=c["long_period_correction"]
        expected += corr["direction"]*corr["arcseconds"]/3600/corr["every_days"]
        assert got==pytest.approx(expected)

def test_jupiter_saturn_historical_inputs_are_not_modern_j2000_inputs():
    assert CONSTANTS["Jupiter"]["revolutions"]==53
    assert CONSTANTS["Saturn"]["revolutions"]==13
    assert CONSTANTS["Jupiter"]["manda_apogee_deg"]==202.0
    assert CONSTANTS["Saturn"]["manda_apogee_deg"]==266.0

def test_superior_planet_full_sighra_anomaly_is_recomputed_after_manda():
    jd = KALI_EPOCH_JD + 1_700_000.0
    for planet in ("Jupiter", "Saturn"):
        c = true_longitude(planet, jd, return_components=True)
        expected = (c["manda_corrected_longitude_deg"] - c["mean_sun_longitude_deg"]) % 360.0
        assert c["sighra_anomaly_final_deg"] == pytest.approx(expected)
        assert c["true_longitude_deg"] == pytest.approx(
            (c["manda_corrected_longitude_deg"] + c["sighra_full_correction_deg"]) % 360.0
        )

@pytest.mark.parametrize("angle, expected", [
    (45, -1.0), (135, -1.0), (225, +1.0), (315, +1.0),
    (89.999, -1.0), (90.001, -1.0), (269.999, +1.0), (270.001, +1.0),
])
def test_manda_sign_is_geometrically_continuous(angle, expected):
    from drigganita.historical_model import _manda_sign
    assert _manda_sign(angle) == expected

@pytest.mark.parametrize("angle, expected", [
    (45, -1.0), (135, -1.0), (225, +1.0), (315, +1.0),
    (89.999, -1.0), (90.001, -1.0), (269.999, +1.0), (270.001, +1.0),
])
def test_sighra_sign_is_geometrically_continuous(angle, expected):
    from drigganita.historical_model import _sighra_sign
    assert _sighra_sign(angle) == expected
