# FR — Gate 3 decision (methodology approval), pre-registration v2.2

| Field | Value |
|---|---|
| Author | Final Researcher (FR) |
| Written | 2026-12-22, started 18:36 UTC, file written 18:37 UTC (system clock) |
| Read | A1 v2.2 (§A1, §A4–§A6, §A10, §A17); gate3/{A5,A6,A7,A8,A10}_review.md; I-044…I-052; D-015…D-018; A8 §7.6 (e4)–(e6) |
| Blinding | A5's scratchpad and A5's report §14 were **not opened**. **No D-018 re-run value had been seen.** |
| HOD status | **PENDING HOD APPROVAL** |

**Values I had seen when deciding.** All of them predate D-018:
- **A5 and A5 interim:** the interim certificate (≈ 0.12 passes, 0.088 fails); G2 v1 (T5 0.93 %; 33-iii per configuration ≈ 0.35 %); A5's C1 clip values.
- **G2 at the frozen controller, as quoted by the reviewers:** 33-ii family 0.188 [0.029, 0.473] per-window mean, 0.077 ratio of sums; T5 0.524 / 0.348; 33-iii 0.065 / 0.037; MV-rural ×2 (ii) 0.027 and (iii) 0.389 [0.236, 0.567]; ρ̄ 0.15 rows 0.282 / 0.767 / 0.031.
- **Per configuration:** 33-ii 0.086, 0.009, 0.055, 0.031 and 0.756, t-interval upper 0.58; 33-iii unit f31 c35 0.072 (lib_ML) and 0.035 (IMM), largest configuration 0.268.
- **Other quantities:** MV s_b 1.40; A8 budgets (e4)–(e6); A6 projection ratios.

## 1. Verdict: **PASS WITH CONDITIONS**

The design is sound. Every number the reviewers re-computed reproduced. Every blocking condition can be met with a text edit, a run-matrix edit or a hash; none needs a value run beyond the D-018 re-run already in progress.

The freeze (SHA-256 manifest, §3 item 10) may happen only when all of the following are true:
- (a) A1 v2.3 carries every edit below;
- (b) the D-018 re-run is complete and its values are entered by rule (item 8);
- (c) the 7-day timing checkpoint and the ladder outcome are logged;
- (d) A5 has ratified wolfe3, or wolfe2 v2 is used.

The KR-6 dates are unchanged (freeze by 2027-02-26).

## 2. Reviewer conditions

Format: accept (A), amend (Am), refuse (R). "Text as given" means the reviewer's exact edit goes into A1.

**A5**
- C1: ruled in D-018 (option a).
- C2: A (done: wolfe2 v2, SHA `47963a60…`).
- C3: A.
- C4: A.
- C5: Am. Item 1 reads "dither enters only through the D-018 set-point box (1 − a_d)·Q_max(t); box-change minutes are outside the certificate and logged".
- C6: A, text as given. The two-stage bootstrap (windows within draws, then seeds) is the TOST CI in every 3-draw cell.
- Also A: the F2 intersection–union sentence; w_v dominating J_tune on MV is stated in §A7.

**A6**
- C1: A, merged with A8 C1/C5 (item 10).
- C2: A, text as given.
- C3: A (item 3).
- C4: A, plus tuning parity (item 5).
- C5: A, text as given, and D1 is extended to the raw and projected estimates.
- C6: R (item 4).
- C7: A.
- C8: A.
- Q2 suggestion: A. Add "Under the literal reading of K0 the 33-ii, 33-iii and urban-ii codes would read N-I instead of N-V; F1 is empty under both."

**A7**
- C1: A, text as given (fixed count, uniform onsets, overlap redraw).
- C2: A, text as given.
- C3: Am. The unit value follows the pre-stated rule: the comparator is the family's best no-learning arm. The row therefore reads "entry unit f31 c35: [0.072] % [CI] (lib_ML, family-best no-learning arm); IMM chosen on the unit [0.035] %; family [0.065] %; largest configuration [0.268] %". The bracketed values are slots that the D-018 re-run fills by rule. This also settles A10 C-7 in the same direction: the larger of the two values is the primary one, which is against the null.
- C4: A.
- C5: A.
- C6: A.
- C7: A.

**A8**
- C1: A.
- C2: A. The §A6.2 columns are replaced by (e4) and (e6).
- C3: A, text as given (median of 3 runs on the WSL2 production host; maximum reported).
- C4: A, text as given. wolfe3 is used only if A5 ratifies it under the §A5 unit tests before the checkpoint. Cut 5 (seed vectorisation) is not budgeted. It is allowed only if it is golden-hashed before the checkpoint.
- C5: A (item 10).
- C6: A.
- C7: A.

**A10**
- C-1: A (item 1).
- C-2: Am (item 2).
- C-3: Am. The safety pair goes into the core. The seed cut is refused as a pre-emptive cut (item 3).
- C-4: R (item 4).
- C-5: Am (item 6).
- C-6: A.
- C-7: Am, as for A7 C3.
- C-8: A.
- C-9: A.

