"""Phase D, task D2: household pools and constructed LEG communities.

Input  data/interim/leg_households.csv (select_leg_households.py).
Output data/interim/leg_pools.csv (pool role per household) and data/interim/leg_communities.csv
(one row per community member: setting, draw, household).

Rules (assumptions A-064, A-065):
- clean = 2023 coverage >= 0.95, no duplicate timestamps, no negatives
- control households only (treatment households had visits; visit effects stay out)
- PV home  = flag True and daily exports reported >= 300 days of 2023 with >= 100 positive days
- buyer    = clean control home, PV flag unknown or False, and no daily export reported at all
  (unknown flag is treated as no PV: assumption, hidden PV cannot be excluded)
- a community draws members from ONE weather station; stations with fewer than MIN_PV PV homes are skipped
- a setting asking for more PV homes than a station has is skipped there if the shortfall exceeds 10 % of the size; a smaller
  shortfall uses all PV homes and records the achieved share (size 100 at 50 %: 47 and 49 homes)

Run:  cl/bin/python -I swiss/pipeline/leg_communities.py
"""
import os
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
INT = os.path.join(ROOT, 'data', 'interim')
MIN_COV, MIN_EXPORT_DAYS, MIN_EXPORT_POS = 0.95, 300, 100
MIN_PV = 30
SIZES, PV_SHARES, N_DRAWS, SEED = (10, 30, 100), (0.5, 1.0), 200, 20260202


def assign_roles(s):
    ok = (s.cov_2023 >= MIN_COV) & (s.n_dup_ts == 0) & (s.n_neg == 0) & (s.Group == 'control')
    pv = ok & (s.Installation_HasPVSystem == True) & (s.n_daily_export_days >= MIN_EXPORT_DAYS) \
        & (s.n_daily_export_pos_days >= MIN_EXPORT_POS)
    buyer = ok & (s.Installation_HasPVSystem != True) & (s.n_daily_export_days.fillna(0) == 0)
    role = np.where(pv, 'pv', np.where(buyer, 'buyer', 'excluded'))
    return s.assign(role=role)


def draw(pool, size, pv_share, n_draws, seed):
    """Return list of (draw, household_id, role, achieved_pv_share) for stations with enough PV homes."""
    rng = np.random.default_rng(seed)
    out = []
    for st, g in pool.groupby('Weather_ID'):
        pv_ids = g[g.role == 'pv'].Household_ID.to_numpy()
        by_ids = g[g.role == 'buyer'].Household_ID.to_numpy()
        if len(pv_ids) < MIN_PV:
            continue
        asked = int(round(size * pv_share))
        if asked - len(pv_ids) > 0.1 * size:
            continue  # PV shortfall above 10 % of the community: setting infeasible at this station
        n_pv = min(asked, len(pv_ids))
        n_by = size - n_pv
        if n_by > len(by_ids):
            continue
        for k in range(n_draws):
            a = rng.choice(pv_ids, n_pv, replace=False)
            b = rng.choice(by_ids, n_by, replace=False)
            for h in a:
                out.append((st, k, int(h), 'pv', n_pv / size))
            for h in b:
                out.append((st, k, int(h), 'buyer', n_pv / size))
    return out


def main():
    s = assign_roles(pd.read_csv(os.path.join(INT, 'leg_households.csv')))
    s[['Household_ID', 'Weather_ID', 'Group', 'Installation_HasPVSystem', 'role']].to_csv(
        os.path.join(INT, 'leg_pools.csv'), index=False)
    pool = s[s.role != 'excluded']
    print(pool.groupby(['Weather_ID', 'role']).size().unstack(fill_value=0))
    rows = []
    for si, size in enumerate(SIZES):
        for pi, share in enumerate(PV_SHARES):
            res = draw(pool, size, share, N_DRAWS, SEED + 100 * si + pi)
            if not res:
                print(f'size {size} pv_share {share}: infeasible at every station')
            for st, k, h, r, ach in res:
                rows.append({'size': size, 'pv_share_asked': share, 'station': st, 'draw': k,
                             'household_id': h, 'role': r, 'pv_share_achieved': ach})
    c = pd.DataFrame(rows)
    c.to_csv(os.path.join(INT, 'leg_communities.csv'), index=False)
    print(c.groupby(['size', 'pv_share_asked', 'station']).agg(draws=('draw', 'nunique'),
          share=('pv_share_achieved', 'mean')))


if __name__ == '__main__':
    main()
