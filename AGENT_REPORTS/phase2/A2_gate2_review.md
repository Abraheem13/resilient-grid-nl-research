# A2 — Gate 2 Review: Special Issue Scope and Energies Title Norms

| Field | Value |
|---|---|
| Agent | A2 — Special Issue and Journal Requirements Analyst |
| Date | 2026-12-18 |
| Reviewed | `AGENT_REPORTS/phase2/A1_title_candidates.md` (12 candidates; A1 top 3 = T1, T1-R, T3) |
| Binding inputs | `_inputs/special_issue_page.txt` (D-007), `FR_gate1_decision.md` §1.2, §6, §6.3; `docs/PHASE1_BRIEF.md` |
| Verdict | **APPROVE WITH CHANGES** |

**Tags.** [FACT] = from a named source or a script output in this session. [ANALYSIS] = my judgement. Scratch files: `/tmp/claude-0/s/127954732872/scratchpad/a2g2/` (`cr.py`, `cr2.py` → `cr_out.txt`; `pv2.py`).

## 1. New evidence for this review [FACT]

**E1. Energies title style.** I took the 1,000 newest Energies articles (Crossref, ISSN 1996-1073, published from 2026-09-01). Median length is 15 words (mean 15.2, p90 21). 19 % of titles exceed 18 words. **38 % use a colon subtitle.** 1.4 % are questions and 7 % start with a gerund. A1's sample of 10 Volt/VAR titles (median 13.5 words, 1 of 10 with a colon) was too narrow. A colon subtitle is normal in Energies, and a question title is rare.

**E2. Energies precedents for our terms.** These are title-regex hits in the top 300 Crossref relevance results since 2024.
- "Inverter-dominated": 4 hits. All are about system dynamics or protection: RoCoF, an inertia–security boundary with GFM, microgrid protection.
- "PV-rich": 2 hits (Dec 2026, both on distribution networks).
- "DER-rich": **0** hits.
- "Benchmark(ing)": 16 hits, including en19235922, "Benchmarking Physics-Guided **Learning** Against Explicit Control …: A Vehicle-Level **Evaluation Protocol** …" (Dec 2026). That is a direct precedent for the T1 form.
- "Certified": 2 technical uses in 2026: "Certified Benchmarks" (en19235877) and "Certified Algebraic Oracle" (en19204826).
- "Continual": 0 hits. "Online feedback optimization": 0 hits. "Recurring": 0 hits.
- "Regime": 20 hits, mostly in other senses (pricing regimes, hydro operating regimes).

**E3. Volt/VAR spelling in Energies titles (all years).** Volt-Var 7, Volt/Var 7, Volt–Var 4, Volt/var 3, Volt/VAR 3, Volt–VAR 2, Volt-VAR 1, Volt-VAr 1. There is no house style. I agree with A1 Issue 4: use "Volt/VAR" everywhere.

**E4. "Inverter-dominated" evidence.** Source: SimBench `1-MV-rural--0-sw` with 2016 profiles. PV is counted as lv_RES + PV_MV, the definition in A7's `sb_mv.py`. I treated wind as converter-interfaced [ANALYSIS].

| PV scaling | Peak PV / peak load | Inverter-based resources (PV + wind) as a share of local generation energy | Time steps where inverter output > load |
|---|---|---|---|
| ×1 | 0.96 | 0.92 | 52 % |
| ×2 | 1.92 | 0.93 | 60 % |
| ×3 | 2.88 | 0.94 | 64 % |

- At the declared ×2–3 scaling (X6), MV-rural earns "inverter-dominated" at feeder level.
- `case33bw` has **0 sgen** by default, so its inverter share is whatever the project declares.

## 2. SI signal of each candidate (what the Guest Editor reads) [ANALYSIS]

