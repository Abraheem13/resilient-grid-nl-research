# A6 — Gate 0 Review

| Field | Value |
|---|---|
| Reviewer | AGENT 6 (AI/ML Architecture and Methodology Scientist) |
| Date | 2026-12-17 |
| Verdict | **PASS WITH ERRATA** |

Labels: **[F]** fact from a primary source, **[CHECKED]** re-checked by me in this review, **[A]** my analysis.

## 1. Scope reviewed

- **Reports.** I read these sections:
  - A1 §1.1, §2 (all 21 items) and §4 (items L, M, Q);
  - A5 §0, its notation and errata tables (E9, E18), and §2.2.7;
  - RD §4.1–4.4;
  - A4 opportunity table O1–O7 (O5 in full) and the constraints table;
  - ISSUE_TRACKER I-004, I-012 and I-013.
- **Primary sources re-checked by me.**
  - NeurIPS PDF p. 9, rendered at 500 dpi: the C^(ℓ) definition.
  - NeurIPS PDF p. 32, rendered at 300 dpi: Eqs. 57–58.
  - A finite-difference and iteration check of Newton–Schulz. The script is `/tmp/claude-0/s/127954732872/scratchpad/g0py/ns.py`. It uses a random 4×6 matrix g scaled to spectral norm 1/1.1, with numpy.

## 2. Responses to criticisms of my report (A6_reference_paper_technical.md)

| # | Criticism | Response | Evidence |
|---|---|---|---|
| R1 | A1 §2 item 2: A6 misread the C^(ℓ) definition and wrongly says arXiv fixed it. | **ACCEPT.** | [CHECKED] At 500 dpi, p. 9 prints C^(ℓ) := max_t C^(t) / f_ℓ. The superscript inside the max is (t), not (ℓ). The arXiv version's max_i C^(i)/f_ℓ only renames t → i; it is not a fix. |
| R2 | A1 §2 item 3: A6's Newton–Schulz factor is wrong; A5 is right. | **ACCEPT**, with one precision added below. | [CHECKED] The finite-difference gradient of ‖OᵀO − I‖²_F equals 4O(OᵀO − I), with max error 3.8e-10. **Printed Eq. 58** reads O_{i+1} = O_i − ζ(O_i − g_t + 2O_i(O_iᵀO_i − I)), seen in the p. 32 image. That is GD on ½‖O − g‖² + ½‖OᵀO − I‖², as A5 E18 says. At ζ = 1/4 it equals cubic Newton–Schulz at step 1 only. After 6 steps its iterates differ from Newton–Schulz by up to 0.14, and its singular values stall at about 0.8–0.98 instead of reaching 1 (bounded, not blowing up). **Precision:** pure GD on Eq. 57 as written (no proximity term), with ζ = 1/8, reproduces cubic Newton–Schulz at *every* step (difference 3e-16 after 6 steps). The paper's error is therefore the extra (O − g) term and the factor 2. The idea "Newton–Schulz is GD on ‖OᵀO − I‖²" is itself correct. A5's summary phrase "iterates then diverge" applies to the printed (58) only, and A5's E18 table already notes "1/8 for true (57)". |
| R3 | A1 §2 item 4: Eq. 31's C+1 terms is substantive, not cosmetic. | **ACCEPT.** | A literal implementation double-counts the boundary tokens. |
| R4 | A1 §2 item 1: errata counts are inconsistent; A5 alone finds the double kkᵀ shrinkage in Eqs. 71/77. | **ACCEPT.** I missed the double shrinkage. A merged A5 ∪ A6 errata table belongs to Phase 3 (I-004). | [A] For a linear memory, Eq. 71 with the L2 loss gives M(αI − ηkkᵀ) − η(Mk − v̂)kᵀ = M(αI − 2ηkkᵀ) + ηv̂kᵀ. The eigenvalue along a unit k is α − 2η. This agrees with A5. |

**Corrected statements (errata to my report; the original file is not edited):**

- **§4g gap 1, §1.3 CMS row, and §7.10 E8** should read: "The CR defines C^(ℓ) := max_t C^(t)/f_ℓ. The definition is implicit, because the maximum includes ℓ itself. It reuses the time index t as a level index. It is unit-consistent only if f_ℓ is a *relative* frequency, i.e. f_ℓ = C_max/C^(ℓ). The arXiv version renames t → i and does not fix it." Severity: S.
- **§4e Muon row** should read: "One GD step of size ζ on ‖OᵀO − I‖²_F from O_0 = g gives (1+4ζ)g − 4ζ ggᵀg. This is the cubic Newton–Schulz step at ζ = 1/8, and repeated pure GD steps reproduce Newton–Schulz exactly. The printed Eq. 58 is instead GD on ½‖O − g‖² + ½‖OᵀO − I‖². It matches Newton–Schulz only at step 1 (ζ = 1/4), and it does not converge to an orthogonal matrix."
- **§7.10 E15 severity** changes from C to S (claim-level). **E9 severity** changes from C to S.
- **Add E28:** double kkᵀ shrinkage in Eqs. 71/77/81 (credit A5).
- No other criticism of A6 was found. I searched A4, A5, RD, A3, A7, A8 and A2 for "A6". RD I1 asks A6/A5 to confirm the checklist issues against arXiv. My report §1.3, §7.4 and §11 already does this: the arXiv text I read has no seeds, error bars or code link.

