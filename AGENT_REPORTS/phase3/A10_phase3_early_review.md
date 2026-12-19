# A10 — Early Gate 3 review of the Phase 3 package (independent critical reviewer)

| Field | Value |
|---|---|
| Agent | A10, Independent Critical Reviewer (external-journal stance; does not defend the team) |
| Date | 2026-12-19 (task prompt dated 2026-12-18) |
| Task | `AGENT_REPORTS/_prompts/2026-12-18_A10_phase3_early_review.md`: early Gate 3 review, in parallel with A5's last items |
| Reviewed | `docs/PHASE3_BRIEF.md` and everything it lists (PHASE0/1 briefs, FR Gate 1 and Gate 2 decisions); all Phase 3 reports: A7 G1, A5 G2/CERT (`case33bw` part; MV-rural and the I-035 fix are still being written, so not reviewed), A3 bibliography and protocol (+ master CSV), A6 method specification, A8 software and run plan, A9 figures and tables, A1 pre-registration draft v0.1; ISSUE_TRACKER I-033…I-036 |
| Status | **COMPLETE** for what exists. A5's MV-rural G2 and the I-035 fix were still running (`a5p3/code/mvr_*.py`, `deltaout2.py`) and are not reviewed. |
| Verdict | **NEEDS FIXES.** Not READY FOR PRE-REGISTRATION. Not RETHINK: the direction survives, but the paper must be re-centred on the null result and its physics, and two CRITICAL defects must be fixed before the freeze. |
| Pilot folder | `/tmp/claude-0/s/127954732872/scratchpad/a10p3/` (copies of the preserved scripts, plus my own checks; never run inside the repo) |
| Machine | Container, 4 vCPU Intel Xeon @ 2.10 GHz (OpenBLAS core SkylakeX), 15 GB RAM. Load average 7–10 during my runs, because A5's MV-rural jobs ran at the same time. Venv `a7/venv_grid`, one BLAS thread per process, `OMP/OPENBLAS/MKL_NUM_THREADS=1`. |

**Tags.** [RE-RUN]: I re-ran it in this session. [MEASURED-A10]: a new check of mine. [ANALYSIS]: my reasoning. [FACT]: from a named report or file. Severity is **CRITICAL** (blocks the freeze or would sink the paper), **MAJOR** (must be fixed or answered before submission) or **MINOR**.

---

## 0. Bottom line

1. **The numbers reproduce.** I re-ran 7 central numbers. G1 and G2 match exactly, or within seed noise (§1).
   - **A6's hull exit of 0.57 % is an artefact.** It comes from an under-converged FISTA projection. With an exact projection the value is 0.16 %.
   - **The real problem is bigger, and A6 did not see it.** All hull vertices were computed at q = 0. At reactive set-points the controller actually applies, the true sensitivity lies **2–6.5 %** of ‖X₀‖₂ outside the hull, and up to 19 % at feasible ±Q_max points.
   - With those points added as vertices, **A5's certified (ρ, ε) = (0.1, 0.1) fails the exact contraction test (1.00067 > 1)**. The current certificate therefore does not cover the plant in closed loop (**CRITICAL C-1**).
2. **The K2 "win" cannot happen, by construction (CRITICAL C-2).**
   - A1's strict K2 needs a reduction of ≥ 1 violation-minute (VM). A5 shows that every certified method, including no learning, has 0 VM on `case33bw`.
   - KR-2 also leaves only one cell above the cost floor: (ii)-T5. Its label is operator-known.
   - The draft still calls (iii) "the only NL-positive-possible cell" (H5, C6).
   - As written, the pre-registration can only produce tie, lose or inconclusive. A reviewer will call this a rigged null unless it is stated openly and the endpoints are redesigned **before** the freeze.
3. **Is there still a paper? Yes, but only as a well-explained null and value-of-information paper.** It is not a benchmark in which "the learning arms compete" (§4).
   - The honest headline: in PV-rich radial feeders under a stability-certified OFO, a better sensitivity estimate is worth ≤ 0.3 % of the no-control cost and 0 violation-minutes.
   - The physics behind it is clear and checkable: scale-type load/PV regimes; feedback makes the cost only second-order sensitive to model error; an AC library already captures 86 % of the topology value; residual violations are limited by reactive capability.
   - With that framing, Energies, which has a direct precedent (10.3390/en19235922), can accept the paper. With a "benchmarking learning" framing in which every AI arm ties, the paper is exposed in an "AI-Enabled" special issue.
4. **The reports are internally inconsistent on items that must be frozen:**
   - the X₀ definition (A5 uses a different X₀, so ρ̄ = 0.073 vs 0.088 for the same ρ);
   - the hull vertex set (110 / 112 / 374 / 612 vertices);
   - ρ and the OFO step size;
   - arm counts and the main-8 list;
   - tuning protocol (30 random trials vs 32 Sobol trials; 3 draws × 1 seed vs 2 × 2);
   - cell IDs (C1…C13 vs C1…C5 vs 33-i);
   - a "family (iv)" that FR X3 withdrew (§3).
