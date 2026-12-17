# Gate 0 review — A5 (Mathematical and Theoretical Researcher)

| Field | Value |
|---|---|
| Reviewer | A5 |
| Date | 2026-12-17 |
| Verdict | **PASS WITH ERRATA** |

Labels: [F] fact with source · [D] my derivation, checked numerically earlier (`/tmp/claude-0/s/127954732872/scratchpad/a5/checks.py`) · [A] analysis · [H] hypothesis.

## 1. Scope reviewed

**Reports, with a mathematical focus:**
- A6_reference_paper_technical.md: §0, §4(a)–(j), §7.6–7.10, §8. Read in full.
- A1_theme_mapping.md: §1.1, §2 (all 21 items), §4 C–R.
- RD_director_scan.md: §4.1–4.3, D4, W7.
- A4_research_opportunities.md: §0, O1, O3, O5, §4.1, issues A4-1 to A4-7, and the N4 reference rows.
- ISSUE_TRACKER I-004, I-012, I-013.

**Primary sources I re-checked myself:**
- CR text (PDF pages 9 and 26–34), already rendered for my report.
- arXiv:2512.24695 text extraction: Eqs. (100)–(105) exist on arXiv pp. 50–51, where A6 places the Adam derivation. I confirmed the location only; I did not re-derive their content.
- The C3-12 / G4 statements in the A3 map.

**Not done:** I did not check RD's time-scale ranges against R40/R41 (RD §4.3 asked A5/A7 to do so).

## 2. Responses to criticisms of my own report (A5_math_breakdown.md)

| Source | Criticism | Response | Corrected statement (erratum to A5) |
|---|---|---|---|
| A1 §2 #1, I-004 | The error count ("12") uses a different unit from A6's ">25 errata". | **Accept.** | "About 12 substantive mathematical errors (sign, factor, order, causality) within about 30 catalogued errata of all severities. The union of A5 and A6 is about 32 distinct items." I-004 should use this wording. |
| A1 §2 #1 (items only A6 found) | A6 E20: App. A claims momentum in HOPE's memory update, but Eqs. 71/81 contain none. A6 E23: the p. 6 sentence "no backpropagation through M" contradicts standard training and Fig. 3 ("BPTT Length: L"). | **Accept both. I missed them.** E23 also affects my §5.1 abstraction. | Erratum to A5 §5.1 "Gradient isolation": each level's *own update rule* uses only ∇ with respect to its own state. The *outer* level's parameters (projections, the generators of η_t and α_t, and initial states) are trained by back-propagating through the unrolled inner updates (truncated BPTT). So the hypergradient structure applies to every slower-level parameter that feeds a faster level, not only to meta-learned initial states. |
| A1 §2 #18 | A5 Open Q3 (does arXiv derive Adam's optimality?) is answered by A6: arXiv App. B, Eqs. 100–105. | **Accept** (location confirmed by me; content not re-derived). | My U1 stands for the CR. A6's reading ("a target built to yield Adam, with ≈ and un-decayed sums") is consistent with my finding: the bias-corrected moments equal discounted least squares, but there is no optimality result for the update itself. |
| A6 E21 (level indexing vs. Eq. 30 and Fig. 3) | Complements my E24, which covers only Fig. 2 vs. the text. | **Accept as an addition.** | There are three conflicting level-numbering conventions (Fig. 2, §2.2 text, App. C/Eq. 30 vs. Fig. 3). |
| A1 §2 #2, #3 | CMS chunk size C^(ℓ) and the Newton–Schulz factor. | No action: A1 rules A5 correct on both. | — |
| A1 §2 #7 | A5 is the owner of the stability guard (Phase 3). | **Accept.** See §3.3 for a correction to A1's own proposed guard. | — |

## 3. Independent assessment of the other reports (mathematical content)

### 3.1 A6 (reference-paper technical analysis)

Overall the report is mathematically sound and largely independently consistent with A5. Its §7.7 levels analysis reaches the same non-transitivity counterexample as A5 §4. It has six specific errors.

