# A3 — OFO-robustness positioning: required full readings (FR R6), Phase 3 wave 3

| Field | Value |
|---|---|
| Agent | A3, Literature and Citation Intelligence Scientist |
| Date | 2026-12-19 (started); 2026-12-22 (finished, after a usage-limit pause) |
| Task | FR interim ruling R6 (D-013): read Picallo et al. 2022 and Ortmann et al. 2020 in full; state their exact assumptions on sensitivity error; compare with Prop. CERT; give the text for the four positioning places. Prompt: `AGENT_REPORTS/_prompts/2026-12-19_phase3_wave3.md`, section A3. |
| Status | **COMPLETE.** Both papers read in full (arXiv LaTeX sources, all sections, appendix, and the figures). Positioning text is ready, with marked slots for values A5 is still producing (I-037). |
| Pilot folder | `/tmp/claude-0/s/127954732872/scratchpad/a3p3w3/` (`dl/` downloaded sources, kept apart from scripts; `code/ortmann_check.py`; `ortmann_check.log`; `cr_*.json` Crossref records; `arxiv_meta.xml`) |
| Other output | `AGENT_REPORTS/phase3/A3_wave3_additions.csv` (2 new rows, same columns as the master CSV) |

**Tags.** [READ]: read in the full text in this session. [READ-FIG]: read off a figure in the full text; approximate (±0.05 on the axis). [VERIFIED]: checked against Crossref and the arXiv API in this session. [MEASURED]: my own arithmetic, with script and log. [ANALYSIS]: my reasoning. [ABSTRACT]: abstract-level only. [SLOT-A5]: a value A5 is still producing; no number is invented here.

---

## 0. Bottom line

1. **Both texts were read in full.** I read the arXiv versions, because the publisher host was refused by this session's network:
   - **Picallo 2022:** arXiv 2110.00954 **v5** (2022-05-16). This version carries the EPSR journal reference.
   - **Ortmann 2020:** arXiv 1910.03384 **v5** (2022-07-21). This version carries the EPSR banner.
   - Both are the authors' post-acceptance versions. I did not compare them line by line with the publisher PDFs (§1).
2. **Picallo 2022 gives a stochastic, ISS-type guarantee. It is not a mismatch-radius certificate.**
   - Contraction is assumed for the operator built with the **true** sensitivity H_t. The estimation error enters only as an additive term α·L_h·‖h_t − ĥ_t‖.
   - The convergence of the estimate needs four things: a random-walk model of the sensitivity, a linear-Gaussian measurement model, bounded noise covariances, and persistent excitation (dither).
   - Nothing bounds how wrong the estimate may be before the loop stops contracting. Their own constant-H₀ run with a perturbed admittance oscillates at the common step size (their Fig. 6).
   - **Our Prop. CERT conditions on the opposite object.** It requires contraction of the loop built with the *estimate*, for every (truth, estimate) pair in the declared hull. A learner's output therefore cannot destabilise the loop. Picallo's does not, and needs no such hull.
3. **Ortmann 2020 gives no theoretical guarantee at all.** The paper says the robustness analysis "remains an open question".
   - It is a 21-min hardware experiment: 3 DERs, a 10-s period, one overvoltage scenario.
   - The crude model ("all entries of X = 1") worked after the gain was cut 10× (α 100 → 10). The cost was within 12 % of the optimum.
   - My arithmetic [MEASURED] shows why it worked. Only one voltage constraint was active, and on it the crude model has the right sign. With all three constraints active, the crude model's monotonicity matrix is **indefinite** (eigenvalue −0.023). So the crude model would not pass a full-matrix test like ours.
   - **Ortmann is experimental precedent for "approximate sensitivity suffices", not a theorem.**
4. **Reconciling Picallo's gain with our null.** Their gain over constant-sensitivity OFO comes from five differences from our design:
   - a much worse nominal: the zero-injection linearisation, plus up to 20 % line-admittance error;
   - a high-gain penalty: ρ = 100 outside [0.94, 1.06] p.u.;
   - active-power and tap inputs (n_u = 25);
   - 1-s tracking of 1-s load data with noise-free voltage measurements;
   - and, in the perturbed case, an **instability** of the uncertified constant-sensitivity loop, not a cost gap.

   Our design removes each of these on purpose: an AC annual-mean X₀ (R3), a ridge-regularised tracking cost, q-only control, a 1-min period with σ_n = 2·10⁻³, and a certified hull. So the two results are consistent (§5).
