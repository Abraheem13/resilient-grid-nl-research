# A5 — Gate 1 review (Mathematical and Theoretical Researcher)

| Field | Value |
|---|---|
| Agent | A5, Mathematical and Theoretical Researcher |
| Date | 2026-12-18 |
| Subject | Gate 1 packet (`A1_gate1_packet.md`), direction C-AC; I-021, I-026, I-027; RD, A7 and A10 points addressed to A5 |
| Status | **COMPLETE.** The checks are numerical, on `case33bw` AC sensitivities (pandapower 3.5.6). Proof sketches are marked. |
| Code | Pilot code (evidence only), preserved by orchestrator at `AGENT_REPORTS/phase1/pilot_code/a5g1/` (`regimes.py`, `cqlf.py`, `checks2.py`) |

**Tags.** [MEASURED] is script output. [DERIVED] is my derivation, checked numerically where marked "num.". [ANALYSIS] is reasoned but not proved. [CONJECTURE] is unproved.

---

## 1. Scope

**What I read:**
- the Phase 0 and Phase 1 briefs and `GATE1_INSTRUCTIONS.md`;
- the packet's use of A5 material (§0, §1.3–1.4, §2, §3, §4.1, §6 D2–D3);
- A4 §2–§4 (the K0/K3 rows and thresholds);
- ISSUE_TRACKER I-020 to I-027;
- the R&D Director's recommendation (R4), the A10 review (M1, M2, M3, m2) and the A7 review (the redirect targets).

**What I re-checked:**
- every A5 number the packet quotes, against my Phase 1 tables (all correct: −2.273 against 0.570, 432–551 %, δ* = 4.6, 20 and 44 %, r < 22 % and 31 %, IV error 16 % and 8.2 % at 24 h, spectral radius 1.92);
- new AC computations: 6 topologies (base, four single tie swaps T1–T4, and the loss-optimal reconfiguration T5) × 4 operating points (load ×1.0, ×0.75, ×0.5, and ×0.3 with 0.6 MW PV per inverter). Each gives the 6×6 inverter-block dV/dQ by finite differences. All distances below are in the **spectral norm, relative to ‖X_LDF‖₂ = 1.014**.

## 2. Assessment of C-AC (mathematical view)

**Defensible: yes.** The certificate is sound, and K0 is measurable against ground truth.

**Feasible: yes.** CPU only.

**In TSG scope: yes.**

**Novel in its mathematics: no.**
- Thm C-2 is a robustness radius for regularised feedback optimisation (FO).
- Colombino, Simpson-Porco and Bernstein 2019 (arXiv 1905.07363) give tractable monotone-operator / robust-control tests for robust convergence of FO under model uncertainty.
- Chan et al. 2025 (arXiv 2503.24151) handle sensitivity mismatch through regularisation over uncertainty sets, on a distribution grid.
- Both were VERIFIED via the arXiv API, **abstract only**. **I agree with A10 M1:** C-2 is a tool to cite, not a contribution.
- The possible small deltas are listed in §3.1 below. They are weight-independence through architectural projection, plus a hull (vertex-pair) version. Neither is novel until those full texts are read.

**More than incremental?** Only if K2 shows memory value on *directional* regimes whose labels the operator cannot observe (§3.2). On scale-type regimes the certified controller makes memory worthless by construction.

## 3. Checks, errors and responses

### 3.1 Theorem C-2: the packet's use, and corrections

1. **[DERIVED, num.] Closed form of the margin.** For ρ ≥ σ_min², δ*(ρ) = min_s(s + ρ/s) = **2√ρ**, independent of X.
   - This removes a gap in my statement of C-2: the singular-value range must hold over the whole ball, but with the closed form that range does not matter.
   - All quoted margins equal 2√ρ/‖X‖₂.
2. **[DERIVED, num.] The factor of 2 (A1 D3, I-027): ACCEPTED, and it is tight.**
   - For X and X̂ both in B(X₀, r), the exact worst case is λ_min(sym X̂ᵀX) + ρ = ρ + σ_min(X₀)²/2 − r².
   - The worst case is attained by rank-1 perturbations; the construction matches the formula to 5 decimals.
   - So **r\* = √(ρ + σ_min²/2)**, which is 10.4 % of ‖X‖₂ at ρ = 0.01, 22.3 % at ρ = 0.05 and 31.4 % at ρ = 0.1.
   - **A4's statement "20 % > 8.8 %" fails at ρ = 0.01 when X₀ is LinDistFlow:**
     - the AC truth at full load is already 15.7 % from LinDistFlow;
     - with an AC-centred X₀ the load-only set (load ×0.5–1.0) has Chebyshev radius 4.4 % and fits;
     - with PV and light load included, the radius is 9.8 %, which only just fits.
