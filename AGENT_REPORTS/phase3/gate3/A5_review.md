# Gate 3 review: A5 (Mathematical and Theoretical Researcher), pre-registration v2.2

| Field | Value |
|---|---|
| Object | `phase3/A1_preregistration_v2.md` (v2.2) §A5, §A10, §A11, §A17 + sources named in the Gate-3 prompt |
| Date | 2026-12-22 |
| Independence | I did not read any other reviewer's Gate-3 file. No learning arm was run. |
| Scratch evidence | `/tmp/claude-0/s/127954732872/scratchpad/a5p3/g3/` (`t_w2.py`), `/tmp/claude-0/s/127954732872/scratchpad/a5p3/cert_mask.txt` (`code/cert_mask.py`), `/tmp/claude-0/s/127954732872/scratchpad/a5p3/dl_picallo/` (arXiv source) |

## Verdict: **APPROVE WITH CONDITIONS** (C1, C2 and C6 block the freeze; each is a text edit or a choice between two options)

| # | Severity | Condition, exact edit | Blocks? |
|---|---|---|---|
| **C1** | **Major** | **The certificate does not cover clipping of the dithered input.** The applied input is q = clip(q_c + d, ±Q_max), so the plant increment is X·D·Δq_c with D = diag ∈ [0,1]⁶. λ_min(sym(X̂ᵀXD)) is concave in D, and ‖I − α(X̂ᵀXD + ρI)‖ is convex in D, so the worst case lies on the 64 masks D ∈ {0,1}⁶. Over 613² vertex pairs at (0.25, 0.15), **56 of 64 masks give contraction ≥ 1 (worst 1.0658, mask [0 0 0 1 0 1]); λ_min over masks −0.637**, which would need ρ̄ ≥ 0.64 [CALC, `cert_mask.txt`]. Inverter-minutes at the applied limit at the frozen controller: **3–4 % (33-ii), 13–14 % (33-iii), 9 % (MV-rural (iii)), 0–2 % (urban, comm)** [CALC, `an3_*.txt`, field `sat`]. q_c stays in the compact box Q, so this is **a coverage and wording defect, not a divergence risk**. **FR must choose one before the freeze.** (a) Shrink the set-point box to \|q_c,i\| ≤ (1 − a_d)Q_max,i(t). Then D = I and L1–L3 hold as stated, apart from PV-ramp minutes, which are logged. This costs 10 % of Q, so the G2 ceilings at the frozen controller must be re-run under the shrunken box before the freeze. (b) Keep the design and amend §A5: "the contraction certificate covers minutes in which no dithered input clips; clipped inverter-minutes are outside it and are reported per arm and cell", with the clip count added to the KR-5 log. I recommend (b), because it is cheaper and changes no computed value. Gating the dither at the limit does **not** fix this, because d then depends on q_c. | **Yes** |
| C2 | Minor | **`wolfe2.py` does not implement two items the text says it does** (§A5 item 1): there is no KKT check with cold restart (condition a), and no assertion of w ≥ 0 and \|Σw − 1\| ≤ 1e-12 (condition b). The code does return w @ V[S], and in my tests it is exact without them (below). **Edit:** add after the main loop `if x@x - (P@x).min() > 1e-11*sqrt(x@x)·sqrt(sc) and ‖x‖ > abst: cold retry, count`, plus `assert w.min() >= 0 and abs(w.sum()-1) <= 1e-12`, logging both counts per run. Either add these to the code, or change the text to match the code. | Yes (text–code mismatch in a frozen document) |
| C3 | Minor | **Tight mode (abst = 0) hits the iteration cap:** 115 of 3,000 calls, up to 1.5 s per call. The cause is probably the interior points (not separated in my test), and the results are still exact to 6·10⁻¹⁵ [CALC]. **Edit:** "certificate quantities use abst = 1e-12·‖X₀‖₂" instead of 0. | No (timing only) |
| C4 | Minor | §A10.4 MV-mix row: replace the urban/comm proxies with the **measured MV-rural ×2 (iii) values** from the K2-condition run (1 seed; `resK2_mvr_x2_rb0.25_ab0.15.pkl`): s_b of the IMM excess = **1.40 %** J_nc, which needs ≥ **269** event windows for 2.93·SE ≤ 0.25 (36 planned). MV-mix (ii): s_b = 0.15 %, adequately powered. | No |
| C5 | Minor | §A5 table: add "dither enters the certificate only through C1's shrunken box" and the measured saturation share per feeder. In "not covered", item 2 should cite the hull-route deficit as 3·10⁻⁴ **in λ at ρ̄ = 0.25**. | No |
| **C6** | **Major** | **Mismatch between the MV-mix CI and the power calculation.** §A8.4 makes the MV-mix inference "stratified bootstrap, draws fixed, seeds resampled; conditional on the drawn schedules". That CI contains only seed noise (s_w), but the §A10.4 MDE and B-8 use the window variance s_b²/N_w. Under §A8.4 as written, the MV-mix TOST would be far narrower than §A10.4 predicts, and "tie" could be declared on a CI that ignores the dominant variance. This choice could otherwise be made after the results. **Edit (§A8.4, 3-draw cells):** "resample event windows within draws, then seeds within windows (two-stage, draws as strata); the TOST uses this CI". Keep the conditional-on-schedules wording for the between-draw level only. | **Yes** |