5. **Four positioning texts are drafted** (§6), ready for A1/A9 and the manuscript: Introduction, Related Work, Methods (Prop. CERT) and Discussion "Why the null". Picallo's convergence result is "certified convergence in expectation under a stochastic sensitivity model". It must be cited as such, and never "first".
6. **CSV:** Ortmann 2020 and Hauswirth 2024 were added (`A3_wave3_additions.csv`, both VERIFIED), as FR R6 requires.
   - **Erratum:** Ortmann's arXiv banner says "vol. 189, December **2021**". Crossref says vol. 189, issued **2020-12**. Cite 2020.

---

## 1. What was read, and which version [VERIFIED]

| Item | Version read | How obtained | Publisher version | Metadata check |
|---|---|---|---|---|
| Picallo, Ortmann, Bolognani, Dörfler, "Adaptive real-time grid operation via Online Feedback Optimization with sensitivity estimation", EPSR 212 (2022) 108405, 10.1016/j.epsr.2022.108405 | **arXiv 2110.00954v5** (updated 2022-05-16; `sensiestim_v3.tex`, PSCC-2022 template). Read in full: all sections, Prop. 1, appendix proof, 6 figures. The disabled (`\iffalse`) alternative proof was also read; it is not part of the paper. | `arxiv.org/e-print/2110.00954` | Gold OA, CC-BY (Crossref licence; OpenAlex "publishedVersion" OA). **Not read:** `doi.org` → `linkinghub.elsevier.com` was refused by this session's proxy (HTTP 403). | Crossref: title, 4 authors, vol. 212, art. 108405, issued 2022-11. arXiv: journal_ref "EPSR 2022 212, 108405", arxiv:doi matches. |
| Ortmann, Hauswirth, Caduff, Dörfler, Bolognani, "Experimental validation of feedback optimization in power distribution grids", EPSR 189 (2020) 106782, 10.1016/j.epsr.2020.106782 | **arXiv 1910.03384v5** (updated 2022-07-21; `main.tex`, identical to the copy in the source's `arXiv 21.07.2022/` folder, checked with `cmp`). Read in full: all sections, the matrices X and M, and the figure captions. | `arxiv.org/e-print/1910.03384` | Not OA at the publisher (OpenAlex: green OA via arXiv only). Not attempted after the Elsevier host was refused. | Crossref: title, 5 authors, vol. 189, art. 106782, issued 2020-12. arXiv: arxiv:doi matches. |
| Hauswirth, He, Bolognani, Hug, Dörfler, "Optimization algorithms as robust feedback controllers", ARC 57 (2024) 100941 | **Metadata only [ABSTRACT]**, not read in full (not required by R6) | — | CC-BY per Crossref | Crossref and arXiv 2103.11329v2 match |

D-006 caveat: this does not apply here. Both R6 papers were read in full.

---

## 2. Picallo et al. 2022 — what it assumes and what it shows [READ]

### 2.1 Set-up
- **Controller:** projected-gradient OFO, u_{t+1} = Π_{U_t}[u_t − α(∇f(u_t) + Ĥ_tᵀ∇g(y_t)) + ω_{u,t}].
  - The dither ω_u is a bounded, zero-mean, i.i.d. truncated Gaussian, σ_u = 10⁻⁴ p.u.
- **Estimator:** a Kalman-filter form of RLS on h = vec(H).
  - Process model: h_t = h_{t−1} + ω_p, with Σ_p = Σ_{p1} + Σ_{p2}‖Δu‖².
  - Measurement model: Δy_{t−1} = H_{t−1}Δu_{t−1} + ω_m, with Σ_m = Σ_{m1} + Σ_{m2}‖Δu‖² + Σ_{m3}‖Δu‖⁴.
  - In the simulation Σ_{p1} = Σ_{m1} = Σ_{m2} = 0, so only Σ_{p2} and Σ_{m3} are positive.
- **Case study:**
  - Feeder: 3-phase unbalanced IEEE-123.
  - Inputs (n_u = 25): 2 PV + 2 wind units with p and q on all three phases (24 inputs), plus the slack-bus voltage (tap).
  - Outputs: all non-slack phase voltages.
  - Loads: 1-s ECO household data. Generation: 1-min PV and 2-min wind data.
  - Timing: 1-s control rate over 1 h (15:00–16:00).
- **Cost:**
  - f(u) = ½‖u − u_ref‖², with u_ref = maximum available p (so it penalises curtailment), q = 0, and slack voltage = 1 p.u.;
  - g(y) = (ρ/2)·‖max(band violation, 0)‖² with **ρ = 100** outside **[0.94, 1.06] p.u.**
  - So g is zero inside the band. It is a high-gain penalty, not a tracking cost.
- **Nominal:** Ĥ₀ = H₀ = ∇_u h at the **zero-injection point** (u, d) = (0, 0).
  - Case 1 uses the true admittance.
  - Case 2 uses an admittance with **up to 20 % error** on marked lines.
- **Measurement noise:** none is stated for the voltage measurements in the simulation section. Σ_{m1} (disturbance-type noise) is set to 0 with the remark that Δd is negligible at fast sampling.

### 2.2 The exact assumptions under which their guarantee holds (Assumption 1 and Prop. 1)
1. f and g are C¹.
2. **The sensitivity really follows the random walk (Hdyn)** and **satisfies the linear measurement equation (measeq)**, with independent Gaussian ω_p and ω_m.
   - The authors concede the true H_t = ∇_u h(u_t, d_t) is state-dependent. They argue the noises "overapproximate" that dependence.
3. **Bounded covariances:** γI ⪯ Σ_{p,t} ⪯ βI and γI ⪯ Σ_{m,t} ⪯ βI for all t.
4. ‖∇_y g(h(u\*_t, d_t))‖₂ ≤ L_h, a bound at the optimum.
   - The proof uses ‖(Ĥ_t − H_t)ᵀ∇g(y_t)‖ ≤ L_h‖h_t − ĥ_t‖ at the *current* y_t.
   - So in effect it needs the bound along the trajectory. The text supplies this through compactness of U_t and the physical limits [ANALYSIS].
5. **The operator F_t(u) = ∇f(u) + H_tᵀ∇_y g(h(u, d_t)), built with the TRUE sensitivity, is η-strongly monotone and L-Lipschitz.**
6. **Persistent excitation** of Δu: rank[Δu_t … Δu_{t+T}] = n_u for some T. This is supplied by the dither.
7. Step size α < 2η/L², so that ε = √(1 − 2ηα + L²α²) < 1.

**What they conclude** (Prop. 1):
- **Estimator:**
  - ‖E[h_t − ĥ_t]‖² ≤ C₁e^{−C₂t};
  - E‖h_t − ĥ_t‖² = tr Σ_t ≤ C₃ + C₄e^{−C₅t}.
- **Input:** E‖u_t − u\*_t‖ → (σ_u + sup E‖Δu\*‖ + √C₃·α·L_h)/(1 − ε).

The constants C_i are not given numerically.

**What the guarantee does *not* contain** [ANALYSIS]:
- **No admissible size of the sensitivity error.** Stability, i.e. the contraction factor ε, belongs to the true-sensitivity operator. The estimate's error is a bounded additive disturbance.
- **A wrong estimate, including a constant wrong H₀, still satisfies the bound.** The bound merely becomes large.
- **Their Fig. 6 shows how large.** With a perturbed admittance and the common step size, constant-H₀ OFO oscillates with ‖u − u\*‖ ≈ 0.3–0.95 p.u. from about 15:18 [READ-FIG]. The authors call this "diverges".
  - The box U_t keeps it bounded, so this is not a contradiction of Prop. 1. But Prop. 1 cannot exclude it.
- **No projection or containment of Ĥ_t.** The estimate is unconstrained.
- **The guarantee is in expectation**, under the assumed stochastic model of H. It is not deterministic and does not hold for each trajectory.

### 2.3 What they report (results are figures only; there is no table) [READ-FIG]

Approximate readings from the arXiv v5 figures (Fig. 3 = `opterror2grid`, Fig. 4 = `sensierrorgrid5min`, Fig. 5 = `Vviol`, Fig. 6 = `opterrorYnoisygrid`):

| Quantity | True H (u_H) | Estimated Ĥ (u_Ĥ) | Constant H₀ (u_{H₀}) |
|---|---|---|---|
| ‖u − u\*‖ at 15:30, case 1 (Fig. 3) | ≈ 0.04 | ≈ 0.15–0.2 | ≈ 0.25–0.3 |
| ‖u − u\*‖ at 16:00, case 1 (Fig. 3) | ≈ 0.08 | ≈ 0.15 | ≈ 0.43 |
| Number of violating nodes, 5-min moving average, peak (Fig. 5) | ≈ 4 | ≈ 10 | ≈ 20 |
| Relative linearisation error ‖Δy − HΔu‖/‖Δy‖ (Fig. 4) | — | ≈ 0.43–0.70 | ≈ 0.58–0.84 |
| Case 2, perturbed admittance (Fig. 6) | ≈ as case 1 | ≈ as case 1 | same α: sustained oscillation 0.3–0.95; smaller α ("slow"): ≈ 0.25–0.5 |

Points to carry into our text:
- **The learned Ĥ stays a poor linear model.** Its relative error is about 0.4–0.7 (Fig. 4; the text says it "does not converge to 0").
- **The benefit is therefore not "accurate sensitivity".** It is a better-scaled local gain at a nominal that started far from the operating point.
- **Even the true-H loop violates the band** (up to about 4 nodes, Fig. 5). Their g is a penalty, so violation-minutes are not a hard-constraint metric there.

---

## 3. Ortmann et al. 2020 — what it assumes and what it shows [READ]

### 3.1 Set-up
- **Site and feeder:** SYSLAB, DTU Risø. One radial feeder with a vanadium battery (p₃ = 10 kW, cable R₃ = 0.97 Ω vs X₃ = 0.093 Ω), 2 PV units with p = 0 (for repeatability), a 15-kW resistive load and the PCC.
- **DERs and limits:** 3 controllable DERs; PV ±6 kVAr, battery ±8 kVAr.
- **Voltage band:** 0.95–1.05 p.u.
- **Timing:** 10-s actuation period (a hardware limit); 21-min runs.
- **Controller:** **dual-ascent ("integral") FO.**
  - The dual variables update as λ_{min/max} ← [λ + α(band violation)]₊.
  - The reactive power is q = Π_Q[M⁻¹Xᵀ(λ_min − λ_max)], with M = diag(1/6, 1/6, 1/8).
  - There is **no cost on voltage deviation inside the band.** The loop acts only on violated constraints.
  - An anti-windup is used.
- **Model X:** the reduced bus reactance matrix "under no-load conditions and negligible cable resistances", computed from the cable table. The authors note that the feeder is heavily loaded and that the battery cable is resistive, so this model is knowingly mismatched.
- **Benchmarks:** IEEE-1547-type droop (0.95/0.99/1.01/1.05), and an OPF dispatch with full measurements and a nonlinear model.

### 3.2 Assumptions on sensitivity error
- **No formal assumption and no theorem.** Section II: "the approximation error will be compensated by the feedback nature of this scheme. The theoretical analysis of this robustness remains an open question, and is one of the main motivations for the experimental validation."
- **Stability is argued only through the step size**, citing Bertsekas Prop. 1.2.3 for gradient ascent: "stability … is lost if α is chosen too large".
- **Two mismatch tests, both experimental:**
  - (a) the no-load, negligible-R model X at a loaded, resistive operating point, with α = 100;
  - (b) "all entries of X = 1", with **α = 10**.
- **Result:** both drive the voltages into the band. In (b) the cost is "within 12 % of the optimal value".
  - The OPF dispatch, by contrast, keeps a persistent violation because of model mismatch, even with good cable data.

### 3.3 Why the crude model worked [MEASURED, `code/ortmann_check.py` → `ortmann_check.log`]

| Quantity | Value |
|---|---|
| ‖X‖₂, σ_min(X), condition number | 0.3206, 0.01212, 26.4 |
| Raw relative error ‖11ᵀ − X‖₂/‖X‖₂ | 8.37 |
| Best-scaled relative error min_c‖c·11ᵀ − X‖₂/‖X‖₂ | **0.186** (c = 0.106) |
| Loop gain on the active constraint (battery upper limit, row 3): e₃ᵀXM⁻¹X̂ᵀe₃ | 0.326 (model X) vs **2.48** (all ones): ×7.6 |
| α × loop gain | 32.6 (α = 100, model X) vs **24.8** (α = 10, all ones) |
| Eigenvalues of sym(XM⁻¹·11ᵀ), i.e. all three upper constraints active | **−0.023**, 0.000, 6.443 (indefinite) |

[ANALYSIS] What this shows:
- **Only one constraint was active.** On that constraint the crude model had the correct sign (a positive scalar gain), and α was re-tuned by 10×. That kept the effective gain close to the nominal design (24.8 vs 32.6).
- **With more active constraints the crude model would fail** a monotonicity test of the Colombino/CERT type: its symmetric part is indefinite.
- **So the experiment shows robustness to direction-preserving, gain-re-tuned mismatch in a one-constraint regime.** It does not show robustness to arbitrary mismatch.
- The "12 %" is relative to the optimal reactive-power cost. It is **not comparable** to our J_nc-normalised ceilings.

---

## 4. Comparison with our Prop. CERT

Prop. CERT as in A5 §4.1 and FR R6 (status: **I-037 open**; the vertex set, ρ and α are being re-derived by A5):
- Every learner estimate X̂_t is projected onto 𝓗 = co{S_i}, the declared AC sensitivity bank.
- (ρ, α) are certified by the vertex-pair test: max_{i,j}‖I − α(S_iᵀS_j + ρI)‖₂ < 1, with sym(S_iᵀS_j) + ρI ≻ 0, under the premise "truth ∈ 𝓗 (⊕ margin)".

| Aspect | Picallo 2022 | Ortmann 2020 | Prop. CERT (ours) |
|---|---|---|---|
| Kind of result | Theorem: convergence in expectation (estimator) plus an ultimate tracking bound (input) | None. Experiment only. | Deterministic contraction of the closed loop for **every** (truth, estimate) pair in 𝓗 × 𝓗. An applied tool, not new theory. |
| Object required to be contractive / monotone | The operator with the **true** H_t (η, L) | — (α "small enough") | The operator with the **estimate** against every truth: S_iᵀS_j + ρI at every vertex pair (Colombino polytope test) |
| Admissible sensitivity error | Unbounded in the stability sense. It enters only additively, α·L_h·‖h − ĥ‖. | Not stated. Shown for one re-tuned crude model with one active constraint. | Any estimate in 𝓗 (enforced by projection). Truth must lie in 𝓗 ⊕ B(δ_out) [SLOT-A5: δ_out and the vertex set covering the q range, I-035/I-037]. |
| Model of how the truth varies | Random walk plus linear-Gaussian measurement (an overapproximation the authors acknowledge) | — | Truth anywhere in the declared hull at each tick. No stochastic model is needed. |
| Excitation needed for the guarantee | Yes: persistent excitation via dither (σ_u = 10⁻⁴ p.u.) | No | **No.** Stability holds for any learner. The dither a_d = 0.10 (R5) exists only for identifiability (G1). |
| Measurement noise in the evaluation | Not stated for y in the simulation | Real sensors, no state estimation | σ_n = 2·10⁻³ p.u. (declared), with CRN |
| What a bad estimate can do | Large bounded oscillation (their Fig. 6) | Not tested beyond (b) | Can raise cost only. Bounded by Colombino's approximation-error bound ‖ū − u\*‖ ≤ (1/ρ)‖(Π − ∂π)ᵀ∇g‖. Cannot destabilise. |
| Rate | ε = √(1 − 2ηα + L²α²); value not reported | α tuned by hand | Certified worst-case contraction [SLOT-A5: the old value 0.99791/min is superseded by I-037; report the new value, the time constant, and the decay guaranteed within W = 2 h (A10 M-5)] |

**Symbol clash (for A1/A9).** In Picallo, **α is the step size, ε is the contraction factor and ρ = 100 is the penalty weight.** In our notation (A6/A9) α is the OFO step and ρ is the ridge weight. A5's Phase-1 and wave-1 text writes the step as ε.
- When quoting Picallo, write "their penalty weight (ρ = 100 in their notation)".
- Never put their ε next to our step size.

---

## 5. Reconciliation: Picallo's gain vs our null [ANALYSIS]

| Factor | Picallo 2022 | Ours (frozen or ruled) | Effect on the value of estimation |
|---|---|---|---|
| Nominal sensitivity | Zero-injection (no-load) linearisation; case 2 adds ≤ 20 % line-admittance error | X₀ = AC sensitivity, base topology, annual-mean snapshot (R3); bank / Chebyshev centre / library arms | A far-off nominal leaves room for learning. Ours starts near the truth for (i), and the libraries cover (ii)/(iii). |
| Inputs | p, q (3-phase) and slack-voltage tap, n_u = 25 | q only, at 6 inverters | ∂v/∂p and the tap sensitivity vary with loading more than ∂v/∂q |
| Cost | High-gain penalty (ρ = 100) outside [0.94, 1.06]; curtailment term | ½‖V − 1‖² + ½ρ‖q‖² (ridge, Chan-type) | A high gain multiplies the error term α·L_h·‖h − ĥ‖. A ridge with a small tracking gradient keeps the cost second-order in the error (Colombino bound). |
| Time scale | 1-s loop, 1-s load data, 1 h | 1-min loop, 15-min profiles interpolated, W = 2 h | At 1 s the optimum moves within the loop's settling time, so the gain error shows up as tracking error. A slow certified loop averages it out. |
| Identification conditions | Noise-free y stated; tiny dither suffices | σ_n = 2·10⁻³, a_d = 0.10; G1 shows identifiability is the binding limit | Their estimator can learn. Ours is limited by the IV error (A7 G1). |
| Constant-sensitivity comparator | Uncertified: oscillates at the common step in case 2 | B0 and all arms inside the certified 𝓗 with certified (ρ, α) | A large part of their reported gain is a **stability gain** over an uncertified fixed-H₀ loop. Our certificate removes that gain by design. |
| Metric | ‖u − u\*‖ and the count of violating nodes (figures) | Excess J as % of J_nc; violation-minutes as a safety non-inferiority endpoint | Not numerically comparable. Compare direction only. |

**Conclusion.** Our null and Picallo's gain do not conflict. The value of learning Picallo shows is conditional on a poor nominal, a high-gain objective, a fast time scale, clean measurements and an uncertified comparator. The pre-registered design deliberately sets all five the other way, and the G2 ceilings measure what remains.
- **The reconciliation is argued, not tested.** We do not re-run Picallo's case.
- **Recommendation (optional, not required by R6):** one SIL sensitivity row with a zero-injection LinDistFlow nominal for B0 on 33-ii would turn the first row of the table into a measurement. That needs an FR decision and budget, so it is not added here.

---

## 6. Text for the four places named by FR R6

All texts use "stability-certified", "PV-rich" and "SIL". They avoid "first", "novel", "exploration-free", "Safe" and resilience wording (R1, FR §6.2). Citation keys are master-CSV IDs. Slots marked [SLOT-A5] must be filled from A5's post-I-037 outputs before use.

### 6.1 Introduction — paragraph on the gap
> Online feedback optimisation (OFO) is known to tolerate errors in the input–output sensitivity it uses. Robust-convergence tests and approximation-error bounds exist for approximate sensitivities [G1-007 Colombino 2019; G0-058 Colombino 2020], and ridge regularisation is equivalent to a min–max robust formulation [G1-006 Chan 2025]. The sensitivity of the OFO solution to model mismatch has been characterised in closed form and decays with run time [G1-020 Zagorowska & Imsland 2025]. On a real distribution feeder, a Volt/VAR OFO controller with a crude, constant sensitivity met the voltage limits [P3W3-001 Ortmann 2020], and the survey [P3W3-002 Hauswirth 2024] frames optimisation algorithms as robust feedback controllers. Recursive sensitivity estimation inside OFO has also been proposed, with convergence in expectation under a stochastic sensitivity model [G1-024 Picallo 2022]. A null effect of better sensitivity estimates is therefore expected in principle. What is missing is its size. We do not claim that the null exists. We report its **pre-registered, budget-matched quantification** for adaptive sensitivity estimation feeding one fixed, learner-independent, stability-certified Volt/VAR controller, under recurring load/PV regimes and declared topology regimes, with an identifiability gate (G1) and a value-of-information gate (G2) computed before any learner is evaluated. To our knowledge, based on OpenAlex, Crossref, arXiv and Semantic Scholar searches (no IEEE Xplore) and abstract-level comparison for paywalled works, no prior study reports such a gated, budget-matched quantification.

(The last sentence is the FR §6.1-1 template with the D-006 caveat. Picallo 2022 and Ortmann 2020 were read in full, so "abstract-level" applies only to the paywalled works.)

### 6.2 Related Work — new subsection "Robustness of feedback optimisation to sensitivity error"
> **Robustness of feedback optimisation to sensitivity error.** OFO replaces the plant model by measurements, and needs only the input–output sensitivity [G0-012 Hauswirth 2021; P3W3-002 Hauswirth 2024]. Theory on how errors in that sensitivity affect the loop falls into three groups.
>
> **(i) Robust convergence and approximation error.** Colombino et al. [G1-007] give monotonicity-based conditions for robust convergence over polytopic and norm-bounded Jacobian uncertainty. They also give a bound on the distance between the approximate and the exact fixed point, and Colombino et al. [G0-058] treat stability and tracking with LTI plant dynamics. Chan et al. [G1-006] show that ℓ₂-regularised (ridge) FO is a min–max robust FO, including a distribution-grid example with a topology change.
>
> **(ii) Sensitivity of the solution to mismatch.** Zagorowska and Imsland [G1-020] derive the sensitivity of OFO to time-varying model parameters and find that it decreases with run time. He et al. [G1-019 He 2026] analyse how cumulative sensitivity errors shape the closed loop in gray-box FO.
>
> **(iii) Experiments and estimation inside OFO.**
> - Ortmann et al. [P3W3-001] validated Volt/VAR OFO on a real feeder. A no-load reactance model, and even a model with all entries equal to one (with a 10× lower gain), drove the voltages into the band, while a model-based OPF dispatch did not. They state that a theoretical analysis of this robustness was open at the time.
> - Picallo et al. [G1-024] estimate the sensitivity online by recursive least squares with a dither. They prove convergence in expectation under a random-walk sensitivity model, assuming strong monotonicity of the true-sensitivity operator. On IEEE-123 at 1 s they track the AC-OPF solution better than constant-sensitivity OFO initialised at the zero-injection point.
> - Sensitivity estimation with distributed or built-in excitation has followed [G1-012 Li TII 2025; G1-027 Li TCST 2026; G1-008 Amuda 2026].
>
> Our work uses (i) as a tool: Prop. CERT applies the polytopic test of [G1-007] with the ridge of [G1-006]. It uses (ii) and the experiment in (iii) to explain the measured null. It differs from [G1-024] in what is certified: we certify the loop for every estimate in a declared hull, so stability does not depend on the learner, and we evaluate estimators rather than propose one.

(All keys checked against the master CSV: Li TII 2025 = G1-012, "Model-Free Robust Online Feedback Optimization for Voltage Regulation in Distribution Grids"; He 2026 = G1-019.)

### 6.3 Methods — Prop. CERT (A5 §4.1 wording verbatim, plus one positioning sentence)
> "Closed-loop stability does not depend on the learner. Every estimate is projected onto the convex hull of the declared AC sensitivity bank. We then apply the polytopic robust-monotonicity test of Colombino et al. [CDC 2019] to the vertex pairs (S_i, S_j) of that bank, and use a ridge term as in the robust feedback optimisation of Chan et al. [CDC 2025]. For reference we also give two elementary closed-form margins for spectral-norm balls (2√ρ; r\* = √(ρ + σ_min²/2)). None of these results is claimed as new."
>
> *Added sentence (A3, R6):* "This differs from the convergence analysis of OFO with recursive sensitivity estimation in [Picallo 2022]. There, contraction is assumed for the operator with the true sensitivity, and the estimation error enters as an additive term under a stochastic sensitivity model with persistent excitation. Here, contraction is verified for the operator with any estimate in the hull, against any truth in the hull ⊕ B(δ_out), with no excitation or stochastic assumption. The certified worst-case contraction factor is [SLOT-A5] per minute (time constant [SLOT-A5] h), on the vertex set [SLOT-A5: q range covered], with (ρ, α) = ([SLOT-A5], [SLOT-A5])."

### 6.4 Discussion — "Why the null" (mechanisms (a)–(d) of R2)
> **Why the null.** On the tested feeders, perfect sensitivity knowledge was worth at most [SLOT-A5: ceiling, CI; provisional `case33bw` value before I-037: 0.31 % [0.03, 0.64] of J_nc in 33-ii] of the no-control cost after topology changes, and 0 violation-minutes. Four mechanisms explain this.
>
> **(a) Recurring load/PV regimes are scale-type.** They move the AC sensitivity mainly along a scale direction close to X₀ [SLOT-A7/A5: measured regime distance vs estimator error].
>
> **(b) The certified loop is only second-order sensitive to model error.** By the approximation-error bound of Colombino et al. [G1-007], the fixed-point error scales with ‖(X̂ − X)ᵀ∇g‖/ρ. Near the optimum ∇g is small, so the cost excess is second order. This matches the run-time decay of mismatch sensitivity in [G1-020] and the gray-box analysis of [G1-019 He 2026]. It also matches the experiment of Ortmann et al. [P3W3-001], where a crude sensitivity reached the band at a cost within 12 % of the optimum.
>
> **(c) A no-learning AC library identifier recovers most of the topology value.** [SLOT-A5: step-2 share.]
>
> **(d) Residual violations at high PV are limited by reactive capacity, not by the model.** [SLOT-A5/A7.]
>
> **Reconciliation with Picallo et al. [G1-024].** They report clearly better AC-OPF tracking and fewer violations with an RLS-estimated sensitivity than with a constant one. Their comparator, however, is linearised at zero injection (and, in one case, built from admittances with up to 20 % error). Their objective is a high-gain penalty (weight 100) outside [0.94, 1.06] p.u. It acts on active power and a tap as well as reactive power, at a 1-s rate, with no stated voltage-measurement noise. With the perturbed model and the common step size, the constant-sensitivity loop oscillated, so part of the reported gain is a stability gain. Our design sets each of these factors the other way:
> - an AC nominal at the annual-mean operating point;
> - a ridge-regularised tracking cost;
> - reactive power only;
> - a 1-min period with declared measurement noise;
> - a certified hull that keeps every arm, including the constant-sensitivity baseline, contractive.
>
> The two results are therefore consistent. They mark the conditions under which online sensitivity learning pays (fast, high-gain, poorly modelled, uncertified) and those under which it does not (the regime evaluated here). We did not re-run their case, so this reconciliation is argued, not measured.

---

## 7. Corrections and notes for other records

1. **Master CSV G1-024 (Picallo):**
   - The full text confirms that "convergence analytically certified" means **convergence in expectation under Assumption 1**. The earlier note "C = ●" (A3 P3, L8) stands with that qualifier.
   - The relevance note "cite as the base of C-AC" should read "closest architecture; positioned in Related Work (iii) and Discussion".
   - I did not edit the master (own-file rule). Orchestrator/A3 should merge at the next CSV pass.
2. **FR R6 evidence row for Ortmann** ("an approximation of these sensitivities is also sufficient"): confirmed in full text, with the qualifiers in §3.3 (one active constraint; gain re-tuned 10×).
3. **A10 M-4's wording "approximate or constant sensitivity is robust … experimentally (Ortmann)"** holds for that experiment only. Do not generalise it to "any mismatch".
4. **FR §6.2 "First … estimated sensitivity in certified OFO (Picallo 2022)"**: confirmed forbidden. Picallo 2022 already has certified convergence with estimated sensitivity.
5. **Ortmann citation year:** use 2020 (Crossref), not the 2021 printed in the arXiv banner.

## Issues identified
- **A3-W3-1 (closed).** All FR R6 Related Work items map to master-CSV IDs (Li TII 2025 = G1-012; He 2026 = G1-019).
- **A3-W3-2 (Minor, notation).** Picallo's α/ε/ρ clash with ours (§4). A9 glossary note needed.
- **A3-W3-3 (Info).** The Methods and Discussion texts carry slots that depend on I-037. Do not use them before A5's re-certification.

## Open questions
- Does FR want the optional sensitivity row (§5: zero-injection LinDistFlow nominal for B0 on 33-ii) to turn the Picallo reconciliation into a measurement? It is not in the R4 budget.

## What I could not do
- **I could not read the publisher versions.** The Elsevier host was refused by this session's network (HTTP 403). I read arXiv v5 of both papers. Both carry the journal reference and are post-acceptance, but I did not compare them with the typeset versions.
- **Hauswirth 2024 was not read in full** (metadata and abstract only). The texts cite it only as a survey.
- **Zagorowska & Imsland 2025 and He 2026** are cited from abstracts, per FR's evidence table. They were not re-read here.

## Sources consulted
- `docs/PHASE3_BRIEF.md`; `AGENT_REPORTS/phase3/FR_phase3_interim_rulings.md` (R1, R2, R6); `A10_phase3_early_review.md` (M-4, M-5); `A5_G2_value_gate_and_CERT.md` §3–4.1; `A6_method_specification.md` (notation, arms B0–B4); `A3_bibliography_master.csv`; `phase1/FR_gate1_decision.md` §6; `DECISION_LOG.md` (D-006–D-008, D-013); `ISSUE_TRACKER.md` (I-035, I-037, I-038).
- arXiv e-prints 2110.00954v5 and 1910.03384v5. Crossref `/works` for 10.1016/j.epsr.2022.108405, 10.1016/j.epsr.2020.106782 and 10.1016/j.arcontrol.2024.100941. arXiv API (id_list and title query). OpenAlex OA status. UA `research-client/1.0`.
