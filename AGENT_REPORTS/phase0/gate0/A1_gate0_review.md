# A1 — Gate 0 Review

| Field | Value |
|---|---|
| Agent | AGENT 1 (Principal Research Scientist; theme mapping) |
| Date | 2026-12-17 |
| Verdict | **PASS WITH ERRATA** (§5) |

Labels: **[FACT]** = taken from a primary source or a measurement; **[CHECKED]** = I re-checked it myself in this review; **[A]** = my analysis; **[H]** = hypothesis.

## 1. Scope reviewed

**Read in full:**
- A4_research_opportunities (§0, §3 O1/O5, §4.2, §5, §6.3);
- A10_critical_review;
- A9_review (§§2–6);
- gate0/A5, A6, A7 and A8 reviews;
- gate0/A6_arxiv_long_version_results;
- ISSUE_TRACKER I-010 to I-018;
- A7_experimental_feasibility §2.2 (HIL counts).

**Primary checks re-run by me for this review:**
1. **Eq. 71 stability bound** (NL-CR p. 34 form, linear memory, L2 inner loss), checked numerically for the explicit and implicit updates. Script: `/tmp/claude-0/s/127954732872/scratchpad/a1/g0/chk.py`.
2. **A7's GFM insertion method** (PV + GFM linked by `gen=`), re-run in ANDES 2.0.0 on IEEE-14 bus 4 with REGF1, REGF2 and REGCV1. Script: `/tmp/claude-0/s/127954732872/scratchpad/a1/g0/g14.py`.

I did not re-check the arXiv figures myself. I did not run IEEE-39 or the REGF2 eigenanalysis.

## 2. Responses to criticisms of my report (A1_theme_mapping.md)

