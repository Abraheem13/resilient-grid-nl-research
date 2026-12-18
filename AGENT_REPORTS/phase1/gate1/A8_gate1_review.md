# A8 Gate 1 review: software and reproducibility feasibility of C-AC and C-O2

| Field | Value |
|---|---|
| Reviewer | A8, Software Engineering and Reproducibility Scientist |
| Date | 2026-12-18 |
| Reviewed | `A1_gate1_packet.md` (primary C-AC, backup C-O2); wave-1 reviews A10, RD, A5, A4, A7; A7 pilot code `pilot_code/a7g1/` |
| Venue | Energies (MDPI) Special Issue, per D-007, which supersedes D-004. TSG-specific points are dropped. |
| Status | **COMPLETE.** [MEASURED] marks output of my scripts in a fresh scratch venv (`/tmp/claude-0/s/127954732872/scratchpad/a8g1/`, Python 3.13.18, pandapower 3.5.6, SimBench 1.6.3, OpenDSSDirect.py 0.9.4, py-dss-interface 2.3.0, numpy 2.4.6). Nothing was installed outside that venv. No repo code, no git. |

## 1. Scope

**What I read:**
- the Phase 0 and Phase 1 briefs, including D-007;
- `GATE1_INSTRUCTIONS.md`;
- the A1 packet in full;
- A7's review in full, and all A7 pilot scripts and logs;
- A5's and A4's reviews (§3–§5 and §4);
- A10's review (§3–§5);
- RD's recommendation (§2–§6);
- I-008 and I-020…I-029;
- my own Phase 0 §7–§8 and Phase 1 header.

**What I re-checked by computation:**

| # | Claim (source) | Check | Result |
|---|---|---|---|
| R1 | A7 `window33.py` regime audit (A7 §2 table) | Re-ran an unmodified copy in my independent venv, without numba | **Bit-identical log** apart from the timing line: all 14 regimes and all pairwise distances |
| R2 | A7 BFS: "108 µs/PF, max \|ΔV\| 7.8e-12" (A7 §2); the log says 71 µs | Re-ran `bfs.py` 3× | 7.82e-12 p.u. confirmed. Timing was **74–134 µs**, so the report and the log differ by timing noise only (I-008) |
| R3 | "A validated sweep solver is needed for SimBench (transformer, rings)" (A7 §4.3) | Wrote an **independent** fixed-point AC solver (implicit Z-bus Gauss, the BFS-equivalent, on pandapower's Ybus). Compared it with pandapower NR (tol 1e-11) at 24 random profile points per feeder, PV ×2 on SimBench | `case33bw` 2.5e-12 p.u.; LV-rural1 1.2e-13; **MV-rural (101 internal buses, incl. HV/MV transformer) 1.2e-13**. 7–12 iterations. 57–142 µs/PF against 22–33 ms for pandapower: **about 200–400× faster** [MEASURED] |
| R4 | "IEEE-123 is available as OpenDSS scripts and solves in 0.39 ms" (A7 §2) | Solved `IEEE123Master.dss` with **two independent engines**: DSS C-API via OpenDSSDirect.py, and EPRI's C++ engine via py-dss-interface | 132 buses and 278 nodes, both converged. **max \|V₁ − V₂\| = 1.8e-14 p.u.** 0.49 ms/solve with the 7 regulators active; 0.05 ms with control mode off. A repeated seeded sequence was bitwise identical [MEASURED] |
| R5 | A7 `sb_stress.py`, MV-rural PV scaling | Inspected the code and SimBench MV-rural `sgen` types | **Bug** (§3, E1) |

## 2. Assessment from the software and reproducibility side

**Simulator stack (recommendation):**
- **Balanced feeders (`case33bw`, SimBench):**
  - **AC truth:** a fixed-point (BFS-class) solver built on pandapower's Ybus.
    - The R3 check shows that it handles transformers and SimBench topologies at ≤ 2.5e-12 p.u.
    - A7's condition 3 (≤ 1e-8 p.u. against pandapower) is therefore already met on 3 feeders × 24 points.
    - It must still be re-run for every topology in the pre-registered regime set.
  - **Reference and model build:** pandapower NR.
  - The bespoke tree-BFS (A7) is not needed.
- **IEEE-123 (unbalanced):**
  - It is not in pandapower (A7). **OpenDSS is the only practical AC truth.**
  - **Primary engine:** OpenDSSDirect.py (BSD-style NREL licence).
    - Its last PyPI release is 0.9.4 from 2024-03-29, and it has no Python 3.13 classifier. It runs on 3.13 through abi3 wheels.
    - That makes it a maintenance risk.
  - **Cross-check engine:** py-dss-interface 2.3.0 (EPRI engine, MIT, 2026-02, Linux wheels). It agrees with OpenDSSDirect.py to 1.8e-14.
  - **Software cost:**
    - a per-phase sensitivity (3-phase dV/dQ finite differences through the API);
    - pinning `controlmode`, because regulator taps change X and are themselves a regime;
    - an unbalanced extension of A5's theorems (A5/RD's task, not software).
  - **Feasibility: yes.** Solve cost is not limiting (≤ 0.5 ms).