**B-2 [PROPOSED] items.** All are ratified, except ladder step "32 → 16 trials", which is **deleted** (item 5). The MV-mix process is ratified with A7 C1, C2 and C5.

## 3. Rulings

**1. Aggregation (I-047).** One rule applies everywhere. The floor, the G2 ceilings, the TOST margin, every W-window endpoint and the outcome codes all use the **per-window mean of (c − c^orc)/J^nc_W**. The ratio of sums is a reported secondary column. A10 C-1's text goes into A1 as given.

I knew both sets of values when ruling.
- The per-window mean gives ceilings about 2× higher (T5 0.524 against 0.348). It weights low-J_nc windows more, which widens the TOST CIs. Both effects lean **against** our predicted null: toward admission, toward an exploratory win, and away from "tie".
- The ratio of sums would lean toward the null. For example, a T5 win would become impossible, because 0.348 is below 0.5.
- The per-window mean is also how X8's floor and the G1/G2 quantities were defined before any value existed.
- At the values I have seen, eligibility is 0 of 15 under either rule.

**2. Headline (I-048).** This text replaces the "pre-registered principal finding" sentence of R2 in §A1. Bracketed numbers are slots that the D-018 re-run fills by rule:

> "The pre-registered principal finding is a quantified, physically explained null: in none of 15 feeder × regime-family cells did adaptive sensitivity estimation pass both the identifiability and the value-of-information gate. Where topology changes were identifiable (`case33bw`, five tie-switch configurations), perfect sensitivity knowledge is worth on average [0.19] % of the no-control cost (95 % cluster-bootstrap CI [0.03–0.47]; t-interval upper limit [0.58], so this bound is marginal), concentrated in one configuration ([0.52] %) that was singled out post hoc and is reported as exploratory; where the value is larger (MV-rural restoration, [0.39] %, CI to [0.57] %), the changes are not identifiable within the data budget. The reasons are (a) … (d) [unchanged]."

Further rules for the headline:
- "at most", "no learner can gain more than" and "0 violation-minutes" are **banned**, unless a measured value supports them.
- The abstract uses the same sentence.
- §A4.5 row 2 reads "N-V (marginal: 5 configurations; t-interval upper [0.58]; ρ-dependent)". **N-V (marginal)** is applied by rule to any N-V cell whose bootstrap upper limit is below the floor but whose t-interval upper limit is above it.
- The KR-1 resilience-wording ban stands.

**3. Seeds, cap and exhausted ladder (I-045, I-049).**
- **Seeds stay at 10** (FR1-4 kept).
- With A8's cuts 1–4 the median core is 116.8 / 123.6 CPU-h. Adding the safety pair (+4.0 / +4.5) and tuning parity (item 5, ≈ +3 / +3.5, scaled from A8's TP rows) gives ≈ **124 / 132 CPU-h, below the 150 cap without any cut**.
- A seed cut is therefore not needed. It would lower the power of the harm-side and VM contrasts, which are now the informative ones, while the learner seed SD is unmeasured.
- The cap stays at 150 CPU-h.

**New §A6.3 step 3 (replaces steps 3–4).** It is applied once, from the median of 3 timing runs. Steps are taken in order, stopping at the first that gives C ≤ cap:
- (i) drop secondaries 2–3;
- (ii) U2 every 15 ticks on MV-mix (already applied);
- (iii) MV-mix shortened to 6 months, with event and switch counts scaled (A7 C5);
- (iv) **seeds 10 → 8 in every core cell, for every arm**;
- (v) cap raised to 170 CPU-h, if the wall-time projection meets KR-6 (core by 2027-04-30) with ≥ 14 days of margin;
- (vi) seeds 8 → 5, every cell, every arm;
- (vii) if the core still does not fit, KR-6 applies.

No step may cut trials, arms or twins.

If 5 (or 8) seeds prove too few:
- No seeds are added after outcomes exist.
- The pre-stated realised-margin rule makes the cell **"inconclusive"**, never "tie".
- The learner seed SD is reported for each arm and cell.

