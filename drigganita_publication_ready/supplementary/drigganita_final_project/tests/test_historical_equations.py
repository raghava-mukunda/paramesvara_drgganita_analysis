import pytest
import math
from drigganita.historical.equations import (
    R, EquationParameters, mahajyā_from_arc, arc_from_mahajyā,
    quadrant_components, corrected_divisor, slow_equation, fast_equation,
    radial_distance_exact, radial_distance_approx, compare_with_hirose,
)
from drigganita.historical.validate_tables import PARAMS

def test_great_sine_radius():
    assert R == pytest.approx(3437.7466666666664)

@pytest.mark.parametrize("angle", [0, 90, 180, 270, 360])
def test_quadrant_boundaries_are_finite(angle):
    q, reduced, base, upright = quadrant_components(angle)
    assert 0 <= q <= 3
    assert base >= 0 and upright >= 0
    assert base == pytest.approx(mahajyā_from_arc(reduced))

def test_quadrant_base_tracks_positive_sine_of_anomaly():
    for angle in [6, 96, 186, 276]:
        _, _, base, _ = quadrant_components(angle)
        expected_arc = math.degrees(math.asin(abs(math.sin(math.radians(angle)))))
        assert base == pytest.approx(mahajyā_from_arc(expected_arc), abs=1e-8)

def test_divisor_uses_base_sine():
    p=EquationParameters(50.0,1031.0)
    base=mahajyā_from_arc(30)
    assert corrected_divisor(base,p)==pytest.approx(50+base/1031)

def test_slow_jupiter_at_six_degrees():
    slow,_=PARAMS["Jupiter"]
    assert slow_equation(6,slow,table_reduced_anomaly=True)*60 == pytest.approx(32,abs=1)

def test_fast_radial_methods_are_close():
    pb,pu=20.0,30.0
    for q in range(4):
        a=radial_distance_exact(pb,pu,q)
        b=radial_distance_approx(pb,pu,q)
        assert abs(a-b) < 0.01

@pytest.mark.parametrize("planet", ["Jupiter","Saturn"])
@pytest.mark.parametrize("method", ["sqrt","approx"])
def test_hirose_table_reproduction_within_one_arcminute(planet,method):
    slow,fast=PARAMS[planet]
    report=compare_with_hirose(planet,slow,fast,method)
    for col in report.values():
        assert col["max_abs_difference_arcmin"] <= 1
