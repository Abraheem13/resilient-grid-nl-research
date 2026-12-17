# R&D Director — Gate 0 responses, errata and formal recommendations

| Field | Value |
|---|---|
| Author | R&D Research Director |
| Date | 2026-12-17 |
| Subject | (a) Responses to criticisms of `RD_director_scan.md`, with errata; (b) formal recommendations for the Gate 0 → Phase 1 transition; (c) Gate 0 verdict |
| Not in scope | Choosing the research direction or the title. Both belong to Gate 1. |
| Labels | [F] fact with source; [C] I re-checked it myself in this task; [A] my analysis; [H] hypothesis to test |

**Verdict: PASS WITH ERRATA** (§4). Phase 0 is complete enough to *start* Phase 1. It is not complete enough to *select* a direction.

---

## 1. Scope reviewed

**Read in full**
- `A1_theme_mapping.md` §0–§6;
- `A4_research_opportunities.md`, `A9_review.md`, `A10_critical_review.md`;
- every file in `gate0/`: A4, A5, A6, A6-arXiv-results, A7, A8 and the instructions;
- `ISSUE_TRACKER.md`, `APPROVAL_GATES.md`, `DECISION_LOG.md`, `PROJECT_STATE.md`.

**Read only indirectly** (through their Gate 0 reviews and A1's cross-check): A2 ×2, A3 md/csv, and the round-1 A5, A6, A7 and A8 reports. I did not re-read these here (§6).

**Re-checked myself**
1. OpenAlex abstracts of C4-17 (doi:10.1109/tcst.2026.3692709) and N4-03 (doi:10.1109/naps73692.2026.11800014).
2. A numerical check of the Eq. 71 learner bound (inline numpy; values in §2, E-RD-1).

## 2. Responses to criticisms of my scan

**Summary.** I accept every criticism; none is rejected. Corrected statements follow as errata. My original file is not edited.

| # | Criticism (source) | Decision | Evidence |
|---|---|---|---|
| 1 | The W7 / §4.1 stability guard \|α − η‖k‖²\| ≤ 1 is incomplete. The correct bound is η‖k‖² ≤ (1+α)/2 (A5, A6, A1 #7, A10-8). | **Accept** | Eq. 71 with the L2 inner loss applies the kkᵀ shrinkage twice, so the eigenvalue along k is α − 2η‖k‖². [C] With unit k: α = 0.5, η = 0.9 gives −1.3 (expansive); α = 0.5, η = 0.75 gives −1.0; α = 1, η = 1.01 gives −1.02. Self-generated values v = 3k give 1.49 (A5). |
| 2 | The edge-compute claim ("cost ∝ 1/f", §4.3) is unsupported (A6, A1 #6, A10-8). | **Accept** | The App. C O(·) bound is inverted relative to Def. 2, and its "/5" cannot be reconstructed (A5 E25). The binding quantity is the worst-case tick. |
| 3 | D2's core is already covered by C4-17 and six further works (A4, A1 #8, A10). | **Accept** (abstract-level evidence) | [C] The C4-17 abstract states: "neural gain scheduling with provable Lyapunov stability across multiple time scales", "online neural schedulers that adapt controller parameters to changing operating conditions while preserving stability certificates", "per-converter dynamic adaptation states governed by Lyapunov-passivity constraints". Its "multitime-scale" refers to "nested control loops", which supports A4's reading. [C] The N4-03 abstract describes "slow parameter adaptation and fast safety compensation" for GFM "under time-varying virtual inertia", and shows that "rapid changes in virtual inertia introduce a non-passive energy term" that invalidates constant-inertia certificates. That is direct evidence against D2's implicit assumption that a certified set for frozen parameters suffices. N4-01, N4-02, N4-05 and N4-06 (A4) add further overlap. |
| 4 | "Learning rate" terminology clash (A9 T2); "level period = C^(ℓ)" is a unit error (A9 T3). | **Accept** | "Learning rate" conventionally means the step size η. My W1 fix introduced a new ambiguity. C^(ℓ) is in ticks, not seconds. |
| 5 | Samba > HOPE on BoolQ at 1.3B was omitted (A1 #5, A10-13). | **Accept** | Text line 543: 62.11 vs 61.46. |
| 6 | The scan is anchored to the Energies deadline and readership (A1 #16, §4 F–H; A10-8). | **Accept** | D-004 makes TSG the target venue, so the 15 July 2027 deadline no longer binds. |
| 7 | D2's event-scale (seconds) learning level overlaps the 0.1–10 s plant modes (A1 §4 C). | **Accept** | This conflicts with my own D4 condition. |
| 8 | ≥5 seeds is too few (A1 §4 S). | **Accept** | Adopt A7: ≥10 seeds for headline results, ≥5 for ablations. |
| 9 | D3 as a "safe fallback" paper is unverified under TSG (A1 §4 F). | **Accept** | TSG author guidelines remain unreadable (A9: HTTP 403). |

### Errata (corrected statements replacing the scan text)

**E-RD-1 (W7, §4.1).**
- **Learner bound.** For Eq. 71 with the L2 inner loss, the homogeneous update is M ← M(α_t I − 2η_t k_t k_tᵀ). Its spectral norm is ρ_t = max(α_t, |α_t − 2η_t‖k_t‖²|). For 0 ≤ α_t ≤ 1 it is non-expansive iff η_t‖k_t‖² ≤ (1+α_t)/2. The bound that holds for every α_t is η_t‖k_t‖² ≤ ½.
- **Non-expansive is not enough.** [C] With ρ = 1 (α = 1, η‖k‖² = 1, random unit k, bounded targets of size 0.1), ‖M‖ grows like a random walk, reaching 2.9 after 1000 steps. With ρ ≤ 0.9 it stays at 0.13. The guard therefore needs **strict contraction**: ρ_t ≤ ρ̄ < 1 (e.g. α_t ≤ ᾱ < 1 and a margin ε below (1+α_t)/2), or the implicit/proximal update (A5), combined with α < 1.
- **Further conditions.**
  - No self-generated targets, step sizes or retention.
  - Input normalisation.
  - Freezing during detected faults.
- **Closed-loop stability is a separate obligation.** It requires one of:
  - a parameter-independent (common) Lyapunov function over the admissible set;
  - slow-variation or dwell-time bounds (A5, E-A4-7);
  - an explicit treatment of rate-of-change terms (N4-03).

**E-RD-2 (§4.3, edge cost).**
- **Amortised cost.** A level with P_ℓ parameters and chunk length C_ℓ costs on average ≈ c·P_ℓ/C_ℓ per tick. Cost therefore grows with update frequency; it is not ∝ 1/f.
- **Binding cost.** Real-time feasibility is set by the worst-case tick, c·Σ_ℓ P_ℓ, when all level boundaries coincide, plus accumulator memory of Σ_ℓ P_ℓ. Staggering the phases of level boundaries may lower the worst case [H].
- **Claim restriction.** No edge-compute claim will be made until A8 measures p99 per-tick latency against Δt_c on stated hardware.

**E-RD-3 (D2 "Identified issue", novelty sentence withdrawn).**
- **What is already covered.** Certified online adaptation of GFM inertia, damping and controller gains, including multi-time-scale and slow/fast-separated variants, exists at abstract level: C4-17, N4-01–N4-03, N4-05, N4-06.
- **What remains possibly open** (subject to the C4-17/N4-03 full texts and an IEEE Xplore search):
  - (i) continual retention and revision across *recurring* regime sequences, with safety-during-adaptation accounting;
  - (ii) learning levels separated by *update period*, as distinct from control-loop time scales.
- **Status of stability by construction.** It is a means (R53/R54, C3-12), not a contribution.

**E-RD-4 (W1, D2, header).**
- Terminology follows the A9 glossary:
  - learning level ℓ;
  - chunk length C_ℓ (ticks);
  - update period τ_ℓ = C_ℓ·Δt_ℓ (seconds);
  - step size η_ℓ;
  - retention β_ℓ.
- "Learning rate" is never used for a period. "Several separated learning rates" (D2) becomes "several separated update periods τ_ℓ".
- Time-scale separation depends on η_ℓ and τ_ℓ jointly (A5 §5.1).

**E-RD-5 (§1, §4.2).** At 1.3B, Samba beats HOPE on BoolQ (62.11 vs 61.46). Every NL performance statement is to be taken from A6 §6.3.

**E-RD-6 (W13, D3/D4 risks, OQ1).**
- Delete the 15 July 2027 deadline and the "Energies readers" arguments.
- The D4 go/no-go is re-tied to the user's target date (A1 P0-3).
- "SI-central" is a scope label only, not a selection argument.

**E-RD-7 (D2 levels).** Remove the event-scale learning level. Fast event response belongs to the certified base controller. The fastest learning period must be at least about 10× the slowest controlled mode [H, to be calibrated by the H4 pilot].

**E-RD-8 (D2, W4).** Seeds: ≥10 headline, ≥5 ablation.

**E-RD-9 (D3).** D3 is the evaluation backbone, not a stand-alone fallback paper, until TSG article-type rules are verified.

---

## 3. Formal recommendations

### R1 — Phase 0 completeness

| Field | Content |
|---|---|
| Identified issue | Can Phase 1 start on the current package? |
| Supporting evidence | **Reviewer verdicts:** A4, A5, A6, A7, A8, A9 and A10 all give PASS WITH ERRATA, with no CRITICAL items.<br>**Reference paper:** its long-version CL evidence has been read (A6; I-015 resolved).<br>**Feasibility:** measured for QS (OpenDSS ≤0.42 ms/solve) and RMS (A7, A8).<br>**GFM:** GFM models can be inserted and initialised in Kundur and IEEE-14 (A7 [MEASURED]).<br>**Still missing:**<br>• TSG JCR quartile;<br>• TSG author guidelines;<br>• IEEE Xplore novelty search;<br>• full texts of the closest works;<br>• a merged bibliography;<br>• a validated GFM case;<br>• recurrence data. |
| Proposed improvement | Start Phase 1 now. Record **A10-1 to A10-4 as hard preconditions for Gate 1**: no novelty, venue or direction decision until they are met. Record all errata (E-RD-1–9, E-A4-1–11, E-A7-1–3, A5/A6 errata, A9 T1–T11) in one errata register. |
| Expected scientific benefit | Phase 1 discovery runs in parallel with evidence collection, and no claim is built on absence-based novelty. |
| Implementation requirements | Coordinator: errata register and an ISSUE_TRACKER update. User: P0 inputs (A1 §5). |
| Risks and limitations | If the user cannot supply Xplore or full-text access, A10-2/A10-3 stay open and Gate 1 can only select provisionally. |
| Decision | **PURSUE.** Phase 1 starts, with A10-1–A10-4 as Gate 1 preconditions. |

### R2 — What Phase 1 must resolve first (ordered)

| Field | Content |
|---|---|
| Identified issue | The open items are interdependent. Running pilots before the novelty and venue facts are settled could waste compute on an already-published idea or a non-Q1 venue. |
| Supporting evidence | A10-1 to A10-9 and A10-14; A4 K0–K7; A7 §3; I-010, I-011, I-014; C4-17/N4-03 overlap [C]. |
| Proposed improvement | **Tier 0, user (now)** (A1 P0/P1):<br>• confirm JCR quartile and category;<br>• state HIL access;<br>• give a target date;<br>• say whether a qualified or negative result is acceptable;<br>• provide library/Xplore access for C4-17, N4-03, C3-12, N-03 and R46.<br>**Tier 1, evidence (weeks 1–2):**<br>• A10-2 Xplore + Scholar searches per candidate;<br>• A10-3 full-text answers to A4 §4.1 (a)–(e), plus whether C3-12/C4-17 certificates are parameter-independent (K3);<br>• A10-4 merged bibliography;<br>• A10-7 one-paragraph statement of the residual NL ingredient and its isolating ablation.<br>**Tier 2, cheap pilots (container):**<br>• K1 recurrence audit (OPSD; topology recurrence declared synthetic unless logs exist; A10-14);<br>• K0 excitation audit;<br>• K2 isolating ablation at matched update budget on a QS/toy task. **This is the NL kill test.**<br>**Tier 3, only if O1 survives Tier 1:**<br>• validated GFM case (A10-9, E-A7-1: REGF2 defaults unstable; ≤1 ms fixed step);<br>• I-014 fix;<br>• re-costed E2 budget (≈1,000 CPU-h class, E-A7-2). |
| Expected scientific benefit | Each candidate is killed or kept on the cheapest decisive evidence first. |
| Implementation requirements | Tier 2: CPU only, roughly tens of CPU-h (A7 §3 O5 costs). Tier 3: workstation. |
| Risks and limitations | Tier 0 depends on the user. The K2 pilot on a toy task may not transfer to the full task. |
| Decision | **PURSUE** in this order. |

### R3 — Status of D2 (my former primary)

| Field | Content |
|---|---|
| Identified issue | D2's novelty, feasibility and venue fit have all weakened since round 1. |
| Supporting evidence | • **Novelty:** C4-17 and N4-03 overlap at abstract level [C]. N4-03 also shows that time-varying inertia breaks constant-inertia certificates.<br>• **Feasibility:** no validated GFM case; REGF2 defaults are unstable (+6.47 ± j485 s⁻¹); a fixed step of ≤1 ms is needed, which makes it about 10× more expensive; IEEE-39 `AndesEnv` crashes (I-014).<br>• **Venue fit:** TSG scope centres on distribution and microgrids (A9). HIL wording appears in 18 of 100 sampled TSG GFM abstracts, an indicative figure only.<br>• **Evidence base:** CMS-forgetting evidence is weak to moderate (A6, arXiv). |
| Proposed improvement | Demote D2 from primary to a **conditional backup** that is eligible at Gate 1 only if:<br>• the full texts leave a retention/revision gap;<br>• a GFM case is validated;<br>• it is reframed at **microgrid** scale (TSG scope), using Kundur/IEEE-14-sized or reduced-order models instead of IEEE-39. |
| Expected scientific benefit | Avoids a likely "incremental over C4-17/N4-03" rejection. |
| Implementation requirements | Tier 1 full texts; Tier 3 GFM validation. |
| Risks and limitations | It is the most SI-central theme. Dropping it loses GE alignment, which no longer counts under D-004. |
| Decision | **BACKUP (conditional).** |

### R4 — Is there a better direction than D2 and O5? A Phase 1 candidate, not a choice

| Field | Content |
|---|---|
| Identified issue | **The NL premise is weakly supported.** The reference paper's support for CMS retention is weak to moderate: single runs, no forgetting metric, a confounded intervention, and removing CMS costs only +0.80 perplexity (A6, arXiv).<br>**O5 puts the NL learner in the policy**, which raises three problems:<br>• identifiability without exploration (K0);<br>• stability *while policy weights vary* (E-A4-7);<br>• plain CMS averages rather than recalls (A6 Gate 0).<br>**D2 has the problems in R3.**<br>Both D2 and O5 assume, without evidence, that the payoff rests on CMS retention. |
| Supporting evidence | • A6 arXiv results (Table 6; Figs. 6, 8, 10).<br>• A4 E-A4-1, E-A4-5, E-A4-7, E-A4-8.<br>• A6 Gate 0: the O7 physics residual is valid for estimators and surrogates, not policies.<br>• A9 TSG scope.<br>• A7: QS distribution studies are cheap and accepted.<br>• N4-03: parameter-rate terms break certificates. |
| Proposed improvement | Phase 1 should develop and evaluate a third candidate alongside O5 and D2/O1. Call it **"model-layer keyed multi-rate adaptation"**:<br>• **Where the learner sits:** the NL ingredient (period-separated levels τ_ℓ, a keyed slow memory, a meta-learned prior) sits in an **estimator or surrogate**, such as voltage-sensitivity dV/dQ on feeders or microgrid inertia/damping estimates. It is trained on a physics-residual self-supervised signal (O7, O4/D1).<br>• **Controller:** the estimate feeds a **fixed, structurally stable controller** whose stability holds over the admissible model set. A robust-over-a-set certificate is easier to make parameter-independent than a policy certificate [H].<br>• **Task families:** two, both within TSG scope: distribution Volt/VAR (QS) and microgrid secondary frequency (reduced-order model with ANDES Kundur/IEEE-14 validation).<br>• **Evaluation:** the O2 protocol, with the A4 K2 ablation as the core experiment. Comparators:<br>  – single-rate learner;<br>  – plain CMS (no keys);<br>  – NL learner with the meta-prior off;<br>  – multi-forgetting-factor RLS / Kalman filter;<br>  – NLMS bank at matched periods;<br>  – learned-ID bank and oracle-ID bank (upper bound);<br>  – N4-05-style certified bank. |
| Expected scientific benefit | [A]<br>• Ground truth for estimation error exists in simulation.<br>• Identifiability becomes a measurable estimator property, not a hidden policy failure.<br>• Learner safety (E-RD-1) separates cleanly from closed-loop safety.<br>• Stability under parameter variation becomes a robustness-margin question.<br>• The NL hypothesis is tested directly. A positive result is a method; a null result still yields a quantified "classical multi-rate suffices" finding. |
| Implementation requirements | CPU container for QS and reduced-order pilots. Workstation for meta-training. No IEEE-39, no full GFM EMT. In-house RLS/NLMS/bank baselines. |
| Risks and limitations | • **Novelty** [H]: measurement-based sensitivity and inertia estimation and certainty-equivalence adaptive control are classical, and I have **not** searched them in Xplore. The novelty risk is medium to high until A10-2 is done.<br>• **Weaker narrative:** "Estimator plus fixed controller" may read as less "autonomous control" for the SI scope.<br>• **Excitation:** identifiability needs excitation here too (K0).<br>• **Null outcome:** if K2 is null, the NL framing collapses for every candidate, not just this one. Whether such a paper is acceptable is a user decision (A1 P0-4). |
| Decision | **PURSUE as a Phase 1 candidate** for comparison at Gate 1. No selection is made here. |

### R5 — Testbed and safety baseline for all candidates

| Field | Content |
|---|---|
| Identified issue | Inconsistent safety specs, units and testbeds across reports. |
| Supporting evidence | **Safety spec:** A1 §1.4 and §4 D state the guard as "η‖k‖² < 1", which is **wrong for Eq. 71**: α = 0, η‖k‖² = 0.9 gives an eigenvalue of −1.8 [C].<br>**Terminology:** clashes T1–T11 (A9).<br>**Testbeds:** IEEE-39 crash (I-014); OpenDSS for unbalanced feeders and switches (A7). |
| Proposed improvement | All Phase 1 work adopts:<br>(i) the E-RD-1 learner spec: strict contraction or an implicit update, with no self-generated quantities;<br>(ii) the A9 glossary with τ_ℓ in seconds;<br>(iii) QS on OpenDSS/pandapower for distribution; reduced-order models plus ANDES Kundur/IEEE-14 for microgrid/RMS checks; IEEE-39 only after I-014 is fixed;<br>(iv) A7 statistics with ≥10 seeds. |
| Expected scientific benefit | Comparable, reviewer-proof results. |
| Implementation requirements | A5 owns a one-page learner-safety spec. A9 owns the glossary. A8 owns per-tick timing. |
| Risks and limitations | None significant. |
| Decision | **PURSUE.** |

---

## 4. Gate 0 verdict: PASS WITH ERRATA

**Why it is not a FAIL**
- No reviewer found critical, misleading information that remains uncorrected.
- Every major error is now recorded with a correction (the errata above and those of A4, A5, A6, A7 and A9).
- The reference paper's evidence base has been read, including the long version.
- Feasibility has been measured.

**Why it is not a clean PASS**
- Venue Q1 status, IEEE Xplore novelty, the closest-work full texts and recurrence evidence are unresolved.
- My own scan carries nine errata.

**Condition**
- I agree with A10: proceeding to a Gate 1 direction choice without A10-1 to A10-4 would make the package a **FAIL for Gate 1**.

## 5. Issues identified

| # | Issue | Severity | Owner |
|---|---|---|---|
| 1 | A1's guard "η‖k‖² < 1 for the full update" (§2 #7, §4 D) is insufficient for Eq. 71. Use ≤ (1+α)/2 with strict contraction. | Minor (method safety) | A1, A5 |
| 2 | N4-03 shows that adapting virtual inertia adds a non-passive rate term. Any candidate that adapts physical parameters online must treat parameter-rate terms explicitly. | Major (method validity) | A5, A4 |
| 3 | The R4 candidate has no novelty check against classical measurement-based estimation and certainty-equivalence adaptive control. | Major (novelty) | A3, A4 (Xplore) |
| 4 | No errata register exists yet. Errata are scattered across nine files. | Minor (process) | Coordinator |

## Open questions
1. User: is a qualified or negative result on the NL hypothesis (K2 null) acceptable for the paper? This decides whether every candidate needs a method contribution that is independent of NL.
2. User: can you provide Xplore and full-text access (C4-17, N4-03, C3-12, N-03, R46)?
3. Team: should the K2 pilot be run first on the R4 model-layer variant, because it is cheapest and has ground truth, before any policy-layer variant?

## 6. What I could not do
- I did not read the full text of C4-17, N4-03, C3-12 or N-03 (paywalled). My reading is at abstract level only, via OpenAlex.
- I did not search IEEE Xplore or Google Scholar. The classical literature behind R4 is unsearched.
- I could not read the TSG author guidelines (A9 reports 403).
- I did not re-read A2 ×2, A3, or the round-1 A5, A6, A7 and A8 reports in this task. I relied on their Gate 0 reviews and A1's cross-check.
- I ran no simulations. The numerical check was linear algebra only.

## 7. Sources consulted
- **Project files:** all those listed in §1.
- **OpenAlex** `works/doi:` records, with abstracts read on 2026-12-17 (User-Agent `research-client/1.0`):
  - C4-17: Alduaij, Chao, Weng, IEEE TCST, published 2026-05-18, doi:10.1109/tcst.2026.3692709. **VERIFIED** (metadata and abstract).
  - N4-03: Alduaij, Weng, NAPS 2026, published 2026-10-01, doi:10.1109/naps73692.2026.11800014. **VERIFIED** (metadata and abstract).
- **Reference paper:** Behrouz et al., NeurIPS 2025, doi:10.52202/085713-1565 (verified in my scan, R1). The Eq. 71 structure was taken from A5's derivation and checked numerically.
