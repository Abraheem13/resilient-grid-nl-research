# A7: Experimental Feasibility Assessment (Deliverable 7, experimental part)

| Field | Value |
|---|---|
| Agent | AGENT 7, Experimental Research Scientist |
| Date | 2026-12-16 (started), 2026-12-17 (finished after an API-limit interruption) |
| Deliverable | D7 Research Feasibility Assessment: experimental part (testbeds, datasets, baselines, metrics, statistics, compute, risks) |
| Status | **COMPLETE.** Some items are only partly verified; each is marked where it appears and listed under "What I could not do". |
| Venue context | The brief (`docs/PHASE0_BRIEF.md`) names the *Energies* SI. The orchestrator's later message and `DECISION_LOG.md` D-004 change the target to **IEEE Transactions on Smart Grid (TSG), regular paper**, with the Energies SI themes kept as the topical scope. **Conflict note:** this report follows the later instruction (TSG). |

**Evidence labels used in this report**
- **[FACT]**: checked at the source named in that row.
- **[MEASURED]**: I ran it in this container. Details are in §11.2.
- **[ANALYSIS]**: my own reasoning from the facts.
- **[HYPOTHESIS]**: not tested.

**Caveat on the timings:** all [MEASURED] timings come from a shared 4-vCPU, 15 GB container. Other agents were running at the same time (load average about 4.1). Treat the numbers as order-of-magnitude, upper-bound wall times. They are not benchmarks.

---

## 0. Executive summary

1. **No hardware-in-the-loop (HIL) or real-time claims can be made.** There is no physical HIL lab and no real-time simulator (RTDS, OPAL-RT, Typhoon). The realistic ceiling is **software-in-the-loop on open, phasor-domain (RMS) dynamic simulators and quasi-static power-flow simulators**.
   - The SI text explicitly welcomes "hardware-in-the-loop studies … experimental microgrids … field demonstrations".
   - In recent TSG abstracts, real-time or test-bed language is common in the grid-forming and virtual-inertia cluster: 18 of 100 sampled abstracts (§2.2).
   - This is the single largest evidence-bar gap. It is listed as an open question for the user (OQ-1).
2. **ANDES 2.0.0 is the strongest open option for the frequency-stability, virtual-inertia and grid-forming themes.** [FACT + MEASURED]
   - Licence: GPL-3.0-or-later.
   - It has grid-forming models (`REGF1` droop, `REGF2` VSM, `REGF3` dVOC), VSG models (`REGCV1`, `REGCV2`) and stock IEEE 14/39, Kundur, WECC, NPCC and Nordic44 dynamic cases.
   - It now ships a **Gymnasium environment** (`andes.rl.AndesEnv`).
   - Measured cost: a 20 s time-domain simulation of IEEE-39 or Kundur takes about 1 s of wall time; one RL step with 0.1 s control interval takes about 6 ms; SB3 PPO trains at about 60 env-steps/s on CPU.
3. **Grid2Op 1.13.0 + lightsim2grid 1.3.2 (MPL-2.0) is the strongest option for resilience, topology control and storage at transmission level.** Measured: 0.7 ms/step on the 14-bus grid and 1.3–1.8 ms/step on the 118-bus grid. **However, the full L2RPN datasets are hosted on huggingface.co, which is blocked in this container.** Only the bundled reduced test versions are usable here.
4. **Distribution-level voltage control has three good options:**
   - OpenDSSDirect.py with the IEEE 13/34/123-node feeders (measured 0.06–0.42 ms per snapshot solve);
   - pandapower 3.5.6 (BSD-3), which includes IEEE 33-bus `case33bw`;
   - PowerGridworld (BSD-3) and MAPDN (MIT).

   **For EV and storage energy management, use CityLearn 3.10.0 (MIT).** Its `2022_phase_all_plus_evs` dataset has 17 buildings and 8 EVs.
5. **Hydrogen:** I found no open, maintained RL benchmark. PyPSA (MIT) can model electrolysers and H2 stores at planning or dispatch level [ANALYSIS], but there are no electrolyser dynamics.
6. **Compute:**
   - Single-environment studies with 10 seeds × 5–6 methods at about 0.3M steps are **feasible on CPU** (about 80–200 CPU-h). This is borderline in this shared container and comfortable on a multi-core workstation.
   - Large, non-stationary Grid2Op-118 sequences with off-policy learners (about 400 CPU-h or more) are **not feasible in the container**.
   - Training memory-heavy neural modules (more than about 10M parameters) on long time series needs the RTX 5080.
   - The default PyPI wheel `torch 2.15.0+cu132` is compiled for `sm_120` [MEASURED via `torch.cuda.get_arch_list()`]. That is the Blackwell consumer architecture, so a stock install should support the RTX 5080. This is not tested on a GPU.
7. **Statistics:** use at least 10 seeds for headline results and at least 5 for ablations. Report IQM with 95% stratified-bootstrap CIs and probability of improvement (rliable). Use paired per-scenario tests on a fixed held-out disturbance set. rliable 1.2.0 installs and runs on Python 3.13 / numpy 2.5 [MEASURED].

---

## 1. Candidate testbeds and datasets (checked at source)

**How each column was checked**
- *Licence*: from the repository LICENSE file (read via shallow `git clone`) and from PyPI metadata (`pypi.org/pypi/<pkg>/json`).
- *Maintenance*: last commit on the default branch (from the clone) and the latest PyPI upload date.
- *Python*: PyPI `requires_python` and classifiers, plus my own install on Python 3.13.18.
- *Size*: installed `site-packages` directory size.

**Access note:** `github.com` web pages and `api.github.com` are blocked for this session (HTTP 403). Git-protocol clones and `raw.githubusercontent.com` work, so repository facts come from the clones.

**Time-scale codes in the "Simulates" column**
- EMT = electromagnetic transient
- RMS = phasor dynamics
- QS = quasi-static power flow / OPF
- MKT = market / dispatch / planning
- BLD = building / district energy

### 1.1 Simulators and environments

