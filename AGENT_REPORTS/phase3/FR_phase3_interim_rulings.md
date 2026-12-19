# Final Researcher — Phase 3 interim rulings R1–R7 (pre-registration inputs)

| Field | Value |
|---|---|
| Agent | Final Researcher (independent; I wrote none of the reports judged here) |
| Date | 2026-12-19 |
| Type | **Interim ruling, not Gate 3.** Purpose: let A1 finalise the pre-registration text while A5 fixes the certificate (I-035/I-037) and runs MV-rural G2. |
| Prompt | `AGENT_REPORTS/_prompts/2026-12-19_FR_phase3_interim_rulings.md` |
| Read | `docs/PHASE3_BRIEF.md`; `phase1/FR_gate1_decision.md`; `phase2/FR_gate2_decision.md`; all `phase3/*.md` (A7 G1; A5 G2+CERT, `case33bw` part; A3; A6; A8; A9; A1 draft v0.1; A10 early review); `ISSUE_TRACKER.md` I-033…I-038; `DECISION_LOG.md` D-009…D-012 |
| My checks | `/tmp/claude-0/s/127954732872/scratchpad/frp3/` (scripts `fr_r*.py`, logs `fr_r*.log`). Venv `a7/venv_grid`, `python -I`, 1 BLAS thread, `nice` (A5's MV-rural jobs were running; I used none of their outputs). |
| HOD status | **PENDING HOD APPROVAL** |

Tags: [FR-CHECKED] re-run or re-read by me this session; [FACT] from a named report; [ANALYSIS] my reasoning; [RULING] binding on the pre-registration unless the HOD or user overrides.

---

## 0. Rulings at a glance

| # | Ruling |
|---|---|
| R1 | **KR-1 TRIGGERED.** No resilience/reconfiguration/restoration wording in title, abstract, keywords or claims. **Title FR-A is final** (FR-A-R, FR-A-Rr withdrawn). Family (iii) **stays** as a `case33bw`-only **predicted-null cell 33-iii** (label absent to the local controller; latency swept), reported as a negative result in Results/Discussion. |
| R2 | Headline = **pre-registered gated protocol + quantified, physically explained null** (value-of-memory ceilings ≤ 0.31 % of J_nc, 0 violation-minutes). VM becomes a **non-inferiority (safety) endpoint** where its ceiling is 0. Tie margin gets an absolute arm. **No new stress K2 cell.** Instead two **pre-registered gates** that can admit a cell only by a frozen rule: a declared MV feeder screen and a held-out-library G2 row. |
| R3 | **X₀ = AC sensitivity, base topology, annual-mean snapshot** — one definition for norm, ρ̄, B0 and 𝓗. LinDistFlow is not a core arm. A5's "ρ̄ = 0.073" becomes **0.088**. |
| R4 | Arm sets per cell fixed (§R4.2): full set F only in **33-ii**; reduced set R (+B7/B8) elsewhere; A8 cell C4 deleted. Core = **124.9 CPU-h** [FR-CHECKED arithmetic]. **Flag (A6 MB-6), do not exclude.** |
| R5 | **5 evaluation draws** in event cells (33-ii, 33-iii), 3 draws + declared conditional (stratified) inference in 33-i and MV-mix; ≥ 10 seeds, CRN. **a_d = 0.10 primary, 0.20 secondary (33-iii only).** MV-rural = one merged predicted-null year (A8 C5) — accepted. |
| R6 | OFO-robustness positioning mandatory in Introduction, Related Work, Methods (Prop. CERT) and Discussion; two open-access full texts (Picallo 2022, Ortmann 2020) must be read before any Discussion text. |
| R7 | Phase 4 runner **must be spawn-safe and resumable** on every platform. **Recommend WSL2 (Ubuntu, same `uv.lock`) for the core matrix** — needs the user's go-ahead; fallback native Windows with per-platform golden hashes and the ≤ 1e-9 tolerance test. Core count still needed (U5). |

My estimate of readiness for the freeze after these rulings: **about 75 %**; the rest is A5's certificate fix and MV-rural G2, then A1's rewrite and A5/A7 ratification (§8).

---

## R1. KR-1 (I-033): triggered; 33-iii kept as a predicted-null cell; title and SI framing

### Evidence
- **Distance half of KR-1 passes by one configuration only.** `case33bw` (iii) at the declared budget (W = 2 h, a_d = 0.10, σ_n = 2·10⁻³): 1 of 28 configurations (residual 0.636 vs IV error 0.553); MV-rural ×2/×3: 0 of 89/80 at 2 h and 24 h [FACT, A7 §4.4; reproduced by A10 R3].
- **[FR-CHECKED, `fr_r1_window.py`]** Using A7's measured IV-error scaling (∝ σ_n/(a_d√N)) on A7's per-configuration residuals: the single pass has a **15.0 % margin and disappears at σ_n = 2.3·10⁻³**. At a_d = 0.10 a learner sees 1/5/13/17 of 28 configurations with 2/4/8/24 h of post-event data; median data need 626 min. The pass is not robust to a noise assumption that is itself declared, not sourced.
- **Premise half fails as written.** KR-1 requires a citable premise for label latency to the local controller. A7 found **no** source for a latency value; Saleh 2019 (the Gate 1 source for degraded post-fault communications, X4) does not carry it [FACT, A7 §4.5, A3 P3-006]. P1–P5 (abstract level) support only the weaker, by-design premise "a purely local controller has no topology channel".
- **Value is below the floor anyway.** 33-iii ceiling 0.16 % J_nc [CI 0.12, 0.20], VM ceiling 0; a 30-min label delay costs 0.15 % [FACT, A5 §4.2; seed-replicated by A10 R4].

### Decision [RULING]
1. **KR-1 is triggered** (premise half unmet; distance half fragile on `case33bw` and failed on MV-rural).
2. **Title: FR-A is final** — "Benchmarking Adaptive Sensitivity Learning for Stability-Certified Volt/VAR Control in PV-Rich Distribution Networks under Recurring Operating Regimes" (D-011, user "Keep FR-A"). FR-A-R and FR-A-Rr are withdrawn. FR-A stays true under the null (outcome-neutral, FR §6.3-1). The user may still choose FR-B or FR-C from the Gate 2 shortlist.
3. **Cell 33-iii is kept** as a **predicted-null benchmark cell**, not dropped. Reason: KR-1 says "report the failure"; the cell *is* that report (G1 margin, G2 ceiling, label-latency value). This is a scoped amendment of KR-1's "keep families (i)–(ii)": the cell runs, but carries no claim.
   - Label status: "unobservable to a purely local Volt/VAR controller (no topology channel; P3/P4 by design, P5 accepted problem setting; abstract level)". **No "late label after degraded communications" premise.**
   - Latency swept, not sourced: L ∈ {0 (B7), 30 min, ∞}. **L = 2 h is dropped**: with D_r = 2 h and W = 2 h a 2-h label arrives when the window ends and repair restores the base topology, so B8(2 h) ≡ B8(∞) on J_post [ANALYSIS]. L = 2 h returns only in the D_r = 24 h secondary.
4. **SI framing.** Abstract, title and keywords carry no "resilience", "reconfiguration" or "restoration" (KR-1; FR §6.3-5: keyword "resilience of power systems" lapses). The SI link rests on safe/trustworthy learning, physics-informed/hybrid AI (AC physics bank inside a certified projection), voltage stability and adaptive control of PV-rich networks (FR §1.3(3)). Results and Discussion **may** report the post-fault restoration cell as a measured negative result; the cover letter may state factually that post-fault restoration topologies were tested and found below the value floor. "Improves resilience" stays forbidden (FR §6.2).

### Exact edits for A1
- §A1 "Working title": replace with "**Title (final, FR interim ruling R1): FR-A** …; FR-A-R/-Rr withdrawn (KR-1 triggered)."
- §A4.2 row `case33bw` (iii): status → "**Predicted-null cell 33-iii** (KR-1 triggered; KR-2 below floor)". Label column: delete "possibly late at the DMS (P1, P2)" from the premise; keep it only as context.
- §A4.3 latency: L ∈ {0 (= B7), 30 min, ∞} primary; L = 2 h only with D_r = 24 h (secondary).
- §A12 KR-1 status → "**Triggered (FR interim R1, 2026-12-19).** Family (iii) runs as predicted-null cell 33-iii; no resilience wording in title/abstract/keywords/claims."
- §A2 H5: rewrite as in R2 (no longer "the only NL-positive-possible cell").

---

## R2. Headline, outcome table, and whether to add a stress cell (I-038, A10 C-2)

### Evidence
- `case33bw` G2 step-1 ceilings (best no-learning − oracle bank, % J_nc): (i) −0.02; (ii) 0.31 [0.03, 0.64]; (iii) 0.16 [0.12, 0.20]; only **(ii)-T5** clears the 0.5 % floor (0.93 %, p90 2.06 %). VM ceiling **0** for every certified method; at PV ×2 VM is non-zero but Q-capacity-limited and identical across estimators (ΔVM ≤ 0.04) [FACT, A5 §4.2–4.3].
- No-learning AC identifiers capture 86 % of the topology value (1.99 of 2.30 % J_nc) [FACT, A5 step 2].
- The ridge does not explain the null (static excess 1.07 → 0.68 % for ρ 0.01 → 0.3); second-order insensitivity does [FACT, A10 static check].
- A1's strict K2 (cost **and** ≥ 1 VM) cannot produce "win" where the VM ceiling is 0 (A10 C-2).

### Decision: headline and predictions [RULING]
**Primary contribution (replaces A1 §A1 "Primary contribution"):**
> "One primary contribution: a pre-registered, gated evaluation protocol and benchmark for adaptive sensitivity estimation feeding one fixed, learner-independent, stability-certified projected OFO Volt/VAR controller, in which an identifiability gate (G1) and a value-of-information gate (G2) are computed and reported before any learner is evaluated. The pre-registered principal finding is a quantified, physically explained null: on the tested PV-rich radial feeders, perfect sensitivity knowledge is worth at most [X] % (CI) of the no-control cost after topology changes and 0 violation-minutes, because (a) recurring load/PV regimes are scale-type, (b) the certified closed loop is only second-order sensitive to model error, (c) a no-learning AC library identifier recovers most topology value, and (d) residual violations at high PV are reactive-capacity-limited. The NL-derived design point and its classical twins are evaluated as pre-registered methods inside this protocol."

This is consistent with FR1-1 (the benchmark is the headline) and FR §6.1-2. No AI "improvement" is predicted anywhere.

**Endpoint and test changes (made before any learner run; justified only by no-learning G2 results, so not outcome hacking; logged as such):**
1. **VM** becomes a **non-inferiority safety endpoint** in every cell whose G2 VM ceiling is < 1 VM per event/revisit (all `case33bw` cells; MV-rural per A5's pending G2). Criterion: upper 95 % CI of ΔVM (arm − B0) ≤ +1 VM per event/revisit. A VM *reduction* of ≥ 1 is required for "win" only in cells whose VM ceiling is ≥ 1.
2. **Win** (per cell, Holm family F1): relative reduction of excess cost over U1 ≥ Δ_K2 = 15 % **and** absolute ≥ 0.5 % of J_nc (cell mean per window), 95 % CI excluding 0, **and** VM non-inferior. Δ_K2 and the floor are **not** lowered (A5 §4.4).
3. **Tie** (TOST): margin = **max(±Δ_K2/2 of the comparator's excess cost, ±0.25 % of J_nc)**. Reason [ANALYSIS]: in 33-ii the comparator's excess is ≈ 0.31 % J_nc, so a purely relative ±7.5 % margin is ±0.023 % J_nc — equivalence would be undemonstrable by construction and every null cell would read "inconclusive". Half the absolute win floor is the natural dual of the floor.
4. **Cell eligibility for an NL-positive outcome = K0-active ∧ KR-2 mean ceiling ≥ 0.5 % J_nc** (mean, because K2 tests a mean; p90 reported; answers A5 OQ1). On present evidence only **33-ii restricted to T5 windows** is eligible.
5. **Comparator in 33-ii-T5:** best **label-free** non-oracle Tier-1 arm chosen on tuning draws (expected B6/B5). B7 (L = 0) and B8 (30 min) are mandatory reference rows; any T5 win must be worded "for a controller without a topology channel" and reported next to the B7 gap (FR §6.2: no claim on operator-known labels without the labelled bank).

**Outcome table (replaces A1 §A11; IDs OC-n, cells per A9):**

| OC | Cell | Contrast | Endpoint | Predicted | Basis |
|---|---|---|---|---|---|
| 1 | 33-i | every learner vs B0 and vs best Tier-1 | J_exc (TOST) | T | scale-type; ceiling −0.02 % |
| 2 | 33-ii (all windows) | N3 vs best label-free Tier-1 | J_exc in W | T | ceiling 0.31 % < floor |
| 3 | 33-ii, T5 windows | N3 vs best label-free Tier-1 (B7, B8 as reference rows) | J_exc in W; VM NI | **T written**; W arithmetically possible (needs > ½ of the 0.93 % gap) | only eligible sub-cell |
| 4 | 33-ii | N1 vs B5 (KR-4) | J_exc | T or L; W → leakage/budget audit | library sufficiency |
| 5 | 33-ii | M1: N1−N0, N3−N2; M2: N2−N0, N3−N1 | J_exc in W | no mechanism credited | KR-3 |
| 6 | 33-iii | N3 vs best label-free Tier-1 (set R) | J_post; VM NI | T | KR-1 triggered; ceiling 0.16 % |
| 7 | 33-iii | B8(30 min), B8(∞) vs B7 | J_post | descriptive (value of a prompt label) | A5: 0.15 % |
| 8 | MV-mix | N3 vs best Tier-1 in R, per tagged family window | J_exc / J_post | T | G1 fail (K0 inactive) |
| 9 | all | every certified arm vs B0 | VM (NI, +1 VM) | holds | G2: 0 VM |
| 10 | all | every projected arm | n_br | 0 | Prop. CERT, **conditional on A5's frozen certificate (I-037)** |
| 11 | 33-ii, 33-iii, 33-i | classical value of information: B6 − B0, B7 − B0, B0 − B1 (OFO vs droop) | J_exc, VM | B6/B7 W vs B0 in 33-ii (≈ 2 % J_nc); B0 W vs B1 | A5 step 2; droop G2 row pending (A10 m-6). Separate Holm family F4. |
| 12 | settled droop loop | exploration-free LS slope | −1/k | reproduces −1/k | FR §2.3(b), Forssell–Ljung instance |
| 13 | all | G2 ceilings (U1/U2 vs best no-learning; library vs nominal) | mean, p90, VM | reported, not tested | FR1-6 |

### Decision: stress cell [RULING — no new K2 stress cell; two pre-registered gates instead]
A priori assessment of the candidate stress dimensions:
- **Higher PV:** already measured without learning — at PV ×2 the (iii) ceiling *falls* to 0.07 % and VM becomes capacity-limited (A5 §4.3). Not adopted.
- **Larger noise:** IV error ∝ σ_n (A7 §4.1), so learners lose identifiability faster than any value appears. Not adopted.
- **Faster events:** a higher event rate scales the number of windows, not the per-window ceiling that K2 tests. Kept only as the λ_ev secondary (A8 S3, outside the core).
- **Estimate-dependent VM design (A5 OQ2):** declined. A design chosen to make violations depend on the estimate would be engineered towards a learning win.
- **Held-out library (A6 §7, A10 S2):** [FR-CHECKED, `fr_r2_heldout.py`, A5 bank, static OFO fixed point, ρ = 0.1] withholding one restoration configuration from the library costs a static mean **0.024 % J_nc** (median 0.000 %): 27 of 28 configurations have a near-duplicate in the remaining library. The exception, f31 c35 (the 0.636-residual configuration), costs 0.68 % and lies 0.60 ‖X₀‖ outside the hull of the others (so it must stay in 𝓗). A seeded stratified 7-of-28 hold-out is therefore a predicted null a priori.
- **Feeder choice (A10 S3):** identifiability is set by feeder stiffness (dither signature vs σ_n), so feeder choice decides learnability. [FR-CHECKED, `fr_r2_cands.py`] all six SimBench LV feeders have **0 open line switches**, so families (ii)/(iii) are undefined there and (i) is scale-type. They are excluded a priori. MV-semiurb, MV-urban and MV-comm have 8, 11 and 7 open line switches.

Adopted, as gates that admit a cell only by a frozen rule (the denominator is always reported):
- **G-screen (owner A7, then A5 for G2):** candidate list frozen now = SimBench `1-MV-semiurb--0-sw`, `1-MV-urban--0-sw`, `1-MV-comm--0-sw`, with lv_RES + PV-type sgens scaled to peak PV/peak load = 2.0 ± 0.1, DER buses = the six largest PV buses, the same G1 procedure and budgets as A7. A feeder enters the K2 matrix iff some family is K0-active **and** its G2 mean ceiling is ≥ 0.5 % J_nc. It then runs as one reduced-set cell (3 draws) funded by the re-budget ladder. Every candidate's G1/G2 is reported, pass or fail. Time box: results by **2027-02-12**; otherwise the screen is reported as not done and nothing enters.
- **G2-HO row (owner A5):** closed-loop G2 of 33-iii with a library missing a seeded, stratified 7-of-28 hold-out (seed frozen in `thresholds.yaml`; held-out configurations stay in 𝓗). It enters as a cell only if its mean ceiling is ≥ 0.5 % J_nc; otherwise it is reported as a G2 result ("library completeness is not binding").

### Exact edits for A1
- §A1 "Primary contribution" → the quoted paragraph above.
- §A2: rewrite H5 → "33-ii-T5: N3 vs best label-free Tier-1, predicted T; the only eligible sub-cell (K0 ∧ KR-2)". Add H8 (feeder screen: every candidate's G1/G2 reported; entry by rule) and H9 (identifiability law: IV error ∝ σ_n/(a_d√N); stiffness screening rule). Delete "P(win) ≤ 1/3" from H5.
- §A10.2: replace the Win/Tie text with items 1–5 above; add the eligibility rule K0 ∧ KR-2 (mean ceiling).
- §A10.3: add Holm family F4 (classical value-of-information contrasts, OC-11).
- §A11: replace the whole table with the OC-1…OC-13 table above; keep the KR-2 overlay sentence.
- §A9: P1/P2 tier text → "Primary (safety, non-inferiority where the G2 VM ceiling < 1)".
- New §A4.4 "Pre-registered gates G-screen and G2-HO" with the rules above.
- Abstract template (A9 §6.1): state that every cell was predicted null or tie from the G2 ceilings before any learner ran.

---

## R3. One X₀ definition (A6 N-1, A9 N-1, A10 M-1 / K1–K2)

### Evidence [FR-CHECKED, `fr_r3_x0.py`, `case33bw`, 10-MVA p.u.]
| Candidate X₀ | ‖X₀‖₂ | Gap to AC annual-mean | ρ̄ for ρ = 0.1 | ρ̄ for ρ = 0.12 |
|---|---|---|---|---|
| AC, base topology, annual-mean snapshot (A7) | **1.0636** (= 0.1064 p.u./MVAr) | — | **0.0884** | **0.1061** |
| AC, base, α = 1, PV = 0 (A5's G2) | 1.1720 | 10.3 % | 0.0728 | 0.0874 |
| LinDistFlow | 1.0142 | 4.9 % | 0.0972 | 0.1167 |

- X_LDF lies **1.5 %** of ‖X₀‖ outside conv(A5's 715-vertex AC bank); the annual-mean AC X₀ lies 0.15 % from it. A LinDistFlow nominal would therefore mix model error with projection effects (A6's argument, now measured).
- In closed loop the choice is immaterial for results: nominal_LDF vs nominal_AC differ by ≤ 0.10 % J_nc in every cell [FACT, A5 §4.2 table].
- A10's K2 is confirmed: A5's "ρ̄ = 0.073 in A7's normalisation" is wrong; it is **0.088**.
- **Consequence for A5's fix (flag):** if the re-derived certificate needs ρ = 0.12 in A5 units (A10's passing point), that is ρ̄ = 0.106 > 0.1 in the frozen normalisation. This does not reopen KR-1 (already triggered), but the paper must report the certified ρ̄ as is.

### Decision [RULING]
- **X₀ := AC voltage-magnitude sensitivity ∂|V|/∂Q at the DER buses, base topology, annual-mean snapshot of the declared profiles, per feeder × PV scaling.** It is the only norm reference (every distance, error, Chebyshev radius and ρ̄ = ρ/‖X₀‖₂² in the same units), the B0 model, and a vertex of 𝓗.
- LinDistFlow: no core arm. "B0-LDF" may appear only as a supplementary row if time permits. The PHASE3_BRIEF line "LinDistFlow only as the nominal model X₀ source" is **superseded**: the orchestrator should amend the brief, which I may not edit.
- **Definitions that go with it** (A10 K14, K15, K17, K18):
  - `case33bw` PV layout: A7's (one aggregate SimBench PV shape; peak PV/peak load 1.05; A1 share table). A5's 1.000 sits on the FR2-2 boundary.
  - Q limit: Q_max,i(t) = min(0.44 S_i, √(S_i² − p_i(t)²)), applied identically in G2 re-runs and K2 runs.
  - U2 = true AC Jacobian **projected onto 𝓗** (certified upper bound). The unprojected value is a logged diagnostic only.
  - Π_𝓗 = exact Wolfe projection (A6), unit-tested against a QP to ≤ 1e-8. Fixed-iteration FISTA is banned (A10 R6, M-9).

### Exact edits for A1
- §A3.3 "Nominal X₀": delete "LinDistFlow is used only as the source of the nominal-model baseline if A6 specifies it so [PENDING-A6]"; insert the definition above, with ‖X₀‖₂ per feeder × scaling (`case33bw` 0.1064 p.u./MVAr; MV-rural ×2 value from A7/A5, stating which scaling).
- §A5 table: ρ̄ rows → "[PENDING-A5: certified ρ̄ on the frozen vertex set, **normalised by the annual-mean AC X₀**]". Projection row → "exact Wolfe (A6 §2.3); QP unit test ≤ 1e-8".
- §A6 U2 row → "projected onto 𝓗; unprojected value logged as a diagnostic".
- §A3.1 `case33bw`: keep 1.05 (A7 layout); Q-limit formula as above.

---

## R4. Arm set, matched-budget rule, reduced-arm rule (I-036)

### R4.1 Matched budget: flag, do not exclude [RULING]
- **Adopt A6 MB-1…MB-8.** Budget vector (S persistent floats, U learned-parameter writes per hour, O offline configurations = identical declared set, T = **32 scrambled-Sobol trials**). FLOPs and wall time are a reported primary metric (rename κ → **CPS**, A6-5), not matched.
- **No arm is excluded for being outside ±5 %.** Arms carry L/H flags. The K2 comparator is the best non-oracle arm in the cell's information set **among all arms, flagged or not**, chosen on tuning draws. Reason: A1's exclusion would drop B5/B7/B8, the realistic rivals (A6 §6.3). Including them makes an NL win harder, which is the conservative direction. An NL win over an L-flagged arm is reported with the budget ratio.

### R4.2 Arm sets per cell [RULING]
- **F (18):** B_nc, B0–B10, N0–N3, U1, U2 (B8 at one latency).
- **R (10):** B_nc, B0, B1, B2, B4, B5, B6, N3, U1, U2 (A8).

| Cell (A9 ID) | Former A8 ID | Arms | Draws × seeds | CPU-h [FR-CHECKED, `fr_r4_budget.py`, A8 cost classes] |
|---|---|---|---|---|
| **33-ii** (only eligible cell; T5 sub-cell) | C2 | F, B8 at L = 30 min | 5 × 10 | 47.1 |
| **33-iii** (predicted null) | C1 | R + B7 + B8 at L ∈ {30 min, ∞} (13) | 5 × 10 | 24.9 |
| **33-i** (predicted null; J_mix windows inside, A6 §7 generator) | C3 | R | 3 × 10 | 12.6 |
| **MV-mix** (predicted null, merged year) | C5 | R, with U2 refreshed every 15 ticks (A8 ladder step 2) | 3 × 10 | 24.0 |
| ~~family (iv)~~ | ~~C4~~ | **deleted** (FR X3 withdrew it) | — | 0 |
| Tuning | T1, T2 | 13 + 6 arms × 32 trials × 3 tuning draws × 30 d × 1 seed | — | 9.6 + 6.6 |
| Validation | V | — | — | 0.1 |
| **Core total** | | | | **124.9** (≤ 130; cap 150) |

- **Mechanism ablation (N0–N2) runs in 33-ii only.** Its post-switch W = 2 h windows are post-event transients, so M2 is still tested there. 33-iii carries N3 only.
- **Reduced-arm rule (A8, adopted):** in a predicted-null cell, if N3 beats every arm of R, the cell is rerun with F before any claim (escalation, ≈ 15.7 CPU-h). The escalation has priority over every secondary.
- **Secondaries, in this order while ≤ 150 CPU-h:**
  1. Unprojected B2 and N3 in 33-ii, draws 0–2: +4.1 → 129.0. This is the "certified vs uncertified learner" safety evidence (FR §7; A9 issue 4).
  2. a_d = 0.20, 33-iii, R, 3 draws: +12.6 → 141.6.
  3. No-dither probe-cost run (B0, B5, B6, U1, U2), 33-ii, draws 0–2: +5.3 → 146.9.

  Everything else (λ_ev, D_r = 24 h, MV ×3, IEEE-123) is supplementary, after the core.
- **Main-text 8 (frozen once):** B0, B1, B2, B5, B6, B9, B10, N3; U1 and B7 shown as reference lines. B3, B4, B8, N0–N2 go to supplementary tables.
- **IDs:** cells 33-i / 33-ii / 33-iii / MV-mix (A9); outcome rows OC-n; tuning TP-n. A1's C1–C13 and A8's C1–C5 are retired (TV3).

### Exact edits for A1
- §A6: delete the "Count conflict (flag)" bullet; insert the F/R definitions, the per-cell table and the main-8 list above.
- §A7: item 2 → "learned-parameter writes per hour (A6 MB-1); FLOPs and wall time reported as CPS, not matched"; item 5 → "T_tune = 32 scrambled-Sobol trials"; item 7 → "arms outside ±5 % keep running with L/H flags (A6 MB-6); no arm is excluded from the comparator set". Paste A6 §6.2 as the `case33bw` budget table, and the KR-1 variant if the bank changes after A5's fix.
- §A4.1: delete "Mixture regimes" as a cell; J_mix is a secondary metric inside 33-i (A6 §7 generator).
- §A15: OFO step = α; significance level written α_sig (A9 m-3); κ → CPS.

---

## R5. Schedule draws, seeds, a_d, MV-rural role

### Evidence [FR-CHECKED, `fr_r5_boot.py`, 1,500 Monte Carlo replicates, 10 seeds per draw]
Coverage of nominal 95 % CIs for the unconditional mean when the schedule effect has SD s_u (in units of the seed noise):

| Draws | s_u | Hierarchical bootstrap | Stratified bootstrap (draws fixed) | Stratified, conditional target |
|---|---|---|---|---|
| 3 | 0 / 0.3 / 1.0 | 0.967 / 0.917 / **0.787** | 0.921 / 0.808 / 0.393 | 0.92–0.94 |
| 5 | 0 / 0.3 / 1.0 | 0.979 / 0.941 / **0.873** | 0.926 / 0.821 / 0.441 | 0.93 |

Reading: with 3 draws the hierarchical bootstrap under-covers badly once schedules matter, and 5 draws help but are still anti-conservative. The stratified bootstrap is valid only for the conditional (drawn-schedule) target.

### Decision [RULING]
- **Draws:** 5 evaluation draws (ids 0–4) in event-driven cells 33-ii and 33-iii; 3 draws (0–2) in 33-i and MV-mix. ≥ 3 disjoint tuning draws (ids ≥ 1000).
- **Inference:**
  - In 5-draw cells: paired hierarchical bootstrap (B = 10,000). Robustness check: a draw-level t-interval (df = 4) on the 5 draw means, which is exact under normality whatever s_u is. A win or tie is declared only if both agree; otherwise "inconclusive".
  - In 3-draw cells: stratified bootstrap, with inference stated as **conditional on the drawn schedules**. Justification: 33-i has no events and a fixed real profile year, so s_u ≈ 0; MV-mix is predicted null by non-identifiability. The between-draw variance component is reported in every cell.
- **Seeds:** ≥ 10 replicate seeds per (cell, draw), with common random numbers through A8's SeedSequence tree. ROOT is frozen in `prereg/thresholds.yaml`, and streams are pre-generated in full. Adopt A8 §4 verbatim.
- **a_d: 0.10 Q_max primary in every cell; 0.20 secondary in 33-iii only** (A1 §A4.3 adopted). Reasons:
  - 0.10 was the Gate 1 default (A7 Gate 1 review), fixed before G1. Choosing 0.20 now would choose the setting that makes G1 pass.
  - 0.20 gives 1.4·10⁻² p.u./min steps, not checked against flicker limits.
  - G2 shows a_d cannot make 33-iii eligible: even perfect knowledge is worth 0.16 %.
- **MV-rural:**
  - **One merged predicted-null year, MV-mix** (A8 C5 accepted): (i) as background; (ii) switch windows and (iii) event windows tagged. Per-family statistical isolation is knowingly given up.
  - Scaling ×2 only; ×3 is a supplementary row.
  - Role: external-validity null on a stiff feeder (G1: dither signature 10–20× below σ_n).
  - The 2 configurations outside the hull are dropped from the event set.
  - Controller reference/deadband per feeder: frozen with A5/A6 (A8 I-A8-4).
  - Eligibility follows the K0 ∧ KR-2 rule. A high MV G2 ceiling alone does not make a cell eligible while K0 is inactive.

### Exact edits for A1
- §A8.1 → the draw, seed and inference rules above. Delete the §A10.4 caveat, replaced by the rule.
- §A4.3 → a_d as ruled (no longer [PENDING-FR, A5]).
- §A3.1 / §A4.2 MV-rural rows → "MV-mix, one merged predicted-null year, ×2" plus the eligibility sentence.

---

## R6. Prior-work positioning for OFO robustness (A10 M-4)

### Evidence [FR-CHECKED, Crossref `/works` + OpenAlex/arXiv abstracts, UA `research-client/1.0`, `fr_r6_refs.log`]
| Work | Status | Why it must be positioned |
|---|---|---|
| Ortmann, Hauswirth, Caduff, Dörfler, Bolognani, EPSR 2020, 10.1016/j.epsr.2020.106782 (arXiv 1910.03384) | VERIFIED; arXiv abstract read: on a real feeder FO met constraints, and "an approximation of these sensitivities is also sufficient" | Experimental precedent for our null. **Not in the master CSV.** |
| Hauswirth, He, Bolognani, Hug, Dörfler, ARC 2024, 10.1016/j.arcontrol.2024.100941 | VERIFIED; abstract read | Survey: optimisation algorithms as robust feedback controllers. **Not in CSV.** |
| Picallo, Ortmann, Bolognani, Dörfler, EPSR 2022, 10.1016/j.epsr.2022.108405 (arXiv 2110.00954) | VERIFIED; abstract read: RLS-OFO vs constant-sensitivity OFO, IEEE-123, sub-second | Closest architecture. Its reported gain over constant sensitivity must be reconciled with our null (time scale, mismatch size). |
| Colombino, Simpson-Porco, Bernstein, CDC 2019 (arXiv 1905.07363) | in CSV; read in full by A5 | Approximation-error bound ‖ū − u\*‖ ≤ (1/ρ)‖(Π − ∂π)ᵀ∇g‖ explains the second-order insensitivity; polytope test is Prop. CERT's source. |
| Colombino, Dall'Anese, Bernstein, TCNS 2020, 10.1109/tcns.2019.2906916 | VERIFIED; abstract read; in CSV | OFO stability/tracking under LTI dynamics. |
| Chan et al., CDC 2025 (arXiv 2503.24151) | in CSV; read in full by A5 | Regularised robust FO with a topology-change example: the non-learning alternative. |
| Zagorowska & Imsland, ECC 2025, 10.23919/ecc65951.2025.11186978 | VERIFIED; abstract read: closed-form sensitivity of OFO to model mismatch, decreasing with run time | Direct analytical precedent for "mismatch matters little". In CSV. |
| He, Bolognani, Muehlebach, Dörfler, TAC 2026, 10.1109/tac.2026.3693174 | VERIFIED; abstract read | Gray-box FO: how cumulative sensitivity errors shape closed-loop behaviour. In CSV. |
| Hauswirth et al. TAC 2021 (timescale separation); Bianchi & Dörfler EJC 2025 | in CSV | Needed to justify the slow certified rate (A10 M-5). |

### Decision [RULING]
- **Introduction, ¶ on the gap:** state that OFO is known to be robust to sensitivity error (Colombino 2019/2020; Ortmann 2020; Hauswirth 2024; Zagorowska & Imsland 2025; Chan 2025). Our contribution is **not** that the null exists but its **pre-registered, budget-matched quantification** under recurring and topology regimes, with the gates. Use the FR §6.1-1 novelty template with the D-006 caveat.
- **Related Work, new subsection "Robustness of feedback optimisation to sensitivity error":** all rows above, plus Picallo 2022, Li TII 2025, Li TCST 2026 and Amuda 2026 (estimation inside OFO).
- **Methods, Prop. CERT:** A5 §4.1 wording verbatim (Colombino polytope + Chan ridge; closed forms "elementary, not new").
- **Discussion, "Why the null":** the mechanisms (a)–(d) of R2, each tied to Colombino's bound, Ortmann's experiment, Zagorowska & Imsland's run-time decay and He 2026. Reconcile with Picallo 2022 explicitly.
- **Mandatory reading before any Discussion text (owner A3):** full texts of **Picallo 2022 (arXiv 2110.00954)** and **Ortmann 2020 (arXiv 1910.03384)**. Both are open access, so D-006 does not excuse skipping them. Add Ortmann 2020 and Hauswirth 2024 to the master CSV.

### Exact edit for A1
- Add §A2 note under H2: "The null is expected in principle from OFO robustness theory (R6 list); the pre-registered question is its size."

---

## R7. Windows workstation (D-012, A10 M-8)

### Evidence [FR-CHECKED, `fr_r7_spawn.py`]
- The pilot pattern `Pool(n, initializer=lambda: XC.update(XC))` with a `__main__`-computed global (A5 `run_g2.py` line 34) works under `fork` and **fails under `spawn` with PicklingError**. Spawn is the only start method on Windows.
- A variant passing state and environment pins through `initargs` works under spawn.
- Thread pins must be in the parent's `os.environ` (or set by `_env.py` before numpy is imported). An initializer is too late, because spawn re-imports the main module, and numpy with it, before the initializer runs.

### Decision [RULING]
1. **Mandatory on every platform:** the Phase 4 runner is spawn-safe (no lambdas or closures; state passed explicitly or rebuilt from config in the worker; every entry point under `if __name__ == "__main__"`; `_env.py` imported first).
   - It is resumable: skip runs whose `manifest.json` has status OK.
   - Results go to a local non-synced directory, excluded from real-time scanning; power and sleep settings are fixed.
   - A CI job runs the smoke matrix with start method `spawn` on Linux, which catches regressions without a Windows runner.
2. **Recommended execution: WSL2 (Ubuntu), same `uv.lock` as the container.** It keeps the Linux wheels and the container golden hashes (with `OPENBLAS_CORETYPE = Haswell`, A8).
   - WSL2's default memory cap (about half of host RAM, as far as I know; configurable) still allows ≥ 16 workers at the measured 0.3–0.5 GB RSS.
   - **Installing WSL2 is a change on the user's machine: it needs the user's go-ahead.**
3. **Fallback if the user declines: native Windows CPython 3.13** with the same pins and per-platform golden hashes. Cross-machine acceptance is A8's tolerance test (every pre-registered metric ≤ 1e-9 relative), recorded in `env.json`. Bit-identity across OSes is not required.
4. **Open user input (U5):** the physical core count. Wall time ≈ 125/(0.9 P) h, about 17 h at P = 8.

---

## 6. Summary of edits A1 must make (checklist)

| § | Edit | From ruling |
|---|---|---|
| A1 | Title final FR-A; new primary-contribution paragraph | R1, R2 |
| A2 | H5 rewritten (33-ii-T5); H8 (feeder screen), H9 (identifiability law); H2 note on OFO robustness | R2, R6 |
| A3.1 | `case33bw` PV 1.05 layout; Q_max = min(0.44 S, √(S² − p²)); MV-rural ×2 as MV-mix | R3, R5 |
| A3.3 | X₀ single definition (annual-mean AC); LinDistFlow removed | R3 |
| A4.1–A4.4 | Mixture cell deleted (J_mix inside 33-i); 33-iii predicted-null; L ∈ {0, 30 min, ∞}; new §A4.4 gates G-screen and G2-HO | R1, R2, R4 |
| A4.3 | a_d 0.10 primary, 0.20 secondary in 33-iii | R5 |
| A5 | ρ̄ and α [PENDING-A5] in annual-mean normalisation; exact Wolfe projection | R3 |
| A6 | F/R sets, per-cell arms, main-8, U2 projected | R3, R4 |
| A7 | writes not FLOPs; 32 Sobol; flags not exclusion | R4 |
| A8 | 5/3 draws; inference rules; A8 seed tree | R5 |
| A9 | VM as a non-inferiority safety endpoint; κ → CPS | R2, R4 |
| A10 | Win/Tie/eligibility rewritten; TOST absolute arm; Holm family F4 | R2 |
| A11 | OC-1…OC-13 table | R2 |
| A12 | KR-1 triggered | R1 |
| A15 | α (OFO), α_sig, CPS | R4 |

## 7. Items for other agents and the orchestrator (not A1)
- **A8:** update the run plan to the R4 table (C4 deleted; 33-iii arms; 5 draws; U2/15 on MV; 32 Sobol trials); secondary order per R4; spawn-safe, resumable runner (R7).
- **A3:** read Picallo 2022 and Ortmann 2020 in full; add Ortmann 2020 and Hauswirth 2024 to the CSV (R6).
- **A7:** G-screen on the three MV candidates by 2027-02-12 (R2).
- **A9:** IDs 33-i / 33-ii / 33-iii / MV-mix, OC-n; main-8 per R4; null abstract template per R2.
- **Orchestrator:** amend the PHASE3_BRIEF X₀ line (R3); ask the user for (a) the workstation core count and (b) go-ahead or no for WSL2 (R7); log these rulings in DECISION_LOG once approved; snapshot A5's G2 scripts into `pilot_code/a5p3/` (A10 m-1).

## 8. What still waits on A5 (not ruled here; do not duplicate)
1. **I-037/I-035 certificate fix:** one frozen vertex set (configurations × loads × PV {0, rated} × feasible q-extremes); ρ̄_need and the exact α-contraction on it, **normalised by the annual-mean AC X₀** (R3); 𝓗 = that set; truth-in-hull δ_out over a full closed-loop year with the exact projection; the worst-case contraction rate and settling time vs W (A10 M-5). OC-10 and the "stability-certified" wording are conditional on this.
2. **MV-rural G2** (×2, with the frozen controller reference). This feeds OC-8, the VM-ceiling test for the non-inferiority rule, and the K0 ∧ KR-2 eligibility. Interim files exist in A5's scratchpad; I did not use them.
3. **G2 re-run of 33-ii (T5) and 33-iii under the K2 run conditions** (dither a_d = 0.10, OU variability, exact projection, frozen certificate, Q-limit per R3), plus a **droop (B1) row** (A10 M-7, m-6), to confirm T5 eligibility before the freeze.
4. **G2-HO row** (held-out library, R2); my static screen predicts ≈ 0.
5. **Run-to-run variance** of J_post / J_exc / VM from G2 replicates, for the MDE (A1 §A10.5).
6. **A5 + A7 ratification** of the R2 K2 text (FR1-4), then Gate 3.

## 9. What I could not do
- Run any closed-loop simulation; the machine was loaded by A5's MV-rural jobs, and closed-loop G2 is A5's. My held-out-library and X₀ checks are static or set-based.
- Read Picallo 2022 or Ortmann 2020 in full (abstracts only; assigned to A3).
- Verify WSL2 memory defaults or any Windows behaviour on Windows itself. The spawn test ran on Linux with the `spawn` context.

## 10. HOD status
**PENDING HOD APPROVAL.** These are the Final Researcher's interim rulings for the pre-registration draft only. They are not Gate 3, and no HOD approval is given, simulated or implied.

## Sources consulted
- **Project files:** as in the header.
- **Crossref / OpenAlex / arXiv** (this session): 10.1016/j.epsr.2020.106782 (+ arXiv 1910.03384 abstract), 10.1016/j.arcontrol.2024.100941, 10.1016/j.epsr.2022.108405, 10.23919/ecc65951.2025.11186978, 10.1109/tcns.2019.2906916, 10.1109/tac.2026.3693174 — all VERIFIED (title, venue, date, authors; abstracts as stated).
- **Data/software:** A5 bank `lib.npz` (copied, read only), A7 `gate.json` and `fam12_case33bw.pkl` (read only), SimBench 1.6.3 network metadata, pandapower/numpy/scipy from `a7/venv_grid`.
- **Evidence** (`/tmp/claude-0/s/127954732872/scratchpad/frp3/`): `fr_r1_window.py/.log`, `fr_r2_heldout.py/.log`, `fr_r2_cands.py/.log`, `fr_r3_x0.py/.log`, `fr_r4_budget.py/.log`, `fr_r5_boot.py/.log`, `fr_r6_refs.py/.log`, `fr_r7_spawn.py/.log`.