1. **§4(e) Muon row, and E15.**
   - "One GD step on ‖OᵀO − I‖² gives (1+2ζ)g − 2ζggᵀg" is wrong [D]. The gradient is 4O(OᵀO − I), so the step gives (1+4ζ)g − 4ζggᵀg, which is NS at ζ = 1/8. A1 #3 confirms this independently.
   - Rating E15 as "C" understates the problem. "Recovers the cubic polynomial" holds **only for the first step**. Iterating Eq. 58 converges to the roots of 2σ³ − σ − σ_g = 0, not to the polar factor. This is substantive for the claim, although it has low impact on our project.
2. **§4(f) and E7 (DGD).**
   - The stated conditions for Eq. 28 ("u = −∇_yL and a unit step on the decay term, or ‖x‖ = 1") are not sufficient. One GD step cannot put coefficient 1 on xxᵀ and coefficient η on the gradient term.
   - [D] The exact reading is **one unit-step GD on ½‖Wx + η∇_yL‖²**, i.e. target −η∇_yL.
3. **§4(f) and §8.1 stability statements** ("‖k‖ = 1, 0 < η ≤ 1 ⇒ stable"; NLMS "0 < η‖k‖² < 2").
   - These are correct for the single factor (I − ηkkᵀ).
   - They are **not** correct for HOPE's Eq. 71 with the L2 inner loss. There the kkᵀ shrinkage enters twice, giving eigenvalue α − 2η‖k‖².
   - Counterexample: α = 0.5, η = 0.9, ‖k‖ = 1 gives |0.5 − 1.8| = 1.3 > 1 (expansive), even though η ≤ 1.
4. **§4(j) and E11 (Eq. 36).** A "transposed convention" does not rescue the left multiplication.
   - In the row convention the write term would be kvᵀ, not vkᵀ.
   - The paper's underbrace (Mk − v)kᵀ is column-convention.
   - So it is an order error, not a convention. Severity should be S, not C.
