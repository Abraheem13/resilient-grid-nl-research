# A7: G-screen of three SimBench MV feeders (FR ruling R2, pre-registration §A4.4)

| Field | Value |
|---|---|
| Agent | A7, Experimental Research Scientist |
| Date | 2026-12-22 |
| Task | `AGENT_REPORTS/_prompts/2026-12-22_A7_gscreen.md`. G1 procedure, unchanged, on the frozen candidates `1-MV-semiurb--0-sw`, `1-MV-urban--0-sw`, `1-MV-comm--0-sw`. |
| Status | **COMPLETE (K0 half of the G-screen).** All 3 candidates × 3 families were run, reported pass or fail. **Result: one cell is K0-active, `urban` family (ii), with a K0 ratio of 3.26 resting on 1 of 11 configurations. It goes to A5 for G2.** `comm` (ii) misses the threshold by 0.6 %, inside the seed spread (flag N-1). `semiurb` is inactive everywhere. Summary in §7. |
| Pilot folder | `/tmp/claude-0/s/127954732872/scratchpad/a7p3/gscreen/` (scratchpad only, no repo code). Base library: `../g1lib.py`. |
| Compute | At most 2 processes with 1 BLAS thread each; A5 shares the container. |

Tags: [MEASURED] means produced by my scripts in this session. [DECLARED] means a choice frozen here **before** any G1 number was computed for these feeders. [ANALYSIS] means my reasoning.

---

## 1. Readings declared before running [DECLARED, 2026-12-22, before any G1 computation on the candidates]

The only things computed before this section was written are a structural inspection (`insp.log`) and a check that the base case is feasible (`basechk.log`). No sensitivity, distance, IV or hull number had been computed.

### 1.1 What stays exactly as in G1
These follow A7 G1 §3 and pre-registration §A4.3:
- **AC truth:** the fixed-point Z-bus solver, validated against pandapower NR on **every** configuration × operating point used (≤ 1e-8 p.u.).
- **Sensitivity:** X = ∂|V|/∂Q from the polar Jacobian.
- **Nominal and normalisation:** X₀ = the base topology at the annual-mean snapshot (R3). ρ̄ = ρ/‖X₀‖₂².
- **Families:**
  - (i): k-means with k = 8 on hourly [load, PV, wind] (wind included where the feeder has Wind_MV), plus the peak snapshot and the maximum-reverse-flow snapshot.
  - (ii): for each tie, the loss-minimising branch exchange at peak load, plus all of them combined.
  - (iii): a single-line fault, then restoration with one tie. The result must be radial and fully energised, with 0.90 ≤ V ≤ 1.10 p.u. and line and transformer loading ≤ 100 %, checked at peak load with no PV and at maximum reverse flow.
- **Operating points** for (ii) and (iii): peak load without PV, maximum reverse flow, and the annual mean.
- **Hull:** the vertex-pair test with ρ̄ ≤ 0.1 and greedy pruning.
- **IV estimation:** closed loop, the 1547-like curve, dither a_d ∈ {0.10, 0.20}, σ_n ∈ {5·10⁻⁴, 2·10⁻³, 5·10⁻³}, 3 seeds, 7 days starting 3 days before the maximum-reverse-flow day. It runs on the base topology and on the p90 restoration configuration.
- **Budgets:** 7 d pooled for (i) and (ii); W = 2 h single-visit for (iii), with 24 h reported as well.
- **K0 decision point:** σ_n = 2·10⁻³ and a_d = 0.10. The secondary settings are reported only.

### 1.2 PV scaling
One factor s per feeder multiplies every sgen of type lv_RES and every type containing "PV" (here PV_MV). s is set so that peak(ΣPV)/peak(Σload) = 2.00 over the 2016 profiles, which is inside 2.0 ± 0.1:

| Feeder | s |
|---|---|
| semiurb | 3.600 |
| urban | 6.791 |
| comm | 6.366 |

- **lv_RES is PV-shaped on all three feeders:** it produces ≤ 0.03 % of its energy between 22:00 and 04:00 (`insp.log`).
- Wind_MV, Hydro and Biomass are not scaled.