5. **Compute:** A8's timing reproduces; my runs are 18–30 % *faster*, so A8 is conservative. The new fact that the workstation runs Windows with 32 GB RAM changes the determinism and multiprocessing plan, but not the budget (§5).

**My estimate of readiness for the freeze: about 65 %.** G1 is done. G2 is done for `case33bw`. Methods are specified. The run plan exists. Still open: the certificate re-derivation, the K2/outcome-table redesign, the consistency pass, MV-rural G2 and the FR rulings.

---

## 1. Re-checks of central numbers [RE-RUN]

Scripts were copied from `AGENT_REPORTS/phase3/pilot_code/` (and from `a5p3/code/` for A5, whose scripts were not preserved; see m-1) into `a10p3/`. The inputs were regenerated from scratch, not copied as pickles: `fam3.py` and `fam12.py` were run for `case33bw`, and `prep.py`, `lib.py` and `cert3.py` were run for A5.

| # | Owner | Claimed | My re-run | Verdict | Evidence (`a10p3/`) |
|---|---|---|---|---|---|
| R1 | A7 (G1) | Family (iii) `case33bw`: 28 admissible configurations; solver vs pandapower 5.8·10⁻¹¹ p.u. | 28; 5.8·10⁻¹¹; 21 of 32 faults restorable by one tie | **Reproduced** | `a7/fam3_case33bw.log` |
| R2 | A7 (G1) | Pooled IV error, `case33bw`, σ_n = 2·10⁻³, a_d = 0.10: 0.553 (2 h), 0.135 (24 h), 0.049 (7 d); 0.274 at a_d = 0.20 | 0.553 / 0.135 / 0.049; 0.274 (3 seeds, 7 d) | **Reproduced exactly** | `iv_sub.py` → `iv_sub.log` |
| R3 | A7 (G1) | (iii) max directional residual 0.636; 1/28 configurations above the IV error at 2 h; 13/28 at a_d = 0.20; 18/28 at 24 h; ρ̄_need 0.058; all families 0.060 | 0.636 (second 0.413); 1 / 13 / 18; 0.058; 0.0603 | **Reproduced.** The pass hangs on one configuration, with a 15 % margin. | `g1_chk.py` → `g1_chk.log` |
| R4 | A5 (G2) | (iii) W = 2 h step-1 ceiling vs oracle bank: mean 0.161 %, p90 0.502 %, max 4.78 % of J_nc; VM ceiling 0; lib_ML accuracy 17 %; IMM weight on the truth 0.38 | **0.154 % / 0.490 % / 4.99 %**; VM 0 for every controlled method; 0.17 / 0.39 | **Reproduced.** My run is an independent noise replicate: A5's (iii) jobs used seeds 120–791 and mine 0–671. The ceiling is seed-robust. | `res_iii_0.002_s0_pv0.65.pkl` → `an_iii_a10.txt` |
| R5 | A5 (CERT) | Union bank (374 vertices, PV = 0, q = 0): λ_min = −0.0720; ρ = 0.1, ε = 0.1 contraction 0.99791; ‖X₀,AC‖₂ = 1.172 (10-MVA p.u.) | −0.0720; 0.99791; 1.1720 | **Reproduced.** The bank, however, has no PV and no q vertices; see C-1. | `a5/` (`lib.py`, `cert3.py`, `cert_u.py`) |
| R6 | A6 (S7) | AC-truth X(t) outside 𝓗 by max **0.57 %**, median 0.11 % of ‖X₀‖₂ (2 d, base topology, q = 0) | A6's own FISTA code gives 0.0057 / 0.0011. **The exact QP (CLARABEL at 1e-12, cross-checked with NNLS) gives 0.0016 / 0.0001.** A full year at q = 0 gives max 0.0023. | **Not reproduced as a property of the plant.** The 0.57 % comes from FISTA stopping early (tolerance on the change in f every 25 iterations), so the "projection" is not the nearest point. | `proj_check_a10.log`, `hull_chk.log`, `hull_chk2.log` |
| R7 | A8 (timing) | `case33bw`, IV-RLS + hull projection every tick: 0.492 s per simulated day (loop); nominal 0.232 s/day; setup about 20 s | 7-day runs: **0.405 s/day** and **0.164 s/day**; setup 7.9 / 5.6 s (with load 7–10 on the host) | **Reproduced. A8 is conservative by 18–30 %.** | `t_ivrls7.json`, `t_nom7.json` |

