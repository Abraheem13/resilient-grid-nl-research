# A7 — Gate G1 (regime gate), Phase 3 wave 1

| Field | Value |
|---|---|
| Agent | A7, Experimental Research Scientist |
| Date | 2026-12-18 |
| Task | G1 regime gate: FR1-5, FR X2, KR-1 (prompt `AGENT_REPORTS/_prompts/2026-12-18_phase3_wave1.md`, section A7) |
| Status | **COMPLETE.** All three families ran on both feeders on AC truth. Family (iii) ran first. The label-latency source search is done; its result is "no direct source" (§4.5). |
| Pilot folder | `/tmp/claude-0/s/127954732872/scratchpad/a7p3/` (scratchpad only, no repo code) |

**Tags.** [MEASURED]: produced by my scripts in this session. [VERIFIED]: checked against Crossref and/or OpenAlex in this session. [ANALYSIS]: my reasoning. [DECLARED]: a design choice, synthetic, to be frozen in the pre-registration.

---

## 0. Bottom line

| Family | `case33bw` (PV 1.05× peak load) | MV-rural PV ×2 | MV-rural PV ×3 |
|---|---|---|---|
| (iii) post-fault restoration | **PASS, marginal.** 1 of 28 configurations at the declared budget (2 h, a_d = 0.10); 13/28 at a_d = 0.20; 18/28 with 24 h of data. Hull fits at ρ̄ = 0.058. | **FAIL.** 0 of 89, both at 2 h and at 24 h. Hull fits after 2 of 89 configurations are dropped (ρ̄ = 0.022). | **FAIL.** 0 of 80. Hull fits at ρ̄ = 0.011. |
| (ii) declared tie-switch topologies | **PASS.** 5 of 5 configurations at 7 d pooled (also at 3 d). Hull fits at ρ̄ = 0.046. | **FAIL.** 0 of 7 at σ_n = 2·10⁻³. Hull fits (ρ̄ = 0). | **FAIL.** 0 of 7. |
| (i) recurring load/PV regimes | **FAIL, as predicted.** Scale-type: directional residual ≤ 0.013, against an IV error of 0.049. Hull fits. | **FAIL.** Residual ≤ 0.005. | **FAIL.** Residual ≤ 0.007. |
| KR-1 premise: label latency to the local DER controller | **No direct source found** (no standard or utility-practice text reachable; §4.5). Eight verified papers (P1–P7) support, at abstract level, a weaker premise: the label is *unavailable* to a purely local controller. | same | same |

- Test criterion (KR-1): at least one configuration has a directional distance greater than the pooled IV error at σ_n = 2·10⁻³, inside a hull certified at ρ̄ ≤ 0.1. Here a_d = 0.10 Q_max.
- **Verdict on KR-1:** **triggered on MV-rural.** **Not cleanly cleared on `case33bw`.** The distance test passes there only by one configuration, with a 15 % margin. The latency-premise half of KR-1 is unmet in the strict sense.
- **Recommendation:** keep **FR-A** (the base title). Do not move to FR-A-R or FR-A-Rr. Keep family (iii) only as a `case33bw` benchmark cell, under the absent-label premise with the latency swept, if FR rules so. Details in §6.

---

## 1. Purpose
This report runs gate G1 (FR1-5) for each feeder on AC truth, in the order family (iii), (ii), (i). It reports four things per family:
- the scale/direction split;
- set-based distances in the spectral norm, relative to ‖X₀‖₂ (FR X2);
- the pooled multi-visit IV estimator error at σ_n ∈ {5·10⁻⁴, 2·10⁻³, 5·10⁻³};
- the dither voltage signature at a_d, and whether the set fits the hull at ρ ≤ 0.1.

It also looks for a citable source on label latency (KR-1).

## 2. Inputs
- `docs/PHASE3_BRIEF.md`; FR Gate 1 (§1.2, §2.3, §3.2 X1/X2/X4, FR1-5, KR-1, KR-6); FR Gate 2 (§4.2 testbed shares, FR2-2, FR2-6); my Gate-1 review (dither ±10 % q̄ default); A5's Gate-1 regime scripts (`a5g1/regimes.py`, `checks2.py`), read for conventions; A3's Phase-3 note on Saleh 2019 (P3-006).
- **Software:** Python 3.13; pandapower 3.5.6; SimBench 1.6.3; numpy 2.4.6; scipy 1.18.1; networkx 3.7; cvxpy 1.9.4 (CLARABEL); scikit-learn 1.10.0. Venv: `a7/venv_grid`. One BLAS thread per process.
- **Real exogenous data:** SimBench `1-MV-rural--0-sw`, 2016 profiles, 35,136 quarter-hours (ODbL, fetched at runtime, not redistributed).