| Tool | Simulates | Licence (exact, at source) | Last commit / latest release observed | Python | Installed size | CPU-feasible? [MEASURED] | Data access |
|---|---|---|---|---|---|---|---|
| **Grid2Op** (`Grid2op/grid2op`) | QS: AC power flow per 5-min step; topology, redispatch, curtailment and storage actions; L2RPN environments | LICENSE.md: "Mozilla Public License Version 2.0"; PyPI `MPL-2.0` | Commit 2026-12-16; PyPI 1.13.0 (2026-12-16) | ≥3.8; classifiers 3.8–3.13; **imports on 3.13** | 33 MB (+ deps) | Yes. With the lightsim2grid backend, do-nothing steps take 0.70 ms (14-bus sandbox), 1.28 ms (118-bus `wcci_2022_dev`) and 1.80 ms (118-bus `idf_2023`). With the pandapower backend they take 19–48 ms. | Reduced test versions of 18 environments are bundled (`test=True`). **Full datasets download from `huggingface.co/datasets/grid2op/l2rpn-datasets` or an Azure blob (`grid2op-datasets/datasets.json`). Both are blocked here.** The dataset repo LICENSE is MPL-2.0. I found no separate licence statement for the data itself. |
| **lightsim2grid** | QS: fast C++ Newton power-flow backend for Grid2Op | LICENSE: "Mozilla Public License Version 2.0"; PyPI classifier MPL 2.0 | Commit 2026-12-04; PyPI 1.3.2 (2026-12-04) | cp39–cp314 wheels | 29 MB | Yes (see above) | None |
| **pandapower** | QS: power flow, OPF (PYPOWER interior point), 3-phase PF, short circuit, state estimation, time series. **No dynamics.** | LICENSE: "BSD 3-Clause License" (Univ. Kassel, Fraunhofer IEE) | Commit 2026-12-07; PyPI 3.5.6 (2026-10-07) | ≥3.10; 3.10–3.14 | 37 MB | `runpp`: 22–41 ms per call for case9 through case1888rte (Python overhead dominates). `runopp`: 0.12–0.33 s for case9 through case118. | Cases are bundled. |
| **PyPSA** | MKT/QS: linear OPF, unit commitment, capacity expansion, non-linear PF. **No dynamics.** | LICENSE: "MIT License … 2015-2026 PyPSA contributors" | Commit 2026-12-15; PyPI 1.4.0 (2026-10-09). The resolver installed **1.2.4** alongside Grid2Op because of the pandas<3 pin. | ≥3.11 | 3.5 MB (+ linopy, highspy) | Yes. A 3-bus + PV + BESS model over 8,760 hourly snapshots solves with HiGHS in **5.7 s**. | Example networks download from `data.pypsa.org`, **blocked here**. Self-built networks work. |
| **ANDES** (H. Cui, `curent/andes`) | **RMS** time-domain simulation, power flow, eigenvalue analysis. Models include `REGF1` "Grid-forming inverter using droop", `REGF2` "Grid-forming inverter with VSM control", `REGF3` "…with dVOC", and `REGCV1`/`REGCV2` "Voltage-controlled VSC with VSG control" (docstrings read in the installed package), plus REGCA1, REECA1, REPCA1, PVD1, ESD1 and PLL1/2. | LICENSE: GNU GPL ("ANDES … Copyright (c) 2015-2026 Hantao Cui"); PyPI `GPL-3.0-or-later` | Commit 2026-12-08; PyPI 2.0.0 (2026-03-12) | ≥3.11; 3.11–3.13 | 9.4 MB | Yes. A 20 s TDS takes 0.9–1.6 s for Kundur, IEEE-14 and IEEE-39. `andes.rl.AndesEnv`: 6 ms/step (dt = 0.1 s) and 3 ms reset. SB3 PPO trains at 62 steps/s. | Stock cases bundled: ieee14 (about 50 variants), ieee39, kundur (about 30 variants), wscc9, npcc, wecc, nordic44, GBnetwork, smib. |
| **PowerGridworld** (NREL) | QS: multi-agent Gym framework with an OpenDSS power-flow backend | LICENSE: "BSD 3-Clause License … 2021, Alliance for Sustainable Energy, LLC" | Commit 2026-11-15; **not on PyPI**. pyproject version 0.0.1. The README badge points to `NatLabRockies/PowerGridworld`, so the organisation may have been renamed (not confirmed). | `requires-python >=3.11`; README says 3.11–3.14 | Not measured | `pip install git+…` worked on 3.13 and `import gridworld` succeeded, with a warning that RLlib was absent. **No environment was run.** | No external data noted |
| **gym-anm** | QS: distribution active network management (AC power flow), Gymnasium API | LICENSE.md: "MIT License … 2020 Robin Henry" | Commit **2024-11-14**; PyPI 2.0.1 (2024-11-14). **Stale for about 2 years.** | 3.10–3.13 | 0.8 MB | `ANM6Easy-v0`: 15 ms/step; PPO trains at 66 steps/s | None |
| **CityLearn** | BLD: district demand response, batteries, heat pumps, **EVs** (v3); hourly, with some 15 s demonstration datasets | LICENSE: "MIT License … 2020 Jose Ramon Vazquez-Canteli" | Commit 2026-12-14; PyPI 3.10.0 (2026-12-14). The PyPI home page now points to `citylearn-project/CityLearn`. | ≥3.10; 3.10–3.14 | 6.9 MB | Random policy: 2023 phase-2 dataset (3 buildings) 39 ms/step; 2022 `plus_evs` (17 buildings, 8 EVs, 8,760 steps) 6.8 ms/step. SB3 on the 3-building dataset: **SAC 25 steps/s, PPO 57 steps/s**. | Its dataset fetcher calls `api.github.com`, which is **blocked here**. Workaround: sparse git checkout of `data/datasets/` (done). 36 datasets are listed. The repository is MIT; I found no separate data licence file. |
| **OpenDSSDirect.py** (+ DSS C-API / dss-python) | QS: unbalanced multi-phase distribution power flow, time series | OpenDSSDirect LICENSE: "Copyright 2017 Alliance for Sustainable Energy, LLC" (BSD-style text; PyPI classifier "Other/Proprietary License"). dss-python LICENSE: "BSD 3-Clause License". | OpenDSSDirect.py commit **2024-03-29**, PyPI 0.9.4 (2024-03-29); dss-python commit 2024-06-26. **Slow release cadence.** | Classifiers up to 3.12; **works on 3.13** | About 29 MB including the native backend | Snapshot solve: IEEE-13 0.06 ms, IEEE-34 0.36 ms, IEEE-123 0.42 ms | Feeders come from `dss-extensions/electricdss-tst` (licence: BSD-style; "Copyright (c) 2008-2024, Electric Power Research Institute"). Includes IEEE 13, 34, 37, 123, 8500 and 9500 and the European LV test case. |
| **py-dss-interface** | Same engine (OpenDSS) | LICENSE: "MIT License … 2025, Paulo Radatz" | Commit 2026-08-12; PyPI 2.3.0 (2026-02-16) | 3.9–3.14 | 34 MB | Imports on 3.13; no solve test | Same feeders |
| **GridCal → VeraGrid** (`SanPen/GridCal`) | QS/RMS/EMT. **The README claims** "RMS, EMT, short circuit, … OPF"; I tested only the import. | LICENSE.md: "Mozilla Public License Version 2.0"; PyPI `MPL2` | Repository commit 2026-12-16. **Renamed to VeraGrid.** `GridCalEngine` 5.4.1 (2026-02-02) **fails to import**: `AttributeError: module 'pulp' has no attribute 'LpStatusOptimal'` with pulp 4.3.1. `VeraGridEngine` 7.0.3 (2026-12-16) imports. | Classifier 3.10; `>=3.8` | VeraGridEngine 112 MB | Import only | None |
| **PowerModels.jl** (LANL) | QS: OPF formulation library. **Julia, not Python.** | LICENSE.md: "Copyright (c) 2016, Los Alamos National Security, LLC" (BSD-style with a US-government notice) | Commit 2026-11-30 | Julia (not installed) | – | Not tested. It would need a Julia toolchain plus a Python bridge, which is an extra reproducibility burden. | – |
| **PowerSimulationsDynamics.jl** (NREL-Sienna) | RMS dynamics with modular inverter models (outer, inner, filter, DC-side, frequency-estimator source files are present) | LICENSE: "BSD 3-Clause License … Alliance for Sustainable Energy, LLC and The Regents of the Univ…" | Commit 2026-11-06 | Julia | – | Not tested | – |
| **TOPS** (`hallvar-h/TOPS`, the former DynPSSimPy) | RMS dynamics in pure Python; has a `VSC(DAEModel)` class and an IEEE-39 case with all controls | LICENSE: "MIT License … 2022-present Hallvar Haugdal" | Commit 2026-11-24. PyPI has a package named `tops` 0.10.0 ("Tiny open power system simulator"); I did not confirm it is the same project. | ≥3.10 | – | Not installed | – |
| **pydae** (`pydae/pydae`) | RMS/DAE in Python; the docs include VSC and VSG controllers (`vsg_ll`, `uvsg`, `leon_vsg_ll`, `i_vsg_ll`) | Sub-package pyprojects say `license = {text = "MIT"}`; LICENSE files are in `packages/*`. **No top-level LICENSE.** | Commit 2026-12-13; PyPI `pydae` 1.10.0 (2026-12-13) | ≥3.10 | – | Not installed | – |
| **OpenModelica Microgrid Gym (OMG)** (`upb-lea`) | Averaged/EMT-level inverter control via OpenModelica FMUs, with a Gym API | LICENSE: "GNU GENERAL PUBLIC LICENSE Version 3" | Commit **2022-02-24, inactive for about 4.8 years** | Needs OpenModelica | – | Not tested. **Not recommended** because it is stale. | – |
| **pymgrid** (Total-RD) | Microgrid energy management | LICENSE: "GNU LESSER GENERAL PUBLIC LICENSE Version 3"; PyPI `GNU LGPL 3.0` | Commit 2023-05-01; PyPI 1.2.2 (2023-01-25). **Stale.** | – | – | Not tested | – |
| **SimBench** | QS benchmark grids with time series (LV/MV/HV) for pandapower | "The database called SimBench is made available under the Open Database License (ODbL 1.0) … individual contents … Database Contents License"; code is BSD-3 | Commit 2026-09-22; PyPI 1.6.3 (2026-09-22) | ≥3.11 | Wheel ≤91 MB | Not tested | Bundled |
| **Simulink / Simscape Electrical, PSCAD, PowerFactory, RTDS/OPAL-RT/Typhoon** | EMT / real-time | Proprietary | – | – | – | **Not available.** There is **no open Python equivalent with Simscape-level EMT inverter switching models.** VeraGrid's EMT claim is untested. | Licence needed (OQ-2) |