- **ANDES (GPL-3.0) is no longer needed for C-AC or C-O2.** Dropping it removes the GPL constraint behind U6. It returns only if C-B is reactivated.

**Compute (container: 4 cores, 15 GB; workstation: RTX 5080):**
- **Per-run cost [ANALYSIS on R3 timings plus a micro-benchmark]:**
  - 1 simulated year at Δt = 1 min is 525,600 power flows at about 0.06–0.14 ms;
  - a light learner step costs about 0.09 ms [MEASURED: RLS on 36 parameters, spectral-ball projection and OFO step, `stepcost.py`];
  - AC-truth X checkpoints cost 7 power flows every 15 min;
  - total: **about 2–2.5 min/run.**
- **A7's matrix** (12 methods × 10 seeds × 2 feeders × 3 regime sets = 720 runs) is about **25–30 CPU-h**. This agrees with A7's 25–40 CPU-h.
- **The Gate 1 reviews inflate this about 20×:**
  - A4 lists about 23 baselines plus a 4-arm NL factorial, about 27 methods;
  - RD's phase diagram has 3 × 3 × 3 = 27 cells;
  - 27 × 27 × 10 seeds × 2 feeders = **14,580 runs, about 500–600 CPU-h**, before the heavier GP and in-context-transformer baselines;
  - that is about 5–6 days of wall time on the container and is not feasible within the usage limits.
  - **A pruned, pre-registered matrix is required** (condition S3).
- **GPU: not needed.**
  - All plant, estimator and OFO code is small dense numpy.
  - The only NN components are M2 meta-training and the small in-context-transformer baseline. Both are CPU-feasible at that size.
  - The RTX 5080 is optional, for those components only. Torch ≥ 2.8 (cu128) carries sm_120 (my Phase 0 §7).
  - The workstation's value is **CPU cores** for the run matrix. Its core count is unknown (U5).

**Seeds and determinism (I-008, extended) [MEASURED, `det.py`]:**
- At a fixed thread count, pandapower, the numpy solver and OpenDSS are bitwise reproducible across processes.
- **Results change bitwise with the OpenBLAS thread count (1 vs 4) and with numba installed vs absent.** The size of the change was not measured; round-off level is expected.
- **Performance trap:** with 4 BLAS threads, on a loaded machine, the MV-rural solve took 59 ms instead of 0.14 ms (about 400×), and pandapower took 247 ms instead of 32 ms.
- **Rules:**
  - `OPENBLAS_NUM_THREADS = OMP_NUM_THREADS = 1` per process, with parallelism across processes;
  - numba presence pinned in the lock file;
  - `np.show_config()` (BLAS build) and the OpenDSS engine version string recorded in `env.json`;
  - seeds from a `SeedSequence` tree;
  - **common random numbers**: exogenous, noise and dither streams keyed by (feeder, cell, seed) only, so all methods see identical disturbances (A7 condition 4), and learner-initialisation streams additionally keyed by method;
  - timings reported as the median of repeated runs on an idle machine.

