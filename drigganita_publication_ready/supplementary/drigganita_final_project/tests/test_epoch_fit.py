import numpy as np
import pytest

from drigganita.historical_model import (
    KALI_EPOCH_JD, mean_longitude, true_longitude, CONSTANTS
)

def wrap_deg(x):
    return (np.asarray(x) + 180.0) % 360.0 - 180.0


def julian_calendar_jd(year_astronomical, month, day):
    y, m = int(year_astronomical), int(month)
    if m <= 2:
        y -= 1
        m += 12
    return (np.floor(365.25 * (y + 4716))
            + np.floor(30.6001 * (m + 1)) + day - 1524.5)


def test_default_epoch_preserves_conventional_kali_result():
    jd = 2461383.5
    old = mean_longitude("Jupiter", jd)
    explicit = mean_longitude("Jupiter", jd, epoch_jd=KALI_EPOCH_JD)
    assert explicit == pytest.approx(old)


def test_changing_epoch_changes_mean_longitude_by_mean_motion():
    jd = 2461383.5
    shift_days = 100.0
    a = mean_longitude("Jupiter", jd, epoch_jd=KALI_EPOCH_JD)
    b = mean_longitude("Jupiter", jd, epoch_jd=KALI_EPOCH_JD + shift_days)
    corr = 1.0 / 3600.0 / 141478.0
    expected = -(360.0 * 53 / 229613 + corr) * shift_days
    assert wrap_deg(b-a) == pytest.approx(wrap_deg(expected), abs=1e-8)


def test_true_longitude_accepts_epoch_parameter():
    jd = 2461383.5
    a = true_longitude("Saturn", jd, epoch_jd=KALI_EPOCH_JD)
    b = true_longitude("Saturn", jd, epoch_jd=KALI_EPOCH_JD + 100.0)
    assert np.isfinite(a) and np.isfinite(b)
    assert abs(float(wrap_deg(a-b))) > 0.1


def test_julian_calendar_bce_bounds_are_ordered():
    jd_4000_bce = julian_calendar_jd(-3999, 1, 1)
    jd_1000_bce = julian_calendar_jd(-999, 12, 31)
    assert jd_4000_bce < jd_1000_bce
    assert KALI_EPOCH_JD < jd_1000_bce


def test_wrap_degrees():
    assert wrap_deg(181.0) == pytest.approx(-179.0)
    assert wrap_deg(-181.0) == pytest.approx(179.0)


def test_ahargana_accepts_array_of_candidate_epochs():
    from drigganita.historical_model import ahargana
    jd = 2461383.5
    epochs = np.array([588465.5, 588565.5, 588665.5])
    got = ahargana(jd, epoch_jd=epochs)
    assert got.shape == (3,)
    assert np.allclose(got, jd - epochs)


def test_mean_longitude_accepts_array_of_candidate_epochs():
    jd = 2461383.5
    epochs = np.array([588465.5, 588565.5, 588665.5])
    got = mean_longitude("Jupiter", jd, epoch_jd=epochs)
    assert got.shape == (3,)
    assert np.all(np.isfinite(got))


def test_true_longitude_accepts_array_of_candidate_epochs():
    jd = 2461383.5
    epochs = np.array([588465.5, 588565.5, 588665.5])
    got = true_longitude("Jupiter", jd, epoch_jd=epochs)
    assert got.shape == (3,)
    assert np.all(np.isfinite(got))
