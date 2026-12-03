import numpy as np
from swiss.experiments import leg_gap as gap


def test_exchange_is_min_of_feed_and_draw_per_step():
    x, i, e = gap.exchange(np.array([0.0, 3.0, 1.0]), np.array([2.0, 1.0, 1.0]))
    assert (x, i, e) == (2.0, 4.0, 4.0)


def test_longer_step_never_lowers_exchange():
    rng = np.random.default_rng(0)
    F, D = rng.random(96 * 4), rng.random(96 * 4)
    xq = gap.exchange(F, D)[0]
    xh = gap.exchange(F.reshape(-1, 4).sum(1), D.reshape(-1, 4).sum(1))[0]
    assert xh >= xq


def test_composite_case_nets_pv_per_building_before_pooling():
    net = np.array([[2.0, 2.0], [1.0, 1.0]])            # two buildings, two steps, kWh without PV
    pv = np.array([0.0, 1.0])                            # kWh per kWp per step
    x, i, e = gap.composite_case(net, pv, np.array([3.0, 0.0]))
    # step 2: building 1 nets to -1 (exports 1), building 2 draws 1 -> exchange 1
    assert (x, i, e) == (1.0, 4.0, 1.0)