## 3. Method

### 3.1 Feeders [DECLARED]

**`case33bw`** (pandapower; 10 MVA base; peak load 3.715 MW):
- PV is author-added and synthetic. Six PV units at buses 8, 13, 17, 24, 29 and 32, each 0.65 MW. That gives **peak PV / peak load = 1.05**, which meets FR2-2's ≥ 1.0.
- Inverter S = 1.1 × P_rated; Q_max = 0.44 S = 0.315 MVAr per unit.
- Profiles: the normalised MV-rural 2016 aggregate load profile, and the normalised lv_RES + PV_MV profile.

**SimBench MV-rural:**
- lv_RES + PV_MV scaled ×2 and ×3, giving peak PV / peak load of 1.92 and 2.88 (this reproduces FR Gate 2 §4.2).
- DER buses: 28, 17, 80, 12, 74 and 82, the six largest PV buses (as at Gate 1).
- Inverter S = 1.1 × scaled PV rating at each bus. Q_max = 0.44 S, which is 0.18–0.34 MVAr at ×2.
- The six open loop switches are the tie switches.

### 3.2 AC truth
- **Solver.** A fixed-point Z-bus solver on pandapower's Ybus, so charging, transformers and taps are included.
- **Validation.** Against pandapower NR on every configuration × operating point used. Maximum |ΔV| is **5.8·10⁻¹¹ p.u. (`case33bw`) and 1.3·10⁻¹¹ p.u. (MV-rural)**, inside the ≤ 1e-8 requirement (FR1-8).
- **Sensitivity.** X = ∂|V|/∂Q at the six DER buses, from the polar power-flow Jacobian, in p.u. per MVAr. It matches pandapower finite differences to ≤ 1.1·10⁻⁴ relative, which is the finite-step error (`t_val.log`).
- **Nominal.** X₀ is the AC sensitivity in the base topology at the annual-mean snapshot. ‖X₀‖₂ is 0.1064 p.u./MVAr on `case33bw` and 0.0179 on MV-rural.
- **Units.** All distances are ‖·‖₂ / ‖X₀‖₂.
- **Normalised regularisation.** ρ̄ = ρ / ‖X₀‖₂². On `case33bw` in A5's 10-MVA per-unit convention, ρ = 1.13 ρ̄.

### 3.3 The three families, defined concretely

**(iii) Post-fault restoration configurations** [DECLARED rule; enumeration MEASURED, `fam3.py`]:
- **Fault set.** A single permanent fault on every in-service non-tie line: 32 lines on `case33bw`, 93 on MV-rural.
- **Isolation.** Open that line (line-level sectionalising assumed). The breaker recloses upstream.
- **Restoration.** Close **one** tie switch that re-energises the whole isolated island.
- **Admissible only if** the result is radial, with every bus energised, and AC-feasible at both peak load without PV and the maximum-reverse-flow snapshot:
  - 0.90 ≤ V ≤ 1.10 p.u.;
  - on MV-rural, line and transformer loading ≤ 100 %.
- **Operating points per configuration:** peak load without PV, maximum reverse flow, and the annual mean.

| Feeder | Faults causing an outage | Restorable by one tie | Admissible configurations | Why the rest fail |
|---|---|---|---|---|
| `case33bw` | 32 | 21 | **28** | Line 0 has no tie. Otherwise V_min < 0.90 at peak (16 candidate ties) or no PF solution (1). |
| MV-rural ×2 | 93 | 84 | **89** | 6 faults have no tie in reach. V_max > 1.10 at maximum PV for 3 ties. |
| MV-rural ×3 | 93 | 76 | **80** | 6 have no tie. V_max > 1.10 at maximum PV for 11 ties. |