### 1.2 Datasets

| Dataset | Content | Licence / terms (at source) | Version / date observed | Access |
|---|---|---|---|---|
| **OPSD Time series** (`data.open-power-system-data.org/time_series/`) | Load, wind/solar generation and prices for European countries/TSOs at 15/30/60 min. "This package version only contains data provided by TSOs and power exchanges via ENTSO-E Transparency, covering the period 2015-mid 2020." | The package README has **no explicit data licence**, only an attribution requirement: "Open Power System Data. 2020. Data Package Time series. Version 2020-10-06. https://doi.org/10.25832/time_series/2020-10-06". The page footer says "Text is licensed under CC-BY". The processing code is MIT (GitHub LICENSE). **Primary-data terms are set by ENTSO-E Transparency. I did not check them** (host not reachable). | Version 2020-10-06; temporal coverage 2014-12-27 to 2020-09-30. **No update since 2020.** | Reachable. 60-min CSV is 130 MB (62 columns); 15-min CSV is 112 MB. DOI resolves (doi.org 302). |
| **Power-grid frequency database** (Rydin Gorjão et al.) | Frequency measurements from multiple synchronous areas | Not checked (osf.io not reachable) | Paper: *Nat. Commun.* 2020, DOI 10.1038/s41467-020-19732-7 (Crossref VERIFIED). Data DOI 10.17605/osf.io/m43tg resolves to osf.io. | osf.io blocked here |
| **Database of power grid frequency measurements** (Jumar et al.) | High-resolution frequency/voltage recordings | Not checked | arXiv 2006.01771 (arXiv API VERIFIED) | Hosting not checked |
| **Pre-processed power grid frequency time series** (Kruse et al.) | Pre-processed 1 s frequency series (CE, Nordic, GB) | Not checked (Zenodo not reachable) | Zenodo DOI 10.5281/zenodo.3744120 resolves; companion paper *IEEE Access* 2020, 10.1109/ACCESS.2020.3016477 (Crossref VERIFIED) | zenodo.org blocked here |
| **Inertia measurements** | I found no open dataset of measured system-inertia values in the reachable sources. Several TSOs publish inertia estimates on their own portals, but I could not reach or check them. | – | – | **Gap.** Inertia studies will have to use simulated ground truth. |
| **IEEE / benchmark transmission cases** | IEEE 9/14/30/39/118 and RTS-24 (pandapower `case9`, `case14`, `case_ieee30`, `case39`, `case118`, `case24_ieee_rts`). Dynamic data in ANDES: ieee14, ieee39, kundur, wecc, npcc, nordic44. PGLib-OPF. | pandapower: BSD-3 (bundled). MATPOWER: "The MATPOWER case files … are not covered by the BSD license" (each case keeps its original terms). PGLib-OPF: "Creative Commons Attribution 4.0 International license". | MATPOWER commit 2026-12-12; PGLib-OPF commit 2023-07-24 | Bundled or git |
| **IEEE distribution feeders** | IEEE 13/34/37/123/8500, European LV (OpenDSS); IEEE 33-bus Baran–Wu (pandapower `case33bw`, 33 buses confirmed); CIGRE LV/MV/HV (pandapower) | electricdss-tst: BSD-style (EPRI and DSS-Extensions copyright). Baran & Wu 1989 source: Crossref VERIFIED, 10.1109/61.25627. | electricdss-tst commit 2024-06-24 | git |
| **L2RPN datasets** | Multi-year 5-min chronics for the 14-bus and 118-bus environments | Dataset repo LICENSE is MPL-2.0. Data terms are not separately stated. | `grid2op-datasets` commit 2026-10-23 | huggingface.co (**blocked here**) |
| **MAPDN data** | 33-bus and 141-bus (plus a 322-bus) PV/load data for voltage control | Repo: "MIT License … 2021 Jianhong Wang" | Commit 2026-05-10 | huggingface.co (**blocked here**) |
| **CityLearn datasets** | 2020–2023 challenge data, EV data (2022), three-phase demonstrations | Repository MIT | See above | git (works) |

