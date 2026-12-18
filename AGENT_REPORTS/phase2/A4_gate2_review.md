# A4 — Gate 2 Review: Title Shortlist (novelty honesty)

| Field | Value |
|---|---|
| Agent | A4 — Research Gap and Novelty Scientist |
| Date | 2026-12-18 |
| Reviewed | `phase2/A1_title_candidates.md` (12 candidates) against FR_gate1 §1.2, §6.1–6.3, FR1-1; A3 literature files; A5 Theorem C-2 |
| Verdict | **APPROVE WITH CHANGES** |
| HOD status | Not applicable (final title fixed after G1, FR §6.3-4) |

Tags: [FACT] named source or API record checked today; [ANALYSIS] my judgement. Scratch: `/tmp/claude-0/s/127954732872/scratchpad/a4g2/` (`oa.txt`, `t.txt`).

## 1. Rule breaks and over-claims

| ID | Problem | Rule |
|---|---|---|
| T4, T4-R | Memory/NL test is the headline. The question form is outcome-neutral, but it primes "yes" and puts C-AC back on top. | FR1-1 |
| T5 | "Hybrid Physics-Data Sensitivity Estimation for Certified Volt/VAR Feedback Optimization" reads as a **method** contribution. That method is owned: estimated sensitivity in certified OFO (Picallo 2022, G1-024), PINN-OFO for Volt/VAR (Shui 2026, G1-044), OFO + online sensitivity (Li TCST 2026, G1-027). "Hybrid" is also false for the IV-RLS/GP arms (A1). | FR1-1; §6.2 (Picallo) |
| T6, T6-R | Lead phrase "Online Feedback Optimization with Learned Voltage Sensitivities" restates the Picallo 2022 / Li 2026 contribution and implies we propose it. "A … Volt/VAR Benchmark" without naming *what* is benchmarked collides with existing Volt/VAR RL benchmarks (PowerGym; MAPDN C3-05). | §6.2; FR1-1 |
| T7 | "Learner-Independent Safety Certificate" in the title makes the certificate read as a contribution. FR allows it only as an applied tool, "new" only after FR1-3. "Continual Learning of Voltage Sensitivities" as lead invites a CL-novelty reading (Liu 2024, G1-001). 20 words. | §6.2 (theorem as contribution); §6.1-3 |
| T2-R | "Resilience-Oriented" reads like "improves resilience" before it is measured. 21 words. | §6.2 |
| **"Safe" in T2, T3, T6** | **Over-claim under some outcomes.** Prop. CERT / A5 Thm C-2 certifies contraction/ISS of the quasi-static OFO loop under (B1)–(B4) on the declared regime set. It does **not** guarantee voltage limits. Violation-minutes are a *primary metric* (FR1-9), and KR-5 requires any violation to be reported. In Energies, "safe" Volt/VAR means constraint satisfaction (en19133071, en18020333). If the certified loop logs violation-minutes > 0, "Safe Adaptive Voltage Regulation" is false. That breaks §6.3-1 (true under any outcome). | §6.3-1 |
| "Certified" unqualified (T1, T1-R, T4) | Accurate where it attaches to the control loop (A1 rule 4; A5 shows the certificate holds even with X̂ ≡ X₀). But bare "Certified" also suggests constraint certification. One competitor not in our bibliography owns "provably stable learned Volt/VAR": Yuan, Cavraro, Singh, Cortés, IEEE TPWRS 2024, 10.1109/tpwrs.2023.3268684 [FACT, Crossref; abstract not read]. | precision, not a rule break |
| "Inverter-Dominated" (T1, T3, T4, T5, T7, R-variants) | **Novelty-honesty risk.** The SI pairs this phrase with grid-forming and stability, so readers expect converter-dynamics or low-inertia content. We model a substation-fed feeder: quasi-static AC power flow with grid-following PV reactive-power control. FR §1.3 says "nothing may imply grid-forming". The PV share is not yet declared (A7: MV-rural ×2 → 4 buses > 1.05 p.u.; ×3 → 19). | FR §1.3; A1 Issue 2 |

**Outcome-neutrality under a null K2 [ANALYSIS].** T1, T1-R, T2 and T3 (without "Safe") stay true under a null K2, under KR-2 predicted-null cells, and under KR-1. "Recurring Regimes" is honest because the exogenous recurrence is measured (A7) and "real-world" is not claimed. If G1 fails, T1 is the title whose content is still accurate: its two remaining families are mostly predicted nulls, and a benchmark title carries those without strain.