### 1.3 DER buses (ambiguity A-1, flagged)
"The six largest PV buses" has two readings, and they give different sets on two of the candidates:
- **(a) G1 implementation:** the buses of the largest individual PV-type sgens, unique, taken in order of rated power. This is what G1 used on MV-rural (28, 17, 80, 12, 74, 82). I add a stable tie-break by sgen index.
- **(b) Literal reading:** the six buses with the largest *total* installed PV. On MV-rural this would have given 28, 41, 12, 17, 72, 74, so it differs from the frozen MV-rural set as well.

**Binding reading: (a).** The prompt says the G1 procedure is unchanged, and the pre-registered MV-rural cell already uses (a). **(b) is run as a declared, non-binding sensitivity** on the feeders where it differs. It cannot admit a feeder unless FR rules for (b).

| Feeder | (a) binding | (b) sensitivity |
|---|---|---|
| semiurb | 69, 12, 24, 25, 29, 32 | 69, 82, 98, 56, 12, 24 |
| urban | 119, 120, 121, 125, 132, 134 | same set |
| comm | 39, 21, 47, 52, 79, 88 | 39, 11, 21, 47, 52, 79 |

Inverter S = 1.1 × the scaled PV rating summed over the PV-type sgens at the bus. Q_max = 0.44 S.

### 1.4 Tie switches (ambiguity A-2, flagged)
**Ties = all open *line* switches (et = 'l').** This matches FR's counts of 8, 11 and 7.
- **urban:** its 4 open bus-bus couplers (busbar and base-station couplers) are excluded.
- **comm:**
  - its open bus coupler is excluded;
  - 3 of its 7 open line switches are remote-station circuit-breaker lines (switches 8, 221 and 225), not loop_line_switches. They are included because FR counted them.
- Every tie, once closed, creates exactly one cycle (`insp.log`).

### 1.5 Q limit (difference from R3, flagged)
- G1 used a constant Q_max = 0.44 S. R3 later fixed Q_max(t) = min(0.44 S, √(S² − p²)) for G2 and K2.
- "G1 procedure unchanged" means the constant 0.44 S is kept here.
- **[ANALYSIS]** With S = 1.1 P_rated, the two limits differ only when p > 0.99 P_rated, which is rare. The effect on the IV error is second-order. The dither amplitude is a_d · 0.44 S.

### 1.6 Hull bound (issue B-1, flagged, open at FR)
K0 uses the G1 identifiability hull: the declared vertex set of each family ∪ the (i) vertices, at ρ̄ ≤ 0.1. This is not A5's frozen controller hull 𝒱.

### 1.7 Entry rule
A feeder enters the K2 matrix iff some family is K0-active (at the decision point in §1.1) **and** its G2 mean ceiling is ≥ 0.5 % J_nc (A5). This report supplies the K0 half only. **Any K0-active family is listed for A5's G2.**

### 1.8 Change made during the run (A-3, flagged)
- **What happened.** The family (ii) script crashed on `urban`: six of its 11 rings close only through the two HV/MV transformers (two substation busbars), so the MV-only graph has no cycle.
- **Fix.** If no MV-only cycle exists, look for the loop in the graph that includes the transformers. Only lines are candidates to open.
- **Timing.** The fix was made after the crash and **before** any (ii) number existed for `urban`. Families (i) and (iii) and the other feeders are not affected.
- Rings handled by the fallback: 278, 282, 284, 286, 288 and 296. **The one K0-active configuration (ring 288) is one of them.**

---

## 2. Common results (all three candidates, binding DER rule (a)) [MEASURED]

**AC solver validation**, maximum |V_fixed-point − V_pandapower| over every configuration × operating point used:

| Feeder | Family (iii) | Families (i) and (ii) |
|---|---|---|
| semiurb | 3.2·10⁻¹² | 2.0·10⁻¹² |
| urban | 1.5·10⁻¹² | 6.0·10⁻¹⁴ |
| comm | 2.0·10⁻¹² | 8.0·10⁻¹³ |

All are ≤ 1e-8 p.u. Sources: `fam3_*_a.log`, `fam12_*_a.log`, and the `verr` field in the pickles.