---

## 2. Testbed credibility by Special Issue theme

### 2.1 Theme to testbed matrix

The verdicts in this table are [ANALYSIS]. Compute figures come from the measured step costs in §1.

| Theme | Credible open testbed(s) | Fidelity ceiling | Main reviewer objection to expect | Compute per 1M agent steps (CPU) |
|---|---|---|---|---|
| **Frequency stability, virtual inertia, grid-forming** | **ANDES**: IEEE-39 / Kundur / NPCC with `REGF1-3` and `REGCV1-2` inserted. Classical baselines run as straight time-domain simulations. Alternatives: TOPS, pydae, PSID.jl. | RMS. **It cannot show** sub-cycle current limiting, PLL loss-of-synchronism in EMT detail, or switching effects. | "Averaged RMS GFM models are optimistic about fast dynamics", and "no HIL/real-time validation" | About 4.5 CPU-h with PPO at 62 steps/s; off-policy learners probably about 2× slower [HYPOTHESIS] |
| **Voltage control in inverter-dominated distribution** | OpenDSS IEEE-123/34/13; pandapower `case33bw` / CIGRE / SimBench; MAPDN (33/141-bus, MARL baselines; data blocked here); PowerGridworld | QS (no inverter dynamics). Volt-VAR is commonly evaluated this way. | Realism of PV/load profiles; unbalance (favours OpenDSS) | A full step is dominated by Python and agent overhead. Estimated about 1–3 CPU-h for PPO [ANALYSIS]. |
| **Microgrid / DER / storage energy management** | CityLearn; PyPSA (LP baselines); Grid2Op storage units (7 in the 118-bus environment) | Hourly energy balance; no network physics in CityLearn's classic datasets | "Toy" building counts | About 5–11 CPU-h for SAC/PPO at 25–57 steps/s (measured) |
| **Resilience and restoration** | Grid2Op 118-bus (topology, line outages, opponent environments such as `rte_case14_opponent`); pandapower/OpenDSS with switch reconfiguration | QS. **No protection or transient-stability checks during restoration.** | "Restoration without dynamic security checks" | About 1 CPU-h at roughly 300 steps/s (lightsim2grid plus PPO overhead) [ANALYSIS] |
| **EV / V2G** | CityLearn 2022 `phase_all_plus_evs` (8 EVs, 17 buildings); pandapower/OpenDSS with custom EV loads | Hourly | Small fleet; synthetic plug-in data | As above |
| **Hydrogen** | PyPSA (electrolyser as Link, H2 as Store; standard modelling pattern, **not tested**). No open RL benchmark found. | Dispatch-level only | No electrolyser dynamics; a weak "AI" angle | Optimisation only (seconds to minutes) |

### 2.2 What TSG reviewers are likely to expect (evidence from TSG abstracts)

I queried OpenAlex for IEEE TSG works (ISSN 1949-3053) published from 2024-01-01 and counted keyword mentions in the retrieved abstracts.

**Caveats:** this is a crude regex count. "real-world" matches generic phrasing. Search recall depends on OpenAlex. The regex list is in `oa_tally.py` (§11.2). The finding is [FACT about the abstracts] and [ANALYSIS] in interpretation.

| OpenAlex query | Hits / retrieved | Mentions (count of abstracts) |
|---|---|---|
| "reinforcement learning" | 221 / 100 | safe/constraint 36; "real-world/utility/field" 29; multi-agent 21; **IEEE 123-bus 10; IEEE 33-bus 9; IEEE 39-bus 5**; HIL/real-time/test-bed 2; 118-bus 2 |
| "virtual inertia OR grid-forming" | 279 / 100 | safe/constraint 21; **HIL/real-time/test-bed 18**; real-world 13; IEEE 123-bus 8; MATLAB/Simulink 5; PSCAD/EMT 5 |
| "continual learning OR meta-learning OR non-stationary" | 65 / 65 | real-world 21; safe/constraint 17; HIL/real-time/test-bed 5; 33/69/123/34-bus 2 each |

**Implications [ANALYSIS]:**
1. The IEEE 33-bus and 123-bus feeders are the de facto distribution testbeds in TSG RL papers. Both are available here.
2. Safety and constraint handling is expected.
3. Grid-forming and inertia papers in TSG often carry HIL or real-time evidence. **An RMS-only grid-forming paper is therefore weaker in TSG than an RL distribution-control paper.** A2 found the same pattern (`A2_jcr_q1_venues.md`: TSG paper 10.1109/tsg.2024.3466768 uses a real-time test bed).

---

## 3. Baseline landscape

### 3.1 Software implementations

