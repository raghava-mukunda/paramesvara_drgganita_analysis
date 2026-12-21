import numpy as np
import pytest

from drigganita.hirose_date_model import PARAMETERS, corrected_longitude


@pytest.mark.parametrize("planet", ["Jupiter", "Saturn"])
def test_hirose_date_model_returns_finite_longitude(planet):
    result = corrected_longitude(
        planet, 125.0, 250.0, 40.0, radial_method="approx"
    )
    assert 0.0 <= result["drigganita_hybrid_lon_deg"] < 360.0
    assert np.isfinite(result["manda_correction_deg"])
    assert np.isfinite(result["sighra_correction_deg"])


def test_unknown_planet_rejected():
    with pytest.raises(ValueError):
        corrected_longitude("Mars", 125.0, 250.0, 40.0)


def test_hirose_parameters_present():
    assert PARAMETERS["Jupiter"]["slow"].a == pytest.approx(114 + 17/60)
    assert PARAMETERS["Saturn"]["fast"].a == pytest.approx(90 + 13/60)
