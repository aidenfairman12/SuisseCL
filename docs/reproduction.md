# Reproduction instructions (Phase A, Phase B and Phase C)

Tested environment: macOS x86_64, Python 3.11.5, `swiss/requirements-lock.txt` (CityLearn 3.3.0, torch 2.2.2, numpy 1.26.4, pandas 2.3.3, pytest 9.2.0). See also the top-level README for the CityLearn clone (`CityLearn/` at commit `0eb78bc`, used only for its datasets in the earlier US track; the Swiss pipeline runs on the pip package in `cl/`).

## 1. Environment
```bash
python3.11 -m venv cl && source cl/bin/activate
pip install -r swiss/requirements-lock.txt
```
## 2. Raw data (not in git; hashes and licences in `docs/data/data_source_registry.csv`)
Place originals under `data/raw/` (gitignored). All public, no accounts:
| Folder | Source | Notes |
|---|---|---|
| `data/raw/heapo/` | https://zenodo.org/records/15056919 (`heapo_data.zip`, 458 MB, md5 2b92b0d52487e1a733c35ee59860450d), extract into `heapo/extracted/` | CC BY 4.0 |
| `data/raw/ekz/` | https://zenodo.org/records/21398769 (`dataset.zip`, 904 MB, md5 dd40d5e24aee2a3563bc36285b463dbd), extract into `ekz/extracted/` | CC BY 4.0 |
| `data/raw/meteoswiss/` | https://data.geo.admin.ch/ch.meteoschweiz.ogd-smn/klo/ogd-smn_klo_h_historical_2020-2029.csv (+ `sma`, station/parameter metadata) | cite "Source: MeteoSwiss" |
| `data/raw/energy_charts/` | `cl/bin/python -I swiss/pipeline/download_energy_charts.py 2023` (72 requests, ~40 min, rate limited to 2/min; `all` adds 2016-17, ~2 h) | CC BY 4.0, attribution energy-charts.info |
| `data/raw/energy_charts/dayahead_ch_2023.json` (Phase B) | `curl -s "https://api.energy-charts.info/price?bzn=CH&start=2022-12-31T23:00Z&end=2023-12-31T22:59Z" -o data/raw/energy_charts/dayahead_ch_2023.json` (153 KB, 1 request) | CC BY 4.0 from Bundesnetzagentur \| SMARD.de, stated in the API documentation (SRC-012) |
| `data/raw/ch2025_klo/` (Phase C, manual) | CH2025 DAILY-LOCAL for Kloten, 20 files from `https://rgw.cscs.ch/mchogd:cscs.meteoswiss.ogd.climate/ogd-climate-scenarios-ch2025/klo/ogd-climate-scenarios-ch2025_klo_<variable>_<level>.csv` with `<variable>` in tas, tasmin, tasmax, rsds, hurs and `<level>` in ref91-20, gwl1.5, gwl2.0, gwl3.0 (27 MB with the two metadata files `.../ogd-climate-scenarios-ch2025_meta_stations.csv` and `..._meta_parameters.csv` one level up); fetched with `curl -f -o` per file, not scripted; the SHA-256 of every file is in `docs/data/data_source_registry.csv` (SRC-014) and in `data/raw/ch2025_klo/SHA256SUMS.txt` (`cd data/raw/ch2025_klo && shasum -a 256 *.csv > SHA256SUMS.txt`) | CC BY 4.0; citation required: MeteoSwiss & ETH Zurich (2025): Climate CH2025 - Daily Datasets, https://doi.org/10.18751/climate/scenarios/ch2025/data/1.0/ |
| `data/raw/jasm/`, `data/raw/epfl/` | downloaded but **not used** by the pipeline (see the Phase A completion report, section 4) | JASM has no stated licence (private use only, D-004) |
## 3. Rebuild derived data
```bash
bash swiss/run_pipeline.sh          # ~10 min (EKZ profiling reads 7 GB)
```
Order and transformation IDs are in the script header; outputs and hashes: `data/canonical/MANIFEST.sha256`.
## 4. Tests and experiments
```bash
PYTHONPATH=. cl/bin/python -m pytest swiss/tests -q                       # 362 tests, about 20 min (incl. real year-long rollouts); without raw data 22 skip, see section 7
PYTHONPATH=. cl/bin/python -I swiss/experiments/run_baselines.py         # ~4 min  (EXP-007..012)
PYTHONPATH=. cl/bin/python -I swiss/experiments/run_sensitivity.py       # ~8 min (needs the swiss_sens_* datasets, see below)
PYTHONPATH=. cl/bin/python -I swiss/validation/validate_phase_a.py       # ~1 min
cl/bin/python -I swiss/validation/audit_registries.py                    # registry traceability audit
cl/bin/python -I swiss/contract/export_v1.py                             # ~5 min: contract v1 sample (web/public/bundle/sim/), real rollouts
cl/bin/python -I swiss/contract/export_v1.py --full --out web/public/bundle/sim_full   # ~5 min: full-year contract bundle (about 57 MB)
cl/bin/python -I swiss/contract/export_scenarios.py   # ~4 min: Phase B and Phase C full-year scenarios for the district view (about 12 MB; needs the Phase C cell dataset of 4c)
cl/bin/python -I swiss/validation/mechanism_check.py                     # mechanism-check report from comparisons_year.json
PYTHONPATH=. cl/bin/python -I swiss/dashboard/build_bundle.py            # audit bundle (build on a clean committed tree)
```
Sensitivity datasets: `build_dataset.py --tank-scale 0.5|2.0 --out-name swiss_sens_tank0.5|swiss_sens_tank2`, `--tank-eff 0.99 --out-name swiss_sens_eff0.99`, and `--thermal-subdir thermal_flatcop_T80 --out-name swiss_sens_flatcop` (the flat-COP thermal folder is produced by calling `build_thermal_demand.run(write=True, out_subdir='thermal_flatcop_T80', t_sh={'SFH': 80.0, 'MFH': 80.0})`).
### 4b. Phase B (pins: `swiss/requirements-lock.txt` now includes pvlib 0.16.1 and h5py 3.16.0)
`bash swiss/run_pipeline.sh` also builds, in this order: PV series and capacities (`build_pv.py`, TR-012), scenario tariffs (`build_tariff_scenarios.py`, TR-014), RC parameters (`fit_rc_params.py`, `build_rc_params.py`), the day-ahead tariff (`build_dayahead.py`, TR-015, needs the raw file above), the 15-minute data under `data/canonical/q15/` (`build_15min.py`, TR-016; not in git and not in the manifest) and the datasets `swiss_pv_2023`, `swiss_pvbat_2023`, `swiss_rc_2023` and their `_q15` versions (`build_dataset.py --pv-ratio 1.0 --battery-kwh-per-kwp 1.0 --rc --q15`). Exact optima and scenario results (each writes a JSON in `swiss/experiments/oracle_results/` and a report in `docs/experiments/validation_reports/`):
```bash
PYTHONPATH=. cl/bin/python swiss/experiments/oracle_pvbat.py     # S1, S2 ceilings with replay (~3 min)
PYTHONPATH=. cl/bin/python swiss/experiments/oracle_rc.py        # S3 ceilings, comfort bands, H x C sweep, replay (~8 min)
PYTHONPATH=. cl/bin/python swiss/experiments/oracle_tariffs.py   # scenario tariffs incl. day-ahead on S0 to S3 (~5 min)
PYTHONPATH=. cl/bin/python swiss/experiments/oracle_q15.py       # 15-minute ceilings (~16 min)
PYTHONPATH=. cl/bin/python swiss/experiments/oracle_ev_leg.py    # EV and LEG scenarios (~5 min)
PYTHONPATH=. cl/bin/python swiss/experiments/phase_b_metrics.py  # district metrics (B9)
PYTHONPATH=. cl/bin/python swiss/validation/compare_rc_phase_a.py
PYTHONPATH=. cl/bin/python swiss/experiments/rl.py scales --scenario s1   # reward scales (also s2, s3); baselines: rl.py baselines --scenario s1 --reward bill
bash swiss/hpc/deploy_phase_b.sh; (on UBELIX) bash swiss/hpc/submit_phase_b.sh      # RL grid (27 jobs), see below
PYTHONPATH=. cl/bin/python swiss/experiments/rl_report.py        # after rsync of the results
```
RL on the UBELIX cluster: `swiss/hpc/deploy_phase_b.sh` (VPN on) copies the code, the scenario datasets and the reward scales to `~/SuisseCL_phaseB`; on the cluster, `cd ~/SuisseCL_phaseB && bash swiss/hpc/submit_phase_b.sh` submits SAC central (150,000 steps), SAC per building and MARLISA (100,000 steps) on S1 to S3 with seeds 0 to 2 (12 h limit, 11 h training cap; environment `~/venvs/cl` after `module load Python/3.11.3-GCCcore-12.3.0`). Collect with `rsync -av ubelix:SuisseCL_phaseB/swiss/experiments/rl_results/ swiss/experiments/rl_results/`.
Test suite at the end of Phase B: 221 tests, about 16 minutes (several run real year-long rollouts, including two at 900 s).
### 4c. Phase C (climate, cooling, scenario matrix; needs `data/raw/ch2025_klo/`, see section 2)
`bash swiss/run_pipeline.sh` builds the climate data and the cell datasets when `data/raw/ch2025_klo/` exists (TR-018 to TR-020, DER-023 to DER-027). The cell datasets (`swiss/datasets/climate/`, about 150 MB) are git-ignored like the 15-minute datasets. The matrix runs are NOT part of `run_pipeline.sh`; they take hours and one thread per worker is set inside the scripts:
```bash
cl/bin/python -I swiss/pipeline/build_climate.py                           # scenario weather, PV, spells, validation report (TR-018, TR-019)
cl/bin/python -I swiss/pipeline/build_climate_datasets.py --all            # cell datasets (TR-020), about 25 min; --scenario S --adoption A for one cell; --all-extra adds 1.5 C and 95th-percentile sensitivities
PYTHONPATH=. cl/bin/python swiss/experiments/oracle_climate.py --cell hist_high [--band band] [--replay 5100]   # one exact optimum with replay check (ALG-012)
PYTHONPATH=. cl/bin/python swiss/experiments/climate_matrix.py run [--workers 11]       # matrix: 26 cells, 130 tasks, about 75 min on 11 workers (exact optima, rollouts, controller study; ALG-009, ALG-010, ALG-013)
PYTHONPATH=. cl/bin/python swiss/experiments/climate_matrix.py robust [--workers 11]    # robustness of the MPC on the heat-wave cells (about 35 min); same as climate_robust.py
PYTHONPATH=. cl/bin/python swiss/experiments/climate_matrix.py aggregate                # swiss/experiments/climate_results/climate_summary.json and docs/experiments/validation_reports/climate_matrix.md
cl/bin/python -I swiss/dashboard/climate_series.py [--workers 6]                        # heat-wave week rollouts for the scenario explorer (about 2 min)
bash swiss/hpc/deploy_climate.sh; (on UBELIX) bash swiss/hpc/submit_climate_matrix.sh   # optional cluster run, written but not used (the local runs are final, D-053)
```
Room-unit archetype (D-050): `climate_matrix.py ... --arch ru` and `build_climate_datasets.py --all-ru` (results in `docs/experiments/validation_reports/climate_matrix_ru.md` and `climate_archetypes.md`). After any Phase C change that touches registers or code, rebuild the audit bundle on a clean committed tree (`build_bundle.py`, `export_v1.py`) before running the dashboard freshness tests.
## 5. Randomness and determinism
No stochastic element is used in Phase A (deterministic controllers, one episode) or in the exact optima (HiGHS is deterministic here: repeated solves gave identical values). The RL runs of Phase B are stochastic (seeds 0 to 2: network initialisation, exploration, training windows). The apartment-composite draw is seeded (`SEED=20230101 + meter id`, D-006/D-015). Seed 0 in the CityLearn schema is unused.
## 6. Known gaps in reproducibility
Raw-data downloads depend on third-party availability (Zenodo, geo.admin.ch, Energy-Charts API, the CH2025 bucket at CSCS); all answered on 2026-11-21. The Energy-Charts API may revise historical values, so a fresh download can differ from the hashed copy. The CH2025 files are fetched by hand (no script). The Phase B learning runs need the UBELIX cluster and are stochastic (section 5); their results are committed, not re-run. The full-year replay of the 15-minute programs was never run.
## 7. Reproduction status (checked 2026-11-21 from a fresh clone of `main` at `643417c`)
The check cloned the public repository from GitHub into an empty folder and created a new virtualenv from `swiss/requirements-lock.txt` (macOS, Python 3.11.5, Node 22). The four guards marked "fixed" below were changed in the same check.
| Tier | Step | Needs | Result |
|---|---|---|---|
| 1. Clone only | `pip install -r swiss/requirements-lock.txt` | network | works, about 1 minute |
| 1. Clone only | `cd web && npm ci && npm run build` (the public site) | network | works, about 30 s; every page builds from the committed bundle |
| 1. Clone only | `audit_registries.py`, `lint.py --check-fresh` | nothing | pass; generated datasets that are git-ignored are listed as "not built", not as failures (fixed) |
| 1. Clone only | `pytest swiss/tests` | the committed hourly datasets | 340 passed, 22 skipped, about 20 minutes; the skips are the tests that need raw data, the 15-minute data or the climate cells, plus two `RUN_SLOW` replays (fixed: two EV tests and the scenario freshness test now skip instead of failing without those files) |
| 1. Clone only | experiments on the committed datasets (`run_baselines.py`, `oracle_*.py` for S0 to S3, `export_v1.py`, the Phase B part of `export_scenarios.py`) | the committed hourly datasets | not run as scripts in this check; the test suite runs real rollouts on these datasets and re-runs the Phase B scenario export, which matches the committed files byte for byte |
| 2. Raw data | `bash swiss/run_pipeline.sh` | `data/raw/` (section 2: about 13 GB unpacked; HEAPO and EKZ from Zenodo, MeteoSwiss, Energy-Charts, CH2025 by hand) | works, about 12 minutes; every committed file under `data/interim/`, `data/canonical/` and `swiss/datasets/` is rebuilt **byte for byte** (git shows no change, `MANIFEST.sha256` identical); the git-ignored climate cells and 15-minute datasets match the earlier local build (cell `build_meta.json` files gain two descriptive fields from the current code) |
| 2. Raw data | Phase C matrix (`climate_matrix.py run`, `robust`), `climate_series.py`, the Phase C part of `export_scenarios.py`, 15-minute optima (`oracle_q15.py`), EV scenarios (`oracle_ev_leg.py`) | the cell datasets or the raw EKZ files from tier 2 | not re-run in this check (hours of compute); results are committed and the scripts are the ones that produced them |
| 3. Cluster | Phase B RL grid (`swiss/hpc/`) | UBELIX account, about 12 h a job | documented only; results committed in `swiss/experiments/rl_results/` |