**Phrases the literature already owns, so they work only as the object of "Benchmarking"/"Evaluation":** "adaptive sensitivity estimation" (Picallo 2022; Wang TPWRS 2024, G1-026; Zheng 2026, G1-013; EECSI 2026; Henry and Gupta TPEC 2024, 10.1109/tpec60005.2024.10472179 [FACT, Crossref]); "Volt/VAR benchmark/environment" (PowerGym, arXiv 2109.03970, L4DC 2022 per OpenAlex [FACT]; MAPDN, NeurIPS 2021). T1 and T3 name the benchmarked object precisely (sensitivity estimators under a fixed controller), which separates them from these.

## 2. Ranked top 3 (with the fixes in §3 applied)

| Rank | Title | Words / chars | Why |
|---|---|---|---|
| 1 | **T1′** Benchmarking Adaptive Sensitivity Estimation for Stability-Certified Volt/VAR Control in PV-Rich Distribution Networks under Recurring Regimes | 15 / 142 | The gerund makes the estimators the *object* of evaluation, not our method. That avoids every owned-method claim in §6.2. Stays true under null K2 and KR-1. The certificate is attached to the loop and scoped to what Prop. CERT proves. |
| 2 | **T1-R′** … same … under Recurring Regimes and Post-Event Reconfiguration (fallback T1′) | 18 / 173 | Names a regime family, not a gain. The abstract must say the certificate covers **declared** post-event topologies only (FR X1, G1 hull test), and must position against Yeh TSG 2024 and the TSG 2024 DR-VVC with reconfiguration (10.1109/tsg.2024.3377910). |
| 3 | **T3′** Stability-Certified Adaptive Voltage Regulation in PV-Rich Distribution Feeders: A Matched-Budget Benchmark of Sensitivity Estimators under Recurring Regimes | 17 / 157 | "Matched-Budget" is a true, distinctive rigour claim (FR1-4). Weakness: the phrase before the colon reads like a method, so it ranks below T1′. |

Runner-up: T2 shortened, with "Safe" → "Stability-Certified". "Continual Sensitivity Learning" mislabels the arms (library/IMM identifiers are not continual learners) and draws CL-novelty reviewers. Not acceptable: T4, T4-R, T5, T7, T2-R. T6 and T6-R only with a new lead phrase.

## 3. Concrete wording fixes

1. **"Certified" → "Stability-Certified"**, attached to the control loop. It counts as one hyphenated word, so the length is unchanged. It says exactly what Thm C-2 / Prop. CERT gives, separates us from constraint-safe DRL titles and from Yuan et al. 2024, and signals the SI's "voltage stability" topic. This answers A1 Issue 1: never "certified estimation".
2. **Drop "Safe"** from any title. The loop's voltage safety is a measured outcome (violation-minutes), not a guarantee.
3. **"Inverter-Dominated" → "PV-Rich"**, using a decision rule fixed before any K2 run (FR1-4). Keep "Inverter-Dominated" only if both feeders show peak PV ≥ peak load (reverse substation flow) at the declared scaling. Report that ratio per feeder in the Methods. "PV-Rich" is the literature idiom (TPWRS 2015 PV-Rich LV; ECM:X 2026 review; SSRN 7585068) and matches what is modelled. **FR to confirm that "PV-Rich" satisfies §6.3-2 element E2** ("DER distribution networks"); if not, use "DER-Rich". The SI link to "inverter-dominated networks" goes in the abstract/introduction sentence, not the title. I expect A2 to prefer the SI phrase; this is a judgement for FR.
4. Never use "A Volt/VAR Benchmark" unqualified; always name the benchmarked object (sensitivity estimators/estimation).
5. Keep the abstract novelty sentence as the FR §6.1-1 template. The title must not carry "protocol" and "benchmark" together (one primary contribution).
6. **Bibliography (pass to A3, FR1-2):** PowerGym (arXiv 2109.03970); Yuan et al. TPWRS 2024 (10.1109/tpwrs.2023.3268684); Henry and Gupta TPEC 2024 (10.1109/tpec60005.2024.10472179). Records VERIFIED (Crossref/arXiv/OpenAlex). Abstracts NOT read. Compare them at abstract level before novelty text.

## 4. Verdict

**APPROVE WITH CHANGES.** Shortlist: T1′ (base), T1-R′ (G1-conditional, fallback T1′), T3′ (alternative), with fixes 1–3 binding. Remove T4, T4-R, T5, T7 and T2-R from the shortlist.

## What I could not do
No IEEE Xplore or mdpi.com search (D-006). I did not read the abstracts of the three new items. Literature checks used OpenAlex (5 queries, raw output in `oa.txt`) and Crossref/arXiv records only.