## What I checked by calculation [CALC] and what only by reading [READ]
- **[CALC]**
  - The clip-mask test (C1).
  - `wolfe2.py`, copied read-only, on 3,000 points: 1,000 interior, 1,000 exterior drifting warm-started, 1,000 random exterior.
    - Exterior: KKT ≤ 1.1·10⁻¹⁵; distance equal to my exact Wolfe within 6·10⁻¹⁵.
    - Membership: min w ≥ 1.6·10⁻⁷, \|Σw − 1\| ≤ 4·10⁻¹⁶.
    - Run-time mode: interior error ≤ 1.0·10⁻⁶ (= abst); 0 cap hits; median 4 ms, max 28 ms.
  - The §A10.4 MDE arithmetic: all SEs, the 2.93/3.67 factors and the 81/431 window counts reproduce.
  - MV-rural s_b (C4).
  - B-7 timestamps (below).
- **[READ]**
  - Picallo 2022 arXiv 2110.00954v5 source (`sensiestim_v3.tex`): Assumption 1, Prop. 1, appendix proof (the `\iffalse` block at lines 896–1015 excluded).
  - §A5, §A10, §A11, §A17 of v2.2; FR rulings; D-015 to D-017.

## Q1. Can it be frozen as written? What could still change after the results?
Not yet: C1, C2 and C6 must be resolved first. Once they are, these items remain open after results, and each needs its rule fixed now:
- (i) The MV-mix CI construction (C6).
- (ii) The G2-HO row, re-run "with the frozen seed at the freeze" (§A11). The rule to state is: the re-run value replaces 0.088 % whatever it is, and it can change no eligibility code. It cannot, because G2-HO is reported only.
- (iii) B-9 (A8 re-time). Any change in MV-mix event counts must be fixed before the SHA. A post-freeze re-time may change only wall time.
- (iv) If C1(a) is chosen, every ceiling at the frozen controller is re-measured before the freeze. The eligibility codes are then re-derived by the unchanged rule.

Nothing else in §A10–§A11 has free choices left: comparators are fixed on tuning draws, and the "both procedures agree" rule is stated.

## Q2. B-1 on its merits: **agree** [ANALYSIS]
"ρ̄ ≤ 0.1" in K0 was a design target. It stood in for "the stabilising ridge does not mask the value of identification". G2 now measures that concern directly, at the frozen ρ̄ = 0.25. Both readings give the same F1 = ∅: 0 of 15 cells are eligible under either, and only the N-V/N-I labels change. Not being blind therefore cannot have moved any confirmatory outcome. Keep the disclosure. B-7(a): the K2-condition runs were launched with ρ̄ = 0.25 (log header) at about 10:16, after `twoset_grid.log` (10:16:04) and `certCC.txt` (10:15:50). Their first values were written at 11:16 (`runK2_rb0.25.log`, 3,589 s) [CALC, scratch mtimes; mtimes are not tamper-evident]. The choice also goes against a positive finding: ρ̄ = 0.15 would give T5 0.767 and family 0.282.

## Q3. B-8: **accept "possibly inconclusive"** and do not buy events
With the measured MV-rural (iii) SD (C4), 2.93·SE ≤ 0.25 needs about 269 windows on the excess scale (907 on the IMM − B0 contrast scale), against 36 planned. That is a 7–25× increase, for a cell whose null already rests on N-I (no K0-identifiable configuration). Keep the §A10.4 rule. Only after C6 is fixed is an "inconclusive" there honest.

## Q4. Ratification of the [PROPOSED] items in my area (B-2, B-3)

| Item | Decision |
|---|---|
| K2 text §A10.2 items 1–8, as amended by D-015/D-017 (B-3) | **Ratify.** The tie margin max(Δ_K2/2·excess, 0.25 % J_nc) is right; the 0.25 % arm binds in every cell, as stated. Add one sentence to F2: "the study-level confirmatory-null statement is an intersection–union claim (all F2 tests must pass); Holm controls the per-cell claims." |
| NI tests in F2; set "E" | Ratify both. |
| Item 9, "exceeds prediction" | Ratify. The "defect until audited" rule for an N3 gain above the comparator–U1 gap is correct, since U1 bounds the gain. |
| w_v = 1 % J_nc per VM-minute | Ratify, for tuning only. MV-rural controlled VM is 3.63 per (iii) window, so w_v dominates J_tune there; say this in §A7. |
| 33-ii schedule; timing draw 2000 (disjoint); S-7 (X_v = vertex) | Ratify. |
| MV-mix event process | Not reviewed; deferred to A7. |
| Other notation items | Not in my area. |
| MDE table §A10.4 | **Verified** [CALC]: T5 SE 0.041, family 0.0184, 33-iii 0.0295, urban 0.128 (81 windows), comm 0.296 (431 windows). Factors 2.926 and 3.665 are correct. Replace the proxy by C4. |
| Certificate wording §A5 | Ratify, subject to C1 and C5. The numbers in it are mine and were re-checked: L1 0.98403, L2 0.98451, L3 0.99420, year ≤ 0.98800, MV values. |
| Picallo 2022 (A3's reading) | **Confirmed from the source** [READ]. Assumption 1 places η-strong monotonicity and L-Lipschitz on F_t = ∇f + H_tᵀ∇g with the **true** sensitivity H_t. Prop. 1 gives ε = √(1 − 2ηα + L²α²) < 1. In the proof, the estimate error enters only additively (αL_h‖h − ĥ‖), and the bound holds in expectation under a random-walk sensitivity model with persistent excitation. So Picallo does not certify the estimated-gradient loop, and our L2/L3 test with X̃ ∈ 𝓗 against the sampled true X is the missing step. |
| A8 `wolfe2.py` (B-9; I-042) | **Ratify as numerically correct.** It returns the exact projection (KKT ≤ 1.1·10⁻¹⁵, matches my solver to 6·10⁻¹⁵, convex weights) [CALC]. It is **conditional on C2**: the code or the text must change. C3 is advisory. |
