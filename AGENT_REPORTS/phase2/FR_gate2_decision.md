# Final Researcher — Gate 2 Decision (title shortlist)

| Field | Value |
|---|---|
| Agent | Final Researcher (gate authority; independent of A1, A2, A4, A9 and A10) |
| Date | 2026-12-18 |
| Gate | Gate 2: title shortlist (Phase 2) |
| Decision | **PASS WITH CONDITIONS** |
| Venue | Energies (MDPI) SI "AI-Enabled Resilient Power Grids: Intelligent Control, Grid-Forming Technologies, and Coordinated Energy Management", Featured Section "Artificial Intelligence and Smart Energy" (D-007). Quality bar: Scopus CiteScore Q1 (D-008). Deadline 15 July 2027. |
| Reviewed | `phase2/A1_title_candidates.md`; `phase2/A2_gate2_review.md`, `A4_gate2_review.md`, `A9_gate2_review.md`, `A10_gate2_review.md` (all APPROVE WITH CHANGES); `phase1/FR_gate1_decision.md` (§1.2, §1.3, §4, §5, §6); `_inputs/special_issue_page.txt`; `APPROVAL_GATES.md`; `RESEARCH_LOG.md` (EECSI 2026 check) |
| HOD status | **PENDING HOD APPROVAL** |

**Tags.** [FR-CHECKED]: I re-ran it or re-read a primary source in this session. [FACT]: from a named report. [ANALYSIS]: my reasoning.