| # | Criticism (source) | Response | Corrected statement / evidence |
|---|---|---|---|
| E-A1-1 | My guard "bound η‖k‖² < 1 for the full update" is insufficient for Eq. 71 (A5 §3.3; A10-8 cites my §4 D as the fix for RD). | **Accept.** [CHECKED] With the explicit update M ← M(αI − 2ηkkᵀ) + ηv̂kᵀ, the spectral radius is: 1.30 at α = 0.5, η‖k‖² = 0.9 (counterexample confirmed); 1.00 at the bound 0.75; and 1.20 at α = 0, η‖k‖² = 0.6. | **Replaces §2 item 7 ("Resolution") and §4 D:** "For NL-CR Eq. (71) with L2 inner loss and retention α ∈ [0, 1], the explicit update is non-expansive along k iff \|α − 2η‖k‖²\| ≤ 1, i.e. η‖k‖² ≤ (1+α)/2, and η‖k‖² ≤ ½ uniformly if α can approach 0. The preferred guard is the implicit (proximal) update, which is non-expansive for every η > 0, with no self-generated targets. The condition η‖k‖² < 1 is sufficient only for the single-shrinkage rule W(I − ηkkᵀ) + ηvkᵀ (my §1.1/§1.4 P-DR row) and must not be transferred to Eq. (71)." Learner non-expansiveness is still not closed-loop stability. |
| E-A1-2 | My ANDES "naive insertion into IEEE-14 failed TDS initialisation" reads as a model limitation (A7 gate0 §2.1c). | **Accept.** [CHECKED] With A7's method, REGF1, REGF2 and REGCV1 on IEEE-14 initialise (max\|g\| = 6.5e-12) and complete a 10 s TDS in about 1.1 s wall. My failure was a case-authoring error: the replaced machine's TGOV1 stayed connected. | **Replaces §0 item 6, §2 item 13, F6 and issue 3:** "No bundled ANDES 2.0.0 case or unit test uses a GFM/VSG model (A1, A7 confirmed). The models REGF1–3 and REGCV1–2 can be added to Kundur, IEEE-14 and IEEE-39 and initialise if the host PV set-point respects Q limits (A7, A1 re-check). Default REGF2 parameters show an unstable mode of about 77 Hz that the default step hides (A7, I-018; not re-checked by me). GFM work therefore needs hand-authored cases, parameter validation against a published response, and fixed steps of 1 ms or less, at about 10× compute." |
| E-A1-3 | Newton–Schulz wording (A6 gate0 R2). | **Accept the precision.** | **§2 item 3:** "Pure GD on Eq. (57) with ζ = 1/8 reproduces cubic Newton–Schulz at every step. Printed Eq. (58) adds an (O − g) term and a factor 2. It matches Newton–Schulz at step 1 only, and its singular values stall at about 0.8–0.98: bounded, not divergent." Replace "iterates diverge" with "iterates differ". |
| E-A1-4 | A7/A8 timing reconciliation (A8 gate0 R1). | **Accept the added measurements.** | **§2 item 11** add: `AndesEnv` Kundur, idle: 6.4 ms/step at Δt_c = 0.1 s; 2.1 ms/step at 0.01 s; about 1.7× continuous TDS (A8, measured). |
| E-A1-5 | Errata count wording (A5 gate0, row A1 §2 #1). | **Accept.** | "About 12 substantive mathematical errors within about 30 catalogued errata; the A5 ∪ A6 union is about 32 items." |
| E-A1-6 | Labels C1a/C1b clash with A3 entry IDs; bare "Eq. n" (A9 T6, T11). | **Accept as conventions.** | Read my A2 theme clusters as TC1a–TC6 and my equation references as "NL-CR Eq. (n)". No content change. |

No other criticism of A1 was raised. A6 and A10 judge A1 §1–§2 correct or adequate.

## 3. Independent assessment: is the package a correct, complete basis for Phase 1?

**Correct, once the errata are carried [A].**
- The equation findings are confirmed by three agents: A5, A6 and A10 (V20–V24).
- No fabricated reference was found (A10 V1–V16).
- The A7/A8 feasibility conflict is resolved by measurement.

Two residual inaccuracies remain in reports that are not mine:
- A4 §6.3 and §0 say "linear multi-rate learners are classical" in places that read as *equals* multi-forgetting-factor RLS. "Approximately emulated by" is the defensible wording (A5).
- A4 O5 says the closed loop is "stable for any learned weights" (C3-12). Under online, time-varying weights this needs a parameter-independent (common-Lyapunov or monotone-structure) certificate, not a frozen-weight one (A5). A3 G4's reading of C3-12 conflicts with A4's.

**Not yet complete for a direction decision [A].** Phase 1 can start, but Gate 1 cannot decide without the following:
- **I-016:** an IEEE Xplore search, C4-17 and N4-03 in full text, and a TSG author-guideline and AI-policy sheet.
- **A10-14:** evidence that regimes actually recur.
- **I-017:** an O5 identifiability pilot.
- **I-014 / I-018:** a validated GFM case.
- A merged bibliography (A9, A10-4).

The NL evidence base is now explicit: "CMS reduces forgetting" is weak-to-moderate in language tasks and untested for grids (A6 arXiv results). It should therefore be stated in every direction as **[H]**, not as motivation-by-fact.

**I-013: evidence on each side (not decided here; Gate 1 decides).**

| | For | Against |
|---|---|---|
| **RD D2 ≈ A4 O1** (multi-rate continual GFM inertia/damping) | SI title and topics 7/12 fit best (A2; A4 §5 SI-fit 5). Physically clean time-scale-separation story; learning slower than 0.1–10 s modes (A1 §4 C). ANDES models exist and insert correctly (E-A1-2). Kundur `AndesEnv` is CPU-feasible (A8 R1). | Close-work density: C4-17, N4-01–N4-03, N4-05, N4-06 all abstract-verified (A10 V1–V5). A4 novelty score is 2, and RD's novelty sentence is falsified (A10). The evidence bar is high: HIL/real-time wording appears in 18/100 GFM abstracts against 2/100 RL abstracts (A7 §2.2, crude regex). We have no HIL (I-009). No validated GFM case; REGF2 default unstable; about 10× compute at a 1 ms step (I-018); IEEE-39 `AndesEnv` crash (I-014). |
| **A4 O5 + O2** (multi-rate continual Volt/VAR, exploration-free; CL protocol) | Higher A4 score (3.95 vs 3.35), robust to A4's own sensitivity test. QS Volt/VAR on IEEE-33/123 is an accepted TSG evaluation form (A7 R-E3). Fast solves (0.06–0.42 ms in OpenDSS) allow many regime sequences. Answers the N4-15 exploration objection. No Volt/VAR CL work found (A4 §4.2; OpenAlex/arXiv only). | **Identifiability** without exploration is unanalysed (I-017; A7 gate0 point 4). **Recall:** plain CMS averages and does not retrieve, so a keyed or regime-indexed mechanism is needed (A6), and a configuration lookup or multi-forgetting-factor RLS may match it (A4's own risk). "Recurring" topologies may be synthetic (A10-14). Weaker SI-title fit (not grid-forming), which matters less now that the venue is TSG (D-004). The combination score is generous (A10). Coverage gap: no Xplore search. |
| **Shared** | Both make multi-forgetting-factor RLS/Kalman a mandatory baseline. Both use O2 as the evaluation backbone. Both rest on the same untested NL hypothesis [H]. | Neither yet states the falsifiable NL-specific ingredient (per-level retention across revisits plus meta-learned priors) and the ablation that isolates it (A10-7). |

**[A] What would discriminate the two:**
- the C4-17 and N4-03 full texts (decisive for O1);
- an O5 identifiability pilot plus a recurrence data source (decisive for O5);
- the user's HIL answer (OQ-1).

## 4. Missing critical information for Phase 0

1. **TSG venue sheet** (A10-1, I-016): scope, page and over-length rules, AI and data policy, and the JCR quartile confirmed by the user. I-003 still cites MDPI.
2. **IEEE Xplore coverage and C4-17/N4-03 full texts** (I-016). Until these exist, every gap must be worded as "not found in OpenAlex/arXiv".
3. **The time-scale band table** (my §1.2) still has UNVERIFIED ranges. A Phase 1 time-scale figure needs cited bands (A9).
4. **A recurrence dataset or a declared synthetic protocol** (A10-14), and the OPSD/ENTSO-E terms of use (A7).

None of these is wrong information. Each is a missing precondition.

## 5. Verdict: **PASS WITH ERRATA**

**Reasons:**
- The package is correct on every primary-source point I re-checked or that was independently re-checked.
- The errors found (my guard E-A1-1, my GFM insertion E-A1-2, and A6/RD items) are bounded and corrected above or in their owners' reviews.
- Nothing would mislead Phase 1 if errata E-A1-1 to E-A1-6 are carried and I-016, I-017, I-014 and I-018 are treated as preconditions of the Gate-1 direction decision.

I-013 remains open by design.

## What I could not do

- I did not re-check A7's IEEE-39 or Kundur GFM runs, the REGF2 eigenvalues, or the arXiv CL figures.
- I did not access IEEE Xplore, TSG guidelines, or JCR.
