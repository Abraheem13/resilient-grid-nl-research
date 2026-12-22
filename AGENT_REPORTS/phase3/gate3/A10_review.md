# A10 — Gate 3 adversarial review of the pre-registration v2.2

| Field | Value |
|---|---|
| Reviewer | A10, Independent Critical Reviewer (external-journal stance) |
| Date | 2026-12-22 |
| Object | `AGENT_REPORTS/phase3/A1_preregistration_v2.md` (v2.2) and the sources named in `AGENT_REPORTS/_prompts/2026-12-22_gate3_reviews.md` |
| Independence | No other Gate 3 review file was read. No git. No learning arm was run. Only this file was written. |
| Status | COMPLETE |

## 1. Verdict

**APPROVE WITH CONDITIONS.** Five conditions block the freeze (C-1 to C-5). They are text and run-matrix edits; none needs a new value run. The numbers reproduce (§2). The weak points are the claim wording and one endpoint definition, not the data.

## 2. What I checked, and how

**By calculation.** Scripts and logs are in `/tmp/claude-0/s/127954732872/scratchpad/a10g3/`. I used A5's raw pickles and my own regenerated A7 X₀, with 1 BLAS thread. No learner was run.

| # | Headline number (A1 v2.2) | My recompute | Script / log |
|---|---|---|---|
| R1 | L1 λ_min −0.1122 on the 613-vertex set; contraction at (0.25, 0.15) 0.98403; nominal 0.96219; L3 0.99420 with λ + ρ̄ ≥ 0.068 | −0.1122; 0.98403; 0.96219; 0.99420 / 0.0685 (‖X₀‖ = 1.0636 from my regenerated `fam12_case33bw.pkl`) | `cert_chk.py/.log` |
| R2 | 33-ii family 0.188 [0.029, 0.473]; T5 0.524 [0.373, 0.713], ratio-of-sums 0.348; 33-iii 0.065 [0.042, 0.090] | 0.188 [0.027, 0.476]; 0.524 [0.367, 0.701], 0.348; 0.065 [0.043, 0.091] (own cluster bootstrap, 5,000 resamples) | `g2_chk.py`, `g2_resK2_ii_iii_rb0.25_ab0.15.log` |
| R3 | ρ̄ 0.15 sensitivity: 0.282 / 0.767 / 0.031 | 0.282 / 0.767 / 0.031 | `g2_resK2_ii_iii_rb0.15_ab0.1.log` |
| R4 | MV-rural ×2: (ii) 0.027 [−0.002, 0.064]; (iii) 0.389 [0.236, 0.567] | 0.027 [−0.002, 0.061]; 0.389 [0.235, 0.569] | `g2_resK2_mvr_x2_rb0.25_ab0.15.log` |
| R5 | 33-iii K0 unit f31 c35 (A1 quotes the family value 0.065) | **unit at the frozen controller: 0.035 % (IMM, best), 0.072 % (lib_ML)** | `unit_chk.py/.log` |
| R6 | 33-ii N-V code ("upper 95 % CI < floor") | 5 configuration means: 0.086, 0.009, 0.055, 0.031, **0.756 (T5)**. A t-interval (df 4) gives [−0.21, **0.58**], so the upper limit is above the floor. | `fam5_chk.py/.log` |
| R7 | B-7(a): ρ̄ fixed before any K2-condition G2 value | File times (system clock, not tamper-proof): `certCC.txt` 10:15:50 and `twoset_grid.log` 10:16:04; `yr_rb0.15.log` 10:30 holds δ_out only, no costs; the first `resK2_*` file is 10:50, `case33bw` 11:16. **The order holds.** | `ls --full-time` |
| R8 | TOST power arithmetic (§A10.4) | SE 0.128 for MV-mix (urban proxy). N_w ≥ 82 / 433 needed. 33-iii and T5 SE 0.030 / 0.041. | by hand |

**By reading only:** the FR rulings (D-013, D-015, D-016), A3's positioning, A7's G-screen, A8's runner and ladder, and the I-045 figures (A8 preliminary; not re-costed by me).

## 3. Conditions