**(ii) Declared tie-switch topology regimes** (`fam12.py`):
- `case33bw`: A5's Gate-1 set T1–T5. T5 is the Baran–Wu loss-optimal configuration.
- MV-rural: for each of the 6 rings, the loss-minimising branch exchange at peak load, plus all six combined. That makes 7 configurations.
- Each is evaluated at the same three operating points as (iii).

**(i) Recurring load/PV regimes** (base topology):
- k-means (k = 8) on hourly [total load, total PV] from the real 2016 profiles. MV-rural also uses wind as a feature.
- The representative of each regime is the real 15-min snapshot nearest its centroid. The peak and maximum-reverse-flow snapshots are added, plus X₀.
- **Recurrence** (`fam12_case33bw.log`): 116–735 visits per year per regime; median dwell 2–6 h; median gap 8–21 h; 487–2,262 h per year. MV-rural is similar: 84–408 visits, dwell 2–7 h.

### 3.4 Set-based tests (`gate.py`)
- **Scale/direction split:** the scale factor c* = argmin_c ‖X_k − c X_ref‖₂ and the directional residual e_k = min_c ‖X_k − c X_ref‖₂.
  - For (ii) and (iii), the reference is the base topology **at the same operating point**.
  - For (i), the reference is X₀.
  - A configuration counts at its maximum residual over the three operating points.
- **Chebyshev radius** of each set (SOCP, spectral norm). The tight single-ball radius is r̄*(ρ̄) = √(ρ̄ + σ̄_min(X₀)²/2).
- **Hull (vertex-pair) test:** ρ̄_need = max(0, −min over vertex pairs of λ_min(sym(X̂ᵀX))). The declared set always contains the (i) vertices.
  - If ρ̄_need > 0.1, configurations are greedily dropped (the one in most violating pairs first) until the set fits.

### 3.5 Pooled IV error and dither (`ivsim.py`, 105 runs)

**Closed-loop setup** [DECLARED]:
- AC plant on the validated solver; 1-min quasi-static steps; one 7-day window.
- The window is the real 15-min profiles interpolated to 1 min, starting 3 days before the maximum-reverse-flow day (late May 2016).
- Synthetic sub-15-min variability: load ±3 % OU (15 min); PV ±10 % OU (5 min).
- Droop: an illustrative 1547-like Volt/VAR curve (0.92/0.98/1.02/1.08 p.u.); a first-order lag with gain 0.5 per minute; q = clip(q_c + d, ±Q_max).
- Dither: d i.i.d. uniform ±a_d Q_max, with a_d ∈ {0, 0.10, 0.20}.
- Measurement noise: σ_n ∈ {5·10⁻⁴, 2·10⁻³, 5·10⁻³} p.u.
- 3 seeds.

**Estimator:** batch IV on differences, y = ΔV_m, φ = [Δq; Δp_PV], z = [Δd; Δp_PV].
- The error is ‖X̂ − X̄_window‖₂ / ‖X₀‖₂. X̄_window is the AC Jacobian sensitivity averaged every 15 min over the window.
- Windows N ∈ {30 min, 2 h, 8 h, 24 h, 3 d, 7 d}; the median over non-overlapping windows, then the mean over seeds.
- "Pooled multi-visit" error is read as the error at an equal total of pooled samples [ANALYSIS: one differenced sample is lost per visit boundary, which is negligible].

**Declared data budgets:**
- (i) and (ii): **7 d pooled**, also 3 d. The rarest (i) regime accrues 7 d of data in about 6 months.
- (iii): **2 h, single visit.** This is FR1-9's post-event window W. Restoration configurations do not recur on a useful time scale. 24 h is also reported, as an upper bound on the restoration-to-repair dwell; that dwell is unsourced and must be swept.

**Run checks.** IV runs were made on the base topology and on one representative restoration configuration per feeder (the p90 directional change). The errors agree to 1 %, so the base-topology error is used for all configurations. Saturation was ≤ 0.1 % of steps in every run. Without dither (a_d = 0) the IV instrument has rank 0, so the estimate is undefined (inf).

## 4. Results

### 4.1 Pooled IV error (relative to ‖X₀‖₂; a_d = 0.10; mean of 3 seeds) [MEASURED, `summ_iv.txt`]

