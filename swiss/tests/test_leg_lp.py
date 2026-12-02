import numpy as np
from swiss.models import leg_lp, rc_building as rc


def _case(K=24, nh=2, pv_peak=3.0):
    ta = np.full(K, 5.0); ghi = np.zeros(K)
    e_t = np.full(K, 0.1035); n_t = np.full(K, 0.047)
    cop = np.full((nh, K), 3.0); base = np.zeros((nh, K)); other = np.full((nh, K), 0.3)
    pv = np.zeros((nh, K)); pv[0, 10:14] = pv_peak
    area = np.full(nh, 150.0); qmax = np.full(nh, 10.0); T0 = np.full(nh, 21.0)
    return ta, ghi, e_t, n_t, cop, base, other, pv, area, qmax, T0


def test_thermostat_state_is_feasible_and_step_matches_rc_model():
    a = _case()
    q, T = leg_lp.solve(*a)
    assert q.shape == (2, 24) and (q >= -1e-9).all()
    T1 = leg_lp.step(a[10], a[0][0], a[1][0], q[:, 0], a[8])
    assert np.allclose(T1, T[:, 0], atol=1e-6)
    t = rc.step_temperature(a[10][0], a[0][0], a[1][0], q[0, 0], a[8][0])
    assert abs(t - T1[0]) < 1e-9


def test_comfort_band_respected_with_enough_capacity():
    q, T = leg_lp.solve(*_case())
    assert T.min() >= rc.PRIORS['comfort_lower_c'] - 1e-6 and T.max() <= rc.PRIORS['comfort_upper_c'] + 1e-6


def test_leg_term_moves_heat_to_the_pv_hours_of_the_neighbour():
    # home 0 has PV at midday, home 1 none: the exchange term pulls home 1's heating into those hours (it draws while home 0 feeds)
    a = _case(pv_peak=6.0)
    q0, _ = leg_lp.solve(*a, leg_w=0.0)
    q1, _ = leg_lp.solve(*a, leg_w=1.0)
    assert q1[1, 10:14].sum() >= q0[1, 10:14].sum() - 1e-6
    assert q1[1, 10:14].sum() > 0


def test_peak_term_does_not_raise_the_peak():
    a = _case()
    def peak(q):
        net = a[6] + a[5] + q / a[4] - a[7]
        return net.sum(0).max()
    q0, _ = leg_lp.solve(*a, peak_w=0.0)
    q1, _ = leg_lp.solve(*a, peak_w=5.0)
    assert peak(q1) <= peak(q0) + 1e-6
