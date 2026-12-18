# A10 — Gate 2 Review: Title Shortlist (strict external reviewer)

| Field | Value |
|---|---|
| Agent | A10 — Independent Critical Reviewer |
| Date | 2026-12-18 |
| Reviewed | `AGENT_REPORTS/phase2/A1_title_candidates.md` (12 candidates), against FR Gate 1 §1.2, §4 FR1-1/FR1-9, §6.1–6.3, and the SI page |
| Verdict | **APPROVE WITH CHANGES** |

**Tags.** [FACT] = from a named file or a script I ran. [ANALYSIS] = my judgement as a reviewer.

**The test I applied.** Would a reviewer who reads only the title, and then the paper, feel misled about four things: what is certified, whether this is a benchmark or a method paper, whether the networks really are "inverter-dominated", and whether anything goes beyond simulation?

## 1. Evidence behind the main objections

**E1 — What the certificate actually certifies.** [FACT, A5 Gate 1 review §3.1; A5 Phase 1 §4; FR §3.2 X1]
- Prop. CERT is a **closed-loop stability (convergence) certificate** for projected OFO under sensitivity mismatch.
- It holds only under (B2): the truth must lie in the hull of the **declared, AC-modelled** regimes.
- It holds equally with X̂ ≡ X₀, that is, with no learning at all.
- It does **not** guarantee that voltage limits are met during adaptation. Violation-minutes are a *primary metric* (FR1-9) because violations can occur.
- **Consequences:**
  - "Safe …", "Safety-Constrained …" and "Safety Certificate" tell a reader that the paper guarantees constraint satisfaction. It does not.
  - An unqualified "Certified" is ambiguous in this field. To Volt/VAR practitioners, "certified" first suggests inverter conformance certification (IEEE 1547.1 / UL 1741 testing of the Volt-VAR function) [ANALYSIS, general domain knowledge].

**E2 — The "inverter-dominated" evidence is weak.** [FACT, my script on SimBench 1.6.3 via the existing `a7/venv_grid`, output summarised here; A7 Phase 0 line 116; A5 Phase 1 §pilot]

The simulation is quasi-static with **no inverter dynamics** (A7). The SI uses "inverter-dominated" next to "synchronization, virtual inertia". A reviewer from the grid-forming community will read the term as converter-dynamics territory, which this paper does not enter.

| Feeder | What the data show |
|---|---|
| `case33bw` | No native DER (0 sgen). The PV is added by us: in A5's pilot, 6 × 0.6 MW = 3.6 MW against 3.715 MW of load. That makes it **PV-rich by construction**. |
| SimBench `1-MV-rural--0-sw` | Installed generation: wind 11.4 MW, aggregated LV RES 12.5 MW, PV_MV 0.32 MW, biomass 0.94 MW, hydro 0.38 MW. Annual energy relative to load: wind ≈ 1.01, lv_RES 0.26, PV_MV 0.007. Peak generation is 18.4 MW against a peak load of 7.5 MW. |

- MV-rural is therefore **RES-dominated, mostly by wind**, and SimBench does not specify the wind converter type.
- "Inverter-dominated" holds there only if all wind is assumed to be converter-interfaced.
- The "PV ×2–3" scaling (X6) also needs to say **which sgen types** are scaled. Scaling PV_MV alone changes almost nothing.

## 2. Titles that break a §6.3 rule or over-claim

| ID | Problem | Rule / basis |
|---|---|---|
| T2, T3, T6, T7, T2-R, T3-R, T6-R | "Safe", "Safety-Constrained" or "Safety Certificate" over-claims: the certificate gives stability, not voltage-limit safety (E1). | §6.1-3 (the claim is "closed-loop safety does not depend on the learner", which is a stability property); FR1-9 |
| T7 | Puts the certificate in the headline, which invites a search for a theorem. "Continual Learning" also mislabels classical RLS/IMM arms. 20 words. | §6.2 "Any theorem presented as a contribution"; length ≤ 18 |
| T4, T4-R | Makes memory the headline. A null answers the question, but the paper then reads as a failed method paper. "Remembering" is anthropomorphic. | FR1-1 |
| T5 | "Hybrid Physics-Data Sensitivity Estimation" reads as a proposed hybrid method. Most arms are not hybrid, and the paper is a benchmark. | FR1-1 (benchmark is the primary contribution); misleads on benchmark vs method |
| T2-R | "Resilience-Oriented" sits next to "improves resilience" in a reader's eye. 21 words. | §6.2; length |
| T2, T4-R, T6-R | More than 18 words. | A9 length limit |
| All titles with "Inverter-Dominated" (T1, T3, T4, T5, T7, T1-R, T3-R, T4-R) | Not earned by a QS study on feeders whose converter share is assumed or added by us (E2). This is not a §6.3 breach, because §6.3-2 allows "DER". It is a reviewer-credibility problem. | §6.3-2 permits the "DER" alternative |
| T1-R | "Post-Event Reconfiguration" can be read as "this paper performs AI-driven reconfiguration", which is an SI topic. A Guest Editor could expect a reconfiguration method that is not there. | Misleading signal; X4 limits the claim to adaptation under label latency |

