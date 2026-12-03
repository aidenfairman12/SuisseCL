# SuisseCL

What is sharing solar with neighbours worth to Swiss heat-pump homes? A simulation of local electricity communities built from 593 real heat-pump homes in canton Zurich, after an earlier study of a six-building district on CityLearn 3.3.0, with a public site that traces every number to its source.

**Live:** https://suisse-cl.vercel.app/ · **Status:** complete. Phases A to C (the six-building district: heating baseline; solar, battery and control; climate and cooling) were approved on 2026-11-20, and Phase D (the energy community with real homes) on 2026-12-03 (D-063). Phase E (the 2026 export price, uncertainty from the homes, a shared battery, the gap to the composite, site and summary) is done and awaits the gate.

![The SuisseCL home page](docs/img/landing.jpg)

## Main findings

**Energy community with real homes (Phase D)**
- **Sharing solar saves a community about 4 % of its bill at EKZ's 2026 prices.** A community of 30 heat-pump homes, half with solar, saves 3.6 to 4.0 % of its net electricity bill (depending on the export price of the last quarter of 2026, published in January 2027; 3.0 to 4.9 % across 400 constructed communities), priced with EKZ's 2026 household tariff and its 2026 feed-in payment (the quarterly market price, at least 6 Rp/kWh). That is 1,627 to 1,815 CHF a year for the community. 2.1 points come from the new 40 % grid-fee discount and 1.7 from the gap between the retail price and the export payment; at flat export prices of 4 and 10 Rp/kWh the saving is 6.0 and 2.6 %. At EKZ's 2023 tariff and an assumed 8 Rp/kWh export price the same communities saved 5.0 %: about the same in francs, of a bill about 28 % smaller, because heat-pump homes draw most in winter, when the 2026 energy price is highest.
- **Most shared solar arrives at the wrong time.** Neighbours use 31 % of the exported solar within the same 15 minutes; 45 % comes at the wrong time of day, 7 % on the wrong day and 16 % in the wrong season.
- **A shared battery would help but does not pay yet.** A 50 kWh community battery, charged only from the community's own surplus, raises the saving to 4.7 to 5.2 % at 2026 prices, about 480 to 540 CHF a year for the community; it pays back over 15 years only at 89 to 138 CHF per kWh of capacity, against about 586 CHF/kWh for installed home batteries (Swissolar).
- **Smart control adds little to the sharing.** Steering heat pumps toward the community adds 0.4 points beyond tariff-only steering (24 metered homes, solar assumed on 12, eight test weeks, 2023 tariff) and raises the community's highest 15-minute import by 34 %, or 11 % with a peak term.

Numbers come from `docs/phases/phase_d_completion_report.md` and `docs/phases/phase_e_completion_report.md` (the headline moved to 2026 prices in D-068). Imports are measured, exports are modeled (rebuilt from daily totals), the metered year 2023 is priced as if it happened in 2026, and communities are constructed (drawn from homes near one weather station, not one municipality). The 593 homes include 95 with solar; resampling the homes 1,000 times keeps the median saving within a band about 0.6 points wide in 90 % of the replicates. The earlier six-building composite shared only 3 to 4 % of its imports mainly because it had solar on every building, so all of them exported at the same hours (Phase E, E4).

**Six-building district (Phases A to C)**
- **Warming cuts heating more than it adds cooling.** At +3 °C the district's heating electricity falls 25.8 % (70,388 to 52,258 kWh a year, 18,130 kWh less). In the same typical year, cooling one apartment building adds 2,046 to 4,167 kWh and cooling five of the six buildings 10,809 kWh; solar directly covers 74 to 89 % of it. Across all climates and heat-wave years, one cooled building adds 1,072 to 4,535 kWh. The yearly heat peak falls less than the yearly heat (10.1 % against 25.8 %).
- **Flexibility is worth little today and about 16 % of the bill with solar, a battery and building mass.** The exact optimum saves 0.84 % with today's setup and 6.03 / 15.60 / 15.96 % in the three richer scenarios.
- **A planner reaches about three quarters of that.** Model predictive control gets 75 to 78 % of the optimum and a simple solar rule 37 to 45 %; without a peak term the planner raises the district peak to about 155 kW against 58 to 63 kW for the thermostat, and a small peak weight brings it back to 63 to 70 kW. Learning controllers did not beat their reference.

Numbers come from `docs/phases/phase_b_completion_report.md`, `docs/phases/phase_c_completion_report.md` and `docs/experiments/validation_reports/heat_peaks.md`. The buildings are a constructed composite, storage is synthetic and cooling is modeled; see the limits on the site.