**Pooled IV error** (relative to ‖X₀‖₂; a_d = 0.10; mean of 3 seeds; base topology). The run on the p90 restoration configuration agrees within 1 % on `urban` and `comm`. On semiurb it is 2–19 % higher in the 2 h to 7 d windows, and the gate uses the base value (same convention as G1). Source: `summ_iv_a.txt`.

| Feeder | ‖X₀‖₂ (p.u./MVAr) | σ_n | 2 h | 24 h | 3 d | 7 d |
|---|---|---|---|---|---|---|
| semiurb | 0.0198 | 5·10⁻⁴ | 0.922 | 0.171 | 0.116 | 0.078 |
| semiurb | | **2·10⁻³** | **2.881** | 0.620 | 0.409 | **0.289** |
| semiurb | | 5·10⁻³ | 7.405 | 1.544 | 1.029 | 0.727 |
| urban | 0.0159 | 5·10⁻⁴ | 0.455 | 0.113 | 0.067 | 0.043 |
| urban | | **2·10⁻³** | **1.853** | 0.451 | 0.265 | **0.171** |
| urban | | 5·10⁻³ | 4.799 | 1.126 | 0.662 | 0.427 |
| comm | 0.0149 | 5·10⁻⁴ | 0.558 | 0.133 | 0.072 | 0.045 |
| comm | | **2·10⁻³** | **2.005** | 0.486 | 0.281 | **0.178** |
| comm | | 5·10⁻³ | 5.192 | 1.210 | 0.702 | 0.448 |

**Per-seed 7-d error** at σ_n = 2·10⁻³ (one window per seed):

| Feeder | Seed values |
|---|---|
| semiurb | 0.299, 0.344, 0.223 |
| urban | 0.167, 0.150, 0.197 |
| comm | 0.190, 0.186, 0.159 |

- Halving rule: at a_d = 0.20 every error roughly halves (7 d: 0.144 / 0.086 / 0.089).
- Saturation: none on the base runs; ≤ 2.5 % on the semiurb restoration run.

**Dither voltage signature** (closed loop, paired against a_d = 0, σ_n = 2·10⁻³, DER buses). The RMS ΔV is **4–7× below σ_n = 2·10⁻³** on all three feeders. They are stiffer than `case33bw` (RMS 8.7·10⁻⁴) and less stiff than MV-rural (1.1·10⁻⁴).

| Feeder | a_d | RMS ΔV (p.u.) | max | max step-to-step | mean \|ΔQ\| (MVAr) |
|---|---|---|---|---|---|
| semiurb | 0.10 | 3.9·10⁻⁴ | 1.2·10⁻³ | 2.1·10⁻³ | 0.037 |
| semiurb | 0.20 | 7.8·10⁻⁴ | 2.4·10⁻³ | 4.3·10⁻³ | 0.073 |
| urban | 0.10 | 2.8·10⁻⁴ | 9.5·10⁻⁴ | 1.6·10⁻³ | 0.031 |
| urban | 0.20 | 5.6·10⁻⁴ | 1.9·10⁻³ | 3.2·10⁻³ | 0.063 |
| comm | 0.10 | 5.2·10⁻⁴ | 1.7·10⁻³ | 2.9·10⁻³ | 0.056 |
| comm | 0.20 | 1.0·10⁻³ | 3.4·10⁻³ | 5.7·10⁻³ | 0.112 |

**K0 margin** below is (largest directional residual inside the certified hull) / (pooled IV error at the decision point). K0 is active iff the ratio is > 1. Since the IV error scales ∝ σ_n, the noise level at which the result would flip is σ_n* = 2·10⁻³ × ratio.

---

## 3. Feeder 1: `1-MV-semiurb--0-sw` (s = 3.600; DER buses 69, 12, 24, 25, 29, 32; Q_max 2.75 / 0.33 × 5 MVAr) [MEASURED, `gate_a.log`]

**Families.**
- (i): 8 k-means regimes plus 2 extremes.
- (ii): 8 ring branch exchanges. The "combined" configuration is not radial (rings 235 and 237 both choose line 108), so by rule it is excluded.
- (iii): 113 faults → 108 restorable → **172 admissible configurations**; 5 faults have no tie in reach.

