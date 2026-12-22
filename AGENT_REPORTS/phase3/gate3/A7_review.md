# A7 — Gate 3 review of the pre-registration v2.2 (cells, schedules, event processes, K0 use, 15-cell table)

| Field | Value |
|---|---|
| Date | 2026-12-22 |
| Prompt | `AGENT_REPORTS/_prompts/2026-12-22_gate3_reviews.md` |
| Object | `A1_preregistration_v2.md` v2.2 (§A3.1, §A4.2–A4.5, §A6.2–A6.3, §A8, §A10, §A11, §A17 B-1…B-9) |
| Also read | `FR_blind_rulings_I039_I040.md`; A5 §10–§11; A8 §4 and the C1/C5 rows; my `A7_G1_regime_gate.md`, `A7_G_screen.md` and raw logs. I did **not** open any other file in `gate3/`. No learning arm was run. |
| New calculations | `scratchpad/a7p3/gate3/percfg.py` (+ `percfg_rb0.25.log`, `percfg_rb0.15.log`) and `mvsb.py` (+ `mvsb.log`). Both only **read** A5's existing no-learning G2 pickles (`a5p3/resK2_*.pkl`) with A5's own window definition (`an3.py`: 120 min from the event, % of J_nc, minus `oracle_bank`). 1 process, 1 BLAS thread. |

## Verdict: **APPROVE WITH CONDITIONS**

Three conditions block the freeze (C1–C3); each is a one-paragraph text edit, and none changes a verdict in the 15-cell table. C4–C7 do not block.

## 1. Conditions

| # | Severity | Finding | Exact edit wanted | Blocks freeze? |
|---|---|---|---|---|
| **C1** | Major | **The event onset time is not declared.** §A4.3 gives only λ_ev = 12/yr, D_r and the faulted-line rule, for 33-iii and MV-mix. The value depends strongly on the hour: v1 per hour was 08 h 0.29, 12 h 0.22, 17 h 0.08, 20 h 0.06 % (A5 §4.2). The G2 used fixed onsets at 08, 12, 17 and 20 h (`run_g2b.py`, lines 24–26). Whether the count is fixed or Poisson is also open. §A10.4 assumes exactly 12 events per draw (N_w = 60). As written, `schedules.py` could choose the onset rule after results. | Add to §A4.3, 33-iii event process: "Exactly λ_ev events per draw-year (fixed count). Onset minutes are drawn uniformly without replacement from the 525,600 minutes of the simulated year, from the draw's schedule stream. An onset whose interval [t, t + max(W, D_r)] overlaps an earlier event's interval is redrawn. The G2 used four fixed onsets (08, 12, 17, 20 h); K2 uses the uniform rule, so night events (low PV, low value) are included and the K2-condition ceiling is expected to be below the G2 value." | **Yes** |
| **C2** | Major | **MV-mix has no rule for collisions between switching and faults.** The proposed MV-mix process runs the 33-ii switching rule over 7 (ii) configurations (7 × 24 = 168 switched days, 06:00–24:00) **and** 12 faults per year in the same merged year. A fault on a switched day would happen on a non-base topology. The 87 restoration configurations are not defined there, and they are not in the 874-vertex 𝓗 or covered by the certificate (§A5 scope item 4). | Add to §A4.3, MV-mix: "(iii) onsets are drawn only from minutes of non-switch days (197 days); no fault occurs on a switch day. The 168 switch days are drawn without replacement. Everything else is family-(i) background, tagged as such." | **Yes** |
| **C3** | Major (internal inconsistency) | **The 33-iii entry unit's G2 is not quoted.** The §A4.5 header says G2 is reported "on the entry unit". The unit for 33-iii is f31 c35 (§A10.2 item 4). Row 3, however, quotes the **family** (0.065 %), and the only unit value quoted (≈ 0.35 %) is G2 v1, which is superseded. My recomputation from A5's frozen-controller pickle is in §3. | §A4.5 row 3 and §A10.2 item 4: replace "0.065 % [0.042, 0.090] (family …)" with "**entry unit f31 c35: 0.072 % [0.032, 0.123]** (lib_ML, the family's best no-learning arm; 48 windows; CI by day × onset cluster; ρ̄ 0.15: 0.088 [0.039, 0.151]); family 0.065 % [0.042, 0.090]; largest single configuration 0.268 % (f6 c34). Source: A7 Gate-3 recomputation of A5 `resK2_ii_iii_rb0.25_ab0.15.pkl`, to be confirmed by A5." | **Yes** (one line; the N-V verdict is unchanged) |
| C4 | Minor | **33-ii schedule.** "Assigned to 24 days" does not say the 120 days are distinct. | §A4.3: "… 120 distinct days, drawn without replacement …". | No |
| C5 | Minor | **Ladder step (iv) halves the MV-mix events.** It shortens MV-mix to 6 months, which cuts N_w from 36 to 18. | §A6.3 (iv): "the event and switch counts scale with the episode (6 faults, 12 days per (ii) configuration per draw); the B-8 'possibly inconclusive' statement applies a fortiori." | No |
| C6 | Minor | **The §A10.4 MV-mix power row uses urban/comm proxies.** An MV-rural value exists (my §4). | Add to the MV-mix (iii) row: "MV-rural ×2 measured s_b = 1.398 (IMM excess, 2,136 windows, 1 seed); N_w needed ≈ 270 / 420 (normal / t)". Add a (ii) row: "s_b 0.150 (IMM) to 1.575 (lib_ML); N_w needed 3–535 vs 504 planned → proxy-dependent". | No |
| C7 | Editorial | §A4.2, 33-iii: "the pass disappears at σ_n = 2.3·10⁻³" is correct by calculation (0.553 × 2.3/2 = 0.636 = the max residual). | Write "≥ 2.30·10⁻³ (ratio 1.150)". | No |