**Limitation.** The model's heat pumps can deliver about 1.5 times the rated heat of the one installed unit that could be checked against a HEAPO site visit (SFH-low, 1.53 at A2/W35), so savings may be somewhat optimistic; see `docs/experiments/validation_reports/hp_sizing_ratio.md`.

## Quick start
```bash
python3.11 -m venv cl && source cl/bin/activate
pip install -r swiss/requirements-lock.txt      # CityLearn 3.3.0, torch 2.2.2, numpy 1.26.4, pandas 2.3.3, ...
cd web && npm ci && npm run dev                 # dashboard on http://localhost:3000
```
Raw data are not in git; sources, licences and download steps are in `docs/reproduction.md` and `docs/data/data_source_registry.csv`.
**Reproducibility (checked from a fresh clone on 2026-11-21):** without raw data the site builds and the test suite passes (tests that need raw data skip); with the raw data `swiss/run_pipeline.sh` rebuilds every committed derived file byte for byte. The learning runs need a cluster and are not re-run. Details: `docs/reproduction.md` section 7.

## Details
**Scope.** The work ran in four phases, each closed with a completion report in `docs/phases/`. Phase A: hourly heating baseline for six representative buildings, stock controllers and validation. Phase B: assumed rooftop solar, battery and export price, a building thermal (RC) model, scenario tariffs including day-ahead prices, a 15-minute environment, EV and energy-community scenarios, exact cost optima, reinforcement learning and model predictive control. Phase C: CH2025 climate scenarios for Kloten with heat-wave weeks, cooling in two system archetypes at three adoption levels, and the controller study repeated across the climate matrix. Phase D: local electricity communities of real HEAPO homes under the 2026 sharing rules, 15-minute exports rebuilt from daily totals and checked on measured EKZ installations, the value of sharing at zero action with export-price and discount sensitivities, and heat-pump control on metered homes with assumed solar.
Built mainly with Claude Code agents, with ChatGPT working in parallel on the dashboard visualization, under a documented decision log; every decision, assumption and issue is recorded in `docs/decisions/`. Everything is documented for audit: sources and licences, transformations, assumptions, decisions, known limitations and validation reports (`docs/`).
The six buildings are a **constructed composite** of representative models from two datasets (three HEAPO houses, three ETH/EKZ apartment-building heat-pump
meters); they are not neighbours. Thermal storage is synthetic and heat timing is unvalidated.

### Layout
| Path | What |
|---|---|
| `swiss/` | Swiss simulation: `pipeline/` (raw data to canonical datasets), `models/` (heat pump), `citylearn_build/` (CityLearn dataset), `experiments/` (controllers, reward, results), `validation/`, `contract/` (data contract 1.1.0), `dashboard/` (audit-bundle builder), `tests/` |
| `data/` | `raw/` (gitignored, licensed), `interim/`, `canonical/` (hourly and 15-minute series, `MANIFEST.sha256`) |
| `docs/` | Project plan, decision/assumption/issue registers, source/model/experiment registries, QC and validation reports, phase completion reports, data contract |
| `web/` | Next.js dashboard (static export); reads `web/public/bundle/*.json` (audit bundle; `leg.json` for the community study), `sim/` and `sim_full/` (data contract 1.1.0, Phase A) and `sim_scenarios/` (Phase B and C District-view scenarios) |
| `my_data/` | Earlier US cooling-control experiments on CityLearn challenge datasets (legacy; see the end of this file) |
| `CityLearn/`, `cl/` | Local CityLearn clone and virtualenv (both gitignored) |

### Setup
```bash
python3.11 -m venv cl && source cl/bin/activate
pip install -r swiss/requirements-lock.txt      # CityLearn 3.3.0, torch 2.2.2, numpy 1.26.4, pandas 2.3.3, ...
```
Raw data are not in git; sources, licences and download steps are in `docs/reproduction.md` and `docs/data/data_source_registry.csv`.

### Common commands (from the repository root)
```bash
PYTHONPATH=. cl/bin/python -m pytest swiss/tests -q                      # full test suite (362 tests, about 20 minutes, includes real rollouts; tests needing raw data skip)
PYTHONPATH=. cl/bin/python -I swiss/experiments/run_baselines.py        # baseline controllers, full year
cl/bin/python -I swiss/contract/export_v1.py                            # data contract v1 sample for the dashboard (about 5 minutes)
cl/bin/python -I swiss/contract/export_v1.py --full --out web/public/bundle/sim_full   # full-year contract bundle (about 57 MB, about 5 minutes)
cl/bin/python -I swiss/contract/export_scenarios.py                                   # Phase B and Phase C scenarios of the district view (about 12 MB, about 4 minutes)
cl/bin/python -I swiss/validation/mechanism_check.py                    # mechanism-check report from the exported comparisons
PYTHONPATH=. cl/bin/python -I swiss/dashboard/build_bundle.py           # audit bundle (build on a clean committed tree)
PYTHONPATH=. cl/bin/python -I swiss/dashboard/lint.py --check-fresh     # dashboard guards: provenance, roles, carbon wording, freshness
cd web && npm ci && npm run dev                                         # dashboard on http://localhost:3000
```