**New checks behind C-1** [MEASURED-A10; `hull_chk*.py`, `hull_q*.py`]:
- **Distance of the truth to the A6/A7 110-vertex hull,** at reactive set-points the OFO actually uses, over 2 days in late May:
  - schedule-like q (absorbing at high PV, injecting at heavy load): max 2.4 %, median 0.9 %;
  - all q = −Q_max: max 6.5 %, median 2.9 %;
  - all q = +Q_max: max 2.8 %, median 2.4 %;
  - random q in the box over a full year: max 4.4 %, median 1.1 %.
- **New vertices.** At the 34 configurations × 3 operating points, I added the physically plausible q-extreme points: q = +Q_max at peak without PV; −Q_max at maximum reverse flow; ±Q_max at the mean. Voltages at these points stay within 0.913–1.041 p.u. These vertices lie up to **19 %** (median 2.1 %) outside conv(q = 0 set).
- **ρ̄_need of the union** rises from **0.0603 to 0.0825**, which is ρ = 0.093 in A5's units.
- **Exact contraction test,** max‖I − ε(SᵢᵀSⱼ + ρI)‖₂ over 248 vertices, in A5's units:
  - (0.1, 0.1): **1.00067 → not certified**;
  - (0.1, 0.15): 1.00224;
  - (0.12, 0.1): 0.99867 → certified.
  - The same test with the q = 0 vertices only gives 0.99746 (certified). The failure is therefore caused by the q-dependence.
- A5's `deltaout2.py` (in progress) already adds ±Q_max and PV vertices. This review sets the acceptance test for that fix (§6, C-1).

**One check that did *not* support my own hypothesis** [MEASURED-A10, `static_mismatch.py`].
- I expected the ridge ρ, which the hull certificate forces up, to be what kills the value of estimation.
- In a static fixed-point test (A5 bank, 400 over-voltage disturbances), the excess cost of using the base-topology X against the truth, as % of J_nc, is:

| ρ | Mean excess | Maximum excess |
|---|---|---|
| 0.01 | 1.07 % | 3.3 % |
| 0.1 | 0.85 % | 3.9 % |
| 0.3 | 0.68 % | 2.0 % |

- The dependence on ρ is weak, so "the certificate kills learning" is **not** a supportable headline.
- The supportable mechanism is second-order insensitivity. For T5, a sensitivity error of 77 % costs only 3.9 % of J_nc at the static fixed point.

---

## 2. Does the C-O2R paper still make an acceptable contribution? [ANALYSIS]

### 2.1 What G1 and G2 now say, together
- **Identifiability (G1).**
  - A learner can see a regime change within budget only on `case33bw` (ii) (5/5 at 7 d) and, marginally, (iii) (1/28 at 2 h).
  - On MV-rural it can see nothing: the dither signature is 10–20× below σ_n.
- **Value (G2, `case33bw`).**
  - The best no-learning baseline is within **0.31 %** (ii) and **0.16 %** (iii) of J_nc of the oracle bank, and **−0.02 %** in (i).
  - Every certified method has VM = 0. At PV ×2, violations are Q-capacity-limited and identical across estimators (ΔVM ≤ 0.04).
  - The only sub-cell above the 0.5 % floor is (ii)-T5, at 0.93 %. Its label is operator-known (the Baran–Wu reconfiguration is a commanded switching), so the realistic answer there is to send the switch state. A6's B7 has it, and a 30-min delay costs 0.93 %.
- **The learners cannot reach even these ceilings.**
  - The ceilings are measured against no-learning AC identifiers that are exact up to a pseudo-load scale.
  - A dithered learner pays a probing cost, and at 2 h its error is 0.55 of ‖X₀‖₂, against the identifier's near-exact library entries.
  - The honest prediction is **tie or lose in every cell, for every learner, NL or classical.**

### 2.2 What the paper can honestly claim (max set; every number cell-scoped)
1. **A pre-registered, gated protocol.** It runs a regime/identifiability gate (G1) and a value-of-information gate (G2) *before* any learner is evaluated, and both gates are reported as results.
   - This is the methodological contribution. The novelty template of FR §6.1-1 applies, with the D-006 caveat.
   - A3's anchor table, column P, supports it at abstract level only.
2. **A quantified, physically explained null.** "Under a stability-certified projected OFO on a PV-rich radial feeder, perfect knowledge of the sensitivity is worth at most X % [CI] of the no-control cost after topology switching or restoration, and 0 violation-minutes, because:
   - (a) recurring load/PV regimes are scale-type: directional residual ≤ 0.013 vs IV error 0.049;
   - (b) the closed-loop fixed point is only second-order sensitive to the model error;
   - (c) a no-learning AC library identifier recovers 86 % of the topology value;
   - (d) residual violations at high PV are capacity-limited."
   - Each part is backed by a G1/G2 number already in hand.