| # | Severity | Finding | Exact edit wanted | Blocks freeze |
|---|---|---|---|---|
| **C-1** | Critical (endpoint fork) | The aggregation is undefined across the gate and the test. The ceilings and the 0.5 % floor use the **per-window mean** of excess/J_nc^W. The 33-ii endpoint P4 "J_exc in W" is a **ratio of sums**. The two differ by about 2× in every cell (T5 0.524 vs 0.348; family 0.188 vs 0.077; 33-iii 0.065 vs 0.037; R2). Under the ratio of sums an exploratory T5 "win" is impossible (ceiling 0.348 < 0.5). Under the per-window mean it needs N3 within 0.024 of U1. The choice could therefore be made after results. | §A9 P4 and §A10.2 items 2–3: "Every W-window endpoint, the floor, the TOST margin and the G2 ceilings use the per-window mean of (c − c^orc)/J^nc_W over windows. The ratio of sums is reported as a secondary." Add the ratio-of-sums column to the §A4.5 table. | **Yes** |
| **C-2** | Major (claims) | The headline overstates. (a) The R2 sentence says "on the tested PV-rich radial feeders … worth **at most** 0.19 %". But MV-rural (iii) is 0.389 % (CI to 0.567), T5 is 0.524 %, and 0.19 is a mean, not a maximum. (b) In the abstract, "three identifiable cells … little value to gain" is contradicted by T5, which is identifiable and worth 0.52 % (0.77 % at ρ̄ 0.15). (c) The 33-ii N-V code rests on a 5-cluster percentile bootstrap; the t-interval reaches 0.58 (R6). | (a) FR amends R2: "on the `case33bw` topology family, perfect sensitivity knowledge is worth **on average** 0.19 % (95 % CI 0.03–0.47) …". (b) Abstract: "… worth on average at most 0.19 % per cell, concentrated in one topology (0.52 %) that was singled out post hoc …". (c) §A4.5 row 2: "N-V (marginal: 5 configurations; t-interval upper 0.58; ρ-dependent)". | **Yes** |
| **C-3** | Major (planning, I-045) | The core re-costs to 160–195 CPU-h, so the ladder is exhausted at the conservative figure (174.8 > 150). The run matrix is therefore not frozen. Ladder step (i) also drops secondary 1 first. Secondary 1 (certified vs uncertified learner, ≈ 3.7 CPU-h) is the only "safe learning" evidence for the SI scope. | Add before ladder step (i): "Evaluation seeds 10 → 5 in 33-i, 33-ii, 33-iii." This is justified by G2 variance only: the SE rises 2–3 % (T5 0.041 → 0.042; 33-iii 0.0295 → 0.0301), and it saves ≈ 48 CPU-h (central rows of §A6.2, linear in seeds; A8 to confirm). Move secondary 1 into the core. FR1-4's "≥ 10 seeds" needs an FR amendment, logged before the freeze. Caveat: the learner seed SD is unmeasured, so the 7-day checkpoint must not be used to revisit this. | **Yes** |
| **C-4** | Major (B-8) | The MV-mix (iii) windows are the only cell where value is not excluded (N-I), so both TOST sides are informative there, but N_w = 36 is underpowered. Raising the event count costs almost no CPU, because the episode is one year whatever the event count. | §A4.3 MV-mix: λ_ev = **24** (already a declared supplementary value) and **6 draws × 5 seeds** in place of 3 × 10 (same CPU-h). This gives N_w = 144 ≥ 82 (urban proxy); the comm proxy (433) is still not met, so keep the "possibly inconclusive" rule as the fallback. | **Yes** |
| **C-5** | Major (discretion after results) | §A10.2 item 9 treats an N3 gain above the comparator-to-U1 gap "as a defect until the audit clears it", but no pass/fail criteria are given. | List the criteria now: `test_no_label_leak` passes; budget flags (L/H) reported; the gain reproduces on 5 fresh seeds of the same draws; the gain is ≤ the measured U2 gap. If all pass, report it as exploratory; otherwise report it as a defect. | **Yes** |
| C-6 | Minor (wrong direction) | §A10.1 says the post-hoc "best no-learning" choice is "favourable to admission". It is the reverse: taking the minimum of 4 baselines lowers the ceilings. The effect is small on `case33bw` (≤ 0.024), but on MV (iii) lib_ML is 1.064 against IMM 0.389. | Replace with "favourable to the null; the per-identifier values are given in Tab. S-x". | No (fix in text) |
| C-7 | Minor (unit) | The 33-iii unit is f31 c35, but A1 quotes the family value. | §A10.2 item 4 and §A4.5 row 3: "unit f31 c35 at the frozen controller 0.035 % (IMM; lib_ML 0.072 %); family 0.065 %". | No |
| C-8 | Minor (ρ fork) | The "rejected alternative" lists only (0.15, 0.10). The grid also passed (0.20, 0.10), with an L3 margin of 3·10⁻⁵ and τ 145 min, and (0.25, 0.10). The team's prior (my static check, 2026-12-19) was that a larger ρ weakly lowers the 33-ii value. | §A5: give the full grid and the reason for (0.25, 0.15): the L3 margin, and τ ≤ W/2. | No |
| C-9 | Minor | K0's clause "hull certified at ρ̄ ≤ 0.1" is a q = 0 vertex-pair test that certifies nothing about the plant. TOST in 33-ii/33-iii is in effect a harm-side non-inferiority test (the margin of 0.25 is greater than the whole ceiling). | Rename it "G1 hull compatibility test (q = 0)". State in §A10.2 item 3 that the upper bound is structural. | No |

