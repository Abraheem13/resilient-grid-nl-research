# A4 — Gate 0 review (Research Gap and Novelty Scientist)

| Field | Value |
|---|---|
| Reviewer | A4 |
| Date | 2026-12-17 |
| Subject | Responses to criticisms of `A4_research_opportunities.md`, errata, and the evidence Phase 1 must produce. **No re-ranking** (that is Gate 1's job). |

## 1. Scope reviewed

**Criticisms read:**
- `A10_critical_review.md` (A4 rows; A10-3, -6, -7, -12; issues 1–3 under "absence-based novelty");
- `gate0/A5_gate0_review.md` §3.4 and §4(b–c);
- `gate0/A6_gate0_review.md` §3 (A4 rows);
- `gate0/A8_gate0_review.md` R2 and §3 "A4";
- `A9_review.md` F9 and F12;
- `gate0/A6_arxiv_long_version_results.md` §1, §6 and the overall assessment;
- `A1_theme_mapping.md` items 8 and 17.

**Primary sources I re-checked myself (2026-12-17):**
- The abstracts of N4-31 (arXiv 1503.07338, via the `id_list` API, and the OpenAlex record of 10.1109/cdc.2015.7402726) and N4-32 (OpenAlex record of 10.3390/en11113180). In round 1 I had verified both at **title level only**, as A5 points out.
- The abstract of C3-12 (OpenAlex record of 10.1109/tcns.2023.3338240).

## 2. Responses to criticisms of my report

| # | Criticism (source) | Decision | Evidence / reasoning |
|---|---|---|---|
| 1 | O5's exploration-free learning is not checked for identifiability or persistent excitation (A10 row, A10-6; A5 P7). | **Accept** | I raised identifiability only for O7. Without exploratory actions, a sensitivity model or policy can only be identified along the directions that natural load/PV variation and the controller's own actions excite. Steady-state feeder data is weakly exciting, and weak excitation causes parameter drift ("bursting"). N4-16 (abstract) faces the same problem and solves it with small perturbations that decrease over time, so "no exploration" may be unattainable. → **E-A4-1**, kill criterion K0 (§4). |
| 2 | The NL-specific, falsifiable contribution is not stated; NL may be vocabulary only (A10 row, A10-7). | **Accept** | After excluding self-modification, deep optimisers and HOPE, and after A6's point in row 6, the NL-specific remainder is (i) **period-separated learning levels in which slow levels hold retrievable, keyed regime knowledge** and (ii) **slow levels supplying meta-learned initial states (priors) to fast levels**. → **E-A4-2**, with the isolating ablation in §4. |
| 3 | The combination score inflates the primary (A10 row, A10-12). | **Accept** | Giving "O5 + O2" the better component's novelty (4) was generous. With O5's own novelty (3), the combination scores **3.75** instead of 3.95. With O1 feasibility also corrected (row 8), O1 + O2 scores **3.20** instead of 3.35. The order of the two combinations is unchanged, but I do not use this to re-rank. All §5 scores are **indicative**, and the weights are mine. → **E-A4-3** |
| 4 | Regime recurrence is assumed, not evidenced (A10, issue 3). | **Accept** | No source in A4 quantifies how often inertia levels or feeder configurations revisit an earlier state. Seasonal recurrence of load/PV profiles is plausible and measurable from OPSD. Topology recurrence would be **synthetic** unless the user obtains feeder switching logs. → **E-A4-4** |
| 5 | Novelty is absence-based; IEEE Xplore was never searched (A10, issue 1). | **Accept** | This is already listed in A4-7 and I-006. Every "not found" statement in A4 §3–4 remains search-coverage-limited. No gap enters Phase 1 documents without an Xplore and Scholar search. |
| 6 | A plain CMS averages; it does not recall, so a configuration-indexed bank would likely win (A6 Gate 0). | **Accept** | The corrected CMS update (A5 §2.2.7) has no addressing mechanism, so a slow level stores a running average over the regimes it has seen. "Recall rather than re-learn" in O5/O1/H5 needs an associative memory keyed on regime or configuration features (NL Def. 1 sense), or explicit indexing. Consequences: (a) a bank given oracle regime labels is an **upper bound**, not a baseline to beat; (b) the NL keyed memory can add value only through **label-free regime inference, interpolation to unseen mixtures, and compactness**. → **E-A4-5** |
| 7 | "Linear multi-rate learning *equals* multi-forgetting-factor RLS" is overstated and rests on titles only (A5 §3.4-1). | **Accept** | The abstracts I have now read:<br>• N4-32: "forgetting factors were assigned to each parameter", to track parameters that change at different rates.<br>• N4-31: reformulates forgetting RLS as regularised least squares "to track time-varying model parameters which change with different rates".<br>Both are second-order and update every step, with per-parameter or per-group forgetting. Periodic, clocked, accumulated first-order updates on chained levels are a different scheme. The A5 wording is adopted. → **E-A4-6**. The baseline mandate stands, and an NLMS bank with matched per-level periods is added. |
| 8 | "Stable for any learned weights" (O5, via C3-12) and "projected onto a certified set" (O1) do not imply stability *while* the weights vary (A5 §3.4-2). | **Accept** | The C3-12 abstract says stability holds "both during policy learning and deployment". It does not say whether learning runs *during* the closed-loop dynamics or between episodes, nor whether the Lyapunov function is independent of the policy parameters. Frozen-parameter (pointwise) stability does not imply stability under parameter variation. That requires a common, parameter-independent Lyapunov function over the admissible set, or slow-variation / dwell-time bounds. A3 G4 ("guarantees cover fixed policies") and my reading are therefore not yet reconciled. → **E-A4-7** |
| 9 | O7's physics residual constrains model or estimator parameters, not policy parameters (A6 Gate 0). | **Accept** | → **E-A4-8**: restrict O7 to estimators and surrogates unless a policy-level signal is defined. |
| 10 | The O1 validation row misattributes timings to grid-forming models; O1 should be "conditionally feasible"; IEEE-39 `AndesEnv` crashes, a new issue (I-014) (A8 Gate 0 R2, §3). | **Accept** | A8's 7–8 s per simulated minute were measured on **stock** cases without grid-forming or VSG models. No grid-forming case has yet run, and IEEE-39 segmented stepping currently crashes (A8 R2 [MEASURED]). O4's use of an inertia change via ANDES `Alter` is untested. → **E-A4-9**, and O1 feasibility drops from 3 to 2 (O1 3.00; O1 + O2 3.20). |
| 11 | The HIL share is overstated: it counts regex mentions, not evidence (A9 F9; A1 item 17). | **Accept** | A4 §0 and §2 say "report HIL/real-time evidence", and "nine times as often". The correct reading is that a crude regex found mentions of these terms in 18 of 100 sampled abstracts. → **E-A4-10**. As A1 notes, about 82% did not mention HIL, so HIL makes a paper more competitive but is not mandatory. |
| 12 | Opportunity counts are internally inconsistent (A9 F12). | **Accept** | → **E-A4-11** |
| 13 | CMS forgetting evidence in NL is weak to moderate, and absent outside language (A6 arXiv long version). | **Accept (no conflict)** | A4 already treated every CMS benefit as hypothesis [H5] and named a null result as possible. A6's reading strengthens this: the reference paper offers **no** evidence that transfers to grid control. O5/O1 rest entirely on our own experiments, so the plan must be designed to publish a null result honestly. |

## 3. Errata to `A4_research_opportunities.md` (corrected statements)

| ID | Location | Corrected statement |
|---|---|---|
| E-A4-1 | §3 O5 "What remains unresolved" / "Specific contribution" | "Exploration-free online adaptation identifies the voltage-sensitivity model or policy only along directions excited by natural load/PV variation and the controller's own actions. Persistent excitation is not guaranteed. The design must either show sufficient excitation in realistic profiles, or use bounded, decaying probing (cf. N4-16) and accept the N4-15 objection in weakened form. Without excitation, leakage or projection is needed to prevent parameter drift." |
| E-A4-2 | §0 and §3 O5/O1 (new sentence) | "The NL-specific, falsifiable contribution is limited to: (i) period-separated learning levels with keyed, retrievable regime memory at slow levels, and (ii) slow-level meta-learned priors for fast levels. Linear adaptation rules, stability-by-structure and the evaluation protocol are not NL contributions." |
| E-A4-3 | §5 table, combo rows; §0 item 4 | "O5 + O2: novelty 3, weighted 3.75. O1 + O2: feasibility 2, weighted 3.20. All scores are indicative, with A4-chosen weights." |
| E-A4-4 | §3 O1/O5 "Why it matters" | "Regime recurrence is a hypothesis. Seasonal profile recurrence can be quantified from data. Topology/configuration recurrence is synthetic unless switching logs are obtained." |
| E-A4-5 | §3 O5 "Specific contribution", H5; O1 analogue | "Slow levels can support recall only if implemented as an associative memory keyed on regime or configuration features, or with explicit indexing. A plain CMS level averages across regimes. A configuration-indexed bank with oracle labels is an upper bound. The NL-keyed memory must show value through label-free regime inference, interpolation, or memory and compute efficiency." |
| E-A4-6 | §0 item 3; §3 O4; A4-3 | "A linear multi-rate learner is closely related to, and approximately emulated by, a bank of exponentially-weighted LS/NLMS estimators with level-specific forgetting factors. Multi-forgetting-factor RLS (N4-31, N4-32: per-parameter forgetting, every-step second-order updates) and Kalman filtering with random-walk parameters are therefore mandatory baselines, together with an NLMS bank at matched per-level periods." |
| E-A4-7 | §3 O5 (C3-12 reading), O1 (certified-set projection) | "Structural (monotone) policies guarantee stability for each frozen weight value (C3-12 abstract). Stability *while* weights are updated online needs a parameter-independent (common) Lyapunov function over the admissible set, or slow-variation or dwell-time bounds. Whether C3-12's certificate is parameter-independent must be confirmed from its full text." |
| E-A4-8 | §3 O7 | "O7 applies to estimators and surrogates. It extends to policies only if a policy-level self-supervised signal is defined." |
| E-A4-9 | §3 O1 "Experimental validation"; §3 O4; §5 feasibility rationale | "Authoring and validating a grid-forming/VSG case in ANDES is an unproven Phase 1 prerequisite. Stock Kundur/IEEE-39 cases without grid-forming models take 7–8 s per simulated minute at 10 ms (A8). IEEE-39 `AndesEnv` stepping currently crashes (A8 R2). O1 is **conditionally feasible** (score 2). Changing O4's inertia mid-run via `Alter` is untested." |
| E-A4-10 | §0 item 4; §2 constraints table; §5 rationale | "A crude regex found HIL/real-time/test-bed **mentions** in 18 of 100 sampled TSG grid-forming/inertia abstracts, against 2 of 100 TSG RL abstracts (A7 §2.2). This is indicative only and is not confirmed evidence." |
| E-A4-11 | §0 item 4; §1 item 1 | "Five R&D directions kept (D1–D5; two re-scoped), two added (O5, O7), one R&D direction rejected (D6). The other two 'Rejected' rows are framings, not directions." |

## 4. Evidence Phase 1 must produce for Gate 1 to decide (no ranking implied)

| # | Evidence | Decides | Kill / redirect rule (pre-registered) |
|---|---|---|---|
| K0 | **Excitation audit (O5).** Minimum eigenvalue of the regressor covariance, per regime window, on realistic OPSD-derived profiles for `case33bw` / IEEE-123, with and without bounded decaying probing | Whether exploration-free O5 is identifiable | Redirect O5 to "bounded probing" or drop it if excitation is insufficient in most windows |
| K1 | **Recurrence audit.** How often seasonal profile regimes recur in OPSD; availability of real switching logs | Whether the retention hypothesis has a real-world basis | Synthetic-only recurrence must be labelled as such. If recurrence is negligible, the retention claim is dropped. |
| K2 | **Isolating ablation, matched update budget (O5 pilot, ≥5 seeds).** Compare:<br>• NL learner with keyed slow memory and meta-prior;<br>• single-level learner;<br>• multi-level learner without keys (plain CMS);<br>• meta-prior off;<br>• MFF-RLS / Kalman;<br>• NLMS bank;<br>• regime bank with **learned** regime ID;<br>• regime bank with **oracle** ID (upper bound);<br>• N4-05-style certified bank.<br>Metrics: revision latency, revisit violations, steady performance. | Whether any NL-specific ingredient matters | If the NL learner beats neither the learned-ID bank nor MFF-RLS beyond seed noise, the NL contribution is null. Report it, and Gate 1 decides between protocol-led (O2) and redirect. |
| K3 | **Stability under variation.** Full-text check of C3-12 (and C4-17, N4-03) for a parameter-independent Lyapunov function. If none, derive slow-variation / dwell-time bounds, or construct a common Lyapunov function for the admissible set. | Validity of "stable during online learning" for O5/O1 | If neither is available, the claim is restricted to "stable for each frozen weight" plus empirical evidence |
| K4 | **C4-17 / N4-03 full texts**: points (a)–(e) of A4 §4.1 | O1 (and O3) novelty | If either already learns online at separated rates, O1 merges into O2 (evaluation only) |
| K5 | **A working, validated grid-forming case** in ANDES (or another RMS tool), and a fix for IEEE-39 stepping (I-014) | O1 feasibility | O1 is ineligible at Gate 1 without it |
| K6 | **IEEE Xplore + Google Scholar novelty searches** for the opportunity(ies) Gate 1 shortlists | All novelty statements | No "not found" claim without them |
| K7 | **User inputs**: HIL access (OQ-1); preference on paper type and on whether a null result is acceptable | Evidence bar; O2-led fallback | — |

## 5. Independent assessment of other reports (my area: novelty and gaps)

- **A1 item 8 / RD D2:** I endorse A1's finding. RD's statement that D2 is novel is contradicted at abstract level by C4-17, and further by N4-01–N4-06.
- **A3 G2/G6:** I endorse A10's correction. Forgetting-aware AGC exists (N4-19), and so does adaptation of grid-forming parameters with stability guarantees (N4-01–N4-03). G2 and G6 must be downgraded.
- **A3 G4:** It conflicts with my original reading of C3-12. It stays open until K3.
- **A9 TSG scope evidence:** A9's evidence (IEEE Xplore journal metadata) that TSG's stated scope centres on distribution-side systems is relevant input for Gate 1. I record it here and do not act on it.
- **The literature map is fragmented** (A10-4, A9 §3.3). N4-01–N4-06, N4-13, N4-15, N4-31 and N4-32 must enter the merged bibliography.

## 6. Missing critical information (Phase 0)

None of the following is critical enough to block Phase 1. All of them are open and owned:
- full texts of C4-17, N4-03 and C3-12 (user library access);
- IEEE Xplore and Scholar searches;
- recurrence data;
- a merged bibliography.

## 7. Verdict on my own report: **PASS WITH ERRATA**

The errata E-A4-1 to E-A4-11 weaken several statements, the most important being identifiability, the NL-specific contribution, recall by CMS, the RLS relation and stability under variation. They also lower the indicative scores. None invalidates the opportunity analysis or the closest-prior-work findings. All the corrections become Phase 1 evidence requirements K0–K7.
