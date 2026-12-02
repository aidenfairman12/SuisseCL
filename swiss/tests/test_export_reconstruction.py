import numpy as np
import pytest
from swiss.models.export_reconstruction import reconstruct_day, reconstruct_year

Y = np.clip(np.sin(np.linspace(-np.pi, np.pi * 2, 96, endpoint=False)), 0, None) * 0.2
Y[:30] = 0
Y[70:] = 0


def _imp(zero_from=40, zero_to=60):
    imp = np.full(96, 0.2)
    imp[zero_from:zero_to] = 0.0
    return imp


@pytest.mark.parametrize('method', ['shape', 'net'])
def test_daily_sum_and_support(method):
    imp = _imp()
    x, fl = reconstruct_day(imp, Y, 12.5, method)
    assert fl == 0 and abs(x.sum() - 12.5) < 1e-9
    assert (x[imp > 1e-3] == 0).all() and (x >= 0).all()


def test_zero_export_gives_zeros_and_nan_gives_nan_flag():
    assert reconstruct_day(_imp(), Y, 0.0)[0].sum() == 0
    x, fl = reconstruct_day(_imp(), Y, np.nan)
    assert fl == 9 and np.isnan(x).all()


def test_fallback_when_no_zero_import_interval_still_sums():
    imp = np.full(96, 0.3)
    imp[50] = 0.05
    x, fl = reconstruct_day(imp, Y, 4.0)
    assert fl == 1 and abs(x.sum() - 4.0) < 1e-9


def test_missing_imports_use_daylight_shape():
    x, fl = reconstruct_day(np.full(96, np.nan), Y, 5.0)
    assert fl == 2 and abs(x.sum() - 5.0) < 1e-9 and (x[Y == 0] == 0).all()


def test_no_daylight_shape_uses_midday_window():
    x, fl = reconstruct_day(_imp(), np.zeros(96), 3.0)
    assert fl == 3 and abs(x.sum() - 3.0) < 1e-9


def test_year_wrapper():
    imp = np.tile(_imp(), (3, 1))
    x, fl = reconstruct_year(imp, np.tile(Y, (3, 1)), np.array([1.0, 0.0, 2.0]))
    assert np.allclose(x.sum(1), [1.0, 0.0, 2.0]) and (fl == 0).all()