| Family | Configurations (vertices) | Distance median / max | Directional residual median / max (c* range) | Chebyshev radius | ρ̄_need (with (i)) | Hull at ρ̄ ≤ 0.1 | IV error at budget | **K0 ratio** | **K0** |
|---|---|---|---|---|---|---|---|---|---|
| (iii), W = 2 h | 172 (516) | 0.002 / 0.650 | 0.001 / **0.352** (0.75–1.57) | 0.496 | 0.021 | yes, all | 2.881 | **0.12** | **inactive** |
| (iii), 24 h (reported) | | | | | | | 0.620 | 0.57 | inactive |
| (ii), 7 d | 8 (24) | 0.000 / 0.319 | 0.000 / **0.165** (0.75–1.18) | 0.247 | 0.0003 | yes | 0.289 | **0.57** | **inactive** |
| (i), 7 d | 10 | 0.008 / 0.019 | 0.002 / **0.008** (0.98–1.01) | 0.014 | 0 | yes | 0.289 | **0.03** | **inactive** (scale-type) |

- Only 35 % of the (iii) configurations and 25 % of the (ii) configurations change X at the DER buses by more than 0.01.
- Settings not at the decision point:
  - (ii) passes 2/8 at σ_n = 5·10⁻⁴, and 1/8 at a_d = 0.20 with 7 d.
  - (iii) passes 33/172 at 24 h with σ_n = 5·10⁻⁴.
- **semiurb: K0 inactive in every family. Not sent to G2. The feeder cannot enter.**

---

## 4. Feeder 2: `1-MV-urban--0-sw` (s = 6.791; DER buses 119, 120, 121, 125, 132, 134; Q_max 0.62 MVAr each; both DER rules give the same set) [MEASURED]

**Families.**
- (ii): 11 ring branch exchanges; "combined" is not radial, so it is excluded by rule.
- (iii): 136 faults → 125 restorable → **171 admissible configurations**; 1 fault has no tie in reach.

| Family | Configurations (vertices) | Distance median / max | Directional residual median / max (c* range) | Chebyshev radius | ρ̄_need | Hull at ρ̄ ≤ 0.1 | IV error at budget | **K0 ratio** | **K0** |
|---|---|---|---|---|---|---|---|---|---|
| (iii), W = 2 h | 171 (513) | 0.000 / 1.259 | 0.000 / **0.892** (0.95–1.49) | 0.693 | 0.113 full → **0.084** after 1 dropped | yes, 170 of 171 | 1.853 | **0.48** | **inactive** |
| (iii), 24 h (reported) | | | | | | | 0.451 | 1.98 (9/171) | not the budget |
| **(ii), 7 d** | 11 (33) | 0.000 / 0.575 | 0.000 / **0.558** (0.95–1.00) | 0.288 | 0.030 | **yes** | **0.171** | **3.26** | **ACTIVE (1/11)** |
| (ii), 3 d (reported) | | | | | | | 0.265 | 2.11 | active |
| (i), 7 d | 10 | 0.002 / 0.007 | 0.000 / **0.002** (1.00–1.01) | 0.005 | 0 | yes | 0.171 | **0.01** | **inactive** |

- **The K0-active configuration** is ring 288: close tie switch 288, open line 123 (the loss-minimising exchange at peak load). The loop closes through the transformers (A-3). Its residual is 0.558 at its worst operating point.
  - The pass holds at σ_n = 5·10⁻³ (err 0.427) and at a_d = 0.20 (err 0.086). σ_n* ≈ 6.5·10⁻³.
  - The next (ii) configuration (ring 292) has residual 0.054. The pass rests on **one** configuration out of 11.
- **Dropped from (iii):** fault on line 14 restored via switch 286. Dropping it brings ρ̄_need from 0.113 to 0.084.
  - ρ̄_need over all families together is 0.113 before this drop; that number is not used by the per-family K0.
- **Only 8 % of the (iii) configurations change X by more than 0.01.**
- **urban: K0 ACTIVE in family (ii).** It goes to **A5 for G2** (urban-ii, ring 288 windows).
  - Entry also needs a G2 mean ceiling ≥ 0.5 % J_nc.
  - [ANALYSIS] By analogy with 33-ii, where the mean over all windows was 0.31 % and only the T5 sub-cell reached 0.93 %, a single strongly changed configuration among 11 may clear the floor only as a sub-cell. The rule tests the feeder's G2 *mean* ceiling, so FR should say whether a sub-cell like 33-ii-T5 is admissible here (Q-2).