## 2. The 15-cell table (§A4.5) against my raw outputs [CALCULATED]

Every K0 ratio was recomputed from `a7p3/gate.log` (primary rows: σ_n 2·10⁻³, a_d 0.10, budgets per §A4.3) and from `a7p3/gscreen/gate_a.log`. Each matches to the quoted digits:
- 33-i: 0.013/0.049 = 0.27.
- 33-ii: 0.739/0.049 = 15.1, with 5/5 configurations passing.
- 33-iii: 0.636/0.553 = 1.15, with 1/28 passing.
- MV (i): 0.005/0.582 = 0.009.
- MV (ii): 0.166/0.582 = 0.29.
- MV (iii): 1.224/5.951 = 0.21.
- Screen cells: 0.03, 0.57, 0.12, 0.01, 3.26, 0.48, 0.06, 0.994 and 0.42.
- ‖X₀‖₂ = 0.1064 and 0.01786.

Two further checks:
- **MV (iii) is in-hull.** The 1.224 residual belongs to faults on lines 74–76 via switch 199, which are **kept** in the 87-configuration set. The dropped configurations are lines 77 and 78. The ratio therefore refers to the pruned hull, as the header requires.
- **The totals add up.** K0-active cells are 3, all N-V. The 12 inactive cells split 2 + 2 + 7 + 1. Eligible: 0. The null codes follow the I-043 definitions in every row. I checked each upper CI against 0.5: 0.473, 0.090, 0.064, 0.173 and 0.482 are below it, and MV (iii) at 0.567 is above it, so N-I only.
- **Cells, flags and observability statements (§A4.2)** are consistent with my G1/G-screen reports and with D-015 Q-1–Q-4 and A-3.

## 3. A7-specific question: is N-V justified for the 33-iii K0 unit (f31 c35)? [CALCULATED]

**Yes, and it no longer needs the family value as a stand-in.** I recomputed the unit's own step-1 ceiling from A5's K2-condition run at the frozen controller. The run has 48 windows: 6 days × 4 onsets × 2 seeds.