**My scratch work** (never run in the repo): `/tmp/claude-0/s/127954732872/scratchpad/frg2/`.
- `fr_share.py` and `fr_lvres.py` produce `fr_share_out.txt`. They use SimBench 1.6.3 in the existing `a7/venv_grid`.
- `check.py` (A1's script, copied) reads `fr_titles.txt` and produces `fr_titles_out.txt`.
- `fr_api.py` produces `fr_api_out.txt` (Crossref and OpenAlex).
- `fr_yuan.txt` holds the Yuan et al. abstract (OpenAlex).
- Copies of the A2 and A9 scripts (`pv2.py`, `pvshare.py`, `wc.py`).

**Word-count convention** (A1/A9): a hyphenated compound counts as 1 word, and so does "Volt/VAR". The ≤ 18-word limit is a project rule. Energies itself sets no title limit (19 % of recent titles exceed 18 words).

---

## 1. Decision

**PASS WITH CONDITIONS.** I approve the shortlist in §2. Conditions FR2-1 to FR2-11 (§5) bind it.
- The **user (the human author) may choose any title on the shortlist.** The recommended base and the G1 variant are my advice, not a constraint.
- Any wording outside the shortlist comes back to the FR.
- **The final title is fixed after G1, by 2027-02-12** (FR §6.3-4, KR-6).

## 2. Approved shortlist

| ID | Role | Title | Words / chars |
|---|---|---|---|
| **FR-A** | **Recommended base.** Valid whatever G1, G2 and K2 show. | **Benchmarking Adaptive Sensitivity Learning for Stability-Certified Volt/VAR Control in PV-Rich Distribution Networks under Recurring Operating Regimes** | 16 / 150 |
| **FR-A-R** | **G1-conditional variant.** It becomes final only if G1 passes for family (iii) by 2027-02-12. **Fallback: FR-A.** | **Benchmarking Adaptive Sensitivity Learning for Stability-Certified Volt/VAR Control in PV-Rich Distribution Networks under Recurring and Post-Fault Reconfiguration Regimes** | 18 / 171 |
| ↳ FR-A-Rr | Sub-form of FR-A-R, used if G1 passes **only** for restoration topologies. Fallback: FR-A. | Benchmarking Adaptive Sensitivity Learning for Stability-Certified Volt/VAR Control in PV-Rich Distribution Networks under Recurring and Post-Fault Restoration Regimes | 18 / 167 |
| FR-B | Alternative: precision over SI signal. It has no AI token, so the SI link rests on keywords and the abstract. | Benchmarking Adaptive Sensitivity Estimation for Stability-Certified Volt/VAR Control in PV-Rich Distribution Networks under Recurring Operating Regimes | 16 / 152 |
| FR-C | Alternative: colon form. **It has no G1 variant within 18 words** (19 words). If chosen and G1 passes, the resilience family goes in the abstract and keywords only, or the author switches to FR-A-R. | Adaptive Sensitivity Learning in Stability-Certified Volt/VAR Control of PV-Rich Distribution Networks: A Benchmark under Recurring Operating Regimes | 17 / 149 |

FR-B's G1 variant is FR-A-R with "Learning" replaced by "Estimation" (18 words).

**Withdrawn, with reasons** (agreeing with ≥ 3 reviewers in each case):
- T4 and T4-R: memory test as the headline (FR1-1).
- T5: an owned method (Picallo 2022, Li TCST 2026), and "hybrid" is false for most arms.
- T7: a certificate as the contribution (§6.2); 20 words.
- T2-R: "Resilience-Oriented" sits next to an unmeasured resilience claim (§6.2); 21 words.
- T2, T6, T6-R: "Safe" or "Safety-Constrained"; > 18 words or a misplaced modifier.
- Every title with "Safe" or "Inverter-Dominated" in its current form (§4.1, §4.2).

## 3. Per-title rule check (FR §6.3, §6.2, FR1-1)

Scan by my script (`fr_titles_out.txt`) [FR-CHECKED]:
- Forbidden terms: none in any shortlisted title (Grid-Forming, Nested Learning, first, novel, real-world, HIL, real-time, improve, outperform, memory-enhanced, "resilient").
- Neither "safe" nor "inverter" appears.
- Similarity to the 340 literature titles is at most 0.33 Jaccard and 0.57 character ratio. No title is near-identical (threshold 0.6 / 0.8).

| Check | FR-A | FR-A-R / -Rr | FR-B | FR-C |
|---|---|---|---|---|
| §6.3-1 outcome-neutral (true under positive or null K2, KR-2, KR-3) | Yes. "Benchmarking" makes the learners the object. No direction of effect. | Yes, and also under KR-1, because it is used only after a G1 pass. | Yes | Yes |
| §6.3-2 E1 Volt/VAR | "Volt/VAR Control" | yes | yes | yes |
| §6.3-2 E2 inverter-dominated or DER networks | "PV-Rich Distribution Networks". PV is a DER, so E2 is met (my ruling, §4.2). | yes | yes | yes |
| §6.3-2 E3 certified/safe + adaptive/continual sensitivity estimation | "Adaptive Sensitivity Learning" plus "Stability-Certified … Control". I rule that learning a sensitivity from data is estimation (§4.3). | yes | "Adaptive Sensitivity Estimation" (literal) | yes |
| §6.3-2 E4 recurring regimes | "Recurring Operating Regimes" | "Recurring … Regimes" | yes | yes |
| §6.3-2 E5 evaluation/benchmark | "Benchmarking" | yes | yes | "A Benchmark" |
| §6.3-3 forbidden terms | none | none | none | none |
| §6.3-4 reconfiguration/restoration/resilience | absent | present; G1-conditional, fallback named | absent | absent |
| §6.2 forbidden claims | none. "Stability-Certified" states the applied certificate, not a theorem contribution (§6.1-3). | none. "Post-Fault … Regimes" names a condition, not "improves resilience". | none | none |
| FR1-1 (benchmark is the headline) | yes: gerund first | yes | yes | Yes: the subtitle declares a benchmark. The lead phrase is a topic, not "we propose". |
| ≤ 18 words | 16 | 18 / 18 | 16 | 17 |

## 4. Resolution of the disagreements

### 4.1 "Safe" vs "Certified" vs "Stability-Certified" (A4, A10, A2, A9)
**Ruling: "Stability-Certified", attached only to "Volt/VAR Control". "Safe" is barred from the title.**
- **What the certificate gives** [FACT, A5 Gate 1 §3.1; FR §6.1-3; FR §3.2 X1]:
  - Prop. CERT / Thm C-2 certify convergence and contraction of the projected quasi-static OFO loop under (B1)–(B4).
  - (B2) requires the truth to lie in the hull of the **declared** AC-modelled regimes.
  - The certificate holds even with X̂ ≡ X₀.
  - It does **not** guarantee voltage limits. Violation-minutes are a primary metric (FR1-9), and KR-5 requires every violation to be reported.
- **Why "Safe" fails §6.3-1.** If the certified loop logs violation-minutes > 0, "Safe … Control" is false. Energies uses "Safe" for constraint satisfaction (en19133071, en18020333: "Safe … Reinforcement Learning", per A1 §1).
- **Why not bare "Certified."** It is ambiguous: it can be read as constraint certification, or as inverter conformance certification (IEEE 1547.1 / UL 1741; A10's domain point, not verified against the standard). "Stability-Certified" costs no extra words.
- **My checks** [FR-CHECKED, `fr_api_out.txt`]:
  - "stability-certified" is established usage: 22 OpenAlex titles since 2018.
  - "certified Volt" has 0 title hits, so there is no collision.
- **Nearest competitor** [FR-CHECKED, `fr_yuan.txt`; I read the abstract]:
  - Yuan, Cavraro, Singh, Cortés, "Learning Provably Stable Local Volt/Var Controllers for Efficient Network Operation", IEEE TPWRS, online 2023 (A4 lists it as 2024), 10.1109/tpwrs.2023.3268684.
  - It **learns the controllers** with stability conditions enforced in training. Our paper learns **sensitivities** under a **fixed** certified controller.
  - So there is no title conflict, but it must be cited and positioned (FR2-11).
- **A2's concern ("Certified" alone is fine) is met.** A2 also rejected "Safety-Certified" because the certificate is a stability certificate. "Stability-Certified" is the exact form of that same reading.

### 4.2 "Inverter-Dominated" vs "PV-Rich" vs "DER-Rich" (A9/A2 vs A10/A4)
**Ruling: "PV-Rich" in the title.** "Inverter-Dominated" is not earned in the title, and "DER-Rich" is rejected.

**My re-check** [FR-CHECKED, SimBench 1.6.3 `1-MV-rural--0-sw`, 2016 profiles, 35,136 quarter-hours, `fr_share_out.txt`]:
- **Installed generation:** lv_RES 12.52 MW (90 units), Wind_MV 11.40 MW (6), Biomass 0.94 MW, PV_MV 0.32 MW, Hydro 0.38 MW. Peak load 7.51 MW.
- **lv_RES is PV-shaped:** it produces 0.0000 of its energy between 22:00 and 04:00. Counting it as PV (A2, A9) is justified.
- **Unscaled energy relative to load:** wind 1.006, lv_RES 0.260, PV_MV 0.007, synchronous 0.108. **This reproduces A10.**

| PV scaling (lv_RES + PV_MV) | Peak PV / peak load | IBR share of local generation energy: wind = IBR | IBR share: wind = non-IBR | Steps with PV > load | Steps with reverse flow (all generation > load) |
|---|---|---|---|---|---|
| ×1 | 0.96 | 0.92 | **0.19** | 6 % | 56 % |
| ×2 | **1.92** | 0.93 | **0.32** | 19 % | 64 % |
| ×3 | **2.88** | 0.94 | **0.42** | 26 % | 68 % |

Scaling PV_MV alone gives a peak-PV ratio of only 0.98 at ×2 and 1.01 at ×3. This confirms A10's warning: the X6 scaling must name the sgen types it scales.

**What this shows** [ANALYSIS]:
- **The reviewers do not actually disagree on the numbers.** A2's and A9's 93–94 % and 1.92–2.88 reproduce exactly, and so does A10's 1.0×.
- **The 93–94 % "inverter-based" share rests entirely on counting the 11.4 MW of wind as converter-interfaced.** SimBench does not specify the wind generator type. With wind counted as non-IBR, the inverter share of local energy is 0.32–0.42, which is below half.
- The study is quasi-static, with no converter dynamics. The SI uses "inverter-dominated" next to synchronization, virtual inertia and grid-forming (topic 12). FR §1.3 says nothing may imply grid-forming.
- **"PV-Rich" holds whatever is assumed about wind.** Peak PV is 1.9–2.9× peak load at the declared ×2–3, and PV alone exceeds load in 19–26 % of steps.
- "PV-Rich" is also the literature idiom: 57 OpenAlex titles with "PV-rich distribution" against 8 with "inverter-dominated distribution" [FR-CHECKED], and 2 Energies hits in Dec 2026 (A2).
- **"DER-Rich" is rejected:** 0 Energies title hits (A2) and 19 OpenAlex hits (A9), and the abbreviation is less readable than "PV".

**What `case33bw` must declare** [FR-CHECKED: 0 sgen; peak load 3.715 MW]:
- A5's pilot layout (6 × 0.6 MW at buses 8, 13, 17, 24, 29 and 32) gives **0.97×**. That is below the 1.0 threshold, so it does **not** yet qualify.
- Declare the PV buses, the ratings (≥ 0.62 MW each on that six-bus layout, or an equivalent layout with peak PV / peak load ≥ 1.0), the inverter apparent-power rating and reactive capability, and the PV profile source.
- State that the placement is author-added and synthetic.
- All of this goes into the pre-registration before any K2 run (FR2-1, FR2-2).

**Where the SI phrase goes.** "Inverter-dominated" may appear only in the cover letter's SI-topic mapping. It must be qualified there as "feeder-level, quasi-static PV-inverter share" and give the wind assumption. In the abstract, use "inverter-interfaced PV" with the numbers.

### 4.3 AI or learning word for SI fit (A2 vs A4/A10/A9)
**Ruling: an AI token is required in the recommended base. I chose "Adaptive Sensitivity Learning".**

**Why a token is required** [FR-CHECKED, `_inputs/special_issue_page.txt`]:
- The SI title begins "AI-Enabled".
- The SI sits in the Featured Section "Artificial Intelligence and Smart Energy".
- 9 of the 12 SI keywords are AI or ML terms.
- A title with no AI token (T1/T3) is a real desk-check risk at the Guest Editor's scope screen (A2). The abstract and keywords cannot fully offset a title that reads as classical estimation.

**Why "Learning" is honest** [ANALYSIS]:
- The evaluated arms include machine-learning estimators: a sparse GP, meta-features with an adaptive last layer, and the NL-derived keyed memory and meta-prior (FR §1.2, FR1-7).
- RLS-type arms are online least-squares learners.
- The title names what is *benchmarked*, not a gain. Under a null K2 (or no value over X₀), "Benchmarking Adaptive Sensitivity Learning" stays true.
- I rule that it satisfies E3 (§6.3-2).

**Why not "Continual"** (A4, A10, A9 against A2's first choice):
- Library/IMM and RLS arms are not continual learners.
- It foregrounds retention, which is the memory test, and so conflicts with FR1-1.
- It invites a continual-learning novelty reading against Liu 2024 (§6.2).
- It has 0 Energies title hits.
- It stays as a keyword, because the protocol measures retention (A9).

**Why not "Estimation" as the base.** It is the more searchable phrase ("sensitivity estimation" 141 OpenAlex titles against 11 for "sensitivity learning" [FR-CHECKED]), but it carries no AI signal. It is kept as FR-B for an author who prefers precision. The searchability cost of FR-A is recovered by the keyword "voltage sensitivity estimation".

### 4.4 "Recurring Operating Regimes", and the wording of the G1 variant
**Base: "Recurring Operating Regimes" adopted** (A9).
- [FR-CHECKED] "operating regimes" has 270 OpenAlex titles, and "recurring operating regimes" has 0, so there is no collision.
- "Regimes" alone can be read as control or market regimes (A9). Energies has 20 "regime" hits, mostly in other senses (A2).
- Honesty condition (A10, §6.2 "real-world"): the abstract must say that the exogenous recurrence is measured from SimBench/OPSD profiles and that plant regimes and event schedules are synthetic and declared (FR2-5).

**G1 variant: "under Recurring and Post-Fault Reconfiguration Regimes"** (A9's form).

| Option | Evidence | Verdict |
|---|---|---|
| "Post-Event Reconfiguration" (A1) | "post-event reconfiguration": 0 titles; "event" is undefined for a reader (A9) | rejected |
| "Post-Event Topologies" (A10) | It avoids implying the paper performs reconfiguration, but it drops the SI's topic-6 token "reconfiguration" (1,447 titles for "network reconfiguration", A9) and is opaque | rejected |
| **"Post-Fault Reconfiguration Regimes"** (A9) | FR X4 defines family (iii) as topologies after a **fault or restoration**, with label latency to the local controller. "Post-fault": 272 titles [FR-CHECKED]. "Regimes" stays the head noun, so reconfiguration reads as the **condition**, not as an action the paper performs. | **adopted** |

A10's misreading risk is handled by FR2-6: the abstract must say that the paper does not perform reconfiguration. If G1 passes only for restoration topologies, use FR-A-Rr ("Post-Fault Restoration Regimes", 18 words).

### 4.5 Colon-subtitle form (A2)
**Colon form approved as an alternative (FR-C), not as the base.**
- **Re-check** [FR-CHECKED, Crossref, the 500 newest Energies articles since 2026-10-01]: median 15 words, 19 % over 18 words, **38 % with a colon**, 7 % starting with a gerund. This reproduces A2's numbers on a fresh sample. A1's 1-in-10 figure came from too narrow a sample.
- **Why the gerund form is recommended as the base:**
  - Its G1 variant fits within 18 words. FR-C-R would be 19 (`fr_titles_out.txt`).
  - It puts the benchmark first (FR1-1).
  - It has a direct Energies precedent, en19235922 "Benchmarking Physics-Guided Learning … : … Evaluation Protocol" (A2; checked at Gate 1).
- **"Matched-Budget" stays out of every title.** It has no search value (46 unrelated title hits) and can be misread as a reactive-power budget (A9). It belongs in the abstract (A4/A10's rigour point).

### 4.6 Smaller points
- **Spelling:** "Volt/VAR" everywhere (A1 Issue 4, A2 E3, A9).
- **"Distribution Networks", not "Feeders"** (A9). It is the SI and §6.3-2 wording.
- **"Benchmarking" needs the archived DOI** (A10; FR1-10). Otherwise use "Evaluating" (same length).
- **A10's optional "Feedback Optimization" is not adopted.** It costs a word. "Online feedback optimization" goes in the keywords instead.
- **Never "protocol" and "benchmark" together in the title** (A4).

## 5. Binding conditions (FR2-n)

- **FR2-1. Testbed share table** in the pre-registration (FR1-4), frozen before any K2 run.
  - Rows: each feeder × declared scaling.
  - Columns: peak load; installed PV by sgen type; **scaled types named (lv_RES + PV_MV)**; peak PV / peak load; IBR share of local generation energy, **with wind as IBR and as non-IBR**; % of steps with PV > load; % of steps with reverse flow; annual PV energy / load.
  - My MV-rural numbers (§4.2) are the reference. A7/A8 must reproduce them.
- **FR2-2. `case33bw` PV declaration:** buses, ratings, inverter rating and Q capability, profile source; author-added. Peak PV / peak load must be ≥ 1.0. **If either feeder is below 1.0 at the frozen design, "PV-Rich" becomes "Active Distribution Networks"** (same length; E2 still met).
- **FR2-3. "Stability-Certified" scope.**
  - The abstract must state that stability is certified over the declared regime set, and that voltage-limit violations are measured and reported, not guaranteed.
  - Wording of Prop. CERT follows FR1-3.
  - If a KR-5 audit finds a certificate breach that cannot be fixed, the title returns to FR.
- **FR2-4. "Benchmarking"** only with the code, the regime and event generators and the protocol archived with a DOI (FR1-10). Otherwise use "Evaluating".
- **FR2-5. First two abstract sentences:** define recurring operating regimes; state that exogenous profiles are real (SimBench, OPSD), that plant regimes and event schedules are synthetic and declared, and that the study is SIL quasi-static only. Never "real-world", "real-time" or "validated".
- **FR2-6. Use of FR-A-R.**
  - Final only if G1 passes for family (iii) by 2027-02-12. Otherwise FR-A (KR-1), and FR-A if G1/G2 slip past 2027-02-26 (KR-6).
  - Every hidden-label event in family (iii) must be fault-initiated, per X4. If not, return to FR.
  - The abstract must say that the paper does not perform reconfiguration or restoration, and that the certificate covers only declared post-fault topologies (hull test, FR X1).
- **FR2-7. Fixing the final title.**
  - The user chooses from this shortlist after G1, by 2027-02-12.
  - Before it is fixed, re-run A1's similarity check and the OpenAlex/Crossref title search on the chosen wording.
  - The IEEE Xplore and mdpi.com searches (FR1-2) need the user's go-ahead.
- **FR2-8. Keywords** (§6): at most 10 [Energies asks for 3–10 keywords, as far as I know; not re-verified this session].
- **FR2-9. Cover letter and the optional pre-submission abstract** (FR1-12a; an outbound action that needs the user's go-ahead):
  - Map the paper to SI topics 2 (safe learning), 3 (physics-informed/hybrid AI), 4 (trustworthy, safety-constrained AI), 12 (inverter-dominated networks, qualified as in §4.2) and 13 (voltage stability).
  - Add topic 6 (reconfiguration and restoration) only after G1 passes.
  - Cite FR1-9 metrics for "measurable improvements".
- **FR2-10. Title framing must not change** with the K2 outcome. Results enter the abstract with numbers and comparators (FR1-9).
- **FR2-11. Bibliography, to A3 before any novelty text.** Abstract-level comparison is required for each item.
  - Yuan et al. TPWRS (10.1109/tpwrs.2023.3268684): abstract read by FR.
  - EECSI 2026 (10.1109/eecsi71504.2026.11801480): abstract read by the orchestrator. It is related work and a possible baseline family, not a conflict.
  - PowerGym (arXiv 2109.03970).
  - Henry & Gupta TPEC 2024 (10.1109/tpec60005.2024.10472179).
  - DR-VVC with reconfiguration, TSG 2024 (10.1109/tsg.2024.3377910).
  - SSRN 10.2139/ssrn.7585068.

## 6. Keywords (SI-aligned; at most 10)

| # | Keyword | SI anchor | Status |
|---|---|---|---|
| 1 | Volt/VAR control | intelligent control | base |
| 2 | voltage sensitivity estimation | (search term; recovers the FR-A "Learning" cost) | base |
| 3 | online feedback optimization | (control community search term) | base |
| 4 | safe learning | topic 2 "safe learning frameworks" | base. Scoped by FR2-3: the field, not a claim. |
| 5 | continual learning | keyword "transfer learning and meta learning" | base. The protocol measures retention (A9). |
| 6 | meta learning | SI keyword | base. The M2 arm is evaluated; no gain implied. |
| 7 | physics-informed and hybrid AI | topic 3; keyword "physics-informed machine learning" | base. AC-physics nominal plus learned correction (FR §1.3). |
| 8 | intelligent control | SI keyword | base |
| 9 | voltage stability | topic 13; keyword "stability" | base |
| 10 | **resilience of power systems** | SI keyword; topic 6 | **G1-conditional (KR-1)**. Otherwise leave the slot empty or use "PV-rich distribution networks". |

If G1 passes only for restoration, "service restoration" may replace keyword 8. That is also G1-conditional.

## 7. HOD status

**PENDING HOD APPROVAL.** This is the Gate 2 FR decision only. The HOD decision is never simulated; it is recorded only from the actual HOD decision.

## Sources consulted (verification status)
- Project files listed in the header, read in full or in the relevant sections.
- SimBench 1.6.3 / pandapower recomputation: [FR-CHECKED], files in `frg2/`.
- Crossref, 500 newest Energies titles: [FR-CHECKED], `fr_api_out.txt`.
- OpenAlex `title.search` phrase counts for 11 phrases: [FR-CHECKED], `fr_api_out.txt`.
- OpenAlex record and abstract for Yuan et al.: [FR-CHECKED], `fr_yuan.txt`. Crossref returned HTTP 429 for this record. The title and venue come from OpenAlex only.
- Not done: IEEE Xplore and mdpi.com searches (D-006); the abstracts of PowerGym, Henry & Gupta, TSG 2024 DR-VVC and SSRN 7585068; the Energies 3–10 keyword rule.