3. **The packet's errors and omissions on C-2:**
   - **(a)** §1.3 row 4 says "sensitivity errors cost optimality, not stability". That is true **only under (B2) and r < r\***. Add the qualifier.
   - **(b)** The norm of the projection ball is unstated. It must be spectral. A Frobenius ball is valid but conservative by up to √6.
   - **(c)** "Keyed balls break (B2) when retrieval is wrong" (§1.4, §6) is too pessimistic. See item 4.
4. **[DERIVED, num.] A hull (vertex-pair) certificate.**
   - sym(X̂ᵀX) is bilinear in (X̂, X). So the C-2 condition holds on conv{S_i} × conv{S_i} **iff it holds on all vertex pairs** (S_i, S_j).
   - Here S_i are the AC sensitivities of the declared regimes. Projecting the learner output onto conv{S_i} is a QP and non-expansive.
   - On the 24 regime conditions:
     - the ball needs ρ ≈ 0.28 (Chebyshev radius 51.9 %);
     - the vertex test needs only **ρ > 0.052**. At ρ = 0.05 six of the 576 pairs fail, all T3↔T5 at heavy load.
     - 20,000 random interior pairs never fell below the vertex minimum.
   - **Consequence:** at ρ ≈ 0.06, a *wrong retrieval among declared regimes is stability-safe*. The RD's supervisory fallback is then optional for stability.
   - **The price:** (B2) becomes "the truth lies in the hull of AC-modelled regimes", so the regime set must be modelled in advance.
   - No common quadratic Lyapunov function, even non-diagonal, improves on the Euclidean one at ρ = 0.05 (LMI; μ = −0.0016 in both cases).

### 3.2 I-026, the certificate–memory window: re-derived

**A1's window of 8–13 % rests on the wrong geometry.**
- The upper bound d ≤ r − 8.8 % assumes X₀ sits at one regime's end. With a centred X₀ the bound is roughly d ≲ 2r\* − D_load ≈ 35 % at ρ = 0.05.
- The correct test is set-based, not arithmetic: Chebyshev radius < r\*, or the vertex-pair test (§3.1 item 4).
- The window also mixes norms (Frobenius IV error against spectral distances). I did not re-run the IV error in the spectral norm (condition C2).

**The RD's scale-versus-direction point (R4): CONFIRMED numerically, but it does not help the paper.**
- For a scale c, the tolerance on the directional part is min_s(cs + ρ/s) = 2√(cρ). This agrees with the RD's lemma.
- Load/PV regimes (same topology) are **87 % scale**: median distance 8.1 %, directional residual 1.1 %, c from 0.83 to 1.20. They are harmless to the certificate.
- Topology regimes are **83 % directional**: median 57 %, residual 41 %.