## 4. Answers to the common questions

**Q1. Can it be frozen as written?**
No. It can be frozen once C-1 to C-5 are applied. With those edits applied, the following could still change after results:
1. Aggregation (C-1). This is the one real fork.
2. The audit verdict on an "exceeds prediction" result (C-5).
3. The ladder outcome if the cost goes above 150 after step (iv). §A6.3 step 4 leaves this to an FR ruling, so the ruling must be made before the freeze, and C-3 makes that possible.

Everything else is mechanical: the comparator is chosen on tuning draws, the G2-HO entry is applied by rule, and the realised-SE rule for an inconclusive outcome is fixed in advance.

**Q2. Is B-1 right on its merits?**
Yes. K0 asks whether a configuration is identifiable within the data budget, and that does not depend on ρ. The literal reading makes the ruling depend on a q = 0 certificate that my early review showed to be invalid (C-1, Phase 3 early review).

The ruling is also **moot for the outcome**: both readings give F1 = ∅. The literal reading empties F1 through K0; FR's reading empties it through the G2 ceilings. So the non-blind ruling cannot have produced the null. The only remaining risk is the wording, which C-9 addresses.

**Q3. B-8: accept "possibly inconclusive" or raise the event count?**
Raise the event count (C-4). It is almost free in CPU and moves the power from clearly inadequate to adequate under the urban proxy. Keep "possibly inconclusive" only as the fallback for the comm-proxy case.

**Q4. B-2 / B-3 [PROPOSED] items in my area (statistics, claims, forking paths)**

Ratified as written:
- NI tests placed in F2, and set E;
- escalation before secondaries;
- "first misfit ends the list";
- 32 → 16 Sobol trials;
- the 33-ii switching schedule;
- w_v = 1 % J_nc per VM;
- H10 and H11;
- timing draw id 2000;
- the library vs 𝒱 split.

Ratified with changes:
- the MV-mix event process, with C-4;
- the "exceeds prediction" rule, with C-5;
- the B-3 K2 text, with C-1 and C-2.

Not refused: no item.

## 5. A10-specific questions

**Is an empty-F1 study worth running, or do the G2 ceilings already answer it?**
For the **upside** in the K0-active cells, the ceilings already answer it. No learner can gain more than 0.19 % (33-ii) or 0.065 % (33-iii), and the TOST upper side is structural. The core matrix adds four things the ceilings cannot:
1. the **harm side**: whether certified learners with matched budgets do worse than a no-learning identifier;
2. VM non-inferiority and breach counts, which are the evidence for the SI's "safe learning" theme. This is why secondary 1 must go into the core (C-3);
3. MV-mix (iii), the one cell where value is not excluded. This needs C-4 to be informative;
4. the classical value-of-information contrasts F4, which are the SI's "measurable improvements": OFO vs droop about 46 %, library vs nominal 1.55 %.

On that basis the study is worth running and is publishable in this Energies SI as a gated benchmark with a confirmatory null, at Scopus-Q1 level. The **desk-reject risk is real**: the paper has no resilience wording (KR-1) and no improvement from AI. The cover letter must lead with items 2 and 4 and with the gate as the method contribution. With I-045, running the full core with 10 seeds is **not** worth its cost (C-3).

**Is 0.5 % J_nc justified, or chosen to give a null?**
Justified by chronology:
- The floor is FR Gate 1 X8, adopted from A6. The file was written 2026-12-18 at 11:15, before any G2 v1 output existed (A5's result files are timed 15:52–16:31).
- In physical terms it is about 1 % of the RMS voltage deviation, below σ_n (A5 §4.4).

The floor did not make the null. On the per-window mean, 33-ii and 33-iii lie below it by 2.7× and 7.7×.

**Is every forking path disclosed?**

| Path | Disclosed? |
|---|---|
| T5 | Yes |
| DER rule | Yes |
| Transformer-loop fallback | Yes. It is also the sole basis of urban-ii's K0 status. |
| ρ | Partly (C-8) |
| Per-window mean vs ratio of sums | **No** (C-1) |
| Post-hoc best baseline | Disclosed, but its direction is stated wrongly (C-6) |
| G2-HO strata | Yes |

## 6. Readiness
Pre-registration: about 85 % ready to freeze. What remains is C-1 to C-5, then the A5/A7 ratifications and the I-045 ruling. Overall paper: about 35–40 % (Phases 0–3 done; implementation, runs, writing and audit remain). This is my estimate.