**Licences and the MDPI data policy (D-007).** Read on 2026-12-18 at `mdpi.com/journal/energies/instructions` and `mdpi.com/ethics`:
- A **Data Availability Statement is mandatory**.
- Code "should" be released in a public repository (GitHub) or as supplementary material.
- Software names and versions and all run parameters must be stated.
- Data and code are encouraged to be FAIR and deposited in a trusted repository.
- GenAI use must be disclosed in Methods and Acknowledgments.
- Articles are CC BY.

| Asset | Licence (verified from) | Implication [ANALYSIS, not legal advice] |
|---|---|---|
| SimBench data | **ODbL 1.0 + DbCL** (`simbench` 1.6.3 LICENSE file); code BSD-3 | Figures and results are "Produced Works" and need attribution only. Any *published derived database* (processed profiles, modified grids, regime sets saved as files) must be ODbL (share-alike). **Do not redistribute it**: fetch at runtime with the pinned `simbench` version. Put any unavoidable derived SimBench files in a separate ODbL-licensed data deposit. |
| OPSD household data | **CC-BY-4.0** (OPSD `datapackage.json`, version 2020-04-15) | Redistribution is allowed with attribution. Prefer download plus SHA-256 check at runtime. |
| IEEE-123 `.dss` files | BSD-3 (EPRI / DSS-Extensions, `License.txt`) | The IEEE PES test-feeder terms are **not verified**. Cite the IEEE PES test feeders and the DSS conversion. |
| pandapower, numpy, scipy, dss-python, altdss | BSD | Compatible with any permissive repo licence |
| OpenDSSDirect.py | BSD-style with NREL clause 3: a research entity that *redistributes* it must publish its source | Depend on it through pip; do not vendor it. |
| py-dss-interface | MIT | Optional cross-check engine |
| ANDES | GPL-3.0+ | Not used, so it no longer constrains U6 |

**U6 recommendation:** code under **BSD-3 or MIT**, plus `LICENSE-DATA.md` listing per-asset terms, plus `CITATION.cff`, plus a Zenodo DOI for the release and the results archive. The DAS cites the SimBench, OPSD and Zenodo records.

**SIL / HIL / digital twin (SI "welcome" item).** Realistic evidence from this stack:
1. **Software-in-the-loop co-simulation.**
   - The controller and estimator run as a separate process. The OpenDSS/pandapower plant is a server.
   - Messages carry delay, loss and quantisation, with real-time pacing at the control period.
   - Report deadline misses and per-step latency. The measured 0.09 ms step against a ≥ 1 s period gives a margin above 10⁴.
   - HELICS 3.6.1 is on PyPI with Python 3.13 wheels, but its licence metadata is inconsistent (BSD field, MIT classifier). A plain socket loop is enough.
2. **"Digital twin" only in the narrow, honest sense:** the continually updated sensitivity estimate X̂, with its fidelity against AC truth reported over time.
3. **Not available:** CHIL/PHIL (no OPAL-RT, RTDS or Typhoon; U4 is unanswered), embedded-target deployment, and inverter EMT dynamics (the plant is quasi-static).
- **SIL must never be labelled HIL.**

**C-O2 fallback.**
- It uses the same stack. The protocol package becomes the product.
- That raises the software bar: an installable package, a documented plant/learner API, frozen regime-schedule files, tests and continuous integration, and a versioned Zenodo release.
- It is feasible. It adds about 1–2 weeks of engineering over C-AC [ANALYSIS].

**Repo layout proposal for Phase 4 (structure only, no code):**