| Feeder | σ_n | 2 h | 8 h | 24 h | 3 d | 7 d |
|---|---|---|---|---|---|---|
| `case33bw` | 5·10⁻⁴ | 0.138 | 0.061 | 0.034 | 0.020 | 0.013 |
| `case33bw` | **2·10⁻³** | **0.553** | 0.238 | **0.135** | 0.079 | **0.049** |
| `case33bw` | 5·10⁻³ | 1.411 | 0.599 | 0.340 | 0.199 | 0.124 |
| MV-rural ×2 | 5·10⁻⁴ | 1.489 | 0.599 | 0.345 | 0.194 | 0.145 |
| MV-rural ×2 | **2·10⁻³** | **5.951** | 2.376 | **1.367** | 0.777 | **0.582** |
| MV-rural ×2 | 5·10⁻³ | 15.22 | 5.99 | 3.41 | 1.95 | 1.46 |
| MV-rural ×3 | **2·10⁻³** | 3.957 | 1.583 | 0.911 | 0.517 | 0.387 |

- **Scaling.** The error goes as about 1/√N, ∝ σ_n and ∝ 1/a_d. At a_d = 0.20 every entry halves (for example `case33bw`, 2 h, 2·10⁻³: 0.274).
- **The regime is noise-limited.** Load-driven disturbance is not the limiting factor.
- **AC sensitivity drift within one week:** 0.030 (`case33bw`) and 0.006 (MV-rural) relative to ‖X₀‖₂.

### 4.2 Dither voltage signature (closed loop, paired a_d vs 0, same seed; DER buses) [MEASURED]

| Feeder | a_d | RMS ΔV (p.u.) | p99 | max | max step-to-step | mean \|ΔQ\| (MVAr) |
|---|---|---|---|---|---|---|
| `case33bw` | 0.10 | 8.7·10⁻⁴ | 2.5·10⁻³ | 4.0·10⁻³ | 7.1·10⁻³ | 0.016 |
| `case33bw` | 0.20 | 1.7·10⁻³ | 5.0·10⁻³ | 7.9·10⁻³ | 1.4·10⁻² | 0.032 |
| MV-rural ×2 | 0.10 | 1.1·10⁻⁴ | 3.0·10⁻⁴ | 4.4·10⁻⁴ | 7.7·10⁻⁴ | 0.011 |
| MV-rural ×2 | 0.20 | 2.2·10⁻⁴ | 6.1·10⁻⁴ | 8.8·10⁻⁴ | 1.5·10⁻³ | 0.021 |
| MV-rural ×3 | 0.10 | 1.7·10⁻⁴ | 4.6·10⁻⁴ | 6.6·10⁻⁴ | 1.2·10⁻³ | 0.016 |

[ANALYSIS]
- **MV-rural.** The MV-rural dither signature is **10–20× below σ_n = 2·10⁻³**. The feeder is stiff: ‖X₀‖₂ is 6× smaller than on `case33bw`, and Q_max is 0.18–0.34 MVAr. This is why IV fails there. Even a_d = 1 (dither the full Q range; extrapolated as ∝ 1/a_d) would bring the 2-h error at ×2 only to about 0.6. That is above the p90 residual (0.287). Only the 3 configurations near 1.22 would clear it, and only at full-range dither.
- **`case33bw` at a_d = 0.20.** Step changes of up to 1.4 % per minute at one bus are noticeable. I have not checked them against EN 50160 or a flicker limit.

### 4.3 Scale/direction split, set distances and hull fit [MEASURED, `gate.log`, `gate.json`]