5. **§4(g) gap 1 (C^(ℓ) "corrected in arXiv").** Withdraw, per A1 #2. The CR already prints max_t C^(t)/f_ℓ.
6. **E9 (Eq. 31, C+1 terms) rated C.** It should be S, because double-counting changes behaviour if implemented as printed (A1 #4 agrees).

### 3.2 RD_director_scan

1. **§4.1 stability remark and W7** (|α − η‖k‖²| ≤ 1).
   - It is correct only for the explicit single-shrinkage factor. For the spectral norm the full condition is max(|α|, |α − η‖k‖²|) ≤ 1.
   - It misses the double shrinkage in Eq. 71 and the feedback from self-generated values: eigenvalue 1.49 in my example with v = 3k (A5 §2.2.12).
   - It also treats learner non-expansiveness as if it were closed-loop safety (A5 P5).
2. **§4.3 "CMS cost ∝ 1/f".**
   - [D] Under Def. 2 the amortised update volume is L_layer Σ_ℓ P_ℓ f_ℓ, which is ∝ f, not 1/f. The App. C bound is inverted and its "/5" is unexplained (A5 E25).
   - For real-time use the **worst-case tick**, L_layer Σ_ℓ P_ℓ, is the binding quantity. A1 #6 agrees.
3. **D4.**
   - The framing is mathematically sound. R64–R67 are the right toolbox; R64/R65 are also verified in A5.
   - A risk RD does not state: the K-time-scale SA results (R65/R66) assume **decreasing** step sizes. Constant-step learners need averaging or tracking results instead (A5 P4). This raises the "corollary" risk RD already flags.

### 3.3 A1_theme_mapping

1. **§2 #7 and §4 D, the guard "bound η‖k‖² < 1 for the full update".** This guard is **insufficient** [D]. For the full Eq. 71 update with L2 inner loss and retention α ∈ [0, 1], non-expansiveness requires |α − 2η‖k‖²| ≤ 1, i.e. **η‖k‖² ≤ (1+α)/2**. A uniform safe bound is η‖k‖² ≤ ½ when α can approach 0.
   - Counterexample to A1's guard: α = 0.5, η‖k‖² = 0.9 gives an eigenvalue of −1.3.
   - Recommended guard: the implicit (proximal) update, which is non-expansive for every η > 0 (A5 §2.2.6), with no self-generated targets.
2. **§1.1 P-DR** ("normalised inputs with η‖k‖² < 1") is fine as a sufficient condition for the single-shrinkage explicit rule. It must not be transferred to Eq. 71.
3. All other math-related items (#1–#4, #6, §4 C, E, M, R) agree with my analysis.

### 3.4 A4_research_opportunities

1. **A4-3, "linear multi-rate learning *equals* multi-forgetting-factor RLS"** (I-013). This is overstated and unsupported: both N4-31 and N4-32 are verified at **title level only**. [A]
   - RLS is a second-order, exact-solve method: it uses the inverse covariance. CMS/DGD-type learners are first-order (LMS/NLMS-type).
   - Multiple-forgetting-factor RLS assigns different forgetting factors to parameter groups or parallel estimators, all updated **every** step. CMS updates on **periodic clocks** with accumulated (zero-order-hold) gradients.
   - A chained or summed set of levels fitted against a shared residual is not a bank of independent estimators.
   - What does hold [D/A]: each exponentially-weighted LS estimator with forgetting factor λ is the exact minimiser of a discounted LS objective (cf. my Adam-moment check). A period-τ, step-η accumulated update approximates an every-step update with step η/τ only for small η.
   - **Corrected statement:** "A linear multi-rate learner is closely related to, and approximately emulated by, a bank of exponentially-weighted LS/NLMS estimators with level-specific forgetting factors; multi-forgetting-factor RLS (and Kalman filtering with random-walk parameters) is therefore a mandatory baseline."
   - The baseline mandate itself is correct and important. Matched update budgets should be added: an NLMS bank with the same per-level periods.
2. **O5 "keeps the closed loop stable for any learned weights (monotone structure, C3-12)" and O1 "updates projected onto an offline-certified set".** Frozen-parameter stability does **not** imply stability while parameters vary (classical LTV/switching result). [A]
   - The claim holds only if the certificate is **parameter-independent**, i.e. there is a common Lyapunov function over the admissible set. Otherwise slow-variation or dwell-time conditions are needed.
   - A3 gap G4 states that existing guarantees "cover fixed policies". This contradicts A4's reading of C3-12 ("valid during learning"). Phase 1 must confirm from C3-12's full text whether its Lyapunov function is independent of the policy parameters.
3. **O3.** The "corollary risk with N4-07/N4-08/R66" is well judged. The decreasing-step caveat in §3.2 item 3 also applies here.

## 4. Missing critical information for Phase 0

None is blocking. Three mathematical items should become Phase 1 tasks:

| ID | Item | Owners |
|---|---|---|
| (a) | A merged A5 ∪ A6 errata table with one severity scale | A5 + A6, Phase 3 |
| (b) | Confirm from full text whether C3-12, C4-17 and N4-03 certificates hold **under parameter variation** (common Lyapunov function) | A4 |
| (c) | Abstract- or full-text check of N4-31/N4-32 before the RLS-equivalence wording is used anywhere | A4 / A7 |

The RD §4.3 time-scale ranges also remain unverified against R40/R41. This is not done by me.

## 5. Verdict

**PASS WITH ERRATA.** The Phase 0 mathematical content is sufficient and mostly consistent, and no error would mislead Phase 1 if the errata above are carried. Required errata:

1. **The stability guards in RD (W7) and A1 (§2 #7, §4 D) are insufficient.** Use η‖k‖² ≤ (1+α)/2 for Eq. 71, or preferably the implicit update.
2. **A4-3/I-013 "equals" must become "approximately emulated by / closely related to".** The RLS baseline stays mandatory.
3. **"Stable for any learned weights" (A4 O1/O5) requires a parameter-independent certificate.** It is an open question for Phase 1.
4. **A6 corrections:** the NS factor; the Eq. 28 reading; the double-shrinkage caveat on its stability statements; severity upgrades for E9, E11 and E15; withdrawal of the C^(ℓ) "arXiv fix".
5. **A5's own errata (§2):** the count wording; adding A6 E20, E21 and E23; the gradient-isolation correction to §5.1.