**Memory value, measured statically (excess cost of the OFO fixed point when using another regime's X̂, as a fraction of the achievable cost reduction, ρ = 0.05, 400 random voltage deviations):**

| Regimes | Median | p90 |
|---|---|---|
| Same topology | 0.0 % | 0.2 % |
| Other topology | 20 % | 163 % (worse than no control) |

**This confirms A10 M2 independently:** at ρ = 0.05 the certified controller ignores scale-type estimate errors.

**Net verdict on I-026:**
- *Stability side:* softer than A1 states. The hull certificate tolerates retrieval errors.
- *Value side:* harder. Only directional regimes are worth remembering, and on `case33bw` those are topology regimes, which are normally SCADA-known (A10; A7's SimBench data agree).
- **The NL claim therefore survives only on directional regimes with unobservable labels** (the RD's rule).

### 3.3 I-027 / I-020: "3–10 % error" — ACCEPTED

- Table P1 gives 2.9–9.9 % at natural-variation scale s ≤ 1, 13.2–31.6 % at s = 4, and 23–28 % at σ_n = 2·10⁻³.
- I-020 should read: "3–10 % at s ≤ 1 and σ_n = 5·10⁻⁴; 13–32 % at s = 4; about 23 % at σ_n = 2·10⁻³ (LinDistFlow pilot, relative Frobenius, 5×5 excited block)".

### 3.4 I-021: does the joint implicit multi-level update have a provable path?

**Yes for two variants. The general case is still open.**

**(i) [DERIVED, num.] Common per-tick retention b on all levels, plus the joint implicit update.**
- The sum s = Σθ^ℓ follows s⁺ = b(I − η′_A κκᵀ)s, with norm ≤ b.
- Each level is driven by at most b‖s‖.
- This gives **‖Θ_t‖ ≤ bᵗ(1 + Kt)‖Θ₀‖**, for any keys, step sizes and firing pattern, without PE. Over 300 random runs the observed ratio stayed ≤ 0.48 of the bound.
- The cost: the levels differ only in period and step size, not in forgetting.

**(ii) [ANALYSIS] Cascade variant.** Level ℓ fits the residual of the slower levels only.
- The system is triangular, each level is an implicit contraction with modulus β_ℓ, so the cascade is ISS. This is a 1-page proof.
- It is closer to multi-forgetting-factor RLS (MFF-RLS), so it is less NL-specific.

**(iii) Heterogeneous retention with the joint update: still [CONJECTURE K3-L].**
- No fixed quadratic norm can be non-expansive per tick. Scalar example, K = 2: the norm grows ×1.25 in one step.
- The routes are a hyperperiod joint-spectral-radius bound, or a computational LMI certificate over the compact key set for a fixed design.

**Agreed with A1:** K3-L is not needed for closed-loop stability, which the projection carries.

### 3.5 A7's redirect targets: can they be certified?

Weight-independence survives for each target **as long as the learner output enters additively or as an initial condition, never as a gain**.

| Target | Certifiable? | Mechanism and caveat |
|---|---|---|
| Feedforward of a predicted disturbance increment Δâ (projected onto a bounded set U) | **Yes** [DERIVED] | It enters the gradient step additively. The iteration matrix is unchanged, so contraction is unchanged and the bound is ISS in ‖Δâ‖. The fixed point is unbiased if Δâ → 0 within a regime. |
| q\* warm start / reset at regime entry (projected onto Q) | **Yes, trivially** | It is a state reset. Contraction is uniform and Q is bounded. Its value is small: OFO converges within minutes in the dominant directions (RD). |
| Memory of a(t) used *instead of* measured V (predictive, open loop) | Stability yes, robustness no | The loop then relies on X̂ᵀX̂ ⪰ 0 and loses feedback. Keep measured-V feedback and add the memory only as feedforward. Note that â = V − X̂q inherits the sensitivity error. |

## 4. Conditions before Phase 2/3

1. **C1 — Regime audit.** Use AC truth, spectral norm and a scale/direction split.
   - Pass if at least 2 regimes with **unobservable labels** have a directional distance above the memory error, the vertex-pair condition holds at ρ ≤ 0.1, **and** the static excess cost of the wrong or absent memory is at least δ.
   - Otherwise redirect: to feedforward memory (§3.5), or to C-O2.
2. **C2 — K0 on the AC plant in the spectral norm.** Full 6×6 block, σ_n ≥ 2·10⁻³, error of the pooled multi-visit memory (A10 m2).
3. **C3 — Restate C-2 and position it as a tool.** Use the closed form 2√ρ, the tight r\*, the hull variant and the projection norm. Position it against Colombino 2019 and Chan 2025; no theory claim before their full texts are read.
4. **C4 — Choose a provable learner variant by default** (§3.4 (i) or (ii)). Report the heterogeneous joint update under K3-L as a conjecture. Not blocking.
5. **Thresholds.** I ratify K0 caps only in the spectral norm and relative to the regime distance, not as absolute caps. The 50 % K3 cap does not apply to C-AC.

## 5. Verdict

**APPROVE WITH CONDITIONS** (C1–C3 blocking). I approve it as a kill-test programme, consistent with A10, with C-O2 as the pre-registered fallback.
- **Certificate:** mathematically sound, and it can be extended to tolerate retrieval errors.
- **Mathematical novelty:** low.
- **Memory value:** survives only for directional, label-unobservable regimes.

## Issues identified

| ID | Severity | Issue |
|---|---|---|
| A5-G1-1 | Major | Memory has no static value on scale-type (load/PV) regimes at ρ = 0.05: 0.0 % median excess cost. Only directional (topology-type) regimes matter, and those are usually operator-known. |
| A5-G1-2 | Major | I-026 is mis-specified. Replace A1's arithmetic window with the set-based / vertex-pair test. The stability side is then softer (ρ > 0.052 covers 6 topologies × 4 loads). |
| A5-G1-3 | Minor | C-2 corrections: margin = 2√ρ; tight two-point radius r\* = √(ρ + σ_min²/2); state the projection norm; qualify the packet's §1.3 row 4. |
| A5-G1-4 | Minor | I-027 D2 and D3 accepted. A4's ρ = 0.01 claim fails when X₀ is LinDistFlow. |

## What I could not do

- I did not re-run the IV estimator on the AC plant or in the spectral norm (C2).
- My memory-value check is static, with isotropic voltage deviations; it is not closed-loop J_rev.
- I did not read the full texts of Colombino 2019 and Chan 2025, only their abstracts.
- I have no general proof of K3-L.

## Sources consulted

| Source | Status |
|---|---|
| Colombino, Simpson-Porco, Bernstein, "Towards robustness guarantees for feedback-based optimization", arXiv 1905.07363 | VERIFIED (arXiv API, title and abstract) |
| Chan et al., "Robust Feedback Optimization with Model Uncertainty: A Regularization Approach", arXiv 2503.24151 | VERIFIED (arXiv API, title and abstract) |
| Project files: briefs, packet, A4, A5 (Phase 1), ISSUE_TRACKER, RD/A7/A10 Gate 1 reviews; pandapower `case33bw` | Internal / software |