| Feeder / family | n configs (vertices) | dist median / max | **dir. residual** median / p90 / max | c* range | Chebyshev radius (family ∪ (i)) | ρ̄_need (vertex pairs) | Fits hull at ρ̄ ≤ 0.1? |
|---|---|---|---|---|---|---|---|
| 33bw (iii) | 28 (84) | 0.322 / 0.779 | 0.242 / 0.372 / **0.636** | 0.79–1.26 | 0.512 | **0.058** | **yes** (all 28) |
| 33bw (ii) | 5 (15) | 0.367 / 0.844 | 0.339 / 0.678 / 0.739 | 0.79–1.40 | 0.495 | 0.046 | yes |
| 33bw (i) | 10 | 0.023 / 0.103 | 0.006 / – / **0.013** | 0.92–1.10 | 0.089 | 0 | yes |
| 33bw all families | – | – | – | – | 0.512 | 0.060 | yes |
| MV ×2 (iii) | 89 (267) | 0.000 / 1.502 | 0.000 / 0.287 / 1.224 | 0.84–2.35 | 0.752 | 0.101 → **0.022** after dropping 2 | yes, 87 of 89 |
| MV ×2 (ii) | 7 (21) | 0.001 / 0.232 | 0.001 / 0.163 / 0.166 | 0.84–1.00 | 0.118 | 0 | yes |
| MV ×2 (i) | 10 | 0.002 / 0.011 | 0.001 / – / 0.005 | 0.99–1.01 | 0.009 | 0 | yes |
| MV ×3 (iii) | 80 (240) | 0.000 / 0.740 | 0.000 / 0.199 / 0.671 | 0.84–1.69 | 0.371 | 0.011 | yes |
| MV ×3 (ii) / (i) | 7 / 10 | – | max 0.166 / 0.007 | – | 0.119 / 0.011 | 0 / 0 | yes |

- **Configurations dropped on MV ×2:** faults on lines 77 and 78, restored through switch 199.
- **Single ball vs hull.** r̄*(ρ̄ = 0.01 / 0.05 / 0.1) = 0.105 / 0.226 / 0.318 on `case33bw`, and 0.100 / 0.224 / 0.316 on MV-rural. **A single ball does not hold** family (ii) or (iii) on either feeder, but the **hull does**. This supports FR X1.
- **Consistency with Gate 1.** My (ii) numbers for `case33bw` (Chebyshev radius 0.495, ρ̄_need 0.046) agree with A5's Gate-1 values (0.519, ρ > 0.052). The differences come from the AC normalisation and from adding PV.
- **(iii) on MV-rural.** Only 27 % (×2) and 24 % (×3) of restoration configurations change X at the DER buses at all (residual > 0.01). The rest switch parts of the feeder that carry none of the six DERs.
- **Largest (iii) changes.**
  - `case33bw`: fault 31→32 restored via tie 17–32 (0.636), then faults on 13–16 restored via the same tie (≈ 0.41).
  - MV ×2: faults on lines 74–76 via switch 199 (≈ 1.22).

### 4.4 Gate counts (configurations with residual > IV error, inside the certified hull) [MEASURED]

| Feeder | Family, budget | σ_n = 5·10⁻⁴ | **σ_n = 2·10⁻³** | σ_n = 5·10⁻³ | a_d = 0.20, σ_n = 2·10⁻³ |
|---|---|---|---|---|---|
| `case33bw` | (iii), 2 h | 18/28 | **1/28** (0.636 vs 0.553) | 0/28 | 13/28 |
| `case33bw` | (iii), 24 h | 23/28 | 18/28 | 10/28 | 18/28 |
| `case33bw` | (ii), 7 d | 5/5 | **5/5** | 5/5 | 5/5 |
| `case33bw` | (i), 7 d | 1/10 (marginal) | **0/10** | 0/10 | 0/10 |
| MV ×2 | (iii), 2 h / 24 h | 0 / 7 of 89 | **0 / 0** | 0 / 0 | 0 / 3 |
| MV ×2 | (ii), 7 d | 2/7 | **0/7** | 0/7 | 0/7 |
| MV ×2 | (i), 7 d | 0/10 | **0/10** | 0/10 | 0/10 |
| MV ×3 | (iii), 2 h / 24 h | 0 / 5 of 80 | **0 / 0** | 0 / 0 | 0 / 3 |
| MV ×3 | (ii) / (i), 7 d | 2/7, 0/10 | **0/7, 0/10** | 0 | 0 |

### 4.5 Label-latency source search (KR-1 premise)

**Searches:** OpenAlex, 11 queries; query strings and hit counts are in `lit/s1.txt`–`s3.txt`. Ten candidates were checked against Crossref with abstracts read via OpenAlex (`lit/ver1.txt`). All are [VERIFIED], at abstract level only.

**Not available:**
- IEEE 1547-2018 and utility FLISR practice documents: IEEE Xplore is waived (D-006).
- The NREL/OSTI report on 1547 interoperability (10.2172/1807667): www.osti.gov was refused by the proxy (HTTP 403), and its abstract says nothing on topology.