| Family | Implementation | Licence (at source) | Status observed | Python 3.13 |
|---|---|---|---|---|
| PPO, A2C, SAC, TD3, DDPG, DQN | **Stable-Baselines3** (`DLR-RM`) | LICENSE: "The MIT License … 2019 Antonin Raffin" | PyPI 2.9.2 (2026-10-26); commit 2026-12-11 | **Yes [MEASURED]**. CPU throughput on Pendulum: PPO 2,034 steps/s, TD3 157 steps/s, SAC 98 steps/s. |
| TQC, RecurrentPPO, etc. | sb3-contrib | "MIT License … 2020 Stable-Baselines Team" | 2.9.2 (2026-10-26) | Installed |
| Single-file reference code | **CleanRL** | "MIT License … 2019 CleanRL developers" | Commit 2026-04-20. **PyPI `cleanrl` 1.2.0 requires Python `>=3.7.1,<3.11`.** | **Not pip-installable on 3.13.** Copy the source files instead. |
| General RL / MARL | Tianshou | "MIT License … 2022 Tianshou contributors" | 2.1.0 (2026-12-04) | Requires ≥3.11 (not tested) |
| | skrl | MIT | 2.1.2 (2026-11-14) | Not tested |
| | Ray RLlib | PyPI "Apache 2.0" | 2.61.0 (2026-12-05) | cp311–cp314 wheels; not tested; heavy |
| | PettingZoo (multi-agent API) | MIT | 1.28.0 (2026-11-30) | Not tested |
| MAPPO | `marlbenchmark/on-policy` | "MIT License … 2021 MAPPO contributors" | Commit 2024-07-18 | Not tested |
| MADDPG | `openai/maddpg` | "MIT License … 2018 OpenAI" | Commit **2020-04-06**; TensorFlow-1 era | **Practically unusable** [HYPOTHESIS]. Reimplement in PyTorch or use MAPDN's implementations. |
| MARL for voltage control | MAPDN | MIT | Commit 2026-05-10; README says Python 3.10, torch 2.9 | Not tested |
| Safe RL (CPO, Lagrangian) | **OmniSafe** (`PKU-Alignment/omnisafe`) | Apache License 2.0 | Commit **2025-03-17**; PyPI 0.5.0 (2024-05-04) | Not tested. Slowing maintenance. |
| Continual learning (supervised: EWC, replay, GEM, …) | **Avalanche** | MIT ("Copyright (c) 2020 ContinualAI") | PyPI 0.6.0 (2024-10-29); commit 2025-03-11 | Not tested. **I found no maintained continual-RL library**, so EWC and replay for RL must be implemented in-house. |
| Forecasting (LSTM/Transformer) | PyTorch | PyPI `license_expression`: "Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND ISC AND MIT AND Zlib" | 2.15.0 (2026-10-28) | **Yes [MEASURED]**. The default wheel is +cu132 and pulls about 3.0 GB of `nvidia-*` libraries even on a CPU host. `download.pytorch.org` (CPU wheels) is blocked here. |
| MPC / OPF baselines | Pyomo (BSD-3, 6.11.0), HiGHS/highspy (MIT, 1.16.1), pandapower OPF, PyPSA | As stated | Current | highspy installed and used by PyPSA [MEASURED] |

### 3.2 Baselines a TSG reviewer would expect, per theme [ANALYSIS]

| Theme | Classical baselines | Learning baselines | Continual / adaptive baselines |
|---|---|---|---|
| Frequency / GFM | Fixed-parameter droop (`REGF1`), fixed-parameter VSM/VSG (`REGF2`/`REGCV1`), a tuned adaptive-inertia rule (bang-bang or a rule based on \|dω/dt\|), and an "oracle" offline-tuned parameter set | DDPG/TD3/SAC/PPO tuning of H/D online | Fine-tuning, EWC, experience replay, a meta-RL (MAML-style) adaptation baseline |
| Voltage control | Local Volt-VAR (IEEE 1547-style curve; the standard text is not checked here), droop Q(V), centralised OPF/MPC (the upper bound) | MADDPG, MAPPO, IPPO/ISAC, a safe-RL variant (Lagrangian) | As above |
| Energy management / EV | Rule-based control (RBC; CityLearn has built-in RBC agents [HYPOTHESIS: not checked]), perfect-foresight LP (PyPSA/Pyomo) as the upper bound, receding-horizon MPC with forecast | SAC (CityLearn standard), PPO, MARL | As above, with forecaster baselines (LSTM/Transformer) |
| Resilience / restoration | Do-nothing, expert/greedy topology agents, MILP restoration | PPO/DQN topology agents (L2RPN lineage) | Scenario-shift evaluation (e.g., seasons, outages) |

---

## 4. Evaluation metrics

| Category | Metric | Notes |
|---|---|---|
| Frequency | Frequency nadir/zenith (Hz), max \|RoCoF\| (Hz/s, over a stated window such as 100–500 ms), settling time (into ±x mHz), steady-state error, COI frequency, frequency-deviation integral (ITAE) | Define RoCoF on the centre-of-inertia frequency with an explicit window. The per-step RoCoF from raw time-domain samples is noisy. |
| Voltage | Max/mean \|V−1\| (p.u.), fraction of time/buses outside [0.95, 1.05] p.u., reactive-power usage, network losses | |
| Safety | Constraint-violation rate and magnitude (thermal, voltage, SoC), episodes ended by simulator divergence or blackout | Grid2Op game-over rate; ANDES `crash_penalty` events |
| Economics / energy | Operating cost, curtailment (MWh), peak demand, ramping, carbon (CityLearn KPIs), regret relative to the perfect-foresight LP | |
| Resilience | Load served or energy not supplied during and after an event, restoration time, survival time (L2RPN score) | |
| Learning / adaptation | Return with IQM and CI; **adaptation speed** (steps until back within x% of pre-shift performance); **forgetting / backward transfer (BWT)** and forward transfer (Lopez-Paz & Ranzato, GEM, arXiv 1706.08840, VERIFIED); average performance over a task sequence | Define these in the protocol before running anything. |
| Deployability | Inference latency per decision (mean and p99, CPU, single thread), parameter count, memory, training wall-clock and energy (GPU-h, CPU-h) | Latency must be compared against the control interval (e.g., 100 ms for frequency support). |

---

## 5. Statistical protocol (recommended)

1. **Seeds.**
   - Headline comparisons: at least 10 independent training seeds per method.
   - Ablations: at least 5.
   - Seeds are fixed and listed before the run.

   Basis: Henderson et al., arXiv 1709.06560 (VERIFIED), shows results flip with few seeds. Colas et al., arXiv 1806.08295 (VERIFIED), gives power analysis for choosing the seed count. Agarwal et al., arXiv 2108.13264 (VERIFIED), shows few-run point estimates are unreliable.

   Compute check: 10 seeds × 6 methods is feasible at the "E2" scale (§6).
2. **Aggregate estimators.** Use the interquartile mean (IQM) and mean, with **95% stratified-bootstrap CIs**, performance profiles and **probability of improvement**, via `rliable`.
   - Licence: Apache 2.0. PyPI 1.2.0 (2024-08-12); classifiers stop at Python 3.8.
   - It **does run on 3.13 / numpy 2.5** [MEASURED API check with synthetic data: `get_interval_estimates`, `aggregate_iqm`, `probability_of_improvement`].
3. **Evaluation sets.** Train and test disturbance or scenario sets are separate and fixed, for example 100 held-out load-step or generator-trip events and held-out Grid2Op chronics.
   - Because all methods face the same scenarios, use **paired** tests per scenario: Wilcoxon signed-rank on the per-scenario metric, averaged over seeds.
   - Use **Holm–Bonferroni** correction across multiple baselines.
   - Report effect sizes (median difference with a bootstrap CI), not only p-values.
