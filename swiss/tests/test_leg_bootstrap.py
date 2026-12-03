from types import SimpleNamespace
import numpy as np
from swiss.experiments import leg_bootstrap as bs


def test_draw_takes_distinct_members_from_each_pool():
    rng = np.random.default_rng(0)
    pv, by = np.arange(100, 146), np.arange(1000, 1331)
    comms = bs.draw(rng, pv, by)
    assert len(comms) == bs.N_DRAWS
    for a, b in comms:
        assert len(a) == bs.N_PV and len(b) == bs.SIZE - bs.N_PV
        assert len(set(a)) == len(a) and len(set(b)) == len(b)
        assert set(a) <= set(pv) and set(b) <= set(by)


def test_resampled_pool_can_repeat_a_home_and_the_matrix_counts_it():
    homes = SimpleNamespace(ids=np.array([1, 2, 3, 4]), pos={1: 0, 2: 1, 3: 2, 4: 3})
    m_all, m_pv = bs.members_matrix(homes, [(np.array([1, 1]), np.array([3, 4])), (np.array([2]), np.array([4, 4, 4]))])
    assert m_pv.tolist() == [[2, 0, 0, 0], [0, 1, 0, 0]]
    assert m_all.tolist() == [[2, 0, 1, 1], [0, 1, 0, 3]]


def test_evaluate_matches_the_d4_formula_on_a_toy_community():
    T = 8
    homes = SimpleNamespace(I=np.array([[1.0] * T, [2.0] * T], 'float32'), X={'net': np.array([[3.0] * T, [0.0] * T], 'float32')},
                            e=np.full(T, 0.1), n=np.full(T, 0.05), e26=np.full(T, 0.12), n26=0.08, p26={'case': np.full(T, 0.07)})
    res = bs.evaluate(homes, np.array([[1.0, 1.0]], 'float32'), np.array([[1.0, 0.0]], 'float32'))['net']
    D, F = 3.0 * T, 3.0 * T                                   # exchange = min(3, 3) every interval
    gain = D * 0.1 + bs.DISC * D * 0.05 - bs.P_EXP * D
    assert np.isclose(res['saving_pct'][0], 100 * gain / (D * 0.15 - bs.P_EXP * F))
    assert np.isclose(res['exchange_pct'][0], 100.0)
    g26 = D * (0.12 + bs.DISC * 0.08 - 0.07)                      # EKZ 2026 prices path (D-068)
    assert np.isclose(res['saving_2026_case_pct'][0], 100 * g26 / (D * 0.20 - 0.07 * F))