### Where to read first
- `docs/phases/phase_d_completion_report.md`: the energy-community study, the one the site opens on.
- `docs/phases/phase_e_completion_report.md`: the extension (2026 export price, bootstrap, shared battery, the gap to the composite); `docs/summary/suissecl_summary.pdf`: a two-page summary of both studies.
- `docs/phases/phase_a_completion_report.md`, `phase_b_completion_report.md`, `phase_c_completion_report.md`: the six-building district, what was built, what was found, limitations.
- `docs/experiments/validation_reports/`: validation, cost-bound and climate-matrix reports.
- `docs/dashboard/data_contract_v1.md`: the simulation-to-dashboard data contract.
- `docs/architecture.md`, `docs/reproduction.md`, `docs/decisions/decision_log.md`, `docs/decisions/issues_and_risks.md`.

---

## Legacy: US cooling experiments (`my_data/`)
Reinforcement-learning experiments for district cooling control on CityLearn challenge datasets; kept for reference. The Swiss work above does not depend on it.

### Layout (legacy)
- `my_data/run.py` – baseline controllers (do nothing, hour rule, RBCs) on full CityLearn datasets
- `my_data/rl.py` – train SAC / MARLISA on the first part of a dataset, score on held-out later weeks
- `my_data/rewards.py` – composite reward (comfort, cost, carbon, peak, ramping; normalised, weights swappable)
- `my_data/make_report.py` + `metrics_template.html` – builds `metrics_overview.html`, a guide to all 21 KPIs
- `my_data/hpc/` – UBELIX (Slurm) setup and job script
- `my_data/results/` – district KPI tables (CSV)

### Setup (legacy)
CityLearn is not vendored here. Clone it next to this repo at the tested commit (the datasets live in its `data/` folder; the pip package does not ship them):

```bash
git clone https://github.com/citylearn-project/CityLearn.git
git -C CityLearn checkout 0eb78bc   # CityLearn 3.3.0
python3.11 -m venv cl && source cl/bin/activate
pip install -r my_data/hpc/requirements.txt   # citylearn 3.3.0, torch 2.2.2, numpy<2, pandas<3
```

`numpy<2` and `pandas<3` are required: the 2023 datasets use a PyTorch LSTM thermal model that fails under NumPy 2 with torch 2.2.2.

### Running (legacy)
```bash
python my_data/run.py [dataset ...]                    # baselines, default 2023 phase_3_1..3
python my_data/rl.py baselines                         # baselines on the held-out window
python my_data/rl.py scales                            # once: reward normalisation scales -> results/reward_scales.json
python my_data/rl.py sac_central --episodes 30 --reward composite --seed 0   # also: sac_decentral, marlisa
#   --weights comfort=1,cost=1,carbon=1,peak=1,ramp=1   (defaults shown)
CITYLEARN_DATA=/path/to/datasets python my_data/rl.py ...   # override dataset location
```
On UBELIX: run `my_data/hpc/setup_env.sh` once, then `cd my_data && sbatch hpc/train.sbatch <agent> --reward composite --seed 0`.

### Protocol (legacy)
Dataset `citylearn_challenge_2023_phase_3_1` (6 buildings). Train on steps 0-1535, evaluate on steps 1536-2207 (28 unseen days). All scores are CityLearn KPIs
normalised to CityLearn's conventional counterfactual (same buildings without storage and partial-load control, PV kept; lower is better).

### Outcome (legacy)
With equal weights the composite reward barely separated "cooling off" from "cooling to setpoint", so agents were paid for trading comfort away; a tuned rule
searched on this reward converged to cooling essentially off. Central SAC (2 seeds, held-out 28 days) reached cost 0.545, daily peak 0.603 and discomfort 0.706
(do-nothing: 0.350 / 0.565 / 0.977). The 2023 phase_3_1/3_2/3_3 datasets hold identical building, weather and price data, so they are one benchmark.
This track led to the Swiss work above, with a heating-dominated setup and a reward designed for it.