3. **Where the value actually is** (classical, not AI):
   - certified OFO vs no control: VM 102 → 0 per day, cost −84 %;
   - having the AC physics bank vs nominal in the 2 h after a switch: 2.3 % mean, up to 32 % of J_nc;
   - a prompt label: 0.15–0.93 %.
   - **A droop (B1) comparison is still missing from G2.** The SI's "measurable improvements" sentence needs it (m-6).
4. **The identifiability law.** The IV error scales as σ_n/(a_d √N), and the feeder stiffness (‖X₀‖·Q_max vs σ_n) decides whether any learner can see a regime. This gives a practical screening rule for operators.
5. **The NL design point and its twins** evaluated as pre-registered predicted-null arms, with TOST. This is a supporting result, not the headline.

**What it cannot claim:** any AI "improvement"; "resilience" (KR-1 should be ruled triggered, see §2.4); "stability-certified" for the plant until C-1 is fixed; that the null is unexpected (see M-4: OFO's robustness to model mismatch is established theory).

### 2.3 What would make it stronger, without cherry-picking
- **(S1) Make the null the headline.** Move the G1/G2 ceilings and their mechanism into the abstract and the contribution list, and keep the benchmark as the vehicle.
  - Title FR-A (the user chose "Keep FR-A") still fits. The change is in the abstract and contribution wording, and A9's §6.1 null template already has most of it. I do not recommend re-opening the title.
- **(S2) A pre-registered "held-out-library" cell** (A6 §7 already proposes it; FR should adopt it).
  - Withhold a pre-declared, seeded, stratified 7 of the 28 restoration configurations from every arm's library. They stay in 𝓗.
  - This is the only mechanism by which a learner can beat a library identifier: the first occurrence of an unmodelled configuration.
  - **Compute its G2 ceiling first** (library-without-held-out vs oracle). If it is below the floor, report that too. That is an honest, physics-based "learning cannot pay even here".
- **(S3) A declared feeder-screening rule instead of hand-picking a "weak" feeder.**
  - Freeze, now, a rule: (dither voltage signature at a_d = 0.10)/σ_n ≥ 1, and peak PV/load ≥ 1.
  - Freeze a candidate list: for example, the SimBench LV-rural and semi-urban feeders, plus IEEE-123 already in the stretch plan.
  - Run G1 and G2 (minutes to tens of minutes each with the existing code) on **every** candidate, and report all of them, passes and fails.
  - A feeder enters the K2 matrix only by the rule. This is the fair chance A7 I-G1-1 asks for, and it is not cherry-picking, because the denominator is reported.
- **(S4) Endpoints that can move.**
  - On `case33bw`, VM is 0 for every certified arm. Pre-register VM as a non-inferiority (safety) endpoint, not as a co-primary win criterion.
  - Either use the cost floor alone for "win" in cells whose VM ceiling is 0, or adopt A5's open question 2: a design in which residual violations depend on the estimate.
  - Decide this **before** the freeze. G2 ceilings are no-learning results, so using them to choose endpoints is not outcome hacking, provided it is logged as such.
- **(S5) Report the ceilings as functions** of a_d, σ_n, PV level and the controller step size, instead of one point. This turns the null into a map of when learning could pay, which reviewers in this SI will value. A small sweep fits inside the A8 headroom if C1 drops to the reduced set R (§5).

### 2.4 Rulings I recommend to FR (input to I-033, I-034, I-036)
- **KR-1: triggered.** The distance condition passes by one configuration with a 15 % margin, at the declared a_d. The premise has no latency source (A7 §4.5). G2 (iii) is below the floor.
  - Keep (iii) as a predicted-null `case33bw` cell, with the reduced arm set R.
  - No resilience wording anywhere.
- **Re-allocate C1's full-set budget** (29.7 CPU-h) to: 5 draws for C2; the held-out-library cell (S2); the screening (S3).
- **I-036:** adopt A6's L/H flags over A1's exclusion rule. X₀ = AC nominal everywhere, defined once (see M-1).

---

## 3. Internal consistency across the seven Phase 3 reports

| # | Item | A7 | A5 | A6 | A8 | A1 | A9 | A3 | Severity |
|---|---|---|---|---|---|---|---|---|---|
| K1 | **X₀ definition** | AC, base topology, **annual-mean** snapshot; ‖X₀‖₂ = 0.1064 p.u./MVAr | "X0_AC" = AC base topology at **α = 1.0 (peak-type), PV = 0**; ‖·‖ = 1.172 (10-MVA) = 0.1172 p.u./MVAr; claims "in A7's normalisation ρ̄ = 0.073" | annual mean (follows A7) | uses A7 | annual mean | annual mean; flags N-1 (AC vs LDF) | LDF/AC both mentioned in b̄_j | **MAJOR** |
| K2 | ρ̄ for ρ = 0.1 | ρ = 1.13 ρ̄ | 0.073 (with its own X₀) | pending | pilot uses **ρ̄ = 0.06**, α = 0.5/(‖X₀‖² + r) | 0.060 + margin, pending | report ρ̄ only | — | **MAJOR.** The same ρ is 0.088 in A7's normalisation, not 0.073. A5's sentence is wrong. |
| K3 | **Hull vertex set 𝓗** | 110 vertices: (i) 10 + X₀ + (ii) 15 + (iii) 84, q = 0, 3 operating points incl. PV | 374 vertices: 34 configs × 11 loads, PV = 0, q = 0. A 612-vertex set is in progress. | 110 (A7's) | 112 raw / 98 dedup | "all three families' vertices" | — | — | **CRITICAL** (C-1). ρ and ε were certified on a different set from the one projected onto, and neither set contains q-dependent truth. |
| K4 | OFO step | — | ε = 0.1 | α, pending | α ≈ 0.42 in A5 units (≈ 4× A5's ε, and not certified) | α (renamed from ε) | **α = Holm family-wise level** | — | MAJOR (symbol collision); MINOR for A8 timing |
| K5 | Arm count | — | 9 G2 methods | "14 Tier-1 arms" (B0–B10, U1, U2 = **13**); 17 with N0–N3 | F = 18 (+B_nc); C1 = 20; R = 10 | 17 | "17 non-oracle" (it includes U1/U2) | — | MINOR (arithmetic) |
| K6 | Main-8 methods | — | — | — | — | B0, B1, B2, B5, B7, B9/B10, N3, U1 | B0, B1, B2, B4, B5, B6, B10, N3 (+U1, U2, B7 as references) | — | MAJOR (must be frozen once) |
| K7 | Matched budget | — | — | learned writes, L/H flags, 32 Sobol trials, 2 draws × 2 seeds × 30 d | flops ± 5 % vs N3 "A1 §A7"; 30 trials × 3 draws × 30 d × 1 seed | flops ± 5 %, exclusion, 30 random trials | — | GEM-type | **MAJOR** (I-036 is open in three versions) |
| K8 | Cell IDs | — | (i)/(ii)/(iii), T1–T5 | — | **C1–C5 = run cells**; T1/T2 = tuning rows | **C1–C13 = outcome rows** | 33-i…MV-iii; OC-n; TP1–TP5 | — | MAJOR. C4 means "N1 vs B5" in A1 and "family (iv)" in A8. |
| K9 | "Family (iv) continuous/mixture" | — | — | J_mix generator within (i) | **runs as cell C4 (12.5 CPU-h)** | J_mix is a secondary metric in (i) | — | J_mix in FWT mapping | MAJOR. FR X3 withdrew it as a cell; A8 budgets an undefined cell. |
| K10 | K2 test arm in (iii) | — | — | N3 | N3 | **H5: "NL M0+M2" (= N2)**; C5: N3 | H-K2b: M2 | — | MINOR |
| K11 | NL-positive-possible cell | marginal (iii) | **only (ii)-T5** (KR-2) | (iii) (pre-A5) | full set in C1 and C2 | **H5/C6: (iii)** | 33-iii | — | **CRITICAL** (C-2: outcome table out of date) |
| K12 | Dither in the comparison runs | a_d = 0.10 | **none** in G2 | B0 dithered | all OFO arms | all OFO arms incl. U1/U2 | — | — | MAJOR. The G2 ceilings and the K2 runs differ in excitation. |
| K13 | Sub-15-min variability | OU 3 %/10 % | **none** | — | OU | OU | — | — | MINOR (state it in the G2 caption) |
| K14 | `case33bw` PV layout | 1 aggregate shape, ratio 1.05 | 6 distinct shapes, ratio **1.000** | A7 | A7 | 1.05 (share table) | 1.05 | — | MAJOR (FR2-2 says ≥ 1.0; 1.000 sits on the boundary) |
| K15 | Inverter Q limit | fixed ±0.44 S | min(0.44 S, √(S² − p²)) | fixed | fixed | fixed | 0.44 S | — | MINOR |
| K16 | (iii) admissibility rule | 0.90–1.10 p.u. at peak-no-PV **and** maximum reverse flow | V_min ≥ 0.90 at α = 1, no PV | — | — | A7 rule | — | — | MINOR (same 28 here; may differ on MV-rural) |
| K17 | U2 ("true X") | — | **unprojected** central differences | **projected** onto 𝓗 (the unprojected one is reported as "uncertified") | — | "AC Jacobian every tick" | — | — | MAJOR. FR1-6's ceiling definition depends on this. |
| K18 | Projection algorithm | — | none (estimates used directly, contraction checked) | **Wolfe (exact)** | **FISTA, 30 iterations** (inexact; timing proxy) | pending | — | — | MAJOR. Inexact projection biases learner arms and produced R6's artefact. |
| K19 | Secondary run order | — | — | — | Report: S1 = a_d 0.20, S2 = no-dither probe. **`budget3_setupfix.txt` has the reverse order** and other CPU-h values. | — | — | — | MINOR |
| K20 | κ | — | — | key of F_IV | — | P5 compute per step | key of M1; κ_abs in T_ε | — | MINOR (A6 proposes CPS) |
| K21 | Dates (KR-6) | — | "by 2027-02-12" | — | 2027-04-30 | full KR-6 table | after G1, by 2027-02-12 | — | consistent. **G1 and G2 dates are met early.** |
| K22 | W, σ_n, a_d, band | 2 h, 2·10⁻³, 0.10 | 2 h, 2·10⁻³ (5·10⁻⁴), none, 0.95–1.05 | same | same | same; band unsourced | same | — | consistent |

---

## 4. What would get the paper rejected (reviewer's view)

1. **"The benchmark is designed so that learning cannot win"** (C-2). The VM criterion has a 0 ceiling, the cost ceilings are below the floor, and the one eligible cell is operator-labelled. That is fatal unless it is stated up front as the finding and the endpoints are fixed before the runs.
2. **"Stability-certified" does not hold for the simulated plant** (C-1). Truth lies outside 𝓗 in closed loop, and the certified (ρ, ε) fail once q is included. Control reviewers check this first.
3. **The one active feeder is a 33-bus test case with author-added PV.** The second feeder is null by non-identifiability. The obvious objection is "your conclusion is an artefact of test-case choice" (M-3). The fix is S3 (declared screening with all feeders reported).
4. **The null is known in principle.** OFO with an approximate or constant sensitivity is robust to model mismatch, both theoretically (Colombino et al. 2019/2020, Chan et al. 2025, Hauswirth et al. 2024 survey) and experimentally (Ortmann et al., EPSR 2020). Without that positioning the result reads as unsurprising (M-4).
5. **The controller is slow.** The certified worst-case contraction is 0.99791 per minute, a time constant of about 8 h. Within W = 2 h only 22 % decay is guaranteed. "Stability-certified" with a settling time longer than the evaluation window invites the comment that the controller is too sluggish to need a good model. State the rate and justify it (M-5).
6. **Statistics:** with 3 schedule draws the hierarchical bootstrap is degenerate (A1 §A10.4). Five draws fit only for C1 + C2, and only if C1 is reduced (M-6).
7. **Strawman rivals:** Amuda-style, Xu-style and the twins are abstract-level reconstructions, with no IEEE Xplore search (D-006). The paper must say "-style" and explain the instantiation choices (known; M-7).
8. **SI fit:** "AI-enabled" with every AI arm null, and no HIL. This is survivable only with S1 framing and the A2/FR precedent (10.3390/en19235922). The optional pre-submission enquiry (FR1-12a) is now more useful than before. It is an outbound step and needs the user's go-ahead.

---

## 5. Compute (A8) with the new workstation facts [FACT: Windows, 32 GB RAM, core count unknown; C-O2R is CPU-only]

- **Budget unchanged.**
  - My timings are below A8's (R7), so 130 CPU-h (100 without C1) is an upper estimate for the arms A8 timed.
  - The heavy arms (B6 with N_b = 110, B9 at about 30k mult-adds per tick, N0–N3) are still allowances (I-A8-3).
- **Wall time:**
  - ≈ 130/(0.9 P) h, about 18 h at P = 8 physical cores;
  - **RAM is not binding.** Measured RSS per worker is 0.28–0.46 GB (A5's G2 and MV-rural workers), so 32 GB allows more than 30 workers. Under WSL2 the default memory cap is about half of host RAM (as far as I know; it is configurable), which still allows at least 16 workers.
  - **The binding unknown is the physical core count (U5). Ask the user for it.**
- **Windows-specific risks to fix in Phase 4 (MAJOR M-8):**
  1. **Bit-identity across OS is not achievable by `OPENBLAS_CORETYPE` alone.** The numpy/scipy/numba builds and libm differ between the Windows wheels and Linux. The cross-machine acceptance criterion must be A8's tolerance test (every metric within ≤ 1e-9 relative), with golden hashes **per platform**.
     - **Preferred: run the matrix under WSL2 (Ubuntu) with the same `uv.lock`.** That keeps the Linux wheels and the container's golden hashes, and it is what I-007 already suggested.
  2. **`multiprocessing` uses spawn on Windows.** The pilots rely on fork: `run_g2.py` uses `Pool(4, initializer=lambda: XC.update(XC))` with a `__main__`-computed global, which cannot be pickled under spawn and would fail.
     - The Phase 4 runner must pass state explicitly, set the thread pins in the environment before workers start, and guard every entry point with `if __name__ == '__main__'`.
  3. **Unattended runs of 18–36 h:** sleep, Windows Update restarts and Defender scanning of thousands of small result files.
     - The runner must be resumable, skipping runs whose `manifest.json` is complete.
     - Results go outside OneDrive and are excluded from real-time scanning.
     - Power settings should be fixed.
  4. **Confirm Windows wheels** (or use WSL2) for every pin: Python 3.13, numba 0.68.1, llvmlite 0.50.0, pandapower 3.5.6, simbench 1.6.3.
- **The GPU stays unused** (A8 §8). Nothing in A6's sizes needs it.

---

## Issues identified

### CRITICAL
- **C-1 (certificate premise; supersedes the scope of I-035).**
  - (a) A6's 0.57 % exit is a FISTA artefact. The exact value is ≤ 0.16 % at q = 0 (R6).
  - (b) The real gap: the hull vertices are computed at q = 0. At set-points the OFO applies, the truth lies 2–6.5 % outside, and up to 19 % at feasible ±Q_max.
  - (c) With q-extreme vertices, ρ̄_need = 0.0825, and **(ρ, ε) = (0.1, 0.1) fails the exact contraction test (1.00067)**. (0.12, 0.1) passes (0.99867).
  - (d) ρ was certified on A5's 374-vertex no-PV bank, while A6 and A8 project onto A7's 110/112-vertex set.
  - **Fix before the freeze:**
    - one frozen vertex set: configurations × load levels × {PV 0, rated} × feasible q-extremes;
    - ρ̄_need and the exact ε-contraction re-computed on it;
    - the projection 𝓗 = that same set;
    - truth-in-hull audited over a full year of closed-loop q, using an **exact** projection (Wolfe/QP, not fixed-iteration FISTA, which A5's `deltaout2.py` also uses);
    - a stated margin δ_out with its measured value.
  - Owner: A5. Checker: A6.
- **C-2 (pre-registered K2 cannot produce a win).**
  - A1's strict floor (cost **and** ≥ 1 VM) against a VM ceiling of 0 makes "win" impossible in every `case33bw` cell.
  - KR-2 leaves only (ii)-T5, which A1's outcome table does not contain: it predicts T in C3. H5/C5/C6 still call (iii) the NL-positive-possible cell.
  - **Fix before the freeze:**
    - rewrite H5 and the outcome table with A5's ceilings;
    - make VM a non-inferiority/safety endpoint where its ceiling is 0;
    - add (ii)-T5 explicitly, with the labelled-bank comparator;
    - state in the abstract template that all cells were predicted null from the G2 ceilings.
  - Owner: A1, with A5/A7 ratifying and FR ruling.

### MAJOR
- **M-1** X₀ and the normalisation are inconsistent (K1, K2). Define X₀ once: AC, base topology, annual mean. Re-express A5's ceilings, Chebyshev radii and ρ̄ in it; A5's "ρ̄ = 0.073 in A7's normalisation" is wrong (it is 0.088). Owners: A5, A9.
- **M-2** Freeze one set each, in A1: the arm list, main-8, tuning protocol (trials, sampler, draws × seeds), matched-budget rule (A6 flags), cell/ID scheme (A9's 33-i / OC-n / TP-n) and U2 definition (K5–K10, K17). Remove A8's cell C4 or define it (K9).
- **M-3** One active feeder with synthetic PV. Adopt the declared screening rule (S3) and the held-out-library cell (S2), each with G2 computed before any K2 run.
- **M-4** Positioning of the null. Add, and read before citing:
  - Ortmann, Hauswirth, Caduff, Dörfler, Bolognani, "Experimental validation of feedback optimization in power distribution grids", EPSR 2020, 10.1016/j.epsr.2020.106782. Crossref metadata VERIFIED in this session; no abstract via OpenAlex. Its relevance (OFO on a real grid with an approximate sensitivity) is as far as I know and must be confirmed by A3.
  - Hauswirth, He, Bolognani, Hug, Dörfler, "Optimization algorithms as robust feedback controllers", Annual Reviews in Control 2024, 10.1016/j.arcontrol.2024.100941. VERIFIED, abstract read: closed-loop robustness and model-free operation.
  - Neither is in the master CSV. The already-held Colombino TCNS 2020 and Colombino CDC 2019 "approximation error" bound should be used to explain the second-order insensitivity. Owner: A3, A5.
- **M-5** The controller's contraction rate (0.99791 per minute; about an 8 h worst-case time constant) is not reported anywhere. Report it, the implied settling time against W, and justify ε. Owner: A5, A9 (methods text).
- **M-6** Statistics: 3 draws are degenerate. Use 5 draws for the active cells, funded by moving C1 to the reduced set R. Owner: A8, A1.
- **M-7** A5's G2 ran without dither, OU variability or projection (K12, K13, K18). Re-run the eligible cell(s) with the K2 run conditions, or state the difference in the pre-registration. Owner: A5.
- **M-8** Windows workstation (§5): spawn-safe runner, per-platform hashes or WSL2, a resumable matrix, and the core count from the user. Owner: A8.
- **M-9** A8's projection proxy is 30-iteration FISTA (K18). Phase 4 must use A6's exact Wolfe projection, with a unit test against a QP to ≤ 1e-8. Owner: A8, A6.

### MINOR
- **m-1** A5's scripts are not in `pilot_code/a5p3/` (only the outputs are). The live `a5p3/code/` is being changed (`mvr_*`, `deltaout*`). Snapshot the G2 scripts that produced `an_ii_iii.txt` now (orchestrator).
- **m-2** A6 says "14 Tier-1 arms"; it is 13 (K5).
- **m-3** Symbol collisions: α (OFO step vs Holm level), κ (×3), ε (OFO step vs T_ε), T1 (topology vs tuning run). A9's symbols table lacks the OFO step size.
- **m-4** A8's secondary order and CPU-h differ between the report and `budget3_setupfix.txt` (K19).
- **m-5** The `case33bw` PV layout (1.000 vs 1.05) and the Q-limit model (K14, K15) must be frozen.
- **m-6** G2 has no droop (B1) row. The SI "measurable improvements" sentence (certified OFO vs droop) needs it.
- **m-7** Forssell–Ljung 1999 has still not been read (A3). Cite it only generically.
- **m-8** The voltage band, event rates, dwell and latency are unsourced. They are declared and swept; say so in Methods (A1 issue 6).

## Open questions
1. FR: accept KR-1 as triggered, with (iii) kept as a predicted-null cell using set R (§2.4)?
2. FR / A1: VM as a non-inferiority endpoint where its ceiling is 0, or a redesigned stress cell (A5 open question 2)? It must be decided before the freeze.
3. FR: adopt S2 (held-out library) and S3 (declared feeder screening) into the core, funded from C1's full-set budget?
4. User (through the orchestrator): the workstation's physical core count, and whether WSL2 may be used for the matrix.
5. User: go-ahead for the optional pre-submission enquiry to the Energies Editorial Office (FR1-12a). It is an outbound step.

## What I could not do
- Review A5's MV-rural G2 or its I-035 fix: still running.
- Time A6's heavy arms (they are not implemented), or measure workstation throughput.
- Read the Ortmann 2020 abstract or full text (OpenAlex has no abstract). Read full texts of Colombino 2020 or Hauswirth 2024; only metadata and abstract.
- Time on an idle host: A5's jobs kept the load at 7–10. My timings are therefore conservative, yet they are still below A8's.

## Sources consulted
- **Project files:** all files listed in the header; DECISION_LOG D-001…D-011; ISSUE_TRACKER I-001…I-036.
- **Crossref** `/works/{doi}` (UA `research-client/1.0`, this session):
  - 10.1016/j.epsr.2020.106782 (Ortmann et al., EPSR 2020-12): **VERIFIED** (title, authors, venue, date);
  - 10.1016/j.arcontrol.2024.100941 (Hauswirth et al., ARC 2024): **VERIFIED**.
- **OpenAlex:** abstract of 10.1016/j.arcontrol.2024.100941 read; none returned for 10.1016/j.epsr.2020.106782 (`a10p3/oa_abs.txt`).
- **Software:** Python 3.13, numpy 2.4.6, scipy 1.18.1, pandapower 3.5.6, simbench 1.6.3, cvxpy 1.9.4 (CLARABEL), numba (A8 pin); venv `a7/venv_grid`.
- **Data:** SimBench `1-MV-rural--0-sw` 2016 profiles (ODbL, from the installed wheel; not redistributed).
- **Evidence** (all in `/tmp/claude-0/s/127954732872/scratchpad/a10p3/`):

| Check | Files |
|---|---|
| R1–R3 | `a7/` (regenerated `fam3_case33bw.*`, `fam12_case33bw.*`), `iv_sub.py`/`.log`, `g1_chk.py`/`.log` |
| R4 | `a5/` (`prep.py`, `lib.py`, `cert3.py`, `cert_u.py`, `run_g2.py`, `sim.py`), `run_g2_iii.log`, `res_iii_0.002_s0_pv0.65.pkl`, `an_iii_a10.txt` |
| R5 | `a5/` outputs |
| R6 and C-1 | `a6/proj_check_a10.py`, `proj_check_a10.log`, `hull_chk.py`/`.log`, `hull_chk2.py`/`.log`, `hull_q.py`/`.log`, `hull_q2.py`/`.log`, `hull_q3.py`/`.log` |
| Static ρ check | `static_mismatch.py`/`.log` |
| R7 | `a8/episode_timing.py` (paths re-pointed), `t_ivrls7.json`, `t_nom7.json` |
