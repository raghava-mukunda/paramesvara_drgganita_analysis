import numpy as np
import pytest
from research.validation_metrics import wrap180, angular_separation, metrics


def test_wrap180_handles_zero_crossing():
    np.testing.assert_allclose(wrap180([359.0, 1.0, 180.0, -180.0]), [-1.0, 1.0, -180.0, -180.0])


def test_metrics_known_values():
    m = metrics(np.array([1.0, -1.0, 2.0, -2.0]))
    assert m["n"] == 4
    assert m["mae_deg"] == pytest.approx(1.5)
    assert m["rmse_deg"] == pytest.approx(np.sqrt(2.5))
    assert m["max_abs_deg"] == pytest.approx(2.0)


def test_angular_separation_identical_and_quarter_turn():
    assert angular_separation(10, 0, 10, 0) == pytest.approx(0.0, abs=1e-7)
    assert angular_separation(0, 0, 90, 0) == pytest.approx(90.0)
