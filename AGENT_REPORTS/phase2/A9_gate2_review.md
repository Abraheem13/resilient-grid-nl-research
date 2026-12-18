# A9 — Gate 2 Review (title shortlist): readability, length, terminology, searchability

| Field | Value |
|---|---|
| Agent | A9 — Visualisation and Manuscript Scientist |
| Date | 2026-12-18 |
| Reviewed | `AGENT_REPORTS/phase2/A1_title_candidates.md` (12 candidates), against FR §1.2, §6.2, §6.3, FR1-1, FR1-11, the A9 glossary (Phase 0 §5) and TV1–TV14 (Gate 1 §4), and the SI scope (`_inputs/special_issue_page.txt`) |
| Verdict | **APPROVE WITH CHANGES** |

Tags: **[FACT]** = script output or a named source read in this task. **[ANALYSIS]** = my judgement. Scripts and raw outputs are in `/tmp/claude-0/s/127954732872/scratchpad/a9g2/` (`wc.py`, `pvshare.py`, `title_phrase_counts.txt`).

## 1. Independent checks

**Length [FACT, `wc.py`].** My counts match A1's (hyphenated compounds and "Volt/VAR" = 1 word). If a counter splits on "-" and "/", every title gains 2–3 words (T1 15→17, T1-R 18→21, T3 17→19). The ≤ 18 rule should name its counting convention; I use A1's.
- Over 18: **T2 (19), T4-R (19), T6-R (20), T7 (20), T2-R (21)**.
- At the limit (18): T5, T6, T1-R, T3-R. They have no room for any fix.

**Rule scan [FACT].** No candidate contains a §6.3-3 forbidden term (Grid-Forming, Nested Learning, first, novel, real-world, HIL, real-time). No base title contains reconfiguration, restoration or resilience (§6.3-4). All 12 spell "Volt/VAR" the same way, which matches my Gate 1 recommendation.

**Searchability [FACT, OpenAlex `title.search`, titles from 2018 on, phrase-quoted].**

| Phrase | Titles | Phrase | Titles |
|---|---|---|---|
| "volt/var control" | 450 | "recurring regimes" | 1 |
| "voltage sensitivity" | 203 | "operating regimes" | 270 |
| "sensitivity estimation" | 141 | "post-event reconfiguration" | 0 |
| "online feedback optimization" | 48 | "post-fault" | 272 |
| "inverter-dominated" (any) | 230 | "network reconfiguration" | 1,447 |
| "inverter-dominated distribution" | 8 | "service restoration" | 434 |
| "PV-rich distribution" / "DER-rich distribution" | 57 / 19 | "matched-budget" | 46 (generic, unrelated) |

**"Inverter-dominated" evidence [FACT, `pvshare.py`, SimBench `1-MV-rural--0-sw`, 2016 profiles, scaling lv_RES + PV_MV as in A8 `sb_mv.py`].**
- **MV-rural.** Peak load is 7.51 MW. At ×1, the in-feeder generators are: lv_RES 12.52 MVA, PV_MV 0.32, Wind_MV 11.4, Biomass 0.94 and Hydro 0.38. Under the PV scaling:
  - peak PV / peak load = **1.92 at ×2** and **2.88 at ×3**;
  - maximum instantaneous PV / load = 4.8 and 7.2;
  - annual PV energy / load = 0.53 and 0.80.

  "Inverter-dominated" is defensible for this feeder if it is stated on a peak or instantaneous basis.
- **`case33bw` has 0 sgen.** Its PV placement and size are still an undeclared design choice. Until they are declared, nothing supports "inverter-dominated" for `case33bw`.

## 2. Titles that break a rule or over-claim

| ID | Problem | Rule |
|---|---|---|
| T2, T7, T2-R, T4-R, T6-R | More than 18 words | Gate 2 length (≤ 18); above the Energies maximum seen (A1 §1) |
| T4, T4-R | The memory test is the headline. "Remembering" is anthropomorphic and not a glossary term (the glossary term is "memory state θ^ℓ"). | FR1-1 |
| T7 | "Safety Certificate" in the title invites reviewers to look for a theorem | §6.2 (no theorem as a contribution); X1 (Prop. CERT is a tool) |
| T5 | "Hybrid Physics-Data" is true for the architecture but not for every estimator arm. "Feedback Optimization" without "Online" reads as FO, not OFO. Adding "Online" makes it 19 words. | Over-claim (T-PHYS); TV13 |
| T6, T6-R | "Learned … Sensitivities" is not "adaptive or continual" estimation, so element E3 is borderline. "Safety-Constrained … Benchmark" is a misplaced modifier: the controller is safety-constrained, the benchmark is not. | §6.3-2 |
| T2-R | "Resilience-Oriented" reads close to "improves resilience" | §6.2 (spirit) |
| All "Inverter-Dominated" titles | Conditional, not a break. Evidence exists for MV-rural (§1) but not yet for `case33bw`. | FR §1.2 claim support |

