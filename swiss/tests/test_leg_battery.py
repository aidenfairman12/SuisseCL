import numpy as np
from swiss.models import leg_battery as lb


def test_charge_then_discharge_with_losses_and_power_limit():
    F = np.array([[10.0], [0.0]])          # (T, R): surplus first, deficit after
    D = np.array([[0.0], [10.0]])
    ch, dis, soc = lb.dispatch(F, D, [20.0])
    assert np.isclose(ch[0, 0, 0], 2.5)                    # power: half the capacity per hour, 15 minutes
    assert np.isclose(dis[1, 0, 0], 2.5 * 0.9)             # round trip 90 %
    assert np.isclose(soc[0, 0], 0.0)


def test_no_surplus_no_charge_and_never_more_out_than_in():
    rng = np.random.default_rng(0)
    F, D = rng.random((500, 3)) * 2, rng.random((500, 3)) * 2 + 2.0   # draw always above feed-in
    ch, dis, _ = lb.dispatch(F, D, [10.0, 50.0])
    assert ch.sum() == 0 and dis.sum() == 0
    F, D = rng.random((2000, 3)) * 4, rng.random((2000, 3)) * 4
    ch, dis, soc = lb.dispatch(F, D, [5.0, 20.0, 200.0])
    surplus, deficit = np.maximum(F - D, 0)[:, :, None], np.maximum(D - F, 0)[:, :, None]
    assert (ch <= surplus + 1e-12).all() and (dis <= deficit + 1e-12).all()
    assert (ch * dis == 0).all()                                          # never both in one interval
    assert (dis.sum(0) <= 0.9 * ch.sum(0) + 1e-9).all()                  # art. 19h para 4: out never above in
    assert np.allclose(np.sqrt(0.9) * ch.sum(0) - dis.sum(0) / np.sqrt(0.9), soc)   # energy balance


def test_capacity_is_respected_and_zero_capacity_does_nothing():
    F, D = np.full((400, 1), 5.0), np.zeros((400, 1))
    ch, dis, soc = lb.dispatch(F, D, [0.0, 10.0])
    assert ch[:, :, 0].sum() == 0 and np.isclose(soc[0, 1], 10.0)
    assert np.isclose(ch[:, 0, 1].sum() * np.sqrt(0.9), 10.0)


def test_sums_match_full_series():
    rng = np.random.default_rng(1)
    T = 96 * 8
    F, D = rng.random((T, 4)) * 3, rng.random((T, 4)) * 3
    e, n = rng.random(T) * 0.1, rng.random(T) * 0.08
    q = np.repeat([1, 2, 3, 4], T // 4)
    ch, dis, soc = lb.dispatch(F, D, [10.0, 40.0])
    s = lb.dispatch_sums(F, D, [10.0, 40.0], e, n, q)
    assert np.allclose(s['charged_q'].sum(2), ch.sum(0))
    assert np.allclose(s['charged_q'][:, :, 1], ch[q == 2].sum(0))
    assert np.allclose(s['discharged'], dis.sum(0))
    assert np.allclose(s['discharged_q'].sum(2), dis.sum(0)) and np.allclose(s['discharged_q'][:, :, 3], dis[q == 4].sum(0))
    assert np.allclose(s['discharged_e'], (dis * e[:, None, None]).sum(0))
    assert np.allclose(s['discharged_n'], (dis * n[:, None, None]).sum(0))
    assert np.allclose(s['charged_n'], (ch * n[:, None, None]).sum(0))
    assert np.allclose(s['soc_end'], soc)