**Result: NO SOURCE FOUND** that states whether or when the switch-state label reaches a *local DER controller* after restoration. This holds for standards, utility practice and research literature alike.

**What the verified literature supports, at abstract level, is a weaker premise:**

| # | Source | Statement in the abstract (paraphrase) | Supports |
|---|---|---|---|
| P1 | Soltani & Khorsand, IEEE Systems J. 2022, 10.1109/jsyst.2022.3153449 | "communication links between switch devices and distribution management system are not well-established" | Switch states do not reliably reach even the DMS in real time |
| P2 | Gandluru, Poudel & Dubey, IEEE TPWRS 2020, 10.1109/tpwrs.2019.2935401 | The operational topology must be *estimated*, under both normal and outage conditions | Topology is not a reliably known label |
| P3 | Huang, Zhang, Lyu & Bai, Energy Reports 2025, 10.1016/j.egyr.2025.01.051 | Smart inverters as local controllers work "with only local observation … under topology change" | A local controller has no topology input |
| P4 | Chen et al., IEEE Systems J. 2023, 10.1109/jsyst.2023.3256121 | Local Volt-VAr "requires no communication, thus avoiding … communication delays and failures" | Local Volt/VAR is communication-free by design |
| P5 | Yeh, Yu, Shi & Wierman, ACM e-Energy 2022, 10.1145/3538637.3538853; Xu et al., IEEE TPWRS 2020, 10.1109/tpwrs.2019.2948138 | Voltage control where the topology is "initially unknown" or after "unknown topology reconfiguration", given frequent reconfiguration | Unknown-topology voltage control is an accepted problem setting |
| P6 | Choi et al., IEEE Access 2020, 10.1109/access.2020.3015517 | Changed topologies kept "for a relatively short term for field workings, fault restoration" need setting changes (for protection) | Restoration topologies are temporary, and setting updates are a known issue |
| P7 | Comden, Wang & Bernstein, PESGM 2023, 10.1109/pesgm52003.2023.10252194 | DERMS communication suffers packet loss, link failures and delays, and is less robust nearer the DERs | Communication latency and failure exist (no value for topology labels) |

Saleh et al. 2019 (10.3390/en12152926) is a microgrid ICT-latency review [VERIFIED; same reading as A3 P3-006]. It cannot carry the premise.

[ANALYSIS] Together, P1–P5 support the claim: *"the regime label is unobservable to a purely local Volt/VAR controller (no topology channel), and may also be late at the DMS for unmonitored switches."* **No source gives a latency value**, so any "late label" case must sweep the latency as a parameter (X4). The "absent label" case rests on P3/P4 (by design) and P5 (accepted problem setting). It does not rest on documented utility practice.

## 5. Limitations
1. **Single-tie restoration.** Only single-fault, single-tie restoration with line-level sectionalising is modelled. Multi-tie load splitting and partial restoration are excluded, and DERs inside an unrestored island are dropped. Real sectionaliser placement is sparser, which would give fewer, coarser configurations.
2. **Feasibility limits.** 0.90–1.10 p.u. (EN 50160 style) was applied at two snapshots, not at every time step. The ext-grid voltage was fixed (1.00 on `case33bw`, 1.025 on MV-rural), with no OLTC or regulator action.
3. **One IV setting.** One 7-day late-May window, one droop law, and an IV estimator without a forgetting factor. A Xu-2020-type **library identifier** would need far less data to tell apart 28–89 *enumerable* configurations. That is the realistic rival (FR1-7, KR-4), but it is not what G1 measures.
4. **Synthetic, declared elements.** The sub-15-min variability and the σ_n values are synthetic. The `case33bw` PV is author-added. MV-rural wind is unscaled.
5. **Unsourced timing.** The restoration-to-repair dwell (2 h vs 24 h) is not sourced; it is swept, per X4.
6. **Abstract-level premise.** The label-latency evidence was read at abstract level only. IEEE Xplore and OSTI were not reachable.