---

## 5. Feeder 3: `1-MV-comm--0-sw` (s = 6.366; DER buses 39, 21, 47, 52, 79, 88; Q_max 3.82 / 0.59 × 5 MVAr) [MEASURED]

**Families.**
- (ii): 7 ring branch exchanges; "combined" is not radial, so it is excluded.
- (iii): 102 faults → 91 restorable → **121 admissible configurations**; 8 faults have no tie in reach.

| Family | Configurations (vertices) | Distance median / max | Directional residual median / max (c* range) | Chebyshev radius | ρ̄_need | Hull at ρ̄ ≤ 0.1 | IV error at budget | **K0 ratio** | **K0** |
|---|---|---|---|---|---|---|---|---|---|
| (iii), W = 2 h | 121 (363) | 0.000 / 1.100 | 0.000 / **0.840** (0.80–1.87) | 0.565 | 0.050 | yes, all | 2.005 | **0.42** | **inactive** |
| (iii), 24 h (reported) | | | | | | | 0.486 | 1.73 (6/121) | not the budget |
| (ii), 7 d | 7 (21) | 0.000 / 0.291 | 0.000 / **0.177** (0.80–1.00) | 0.150 | 0 | yes | 0.178 | **0.994** | **inactive, by 0.6 %** |
| (i), 7 d | 10 | 0.006 / 0.023 | 0.005 / **0.011** (0.99–1.02) | 0.019 | 0 | yes | 0.178 | **0.06** | **inactive** |

- **Near-threshold result (flag N-1).**
  - comm (ii) misses by 0.001: residual 0.177 against an error of 0.178 (σ_n* = 1.99·10⁻³). The configuration is ring 221 (close remote-station CB line switch 221, open line 15).
  - The per-seed 7-d errors are 0.190, 0.186 and 0.159, so the decision lies **inside the seed spread**.
  - Under the frozen rule (mean of 3 seeds) it is **inactive**. I have not added seeds, because that would re-parameterise after seeing the result.
  - It passes at a_d = 0.20 (err 0.089) and at σ_n = 5·10⁻⁴. Neither is the decision point.
  - Ring 221 is one of the three remote-station switches included under A-2. With A-2 read the other way (loop_line_switches only), comm (ii) would have no configuration above 0.01 at all.
- **comm: K0 inactive in every family as written. Not sent to G2.** N-1 goes to FR (Q-3).

---

## 6. Declared non-binding sensitivity: DER rule (b) (§1.3) [MEASURED, `gate_b.log`, `summ_iv_b.txt`]

| Feeder, rule (b) | (iii), 2 h | (ii), 7 d | (i), 7 d | Hull |
|---|---|---|---|---|
| semiurb (69, 82, 98, 56, 12, 24) | residual max 0.447 vs err 3.361 → 0.13, **inactive** | 0.264 vs 0.357 → 0.74, **inactive** | 0.008 vs 0.357, **inactive** | ρ̄_need 0.036 |
| comm (39, 11, 21, 47, 52, 79) | 0.840 vs 1.956 → 0.43, **inactive** | 0.177 vs **0.176 → 1.006**, "active" by 0.6 % | 0.011 vs 0.176, **inactive** | ρ̄_need 0.050 |

**Reading [ANALYSIS].** Rule (b) changes nothing on semiurb. On comm it flips family (ii) across the threshold by the same 0.6 % margin, in the other direction. That confirms N-1: comm (ii) is a knife-edge case, and its sign is set by which DER bus is swapped in, not by the physics. Under rule (b) comm is **not** admitted unless FR rules for rule (b).

---

## 7. Summary of the screen (binding readings) and hand-over to A5

| Candidate | (i) recurring | (ii) declared topology | (iii) restoration | Hull (ρ̄ ≤ 0.1) | Goes to A5 G2? |
|---|---|---|---|---|---|
| `1-MV-semiurb--0-sw` | inactive (0.03) | inactive (0.57) | inactive (0.12) | yes in every family | **no** |
| `1-MV-urban--0-sw` | inactive (0.01) | **ACTIVE (3.26; 1/11 configs, ring 288)** | inactive (0.48) | yes; (iii) after dropping 1 of 171 | **yes: urban-ii** |
| `1-MV-comm--0-sw` | inactive (0.06) | inactive, **0.994 (N-1, inside seed spread)** | inactive (0.42) | yes | **no** as written. FR may route it to G2 at its discretion (Q-3). |