**No forbidden term (§6.3-3) appears in any title** [FACT: I re-read all 12]. Every -R variant correctly names its fallback (§6.3-4).

## 3. Concrete wording fixes

1. **"Certified" → "Stability-Certified", and attach it to the control loop.** Example: "… for Stability-Certified Volt/VAR Control". I agree with A1 rule 4 that it must never sit on the estimator.
   - It still satisfies §6.3-2 ("certified … adaptive sensitivity estimation" remain together in the title).
   - It closes both misreadings in E1.
   - **Drop "Safe" from every title.**
2. **"Inverter-Dominated" → "DER-Rich".** It has the same length and is permitted by §6.3-2.
   - Recover the SI match in the abstract and keywords ("inverter-based resources", "PV inverters").
   - In the Methods, report the per-feeder share of inverter-interfaced generation, and say how wind is treated.
   - Use "Inverter-Dominated" only if that table shows converter-interfaced generation exceeding peak load on **both** feeders, with the wind assumption stated.
3. **"Post-Event Reconfiguration" → "Post-Event Topologies".** It has the same word count and describes a regime family, not an action performed by the paper.
4. **"Benchmarking" stays, on one condition.** The code, the regime and event generators, and the protocol must be archived with a DOI (FR1-10). With only 2 main feeders, a reviewer may otherwise say "comparative study, not benchmark". If the archive slips, use "Evaluating".
5. **Optional: "Volt/VAR Control" → "Volt/VAR Feedback Optimization".** "Volt/VAR Control" alone suggests an IEEE 1547 droop curve, which is what the EECSI 2026 competitor adapts. The cost is one word.
6. **Titles must stay simulation-neutral.** Never add "validated", "real-world" or "real-time". The first lines of the abstract must say that the plant regimes and event schedules are **synthetic and declared**, and that only the exogenous profiles are real. "Recurring Regimes" in a title will otherwise be read as observed field regimes.

## 4. Ranked top 3 (with the fixes applied; word counts follow A1's convention)

| Rank | Title | Words | Why |
|---|---|---|---|
| 1 | **T1\*:** Benchmarking Adaptive Sensitivity Estimation for Stability-Certified Volt/VAR Control in DER-Rich Distribution Networks under Recurring Regimes | 15 | True under a positive or null K2. Every word maps to something actually shown. The benchmark comes first (FR1-1). It is searchable ("Volt/VAR", "sensitivity estimation"). |
| 2 | **T1-R\* (G1-conditional, fallback T1\*):** … under Recurring Regimes and Post-Event Topologies | 18 | Adds the resilience family without promising reconfiguration or resilience gains. Removing the suffix after a G1 fail costs nothing. |
| 3 | **T3\*:** Stability-Certified Adaptive Voltage Regulation in DER-Rich Distribution Feeders: A Matched-Budget Benchmark of Sensitivity Estimators under Recurring Regimes | 17 | "Matched-Budget" tells reviewers the comparison standard up front. "Safe" is removed. The weaker point is that it has no "Volt/VAR" token. |

**Not shortlistable as written:** T2-R, T4, T4-R, T5 and T7. T6 is acceptable only if "Safety-Constrained" is replaced and the "certified" element is restored, and it then stays closest to Li TCST 2026.

## 5. Residual risks (title-level, for FR)

- **Weak SI fit.** With "DER-Rich" instead of "Inverter-Dominated", and with no resilience words if KR-1 fires, T1\* signals the SI only through stability, safe/trustworthy AI and intelligent control. The cover letter and abstract must carry the SI link.
- **Balanced models only.** The main feeders are balanced. If IEEE-123 is not run (KR-6), Volt/VAR reviewers may object, and "Distribution Networks" stays generic. The title is acceptable either way; the Limitations section must say this.
- **Reviewer view of the certificate.** "Stability-Certified" holds with no learning (A5). A strict reviewer will call it the *setting*, not a finding. That is how the title uses it, and §6.1-3 already says the certificate is applied, not new.

## Sources consulted

- `docs/PHASE1_BRIEF.md`
- `_inputs/special_issue_page.txt`
- `AGENT_REPORTS/phase1/FR_gate1_decision.md` §1.2, §3.2, §4, §5, §6
- `AGENT_REPORTS/phase2/A1_title_candidates.md`
- `AGENT_REPORTS/phase1/gate1/A5_gate1_review.md` §3.1
- `AGENT_REPORTS/phase1/A5_identifiability_stability.md` §4
- `AGENT_REPORTS/phase1/A7_recurrence_data.md`
- `AGENT_REPORTS/phase0/A7_experimental_feasibility.md` (line 116)
- `RESEARCH_LOG.md` (EECSI check)
- SimBench and pandapower figures computed with the existing `a7/venv_grid` environment. The scratch directory is `/tmp/claude-0/s/127954732872/scratchpad/a10g2/`, but the run was inline and no files were saved.
- The IEEE 1547.1 / UL 1741 point is general domain knowledge. I did not verify it against the standard texts.
- No external searches were run. A1's similarity checks were not repeated for the reworded titles. The changes are one-word substitutions, but A1 or A2 should re-run the check before G1.