```
pyproject.toml + uv.lock       # pinned; Python 3.13; numba policy explicit
LICENSE  LICENSE-DATA.md  CITATION.cff  README.md (reproduce in 3 commands)
src/<pkg>/
  plants/      fp_ac.py (Ybus fixed-point), opendss_plant.py, ldf.py   # one Plant API: step(q, exo) -> V, sens()
  data/        simbench_io.py, opsd_io.py (SHA-256 pinned), regimes.py (A7 dwell/gap generator)
  estimators/  iv_rls, mff_rls, kalman_rw, lpv_rls, banks/imm, gp_keyed, nl_keyed (M1, M2), ...
  control/     ofo.py, projection.py (spectral ball; hull QP per A5 §3.1), droop.py
  protocol/    metrics.py (J_rev, J_mix, T_eps, forgetting, violations), budget.py (matched-budget accounting)
  utils/       seeding.py (SeedSequence, CRN keys), env_capture.py, logging.py (JSONL)
configs/       one YAML per experiment
prereg/        frozen thresholds and run matrix; SHA-256 recorded in DECISION_LOG before any K2 run
scripts/       run_matrix.py, aggregate.py, figures/, sil/ (plant server + controller client)
tests/         solver vs pandapower <= 1e-8 on every feeder x topology; OpenDSS engine cross-check;
               seed reproducibility; certificate checks (r*, vertex pairs); metric unit tests
results/<run_id>/  manifests committed; bulk data to Zenodo
```

## 3. Errors or unsupported claims

- **E1 (A7 `sb_stress.py`, minor, conclusion unchanged).**
  - The PV mask `type.contains('PV')` selects only the 2 `PV_MV` units (0.32 MVA). The 90 `lv_RES` units (12.5 MVA) are left out.
  - The "DER buses" therefore include 4 arbitrary non-PV `sgen` buses.
  - Hence the flat MV-rural result: V_max 1.041 and 1.3 % for PV ×1–×6.
  - `sb_mv.py` scales `lv_RES + PV_MV` correctly and gives **1.6–2.5 %**.
  - A7 §2's "1.3–2.5 %" should read "1.6–2.5 %". The ≤ 3.8 % conclusion stands.
- **E2 (A7 pilot code portability, minor).**
  - `timing.py` hard-codes `a7/repos/edt/...`.
  - The scripts write outputs (`window33.json`, `sb_stress.json`) to the current directory, which is the repo if they are run there.
  - There is no lock file for `a7/venv_grid`.
  - Distance denominators differ between scripts: ‖X_LDF‖₂ = 1.014 in `window33.py`, ‖X_peak‖₂ in the `sb_*` scripts. Both are labelled "‖X_ref‖" in A7 §2.
  - This is fine for evidence. It must not carry into Phase 4.
- **E3 (packet §1.4 row 7; A10 M6; RD C2).** "IEEE-123 not checked" is answered: available and validated in OpenDSS (R4).
  - RD's C2 asks for it as the main testbed. In software terms that is feasible, but it adds the unbalanced sensitivity and theory work. The decision should weigh that.
  - **New relevance:** Amuda (TPWRS 2026) and Picallo (2022) both use IEEE-123 (A4 §2), so reviewers may expect it.
- **E4 (packet §1.4 row 7, "CPU only, 8–9 min per 17.6k PF").** It implies about 29 ms/PF, which is consistent with my 22–33 ms for pandapower. With the R3 solver the same work takes about 2 s.

**My own items:**
- I-008 is extended, not resolved. The thread-count dependence now covers numpy/OpenBLAS and numba as well as torch.
- My Phase 0 open question (OQ-5/U6) is answered by dropping ANDES.

## 4. Conditions before Phase 2/3

- **S1.** **AC truth:** the Ybus fixed-point solver for balanced feeders, and OpenDSS for IEEE-123. A test gates every pre-registered feeder × topology at ≤ 1e-8 p.u. against pandapower or the second OpenDSS engine.
- **S2.** **Determinism policy** as in §2: one BLAS thread per process, numba pinned, a CRN seed tree, and `env.json` capturing BLAS and engine versions.
- **S3.** **Freeze a pruned run matrix with a CPU-h budget before any K2 run.**
  - The full method list runs only in the cells predicted to matter; a reduced core set runs elsewhere.
  - Target ≤ about 150 CPU-h for the container, or state the workstation core count (U5).
