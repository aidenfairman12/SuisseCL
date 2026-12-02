"""Phase D, task D5 input: metered heat-pump homes with derived heat demand (model M-001 as in Phase A, task A5).

Selection (A-070): HEAPO control homes, clean 2023 (coverage 0.95, no duplicates, no negatives), separate heat-pump meter with coverage 0.95,
survey says house with an air-source heat pump and a living area. 15-minute heat-pump and total meters are MEASURED; other = total - heat pump.
Thermal quantities are DERIVED exactly as in build_thermal_demand.py: baseline/space-heating split of the heat-pump electricity, Carnot-fraction COP
calibrated to SPF 3.7 for space heating (supply 35 C with floor heating, 45 C otherwise; assumption) and 2.8 for the baseline (hot water, 55 C), Kloten temperature (A-069).
Gaps: same rule as A-067. Writes data/interim/leg_hp_homes.npz.  Run: cl/bin/python -I swiss/pipeline/build_leg_hp_homes.py
"""
import os
import sys
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from swiss.models.heat_pump import calibrate_eta, cop, split_baseline  # noqa: E402
from swiss.pipeline.build_leg_homes import fill_cells  # noqa: E402
from swiss.pipeline.leg_data import D, IDX  # noqa: E402

SPF_SH, SPF_DHW, T_DHW = 3.7, 2.8, 55.0


def load_pair(hid):
    q = pd.read_csv(os.path.join(D, '15min', f'{hid}.csv'), sep=';', usecols=['Timestamp', 'kWh_received_Total', 'kWh_received_HeatPump'])
    q['Timestamp'] = pd.to_datetime(q['Timestamp'], utc=True)
    q = q.drop_duplicates('Timestamp').set_index('Timestamp').reindex(IDX)
    return q.kWh_received_Total.to_numpy().reshape(365, 96), q.kWh_received_HeatPump.to_numpy().reshape(365, 96)


def main():
    s = pd.read_csv(os.path.join(ROOT, 'data', 'interim', 'leg_households.csv'))
    m = pd.read_csv(os.path.join(ROOT, 'data', 'raw', 'heapo', 'extracted', 'heapo_data', 'meta_data', 'meta_data.csv'), sep=';')
    s = s.merge(m, on='Household_ID', how='left')
    sel = s[(s.Group == 'control') & (s.cov_2023 >= 0.95) & (s.n_dup_ts == 0) & (s.n_neg == 0) & s.has_hp_submeter
            & (s.Survey_Building_Type == 'house') & (s.Survey_HeatPump_Installation_Type == 'air-source') & s.Survey_Building_LivingArea.notna()]
    print(len(sel), 'homes;', sel.Weather_ID.value_counts().to_dict(), 'PV flag', sel.Installation_HasPVSystem.value_counts(dropna=False).to_dict())
    w = pd.read_csv(os.path.join(ROOT, 'data', 'canonical', 'weather_klo_2023_hourly.csv'), parse_dates=['timestamp_utc'])
    hidx = pd.date_range('2023-01-01', periods=8760, freq='h', tz='UTC')
    w = w.set_index('timestamp_utc').reindex(hidx).ffill().bfill()
    temp = w.temp_c.to_numpy()
    rec = {k: [] for k in ('ids', 'hp15', 'other15', 'eta_sh', 'eta_dhw', 'area', 't_sh', 'e_base', 'e_sh', 'cop_sh', 'cop_dhw', 'qmax', 'filled', 'floor', 'station')}
    for _, r in sel.iterrows():
        tot, hp = load_pair(r.Household_ID)
        miss = np.isnan(tot) | np.isnan(hp)
        tot = np.where(miss, np.nan, tot); hp = np.where(miss, np.nan, hp)
        tot, c1 = fill_cells(tot); hp, c2 = fill_cells(hp)
        hp = np.minimum(hp, tot)
        other = tot - hp
        eh = pd.Series(hp.reshape(-1, 4).sum(1), index=hidx)
        base, sh, B = split_baseline(eh, None, temp)
        floor = r.Survey_HeatDistribution_System_FloorHeating
        t_sh = 35.0 if floor == True else 45.0
        eta_d = calibrate_eta(base.to_numpy(), temp, T_DHW, SPF_DHW)
        eta_s = calibrate_eta(sh.to_numpy(), temp, t_sh, SPF_SH)
        c_sh, c_d = cop(temp, eta_s, t_sh), cop(temp, eta_d, T_DHW)
        heat = sh.to_numpy() * c_sh
        for k, v in dict(ids=int(r.Household_ID), hp15=hp.astype('float32'), other15=other.astype('float32'), eta_sh=eta_s, eta_dhw=eta_d,
                         area=float(r.Survey_Building_LivingArea), t_sh=t_sh, e_base=base.to_numpy().astype('float32'), e_sh=sh.to_numpy().astype('float32'),
                         cop_sh=c_sh.astype('float32'), cop_dhw=c_d.astype('float32'), qmax=float(np.quantile(heat, 0.999)), filled=c1 + c2,
                         floor=bool(floor == True), station=str(r.Weather_ID)).items():
            rec[k].append(v)
    np.savez_compressed(os.path.join(ROOT, 'data', 'interim', 'leg_hp_homes.npz'), **{k: np.array(v) for k, v in rec.items()}, temp=temp)
    print('annual HP kWh median', float(np.median([a.sum() for a in rec['hp15']])), 'area median', float(np.median(rec['area'])),
          'eta_sh', np.round(np.percentile(rec['eta_sh'], [0, 50, 100]), 3), 'qmax kW', np.round(np.percentile(rec['qmax'], [0, 50, 100]), 1))


if __name__ == '__main__':
    main()