| Frozen (ρ̄, ᾱ) = (0.25, 0.15) | Mean [95 % CI], % J_nc | ρ̄ 0.15 sensitivity |
|---|---|---|
| f31 c35, lib_ML − U1 (the family's best NL, the rule A5 applies) | **0.072 [0.032, 0.123]** | 0.088 [0.039, 0.151] |
| f31 c35, best NL chosen on the unit (IMM) − U1 | 0.035 [0.016, 0.056] | 0.042 [0.020, 0.065] |
| Largest of the 28 configurations (f6 c34) | 0.268 | 0.224 |
| f31 c35, B8(30 min) − U1 (label latency, reference) | 0.379 | 0.524 |

- **The upper CI is 4× below the floor** at both ρ̄. No single configuration of family (iii) reaches the floor. **The N-V code therefore does not depend on whether the unit is f31 c35, the family or any one configuration.**
- **Why G2 v1 (0.35 %) differs.** G2 v1 had no dither or OU noise, ran at ρ̄ 0.088, and did not project exactly. It is superseded, so it should not be the unit value quoted in §A10.2 (C3).
- **Caveats:**
  - 48 windows in 24 clusters is a small sample.
  - The fixed onsets bias the value upward relative to uniform onsets (C1), which strengthens N-V.
  - A5 should confirm the number.

## 4. Shared questions

**Q1. Can the document be frozen as written? What could still change after results?**
Not quite. Two inputs are still free and could be set after results:
- the fault onset rule and count (C1);
- the MV-mix switch/fault collision handling (C2).

After C1–C3 I see no remaining free choice in my area. The remaining data-dependent steps are each mechanical and pre-declared:
- comparator selection on the tuning draws;
- the ladder, from timing only;
- the G2-HO seed re-run with its entry rule;
- the post hoc §A10.4 margin rule.

The margin rule can only turn "tie" into "inconclusive", never the reverse, so it is conservative.

**Q2. B-1 (K0 reads the G1 hull). Is the ruling right on its merits?**
**Yes.**
- FR1-5 was written for Gate 1, when the only certified object was the G1 identifiability hull. That hull is certified well inside 0.1: ρ̄_need 0.046 (33-ii) and 0.058 (33-iii) on `case33bw`; 0.022 on MV ×2 after pruning; 0.084 on urban (iii) [FACT, my G1/G-screen logs].
- Identifiability (can the IV estimate separate X_k from c·X_ref?) is a property of the regime set, not of the controller's ridge, so the controller's ρ̄ has no bearing on it.
- **The non-blind timing cannot have biased the outcome.** Under the literal reading all 15 cells are N-I. Under FR's reading 3 are N-V. In both cases 0 of 15 are eligible and F1 is empty. The ruling changes only *which* null reason is reported. It gives the more informative one, because N-V required the frozen-controller G2 to be computed, which A5 did.
- Separately for FR (B-7 a), file times are **consistent** with ρ̄ = 0.25 being fixed first:
  - `certCC.txt` 10:15 and `twoset_grid.log` 10:16 (2026-12-22);
  - before `resK2_ii_iii_rb0.25_ab0.15.pkl` 11:16 and `an3_*.txt` 11:21.
  - File times are not proof.

**Q3. B-8: MV-mix TOST power.**
**Accept "possibly inconclusive"; do not raise the event count.**
- With MV-rural's own spread (s_b 1.40), the TOST needs about 270–420 event windows (my §4 calculation, C6). That corresponds to λ_ev ≈ 90–140 faults per year on one feeder, which is outside any defensible MV fault rate. It would also turn MV-mix into a different, event-dominated cell.
- The MV-mix null rests on N-I, which no event count can change. Family (iii) is single-visit, W = 2 h, and the IV error is 5.95 against a maximum residual of 1.22, about 4.9× short.
- Edit already present in §A10.4; keep it. Add C5 and C6.
- Condition: the abstract and Results must cite N-I (G1 0/89), never the MV-mix TOST, as the reason for the MV null.

**Q4. B-2 / B-3, items in my area.**
- **Ratified with edits:**
  - the 33-ii switching schedule (+ C4);
  - the MV-mix event process (+ C1, C2, C5);
  - the dither and noise settings and the L set (unchanged from R1 and R5; the L = 2 h drop is correct by arithmetic: D_r = W = 2 h);
  - the "exceeds prediction" rule (§A10.2 item 9);
  - NI tests in F2 and the exploratory set E.
- **B-3:** §A10.2 ratified with C3.
- **Outside my area; no objection, not reviewed:** w_v, the ladder 32 → 16, the library vs 𝒱 split, H10/H11 wording, the U2 display, Fig. 7, timing draw id 2000, and the symbols.

## 5. What was checked by calculation, and what only by reading

- **By calculation:**
  - every K0 ratio and count in §A4.5, from my raw logs;
  - the σ_n = 2.3·10⁻³ threshold;
  - the MV (iii) in-hull residual;
  - the per-configuration 33-iii ceilings at both ρ̄ (`percfg_rb0.25.log`, `percfg_rb0.15.log`);
  - the MV-rural ×2 s_b and the TOST window requirement (`mvsb.log`; a level-SD proxy, 1 seed, s_w borrowed from urban/comm);
  - the arithmetic of the 15-cell totals.
- **By reading only:**
  - all G2 values other than the per-configuration ones above (A5 §9–§11);
  - certificate numbers;
  - CPU-h figures;
  - the A8 seed tree;
  - FR's rulings;
  - the [PROPOSED] items outside my area.
- **Not checked:** the s_u schedule effect; A6 arm specifications.