- **S4.** **Data handling:** fetch SimBench and OPSD at runtime with pinned versions and hashes; no SimBench-derived files in the code repo.
- **S5.** **U6:** decide the repo licence (BSD-3 or MIT recommended), and draft the DAS wording now.
- **S6.** **Validation tiers:** SIL co-simulation is the SI's "real-time" evidence, labelled as SIL. No HIL claim unless U4 provides hardware.

## 5. Verdict

**APPROVE WITH CONDITIONS (S1–S6).**
- C-AC and C-O2 are software-feasible on CPU, and no GPU is needed.
- AC truth is now validated for SimBench (1e-13 p.u.) and IEEE-123 (two OpenDSS engines, 1e-14 p.u.).
- A7's regime audit reproduces bit-for-bit.
- The binding risk is run-matrix inflation (about 500–600 CPU-h), not tooling.
- This verdict is on feasibility. The scientific blockers raised by A10, A5, A4 and RD (I-028: memory value only on label-hidden directional regimes) are outside my remit and stand.

## Issues identified
1. **Run-matrix inflation:** about 14.6k runs, about 500–600 CPU-h, if all Gate 1 baselines and cells are adopted (Major, feasibility).
2. **I-008 extended:** results depend bitwise on BLAS threads and numba presence; multi-threaded BLAS causes a slowdown of up to 400× under load (Minor, reproducibility).
3. **E1:** `sb_stress.py` MV-rural PV-mask bug; corrected range 1.6–2.5 % (Minor).
4. **OpenDSSDirect.py is stale** (last release 2024-03) and carries an NREL redistribution clause (Minor, maintenance and licence).
5. **SimBench ODbL share-alike** applies to any published derived database (Minor, licence).

## Open questions
1. **User (U5):** how many CPU cores and how much RAM does the workstation have, and on which OS? This sets the feasible run matrix.
2. **User (U6):** BSD-3 or MIT for the code? Zenodo deposit acceptable?
3. **User (U4):** is any real-time or HIL hardware available? If not, SIL is the ceiling.
4. **FR / RD:** is IEEE-123 (OpenDSS, unbalanced) the main testbed (RD C2), or optional (A4, A7)?

## What I could not do
- I did not measure the size of the bitwise differences across thread counts and numba presence; I only detected them by hash.
- I did not time the GP, IMM or in-context-transformer baselines. Per-run costs above cover light learners only.
- I did not build a SIL prototype, and I did not install or test HELICS.
- I did not verify the IEEE PES test-feeder terms of use; that site was not checked.
- The licence implications are my reading of the licence texts, not legal advice.

## Sources consulted

| Source | Status |
|---|---|
| PyPI JSON API (2026-12-18): OpenDSSDirect.py 0.9.4, dss-python 0.15.7, dss-python-backend 0.14.5, py-dss-interface 2.3.0, pandapower 3.5.6, simbench 1.6.3, lightsim2grid 1.4.0, andes 2.0.0, numpy, scipy, numba, helics 3.6.1, mosaik 3.7.2 | VERIFIED (version, upload date, licence fields and classifiers) |
| `simbench-1.6.3.dist-info/licenses/LICENSE` (ODbL 1.0 + DbCL; code BSD-3) | VERIFIED (installed file read) |
| `data.open-power-system-data.org/household_data/latest/datapackage.json` → version 2020-04-15, CC-BY-4.0 | VERIFIED (fetched) |
| `dss-extensions/electricdss-tst` `License.txt` (BSD-3, EPRI / DSS-Extensions); IEEE-123 `.dss` files | VERIFIED (A7's local clone read) |
| `mdpi.com/journal/energies/instructions`, `mdpi.com/ethics`, `mdpi.com/about/openaccess` | VERIFIED (fetched 2026-12-18; DAS, code, GenAI and CC BY text quoted in §2) |
| Project files listed in §1; A7 pilot scripts | Internal |
| My scripts: `/tmp/claude-0/s/127954732872/scratchpad/a8g1/scripts/{fpgauss.py, dss123.py, det.py, stepcost.py}`; A7 re-run copies in `.../a8g1/a7copy/`; package metadata and `freeze.txt` in `.../a8g1/meta/` | Scratch (throwaway) |