4. **Hyperparameter fairness.** Give every learning baseline the same tuning budget (e.g., N trials on validation scenarios only) and report that budget. Tune classical controllers with a stated procedure.
5. **Reporting.** Show learning curves with CI bands, per-scenario distributions (box or violin plots), failure counts, and all raw per-seed results in the repository.
6. **Reproducibility.**
   - Pin exact package versions. Resolver drift is real: PyPSA resolved to 1.2.4, not 1.4.0, next to Grid2Op.
   - Record hardware and thread counts.
   - Use deterministic seeds where the simulator allows. ANDES `reinit` resets are documented as deterministic in its tests; I did not verify this independently.

---

## 6. Compute budget feasibility

### 6.1 Assumptions

**Measured throughput:**
- On-policy learning (PPO): about 60 steps/s on ANDES and CityLearn, and an estimated about 300 steps/s on Grid2Op + lightsim2grid. The Grid2Op figure is env cost of 1.3–1.8 ms plus PPO overhead of about 0.5 ms from the Pendulum run, so it is [ANALYSIS].
- Off-policy learning (SAC/TD3): 25–157 steps/s, limited by one gradient update per env step on CPU.

**How the container numbers are derived:**
- Container wall time = CPU-h ÷ 4 cores, assuming perfect parallelism. The container is shared with other agents, so real wall time will be longer.
- Container sessions are not guaranteed to persist for days.

**GPU assumptions:**
- Small MLP policies gain little from a GPU, because the simulator is CPU-bound [ANALYSIS]. The workstation's **CPU core count is unknown** (OQ-4).
- For large neural memory modules I assume an effective **10 TFLOP/s** (bf16, about 6·N·D training FLOPs) on the RTX 5080. **This is an assumption, not a vendor specification;** I could not reach NVIDIA pages.
- For CPU I assume an effective 0.15 TFLOP/s.

### 6.2 Budget table

| Scale | Example design | Total agent steps or FLOPs | CPU-h (container) | GPU-h (RTX 5080) | Verdict |
|---|---|---|---|---|---|
| **E1 Pilot** | 1 testbed (ANDES Kundur or Grid2Op 14-bus) × 3 methods × 5 seeds × 200k steps, plus classical baselines on 100 events (about 1 s each) | 3M steps | About 3–14 (PPO) plus less than 0.1 for classical | About 0 | **Feasible in the container** (about 1–4 h wall) |
| **E2 Single-theme paper** | ANDES IEEE-39 with GFM/VSG units × 6 methods × 10 seeds × 300k steps. Evaluated on 100 held-out events per seed. | 18M steps | About 83 (on-policy at 60 steps/s) to about 200 (off-policy at about 25 steps/s) | About 0–10 (the GPU is optional) | **Borderline in the container** (about 21–50 h wall on 4 shared cores). **Feasible on the workstation** if it has 8 or more cores. |
| **E3 Non-stationary / continual sequence** | Grid2Op 118-bus with full L2RPN chronics, 4 regimes × 0.5M steps × 6 methods × 10 seeds | 120M steps | About 111 (PPO at about 300 steps/s) to about 400 or more (off-policy at about 80 steps/s) | Small | **Not feasible in the container.** The full data is also blocked here. Feasible on the workstation over several days, depending on core count. |
| **E4 Memory-heavy learned module** | A 20M-parameter multi-timescale memory model trained on OPSD (about 50k hourly steps × up to 62 series) or CityLearn trajectories; about 2×10⁸ sample-tokens; 5 variants × 10 seeds | About 2.4×10¹⁶ FLOP per run; 1.2×10¹⁸ in total | About 44 per run, so **about 2,200 in total** | About 0.7 per run, so **about 33 in total** | **GPU only.** The CPU route is infeasible. |

**Additional points [ANALYSIS]:**
- **Disk.** The Grid2Op + ANDES + SB3 venv is 7.5 GB, of which torch and `nvidia-*` take 4.2 GB. The container has 59 GB free, so disk is fine.
- **Memory.** All measured runs used less than 2 GB of RAM (not formally profiled).

---

## 7. Risks

| ID | Risk | Severity | Mitigation [ANALYSIS] |
|---|---|---|---|
| R-E1 | **No HIL or real-time platform**, yet the SI explicitly welcomes HIL and TSG grid-forming papers frequently report it (§2.2). | High | State "software-in-the-loop, RMS-domain" explicitly. Never use the words "real-time validated". Report measured inference latency against the control interval. Seek lab access (OQ-1). |
| R-E2 | **RMS fidelity for grid-forming control.** ANDES, TOPS and pydae are phasor models. Current limiting, PLL/EMT interactions and switching effects are absent or simplified. | High for the grid-forming theme | Keep claims to system-level frequency dynamics. Run sensitivity checks on model parameters. If feasible, cross-check a subset of results on a second RMS tool (TOPS or PSID.jl). |
| R-E3 | **Quasi-static simulators** (Grid2Op, pandapower, OpenDSS, CityLearn) have no dynamics. | Medium | Use them only for themes where QS evaluation is accepted (voltage, energy management, topology). |
| R-E4 | **Data access and licensing.** L2RPN and MAPDN data are on huggingface.co, OSF and Zenodo frequency data are blocked here, and OPSD has no explicit data licence (ENTSO-E terms unchecked). MATPOWER case files sit outside BSD. SimBench is ODbL. | Medium | Download on the workstation. Record hashes; Grid2Op's `datasets.json` gives sha256. Cite the DOIs and do not redistribute raw data in the repository unless the licence clearly allows it. |
| R-E5 | **Maintenance and compatibility rot.** gym-anm, OpenDSSDirect.py, OMG, pymgrid, `openai/maddpg` and the CleanRL PyPI package are stale or Python-capped. GridCalEngine 5.4.1 is broken against pulp 4.3.1. | Medium | Pin versions with a lock file (uv). Prefer actively maintained tools: ANDES, Grid2Op, pandapower, CityLearn, SB3. |
| R-E6 | **Licence contamination.** ANDES and OMG are GPL-3.0, and Grid2Op is MPL-2.0. | Low–medium | Keep project code under a GPL-compatible licence if it links ANDES, or keep ANDES as an external dependency. This needs a decision by A8 or the user (OQ-5). |
| R-E7 | **Statistical fragility of RL results.** | High | Follow §5. Use enough seeds, report CIs, and use paired tests. |
| R-E8 | **Sim-to-real gap and the sim-only critique.** Reviewers may ask about robustness to model mismatch. | Medium–high | Train on one parameter set and test on perturbed or held-out parameters (domain shift). Report degradation explicitly. |
| R-E9 | **Unequal tuning budget** between the proposed method and baselines. | Medium | Use a fixed, reported budget (§5.4). |
| R-E10 | **Compute contention.** The container is shared with other agents, and sessions can be interrupted, as this one was. | Medium | Run E2 and above on the workstation with checkpointing. |