The numbers in brackets are the K0 ratio at the decision point. Denominator: 3 candidates, 9 feeder × family cells. **1 cell is K0-active** (urban-ii) and 1 is near-threshold (comm-ii).

**For A5 (G2 on urban-ii)** [DECLARED inputs]:
- Feeder and declarations: §1.2 and §1.3 (rule a).
- The (ii) set: 11 branch exchanges (`fam12_urban_a.pkl`, key `cfgs2`).
- Hull vertices: (i) ∪ (ii) (ρ̄_need 0.030).
- K0-active configuration: ring288 (close switch 288, open line 123).
- X₀, per R3: `fam12_urban_a.pkl` key `X0`.
- IV error table: `summ_iv_a.txt`.

---

## 8. Limitations
1. **Thin pass.** Urban's (ii) pass rests on a single configuration (ring 288), found through the transformer-loop fallback A-3. The other 10 urban (ii) configurations change X by ≤ 0.054.
2. **Same simplifications as G1.** The constant Q_max is kept (§1.5). Restoration uses a single tie with line-level sectionalising. Feasibility is checked at two snapshots. The ext-grid voltage is fixed at 1.025 p.u. with no OLTC. The IV week is late May. There are 3 seeds.
3. **The PV scaling is a declared stress.** ×3.6–6.8 of the installed lv_RES and PV_MV is not a forecast.
4. **One budget is unsourced.** The 24-h (iii) results (urban 9/171, comm 6/121 above the error) are reported only; the restoration-to-repair dwell has no source (A4.3).

## 9. Issues identified and open questions
- **Q-1 (A-1, DER-bus rule).** Rule (a) (G1's implementation) was used as binding. FR should confirm, because rule (b) differs on semiurb, on comm and also on the frozen MV-rural set.
- **Q-2 (urban-ii).** Does the entry rule's "G2 mean ceiling" refer to the whole family or to a sub-cell restricted to ring-288 windows (as in 33-ii-T5)? This needs ruling before A5 reports.
- **Q-3 (N-1, comm-ii).** It is inactive by 0.6 % under rule (a) and active by 0.6 % under rule (b), and both are inside the seed spread. As written it does not enter. FR may want G2 run anyway, as a reported, non-admitting row.
- **Q-4 (A-2, comm ties).** The remote-station CB line switches were counted as ties, following FR's "7 open line switches". The near-threshold configuration uses one of them.
- **Q-5 (B-1).** K0 here uses the G1 identifiability hull. A5's frozen controller hull may differ.

## 10. What I could not do
- G2 for urban-ii; that is A5's step.
- Extra seeds for N-1; I did not add them, because that would re-parameterise after the result.

## 11. Sources and evidence
All evidence is in `/tmp/claude-0/s/127954732872/scratchpad/a7p3/gscreen/` unless noted.
- **Data and software:** SimBench 1.6.3 (2016 profiles, fetched at runtime, ODbL); pandapower 3.5.6; venv `a7/venv_grid`; 1 BLAS thread; ≤ 2 processes.
- **Library:** `gslib.py`, which wraps `../g1lib.py`.
- **Family (iii), run first:** `gs_fam3.py` → `fam3_*.log`, `fam3_*.pkl`.
- **Families (i) and (ii):** `gs_fam12.py` → `fam12_*.log`, `fam12_*.pkl`.
- **IV error and dither:** `gs_ivsim.py` → `ivsim_semiurb_a_urban_a_comm_a.json`, `ivsim_semiurb_b_comm_b.json`; summarised by `gs_summ_iv.py` → `summ_iv_a.txt`, `summ_iv_b.txt`.
- **Gate:** `gs_gate.py` → `gate_a.log`, `gate_b.log`, and the matching `gate_*.json`.
- **Pre-run checks:** `insp.py`/`insp.log` and `basechk.py`/`basechk.log` (structure and base feasibility only).