## 3. Independent assessment of other reports (architecture and methodology content)

| Report | Point | Assessment |
|---|---|---|
| **A5** | Equation audit and ≻/=_f analysis | **Sound.** I independently agree on (7)–(8), (10), (22), (27)–(29), (31), (36)–(38), (58), the (73)/(74)/(77) causality error, (76), non-transitivity of =_f, and the non-uniqueness of levels. One nuance: the summary bullet on (58) should say "printed (58)" (see R2). A5's arXiv spot-check claims (that (7)/(8)/(10) and the order of (22) are fixed in arXiv) were not re-verified by me. |
| **A1** | §2 items 1–7 and §1.1 | **Correct** on every item I checked: items 2, 3, 4 and 7 against the primary sources; item 5 against my §6.3. The §1.1 stability notes (η ≤ (1+α)/2 for a unit key; implicit DGD non-expansive) are consistent with R4. |
| **RD** | §4.1 stability remark | **Incomplete, not wrong.** The eigenvalue α − η‖k‖² describes the decay factor alone. With the L2-loss gradient included, as in Eq. 71, the effective eigenvalue along k is α − 2η‖k‖². Self-generated targets add feedback on top. RD's guard is therefore necessary but not sufficient (agrees with A1 item 7). |
| **RD** | §4.3 edge-compute row ("cost ∝ 1/f", App. C) | **Unsupported.** Under Def. 2, the update cost grows with the frequency, not 1/f. The App. C bound is underived, and its "/5" is unexplained (A5 E25; my E24). Real-time feasibility is bound by the **worst-case tick**, when all levels update together at the least common multiple of the chunk sizes, and by per-stream weight copies (my §7.6). This must be quantified by A8, not cited from App. C. |
| **RD** | §4.2 Table 1 summary | Misses Samba > HOPE on BoolQ at 1.3B (A1 item 5). It also does not mention that the baselines are copied and that the numbers differ between versions (my §6.5 and §6.9). Any manuscript statement about NL performance should use my §6.3/§6.9 and name the version. |
| **A4** | O5 and O1: "slow levels consolidate configuration-specific knowledge so a recurring topology is recalled" | **[A] Architectural gap.** The CMS update rule (Eq. 31, a zero-order-hold accumulated-gradient update) has no addressing mechanism. A slow level stores an *average* over the configurations it has seen, not a per-configuration memory. "Recall instead of re-learn" needs either a keyed associative memory (keys = configuration/regime features, in the sense of Def. 1) or explicit indexing. Otherwise A4's own "configuration-indexed bank" baseline is expected to dominate. H5 should state which retrieval mechanism provides recall. |
| **A4** | O7 (physics residual as the inner objective; from my §8.1) | **Acceptable as a hypothesis, with an identifiability caveat.** A power-balance residual can be zero for many parameter values. It constrains model/estimator parameters, not control-policy parameters. The scope should be limited to estimators and surrogates unless a policy-level signal is defined. |
| **A4, A1 §4 L** | Mandatory multi-forgetting-factor RLS/Kalman baseline | **Endorsed.** It is the classical counterpart of CMS plus the delta rule (my §8.1/§8.3). |

## 4. Missing critical information for Phase 0

None of it is critical. The non-blocking gaps are:

- The arXiv long version has not been read cover-to-cover by anyone. Its §2, §4.1–4.3, §5–6 and its figures are unread.
- The OpenReview reviews are unavailable: `api2.openreview.net` is blocked by the proxy.
- The merged A5 ∪ A6 errata table is deferred to Phase 3 (I-004).
- No one has specified the minimal *correct* learner abstraction that the project will use (corrected CMS, implicit delta rule, keyed slow memory). This should be a Phase 1 output.

## 5. Verdict: **PASS WITH ERRATA**

My report's two errors (R1, R2) and the two severity changes are confined to equation commentary. They do not affect any recommendation: the project already plans to re-derive every equation (I-004) and to drop Muon/Newton–Schulz. The architecture and methodology content in A1, A4, A5 and RD is adequate for Phase 1, provided two errata are carried:

1. RD's stability condition must include the L2-gradient shrinkage and the effect of self-generated targets.
2. "Recall of recurring regimes" (A4 O5 and O1) needs an explicit retrieval mechanism, because a plain CMS cannot provide it.