## 6. Verdict and recommendation
- **G1, family (iii):**
  - **`case33bw`: PASS (marginal).** At the declared W = 2 h single-visit budget, with σ_n = 2·10⁻³ and a_d = 0.10, exactly one configuration clears the IV error, by 15 % (0.636 vs 0.553). The pass is robust only with a_d = 0.20 (13/28), with σ_n ≤ 5·10⁻⁴ (18/28), or with ≥ 24 h of post-event data (18/28). All 28 configurations fit the hull at ρ̄ = 0.058 (ρ ≈ 0.066 in A5's units).
  - **MV-rural ×2 and ×3: FAIL** at every budget with σ_n = 2·10⁻³. The hull fits after 2 configurations are dropped (×2).
- **G1, family (ii):** `case33bw` **PASS** (5/5, 7 d). MV-rural **FAIL** (0/7 at 2·10⁻³; 2/7 only at σ_n = 5·10⁻⁴).
- **G1, family (i):** **FAIL on both feeders**, as pre-registered (scale-type, c* 0.92–1.10, residual ≤ 0.013). These cells stay predicted-null.
- **KR-1:**
  - The distance condition fails on MV-rural and passes only marginally on `case33bw`.
  - The premise condition is **not met as written**: no source on latency to the local controller was found.
  - **I recommend treating KR-1 as triggered for the title, abstract and claims. Keep FR-A.**
- **Optional, for FR to rule on:** keep family (iii) as a `case33bw`-only benchmark cell, under:
  - the "label unobservable to the local controller" premise (P1–P5), with latency swept;
  - a_d = 0.20 declared, with its voltage signature reported (§4.2);
  - the labelled bank with communications as comparator (X4).
- **What this means for G2 (A5)** [ANALYSIS]:
  - On MV-rural, a learner cannot even *see* the topology change within W, so any value there must come from library/IMM identification, not from IV learning.
  - On `case33bw`, (ii) and (iii) are the only cells where learned and nominal X can differ by more than the estimation error.
- **Pre-registration items:** the feeder PV declaration (§3.1); the restoration enumeration rule (§3.3); budgets 2 h / 24 h / 7 d; a_d ∈ {0.10, 0.20}; ρ̄ normalisation by ‖X₀‖₂².

## Issues identified
- **I-G1-1.** MV-rural is too stiff for dither-based IV at realistic σ_n. A third, weaker feeder (an LV feeder, or IEEE-123 via OpenDSS) would be needed if family (iii) must hold on more than one feeder. That conflicts with KR-6 compute.
- **I-G1-2.** The `case33bw` (iii) pass hinges on one configuration at a_d = 0.10. The choice of a_d must be frozen before any result is seen.
- **I-G1-3.** The KR-1 premise has no standard or utility-practice source. "Late" labels need a swept latency.

## Open questions
1. FR: is the "label unobservable to the local controller" premise (P1–P5) enough for KR-1, or is a latency source mandatory?
2. FR/A5: is a_d = 0.20 acceptable as the declared default, given a voltage step of up to 1.4 % per minute at one bus?
3. User: can someone with IEEE Xplore access check whether IEEE 1547-2018 §10 or a FLISR practice paper states whether topology information is sent to DER? This is an outbound step and needs the user's go-ahead.

## What I could not do
- Read IEEE 1547-2018 or IEEE Xplore utility papers (D-006 waiver).
- Fetch the OSTI report 10.2172/1807667 (www.osti.gov refused, HTTP 403).
- Read any full text for P1–P7 (abstracts only).
- Run a library-identifier comparison; that belongs to G2.
- Run seasons other than late May.

## Sources consulted
- **Project files:** as listed in §2.
- **Verified [Crossref + OpenAlex abstract, this session]:** P1–P7 in §4.5 and Saleh 2019. Record text is in `lit/ver1.txt`.
- **Data:** SimBench 1.6.3 `1-MV-rural--0-sw` (2016 profiles); pandapower `case33bw`.
- **Evidence files** (all in `/tmp/claude-0/s/127954732872/scratchpad/a7p3/`):
  - library: `g1lib.py`;
  - family (iii), run first: `fam3.py` → `fam3_*.log/pkl`;
  - families (i) and (ii): `fam12.py` → `fam12_*.log/pkl`;
  - IV and dither: `ivsim.py` → `ivsim.json`, `summ_iv.py` → `summ_iv.txt`;
  - gate: `gate.py` → `gate.log`, `gate.json`;
  - validation: `t_val.py` → `t_val.log`;
  - literature: `oa.py`, `verify.py`, `lit/`.