---

## 8. Issues identified

1. **Venue switch.** HIL and real-time evidence is common in TSG grid-forming papers (§2.2), and our setup cannot provide it. **[ANALYSIS]** A theme that TSG accepts as QS or RMS simulation is lower-risk than a grid-forming paper: for example, distribution voltage control on IEEE-33/123, or energy management with EVs.
2. **Full benchmark datasets are not reachable from the container** (huggingface.co, osf.io, zenodo.org, data.pypsa.org, `api.github.com`). Full-scale experiments must run on the user's workstation.
3. **There is no open measured-inertia dataset** in the reachable sources, so inertia-estimation claims would rest on simulated ground truth.
4. **No hydrogen RL benchmark exists.** A hydrogen-centred study would need a self-built environment, with more validation burden.
5. **Several stated baselines lack maintained implementations:** MADDPG (original), continual-RL baselines and meta-RL baselines need in-house code. That adds implementation risk and needs code review.
6. **CPU torch wheels are unavailable here** (`download.pytorch.org` is blocked). Every venv pulls about 3 GB of CUDA libraries.

## 9. Open questions for the user

- **OQ-1:** Do you or a co-author have access to any HIL or real-time platform (OPAL-RT, RTDS, Typhoon HIL, dSPACE, a lab microgrid)? If not, the paper must be framed as software-in-the-loop simulation only.
- **OQ-2:** Do you have MATLAB/Simulink (Simscape Electrical) or PSCAD licences? They would allow an EMT cross-check of a subset of results.
- **OQ-3:** Can huggingface.co, zenodo.org and osf.io be reached from your workstation? The L2RPN, MAPDN and frequency data live there.
- **OQ-4:** What CPU (core count) and RAM does the RTX 5080 workstation have? E2 and E3 are CPU-bound.
- **OQ-5:** What licence will the project repository use? This matters for GPL (ANDES) compatibility.
- **OQ-6:** Which theme is preferred? This should be decided at Gate 1 together with A1, A4 and the R&D Director.

## 10. What I could not do

- **I did not open any GitHub web page or GitHub API endpoint.** Both are blocked (HTTP 403). Repository facts come from shallow git clones. Star counts, release pages and issue activity were not checked.
- **I did not do a GitHub-wide search for grid-forming/VSG Python models.** Search is blocked. I checked named candidates only (ANDES, TOPS, pydae, OMG, PSID.jl, gym-electric-motor). Other repositories may exist.
- **I did not download or test the full L2RPN, MAPDN, frequency (OSF/Zenodo) or PyPSA example datasets** (hosts blocked). Their data licences beyond the repository LICENSE files are unverified. ENTSO-E Transparency terms are unverified.
- **I did not run PowerGridworld, py-dss-interface, VeraGridEngine, TOPS, pydae, OMG, PowerModels.jl, PSID.jl, Tianshou, RLlib, OmniSafe, Avalanche or MAPDN.** Some were only installed and imported; others were only inspected.
- **I did not do any GPU testing** (no GPU here). The RTX 5080 throughput in §6 is an assumption.
- **I did not read IEEE TSG author guidelines or reviewer criteria** (ieee-pes.org is not allowed). §2.2 is inferred from OpenAlex abstracts.
- The smoke-test "frequency" numbers are crude: an unweighted mean of generator speeds, including tripped units. They are **not** metrics and must not be reused.
- An earlier segmented-stepping ANDES test (giving 2 ms/step) was **invalid**: the stability criteria stopped the simulation at t = 3.5 s. I discarded it and re-ran with `criteria=0` on `kundur_full` (7 ms/step) and with `AndesEnv` (6 ms/step).

## 11. Sources consulted and verification status

### 11.1 Software and data (checked at source on 2026-12-16/17)

- **PyPI JSON API** (`https://pypi.org/pypi/<pkg>/json`): grid2op, lightsim2grid, pandapower, pypsa, andes, gym-anm, citylearn, opendssdirect.py, dss-python, py-dss-interface, GridCalEngine, VeraGridEngine, stable-baselines3, sb3-contrib, rliable, gymnasium, torch, pettingzoo, tianshou, skrl, ray, avalanche-lib, pyomo, highspy, pypower, matpower, simbench, pandapipes, pymgrid, gym-electric-motor, cleanrl, omnisafe, pydae, tops.
- **Git shallow clones** (LICENSE text and last commit): Grid2op/grid2op, Grid2op/lightsim2grid, Grid2Op/grid2op-datasets, e2nIEE/pandapower, PyPSA/PyPSA, curent/andes, NREL/PowerGridworld, robinhenry/gym-anm, intelligent-environments-lab/CityLearn, dss-extensions/{OpenDSSDirect.py, DSS-Python, electricdss-tst}, PauloRadatz/py_dss_interface, SanPen/GridCal, lanl-ansi/PowerModels.jl, NREL-Sienna/PowerSimulationsDynamics.jl, hallvar-h/TOPS, pydae/pydae, upb-lea/openmodelica-microgrid-gym, upb-lea/gym-electric-motor, Total-RD/pymgrid, e2nIEE/simbench, MATPOWER/matpower, rwl/PYPOWER, power-grid-lib/pglib-opf, Open-Power-System-Data/time_series, DLR-RM/stable-baselines3, Stable-Baselines-Team/stable-baselines3-contrib, vwxyzjn/cleanrl, google-research/rliable, marlbenchmark/on-policy, openai/maddpg, Future-Power-Networks/MAPDN, ContinualAI/avalanche, PKU-Alignment/omnisafe, thu-ml/tianshou.
- **OPSD:** `https://data.open-power-system-data.org/time_series/`, `…/2020-10-06/datapackage.json`, `…/2020-10-06/README.md` (fetched).
- **OpenAlex** works API: TSG abstract tally (§2.2) and title searches.

### 11.2 Install and smoke-test log [MEASURED]

**Environment:** Python 3.13.18, uv. Venvs are under `/tmp/claude-0/s/127954732872/scratchpad/a7/`. The repository was not touched.