**The SI is "AI-Enabled …" and sits in the Featured Section "Artificial Intelligence and Smart Energy".**
- The Guest Editor's listed interests include MARL for active distribution networks, inverter-based resource control, and stability and resilience. Volt/VAR in distribution networks is squarely in his area.
- **The main gap: T1, T1-R and T3 (A1's top 3) contain no AI or learning token.**
  - "Adaptive sensitivity estimation" reads as classical RLS-type estimation.
  - At desk check, or in the optional 250-word pre-submission enquiry (FR1-12a), an AI SI may judge such a title out of scope.
- Only T2 and T7 ("Continual … Learning"), T6 ("Learned") and T5 ("Hybrid Physics-Data") send an AI signal.

| ID | SI topics/keywords signalled | AI token | SI-fit risk |
|---|---|---|---|
| T1 | inverter-dominated (emphasis ¶), intelligent control, stability | none | **Medium**: no AI token |
| T2 | continual learning (≈ transfer/meta learning), safe learning, DER | yes | Low (but 19 words, "DER-Rich" un-idiomatic, E2) |
| T3 | safe learning, adaptive control of inverter-dominated networks | none | **Medium**: no AI token, no "Volt/VAR" |
| T4 | memory, certified | weak | Medium; question form is rare (E1) |
| T5 | **physics-informed/hybrid AI** (named SI topic) | yes | Low for fit; A1's honesty caveat stands |
| T6 | learned sensitivities, safety-constrained | yes | Low; "Safety-Constrained Benchmark" is ungrammatical |
| T7 | continual learning, trustworthy/safe AI | yes | Low for fit; 20 words |
| *-R | add **AI-driven resilience: adaptive network reconfiguration, service restoration** | as base | Strongest SI fit, but only if G1 passes |

## 3. Rule breaks and over-claims

None of the 12 candidates uses a §6.3-3 forbidden term (A1 script; I re-checked my variants).

| Title(s) | Problem | Rule |
|---|---|---|
| T2-R | "Resilience-Oriented" reads like a resilience-gain claim | §6.2 ("improves resilience" without the comparator); §6.3-4 |
| T4, T4-R | Memory test as the headline | FR1-1 |
| T7 | "Safety Certificate" in the title invites a search for a theorem | §6.2 (no theorem as a contribution) |
| T2, T3, T3-R | "Safe" asserted for the loop. Prop. CERT certifies closed-loop stability over the **declared** regime hull, while violation-minutes during adaptation is a measured metric (FR1-9, KR-5), so voltage limits are not guaranteed. "Certified" is more exact; "safe learning" belongs in keywords (§6.3-5). | §6.1-3 scope (not a §6.3 break; §6.3-2 permits "safe") |
| T2, T2-R, T4-R, T6-R, T7 | 19–21 words, over the A9 18-word limit. Energies itself does not forbid this (19 % of titles exceed 18 words, E1). | A9 limit |
| All *-R | Valid only after G1 (KR-1). Final title fixed by 2027-02-12. | §6.3-4 |

## 4. Ranked top 3 (with fixes)

The ranking differs from A1 only in adding an AI token. Word counts were checked by script. The new titles contain no forbidden terms.

1. **A2-1 (base, 15 words):** *Benchmarking Continual Sensitivity Learning for Certified Volt/VAR Control in Inverter-Dominated Distribution Networks under Recurring Regimes*
   - This is T1 with "Adaptive … Estimation" changed to "Continual … Learning".
   - It meets §6.3-2 literally ("continual sensitivity estimation").
   - It signals the ML and transfer/meta-learning keywords. It is true under a null K2, because continual learners are what is benchmarked. It follows the en19235922 precedent.
   - **Fallback if A4 judges that "continual" invites an unwanted Liu-2024 comparison:** "Benchmarking *Adaptive Sensitivity Learning* for …" (15 words).
2. **A2-1R (G1-conditional, 18 words; fallback A2-1):** *Benchmarking Continual Sensitivity Learning for Certified Volt/VAR Control in Inverter-Dominated Distribution Networks under Recurring Regimes and Post-Event Reconfiguration*
   - Adds the SI's resilience and reconfiguration topic as a regime family, not as a gain.
   - Keep A1's rule: use "Post-Restoration Topologies" if G1 passes only for restoration.
3. **A2-3 (alternative, colon form, 17 words):** *Certified Volt/VAR Control with Adaptively Learned Sensitivities in Inverter-Dominated Distribution Feeders: A Matched-Budget Benchmark under Recurring Regimes*
   - This is T3 with "Safe Adaptive Voltage Regulation" changed to "Certified Volt/VAR Control with Adaptively Learned Sensitivities".
   - That restores the Volt/VAR search token, adds an AI token and removes the unguaranteed "Safe".
   - "Matched-Budget" is kept.
   - G1 variant (18 words): "… with Learned Sensitivities … : A Matched-Budget Benchmark under Recurring and Post-Event Regimes".

Runner-up: T5, the best literal match to the "physics-informed and hybrid AI" SI topic. Keep "hybrid physics–data" in the keywords and abstract rather than in the title, per A1's honesty caveat.

## 5. Wording fixes and conditions

1. **"Certified" attaches to the control loop** ("Certified Volt/VAR Control"), never to the estimator. This agrees with A1 rule 4. Do not write "Safety-Certified": the certificate is a stability certificate over the declared regime set.
2. **Keep "Inverter-Dominated".** It is the SI's own phrase, and E4 supports it for MV-rural ×2–3.
   - **Condition:** declare PV on `case33bw` at ≥ 1× peak load and give a testbed table (peak PV / peak load, share of inverter-based generation) per feeder. Otherwise use "PV-Rich", the Energies idiom (E2). Do not use "DER-Rich" (0 Energies hits).
   - In the abstract, define the term as a feeder-level, quasi-static share. Energies uses "inverter-dominated" mostly for low-inertia dynamics (E2), so the Guest Editor may otherwise expect GFM or dynamics content.
3. **"Recurring Regimes"** has no Energies precedent (E2). Define it in the first abstract sentence ("recurring operating regimes of load, PV and topology"). Keep the title short.
4. **Make up in the keywords for what the title cannot carry** (§6.3-5). Draw on the SI's keyword list:
   - safe learning; continual learning; meta learning; physics-informed/hybrid AI; intelligent control; voltage stability; resilience of power systems (only if KR-1 passes).
5. **Cover letter and pre-submission enquiry** (FR1-12a; outbound, needs the user's go-ahead):
   - Map the paper to SI topics 2 (safe learning), 3 (hybrid AI), 4 (trustworthy and safety-constrained AI), 12 (inverter-dominated networks) and 13 (voltage stability), plus 6 (reconfiguration and restoration) only after G1.
   - State the measurable metrics (violation-minutes, post-event cost) required by the SI's "measurable improvements" sentence.

## What I could not do

- I did not search mdpi.com (D-006; not attempted). Norms rest on Crossref metadata only.
- The SI has no published papers yet, so I had no SI-specific titles to compare against.
- The PV shares in E4 cover MV-rural only. `case33bw` shares depend on the project's declaration.