**4. B-8 / I-044 (MV-mix power): A7's position is adopted. "Possibly inconclusive" is accepted; λ_ev stays at 12 per year.**
- A10's and A6's power figures rest on the urban proxy.
- The measured MV-rural value (s_b 1.40; A5 C4, A7 C6), which neither of them had, needs about 270 windows.
- λ_ev 24 × 6 draws gives 144 windows, and λ_ev 36 gives 108. Neither reaches 270, so the higher fault rate would buy no decisive power.
- A7's realism objection stands for a single feeder at the rate needed (90–140 per year). It also stands in part for 36 per year.
- The MV null rests on N-I (G1), and the Results must cite that, not the TOST (A7's condition).
- λ_ev 24 stays a declared supplementary run. A5 C6 makes "inconclusive" honest.
- The disagreement is recorded in I-049.

**5. Tuning fairness (I-050a): disclosure is not enough.**
- New §A7 item 4 rule: "Every arm receives at least 8 Sobol trials per tuned dimension, rounded up to a power of 2 and at least 32. That gives 32 trials for d ≤ 4 (B2–B6, B9, B10) and 64 for d = 5–8 (N0–N3)."
- This favours the learners, which is against our own prediction. It costs about 3 CPU-h, measured at the checkpoint.
- A6 C4's convergence flag and dimension counts are still reported. An arm flagged "not converged" at 64 trials keeps its flag; no trials are added.
- **Ladder step 32 → 16 is deleted.**
- Projection compression (I-050b) is disclosed with every tie (A6 C5).

**6. Safety pair and audit criteria.**
- **Safety pair:** secondary 1 (unprojected B2 and N3, 33-ii, draws 0–2) moves **into the core**.

**Audit criteria (A10 C-5), amended.** They apply when an N3 gain exceeds the comparator-to-U1 gap, or N3 beats every arm of R. All of the following must pass:
- (a) `test_no_label_leak` passes on the frozen code tree;
- (b) the budget flags (L/H) are reported;
- (c) the gain reproduces, same sign and ≥ half the size, on 5 fresh seeds of the same draws. The seed ids are SeedSequence branch `audit`, ids 0–4, which are reserved now. They are funded from the escalation reserve;
- (d) N3's cost is not below U1's cost by more than U1's 95 % CI half-width.

If all pass, the result is reported as exploratory, with the reduced-arm escalation run first. If any fails, it is reported as a defect, with the failing criterion named.

**7. Implementation may start now.** The freeze comes after the timing checkpoint.

Allowed before the freeze:
- coding all arms;
- unit tests and the AC validation suite;
- golden hashes;
- analysis scripts, tested only on A5's no-learning G2 pickles and synthetic data;
- schedule generation under A7 C1 and C2;
- the D-018 re-run, with no learner;
- the timing checkpoint on draw 2000, which prints timing only.

**Not allowed before the freeze:**
- any tuning run (TP-1, TP-2);
- any learning arm on a tuning or evaluation draw;
- any J, VM, J_exc or violation output from a learning arm;
- any change of an arm specification after the checkpoint.

**8. When the D-018 re-run values arrive.**
- They replace every pre-D-018 G2 value, using the per-window mean.
- Eligibility is K0 ∧ per-window mean ≥ 0.5 % J_nc.
- N-V, N-V (marginal) and N-I follow the I-043 definitions.
- The headline slots (item 2), the §A4.5 table and G2-HO are filled mechanically.
- T5 stays exploratory whatever its value (Q-2), and the wording ban stays.
- None of this needs a new ruling.

**FR rules only in these cases:**
- (a) a cell becomes eligible (F1 not empty). It is then funded by D-016's rule (outside the cap, 70 CPU-h ceiling, its own reduction order). FR rules only if more than one cell is admitted, or the admitted cell needs arms outside R and F;
- (b) the frozen (ρ̄, ᾱ) fails L1–L3 under the shrunken box;
- (c) the re-run cannot be reproduced by a second agent;
- (d) a value changes sign in a way that makes a headline clause (a)–(d) false. That clause is then deleted, not reworded.

**9. Budget.**
- A8's cuts 1–4 are adopted for every arm (C4), and the checkpoint uses the median of 3 runs (C3).
- The cap and the seeds are unchanged (item 3).

Freed hours go, in this order:
- (1) the safety pair into the core;
- (2) tuning parity;
- (3) the escalation reserve, protected (15–18 CPU-h);
- (4) secondaries 2 and then 3, under "first misfit ends the list".

Expected at median/central: core ≈ 124, + S2 ≈ 138, + S3 ≈ 145. Nothing is reallocated after outcomes exist.

**10. Freeze package.** It is recorded in DECISION_LOG with each file's SHA-256. Any change after that is an amendment under §A14. It contains:
- A1 v2.3 and Part A;
- `thresholds.yaml`;
- A6_method_specification §2–§7;
- wolfe2 v2 (`47963a60…`) and, if ratified, wolfe3 (`7f498a10…`);
- the whole Phase 4 code tree, including the analysis scripts (aggregation, two-stage bootstrap, TOST, outcome-code mapping, audit);
- `run_matrix.yaml` after the ladder;
- schedules and their generator;
- the SeedSequence root entropy, including the `audit` branch;
- `uv.lock` and the golden hashes;
- the 613- and 874-vertex sets and the X₀ pickles;
- the D-018 re-run result files and the 15-cell table;
- the FR rulings, including this decision.

## 4. Residual desk-reject risk at Energies

I judge the risk material, about 30 %. A Special Issue on "AI-enabled resilient grids" may see a null benchmark as off scope when it has no resilience claim (KR-1) and no AI gain.

The risk falls, but does not vanish, if the cover letter and abstract lead with:
- the gate as a reusable method;
- the certified-versus-uncertified safety evidence and the VM non-inferiority;
- the F4 classical value contrasts (OFO against droop, library against nominal).

A pre-submission enquiry to the guest editors, with the abstract, is advised.

*FR — PENDING HOD APPROVAL.*