1. **`venv_grid`:** grid2op 1.13.0, lightsim2grid 1.3.2, pandapower 3.5.6, pypsa 1.2.4 (resolver), andes 2.0.0, gym-anm 2.0.1, opendssdirect.py 0.9.4, py-dss-interface 2.3.0, GridCalEngine 5.4.1, plus stable-baselines3 2.9.2 / torch 2.15.0.
   - All installed.
   - All imported except GridCalEngine (pulp error above).
   - Size: 7.5 GB.
2. **`venv_rl`:** stable-baselines3 2.9.2, sb3-contrib 2.9.2, rliable 1.2.0, citylearn 3.10.0, gym-anm.
   - Installed in 40 s (cached).
   - torch is `2.15.0+cu132`, with archs `sm_75…sm_120`.
3. **`venv_vg`:** VeraGridEngine 7.0.3. Installed and imported.
4. **`venv_pgw`:** PowerGridworld from git. Installed and imported.
5. **Smoke-test scripts:** `/tmp/claude-0/s/127954732872/scratchpad/a7/scripts/` (smoke_grid2op.py, smoke_andes3.py, smoke_andes_rl.py, smoke_dss.py, smoke_misc.py, smoke_citylearn_sb3.py, oa_tally.py).
6. **Hosts refused by the proxy during this work:** `api.github.com` and `github.com` (web), huggingface.co, data.pypsa.org, download.pytorch.org.
   - arXiv returned HTTP 429 once; the retry succeeded.

### 11.3 References (all VERIFIED unless marked)

| Reference | Identifier | Verification |
|---|---|---|
| Behrouz et al., Nested Learning: The Illusion of Deep Learning Architectures | arXiv 2512.24695 | arXiv API, title match |
| Cui, Li, Tomsovic, Hybrid Symbolic-Numeric Framework for Power System Modeling and Analysis (ANDES), IEEE TPWRS 2021 | 10.1109/TPWRS.2020.3017019 | Crossref |
| Thurner et al., pandapower, IEEE TPWRS 2018 | 10.1109/TPWRS.2018.2829021 | Crossref |
| Brown et al., PyPSA: Python for Power System Analysis, JORS 2018 | 10.5334/jors.188 | Crossref (2nd attempt) and OpenAlex |
| Marot et al., Learning to run a power network challenge…, EPSR 2020 | 10.1016/j.epsr.2020.106635 | Crossref |
| Marot et al., L2RPN retrospective | arXiv 2103.03104 | arXiv API |
| Henry & Ernst, Gym-ANM, Energy and AI 2021 | 10.1016/j.egyai.2021.100092 | Crossref |
| Vázquez-Canteli et al., CityLearn v1.0, BuildSys 2019 | 10.1145/3360322.3360998 | Crossref |
| Biagioni et al., PowerGridworld, e-Energy 2022 | 10.1145/3538637.3539616 | Crossref; arXiv 2111.05969 verified via arXiv API |
| Wang et al., MARL for Active Voltage Control (MAPDN), NeurIPS 2021 | arXiv 2110.14300 | arXiv API |
| Heid et al., OMG toolbox, JOSS 2020 | 10.21105/joss.02435 | Crossref (2nd attempt) |
| Meinecke et al., SimBench, Energies 2020 | 10.3390/en13123290 | Crossref |
| Coffrin et al., PowerModels.jl, PSCC 2018 | 10.23919/PSCC.2018.8442948 | OpenAlex record with this DOI. Crossref returned nothing: **PARTIALLY VERIFIED.** |
| Baran & Wu, Network reconfiguration…, IEEE TPWRD 1989 (33-bus) | 10.1109/61.25627 | Crossref |
| Wiese et al., Open Power System Data, Applied Energy 2019 | 10.1016/j.apenergy.2018.11.097 | Crossref |
| OPSD Time series data package, version 2020-10-06 | 10.25832/time_series/2020-10-06 | doi.org resolves to the OPSD page |
| Rydin Gorjão et al., Open database analysis … power grid frequencies, Nat. Commun. 2020 | 10.1038/s41467-020-19732-7 | Crossref |
| Open Access Power-Grid Frequency Database (OSF) | 10.17605/osf.io/m43tg | doi.org resolves. Content and licence **not checked**. |
| Jumar et al., Database of Power Grid Frequency Measurements | arXiv 2006.01771 | arXiv API |
| Kruse et al., Predictability of Power Grid Frequency, IEEE Access 2020 | 10.1109/ACCESS.2020.3016477 | Crossref |
| Kruse et al., Pre-processed power grid frequency time series (Zenodo) | 10.5281/zenodo.3744120 | doi.org resolves. Content and licence **not checked**. |
| Raffin et al., Stable-Baselines3, JMLR 2021 | No DOI | **OpenAlex record only (W3216772467): PARTIALLY VERIFIED** |
| Huang et al., CleanRL | arXiv 2111.08819 | arXiv API |
| Agarwal et al., Deep RL at the Edge of the Statistical Precipice (rliable), NeurIPS 2021 | arXiv 2108.13264 | arXiv API |
| Henderson et al., Deep RL that Matters | arXiv 1709.06560 | arXiv API |
| Colas et al., How Many Random Seeds? | arXiv 1806.08295 | arXiv API |
| Schulman et al., PPO | arXiv 1707.06347 | arXiv API |
| Haarnoja et al., SAC | arXiv 1801.01290 | arXiv API |
| Fujimoto et al., TD3 | arXiv 1802.09477 | arXiv API |
| Lillicrap et al., DDPG | arXiv 1509.02971 | arXiv API |
| Lowe et al., MADDPG | arXiv 1706.02275 | arXiv API |
| Yu et al., MAPPO | arXiv 2103.01955 | arXiv API |
| Achiam et al., Constrained Policy Optimization | arXiv 1705.10528 | arXiv API |
| Ji et al., OmniSafe | arXiv 2305.09304 | arXiv API |
| Kirkpatrick et al., EWC, PNAS 2017 | 10.1073/pnas.1611835114 | Crossref |
| Lopez-Paz & Ranzato, GEM (BWT/FWT metrics) | arXiv 1706.08840 | arXiv API |
| Chaudhry et al., Tiny Episodic Memories | arXiv 1902.10486 | arXiv API |
| Finn et al., MAML | arXiv 1703.03400 | arXiv API, title match |
| TSG example with a real-time test bed (from A2) | 10.1109/tsg.2024.3466768 | Crossref, re-checked: record exists |
| Hu et al., MADRL voltage control, IEEE TSG 2022 | 10.1109/TSG.2022.3185975 | Crossref (2nd attempt) |
| IEEE 1547 Volt-VAR requirements | – | **UNVERIFIED.** The standard was not accessed. Mentioned only as a typical baseline. |