## 3. Ranked top 3 (readability and terminology angle)

1. **T1 (base): APPROVE, with one recommended change.** It is the shortest candidate (15 words) and has the plain search token "Volt/VAR Control". "Certified" attaches to the control loop, which matches C3. No glossary conflicts. The structure is easy to parse: what (benchmarking) → of what (estimation) → for what (control) → where (networks) → under what (regimes).
   - **Change: "under Recurring Regimes" → "under Recurring Operating Regimes"** (16 words). "Regimes" alone is vague outside our group: it can be read as control or market regimes. "Operating regimes" is the established phrase (270 titles against 1) and matches the glossary definition ("recurring operating condition"; TV14).
2. **T1-R (G1-conditional; fallback T1): APPROVE WITH CHANGE.** "Post-Event" is jargon with no search value (0 titles). "Event" is undefined for a reader. FR X4 defines the family as degraded communications after a fault or restoration. Use the parallel form, still 18 words:
   > Benchmarking Adaptive Sensitivity Estimation for Certified Volt/VAR Control in Inverter-Dominated Distribution Networks under Recurring and Post-Fault Reconfiguration Regimes

   "Regimes" stays the head noun, as in the base title. Switching to T1 on KR-1 then deletes only "and Post-Fault Reconfiguration" (plus "Operating" goes back in). If G1 passes only for restoration, use "under Recurring and Restoration Regimes" (16 words).
3. **T3 (alternative): APPROVE only if reworded.** Three problems:
   - (a) It has no "Volt/VAR" token.
   - (b) "Safe Adaptive Voltage Regulation" attaches "adaptive" to the regulation instead of the estimators, and reads like a method paper.
   - (c) "Matched-Budget" has no search value and is ambiguous in this field, where a reader may take it for a reactive-power budget. The term belongs in the abstract.

   Fix (15 words):
   > Certified Volt/VAR Control in Inverter-Dominated Distribution Networks: A Benchmark of Adaptive Sensitivity Estimators under Recurring Regimes

   G1 variant: "… under Recurring and Post-Fault Reconfiguration Regimes" (18 words).

Not shortlisted: T2 (19 words; "Continual Sensitivity Learning" is a non-standard compound; the abbreviation "DER" in a title), T4/T4-R, T5, T6/T6-R, T7, T2-R and T3-R (18 words with two G1 dependencies).

## 4. Concrete wording fixes (apply to whichever title is chosen)

1. **Where "certified" attaches.** Write "Certified Volt/VAR Control" only. Never write "Certified (Adaptive) Sensitivity Estimation", "Certified Benchmark" or "Certified Learning": the certificate is the fixed projection (§6.1-3). "Safe" is an acceptable substitute (SI wording) but must also attach to the control.
2. **"Inverter-Dominated" vs alternatives.** Keep "Inverter-Dominated" because it is the SI's own phrase (E-INV), but make it conditional. The pre-registration (FR1-4) must state, for each main feeder, peak inverter-interfaced generation / peak load. MV-rural ×2–3 gives 1.9–2.9. Keep "Inverter-Dominated" only if this ratio is ≥ 1 on both feeders, `case33bw` included. Otherwise use **"PV-Rich"**, not "DER-Rich": it is more searchable (57 against 19 "… distribution" titles), more precise, and "PV" is a better-known abbreviation than "DER". In the text, say whether the in-feeder wind (11.4 MVA on MV-rural) is counted as inverter-interfaced.
3. **Use "Distribution Networks", not "Feeders", in the title.** It is the SI and §6.3-2 wording and the more common search term. Use "feeder" in the text for `case33bw` and MV-rural.
4. **"Post-Event" → "Post-Fault"** (or whichever family passes G1). See §3.2.
5. **"Recurring Regimes" → "Recurring Operating Regimes"** in base titles that have room.
6. **Keep "Volt/VAR" (IEEE 1547 style) in the title, the keywords and the text.** Search engines match "volt-var" and "volt/var" equally (858 titles each).
7. **Keywords should carry the search terms the title cannot:**
   - voltage sensitivity;
   - online feedback optimization;
   - continual learning (allowed by the glossary, because the protocol measures retention and revision);
   - safe learning;
   - meta learning;
   - physics-informed/hybrid AI;
   - network reconfiguration and service restoration, only if G1 passes (FR §6.3-5).
8. **Notation (FR1-11).** No title contains symbols, so there is no conflict. In the abstract, avoid "FO" (TV13) and bare "level" (TV1), and give the label-observability statement (TV14) wherever the post-fault family is named.

## 5. Verdict

**APPROVE WITH CHANGES.** The shortlist is T1 / T1-R / T3, with the wording in §3 and fixes 1–2 and 4–5 of §4. The "Inverter-Dominated" condition (fix 2) must be met at pre-registration, and the final title stays fixed only after G1 (§6.3-4).
