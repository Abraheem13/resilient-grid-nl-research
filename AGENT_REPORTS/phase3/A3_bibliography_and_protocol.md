# A3 — Phase 3 Wave 1: bibliography merge and protocol reading

| Field | Value |
|---|---|
| Agent | A3, Literature and Citation Intelligence Scientist |
| Date | 2026-12-18 |
| Covers | FR1-2 (bibliography, anchors, Energies/MDPI works); FR1-3 (Lopez-Paz and Ranzato 2017 read in full) |
| Outputs | `AGENT_REPORTS/phase3/A3_bibliography_master.csv` (342 rows) and this report |
| Status | **COMPLETE**, with two limits: the Forssell–Ljung 1999 abstract could not be read (§6), and A5 reads Chan 2025 and Colombino 2019 in full (FR1-3), not this report |

---

## 0. Purpose

1. Merge the three A3 literature files into one master bibliography:
   - deduplicate;
   - apply errata L1–L6 and the Xu 2020 author fix;
   - re-check every record against Crossref or arXiv.
2. Add and verify the six items named for Phase 3.
3. Read Lopez-Paz and Ranzato 2017 (GEM) in full and map its protocol metrics onto ours.
4. Make sure at least 8 verified Energies/MDPI works are in the master file.
5. Build the positioning table for the 14 FR1-2 anchors.

## 1. Inputs

**Read:**
- `docs/PHASE3_BRIEF.md`, `docs/PHASE0_BRIEF.md` (§2 integrity, §5 format) and `docs/PHASE1_BRIEF.md`.
- `phase1/FR_gate1_decision.md`: §2.2, §3.2 (X8, X12), §4 (FR1-1…FR1-12), §5 (KR-1…KR-6) and §6 (claim rules).
- `phase1/gate1/A3_gate1_review.md`: §2–§5, including errata L1–L7.
- `phase2/FR_gate2_decision.md`, `phase2/A4_gate2_review.md` and `phase2/A1_title_candidates.md`: only the lines about the Gate 2 bibliography items.
- `phase1/A4_gate1_hypotheses_novelty.md` §1: the definitions of J_rev, T_ε, J_mix and J_ss.

**Source CSVs (identical 12-column schema):**

| File | Rows |
|---|---|
| `phase0/A3_literature_map.csv` | 148 |
| `phase0/gate0/A3_literature_addendum.csv` | 134 |
| `phase1/gate1/A3_gate1_literature_addendum.csv` | 58 |
| **Total** | **340** |

## 2. Method

1. **Deduplicate.** Rows were keyed on lower-cased DOI and on arXiv id. A normalised-title pass then found pairs of a preprint and its archival version (rule X12: one entry per work, archival version kept).
2. **Re-check records (new in Phase 3).** All queries used UA `research-client/1.0`.
   - **DOIs:** one Crossref batch query (`/works?filter=doi:…`, 7 calls of up to 40 DOIs) covered all 273 distinct DOIs. Title and issue year were compared with each CSV row; the issue year is `published-print`, falling back to `issued`, which is the L3 convention.
   - **arXiv-only rows:** one arXiv API `id_list` query covered all 60 of them. Titles were compared.
3. **New items.** Each was checked against Crossref `/works/DOI` or the arXiv API, plus OpenAlex. Abstracts were read through OpenAlex, and GEM was read in full from the arXiv v6 PDF. Venues were confirmed on landing pages (PMLR, NeurIPS proceedings).
4. **Scripts and raw responses** are in `/tmp/claude-0/s/127954732872/scratchpad/a3p3/`:
   - scripts: `verify.py`, `crbatch.py`, `merge.py`;
   - raw responses: `raw/*.json`, `crossref_batch.json`, `arxiv_batch.json`;
   - GEM text: `raw/gem/gem.txt`.
5. **Fields.** No bibliographic field was typed in by hand. Every value comes from a source row or from an authoritative record.

---

## 3. Results

### 3.1 (a) Master bibliography: `phase3/A3_bibliography_master.csv`

**Schema.** The 12 original columns are kept unchanged. Six provenance columns are added:
- `merged_ids`
- `source_files`
- `errata_applied`
- `fr1_2_anchor`
- `energies_mdpi`
- `p3_check`

**Counts:** 340 source rows − 5 merged + 7 new = **342 rows**.
- Verified flags: 341 `YES` and 1 `PARTIAL` (Kechroud 2010, L5). Every flag is kept from its source.
- 36 Energies works and 3 other MDPI works.
- All 14 FR1-2 anchors are present.

**Re-check results [FACT]:**

| Check | Rows | Result |
|---|---|---|
| Crossref batch: title and issue year | 271 | **All match.** No year or title mismatch, so the L3 issue-year convention already holds throughout. |
| arXiv API batch: title | 60 | All match |
| DataCite DOIs, not in Crossref (N-04 TU Delft; G0-003 Zenodo) | 2 | Flag kept from the source; not re-checked |
| No DOI and no arXiv id (G0-132 MARL2GRID-TR, OpenAlex only; G1-058 Kechroud, PARTIAL) | 2 | Flag kept from the source |
| New in this phase | 7 | Verified (§3.2) |

**Merges, one row per work:**

| Kept row | Absorbed | Basis |
|---|---|---|
| E-C1-01 (NeurIPS DOI 10.52202/085713-1565) | C1-01 | Same arXiv 2512.24695. Gate 0 erratum: cite the proceedings version. |
| G1-039 (Qin 2026, Energies) | G0-123 | Same DOI 10.3390/en19041036 |
| G1-043 (Jadhav 2026, Energies) | G0-124 | Same DOI 10.3390/en19071789 |
| G0-017 (KDD 2024 DOI) | G0-033 (arXiv 2406.17818) | Same title. The arXiv id is carried over (X12). |
| C5-07 (PESGM 2026 DOI) | C5-14 (arXiv 2511.22343) | Same title. The arXiv id is carried over (X12). |

Relevance notes and verification sources of absorbed rows are appended after the marker `|| [ID]`. Nothing is dropped.

**Errata L1–L6 and the Xu fix [FACT].** All were already correct in the Gate 1 addendum rows. I checked each one against the record and logged it in `errata_applied`:

| Erratum | Row | Status |
|---|---|---|
| L1: Feng–Shi–Deka cited as EPSR 2027 (vol. 262, 113622) | G1-028 | Correct |
| L2: Li cited as TCST 2026 | G1-027 | Correct |
| L3: issue-year convention | G1-015 Nowak (2022), G1-010 Li & Wu (2024), G1-011 Tang (2024), G1-017 Peng (2024) | Correct. Also holds for all 271 DOI rows (above). |
| L4: Colombino cited as CDC 2019, 10.1109/cdc40024.2019.9029953, with arXiv 1905.07363 | G1-007 | Correct |
| L5: Kechroud is PARTIAL, and "MPC" is not asserted | G1-058 | Correct |
| L6 and I-032: Xu 2020 with four authors, incl. Peter W. Sauer | G1-049 | Correct |
| X12: Chan has one row, CDC 2025 plus arXiv 2503.24151 | G1-006 | Correct |

### 3.2 (b) New items: verification and abstract-level reading

| Row | Item | Verified (how) | Abstract-level content [FACT] | Relation to C-O2R [ANALYSIS] |
|---|---|---|---|---|
| P3-001 | Tharaka et al., "Adaptive Volt-VAR Control Using Real-Time Grid Sensitivity Estimation for Grid-Connected PV Inverters", EECSI 2026, pp. 809–813, 10.1109/eecsi71504.2026.11801480 | Crossref; OpenAlex abstract | Replaces the fixed droop curve with a curve driven by the real-time dV/dQ sensitivity at the point of common coupling (PCC), estimated from incremental V/Q measurements. One inverter, PSCAD/EMTDC, compared with fixed-curve Volt-VAR. | Prior art for "adaptive sensitivity-based Volt/VAR" at a single PCC. The abstract states:<ul><li>no network-level OFO;</li><li>no stability certificate;</li><li>no recurring-regime or revisit evaluation.</li></ul>It is a possible "adaptive droop" baseline family, not a conflict (same reading as the orchestrator at Gate 2). |
| P3-002 | Fan, Lee, Wang, "PowerGym: A Reinforcement Learning Environment for Volt-Var Control in Power Distribution Systems", L4DC 2022, PMLR 168:21–33, arXiv 2109.03970 | arXiv API; OpenAlex; PMLR landing-page meta | Open-source Gym environment for RL Volt-Var control on 13-, 34- and 123-bus feeders and the 8500-node feeder. The objective is losses plus violations. | It owns "Volt/VAR benchmark/environment". We benchmark *estimators feeding a fixed certified OFO*, not RL policies, so the title must say what is benchmarked. FR-A already does ("Benchmarking Adaptive Sensitivity Learning for …"). |
| P3-003 | Yuan, Cavraro, Singh, Cortés, "Learning Provably Stable Local Volt/Var Controllers for Efficient Network Operation", IEEE TPWRS 39 (2024) 2066–2079, 10.1109/tpwrs.2023.3268684 | Crossref (issue 2024-01); OpenAlex abstract (OpenAlex year 2023 is the online year) | NN surrogates of the optimal-reactive-power-flow (ORPF) manifold, one per DER. Training enforces conditions under which the local controllers converge globally (linearised PF; AC tests on IEEE-37). | It owns "provably stable *learned* Volt/Var". Its guarantee sits on a trained controller. Ours is learner-independent: the estimator output is projected and the OFO is fixed. Wording: "stability-certified" attached to the control loop only (A4 Gate 2). |
| P3-004 | Henry, Gupta, "Measurement-Based/Model-Less Estimation of Voltage Sensitivity Coefficients by Feedforward and LSTM Neural Networks in Power Distribution Grids", TPEC 2024, 10.1109/tpec60005.2024.10472179 | Crossref; OpenAlex abstract | FFNN/LSTM estimators of voltage-magnitude sensitivity coefficients from V, P and Q measurements. More robust to noise than regression (CIGRE benchmark). | Prior art for learned sensitivity estimation. Estimation only: the abstract describes no closed loop and no regimes. A possible offline-learned estimator twin. |
| G1-035 (existing) | Forssell, Ljung, "Closed-loop identification revisited", Automatica 35 (1999) 1215–1241, 10.1016/s0005-1098(99)00022-9 | Crossref (metadata) | **Abstract not read:** OpenAlex and Semantic Scholar elide it, ScienceDirect returns 403, and the open copy's host (urn.kb.se/DiVA) is blocked. | Cite only as the general closed-loop identification reference for "identifies the controller (−1/k), not the plant" (§6.1 item 5, "an instance of"). No section or equation number may be cited until someone reads the text. |
| P3-005 | Lopez-Paz, Ranzato, "Gradient Episodic Memory for Continual Learning", NeurIPS 30 (2017), arXiv 1706.08840 | arXiv API; OpenAlex; NeurIPS landing-page meta; **full text read** | See §3.3 | Source of the protocol metrics |

Two more Energies works were added as rows. Both were re-verified on Crossref and their abstracts read through OpenAlex; the Final Researcher (FR) had checked them at Gate 1 but they were not yet in any CSV:
- **P3-006, Saleh et al., Energies 2019, 10.3390/en12152926.** Information and communication technology (ICT) degradation in microgrids.
  - **Flag for A7/KR-1:** the abstract covers ICT latency in a centrally controlled DC microgrid. It does **not** establish switch-state label latency to a local DER controller after restoration. It cannot carry the KR-1 premise on its own.
- **P3-007, Alleug et al., Energies 2026, 10.3390/en19235922.** An Energies precedent for an outcome-neutral evaluation-protocol paper that reports the explicit prior beating the learned policy.

### 3.3 (b) Lopez-Paz and Ranzato 2017, read in full: protocol metrics and their mapping

**What the paper defines [FACT, §2 and Alg. 1, read in the arXiv v6 PDF].**

**Setting:**
- A continuum of triplets (x_i, t_i, y_i), with a task descriptor t_i observed by the learner.
- The data are "locally iid": iid within a task, with tasks streamed in sequence.
- Each example is seen once. There is no fixed task order, and a future task may coincide with a past one.

**Evaluation:**
- After the last sample of task i, test the model on held-out sets of **all** T tasks. This gives R ∈ ℝ^{T×T}, where R_{i,j} is the accuracy on task j after training on task i.
- b̄_j is the test accuracy at random initialisation.

**Metrics, all larger-is-better:**

| Metric | Definition | Meaning |
|---|---|---|
| ACC | (1/T) Σ_{i=1}^{T} R_{T,i} | Final average performance |
| BWT | (1/(T−1)) Σ_{i=1}^{T−1} (R_{T,i} − R_{i,i}) | Influence of later learning on earlier tasks. Large negative BWT is (catastrophic) forgetting. |
| FWT | (1/(T−1)) Σ_{i=2}^{T} (R_{i−1,i} − b̄_i) | Influence on a not-yet-seen task ("zero-shot" transfer) |

**Further protocol points:**
- **Model selection:** if ACC is similar, prefer larger BWT and FWT.
- **Learning speed:** a finer R, with one row per evaluation step, gives learning curves.
- **Budgets:**
  - a fixed episodic-memory budget M (m = M/T per task);
  - a hyper-parameter grid for every method, with the best result reported (App. A);
  - CPU training time reported (Table 1);
  - ACC reported as a function of memory size (Table 2).
- **Baselines:**
  - "single" (one model);
  - "independent" (one model per task);
  - "multimodal";
  - EWC and iCaRL;
  - "single trained on shuffled iid data" as the oracle upper bound (Table 3).
- **Experiments** (MNIST permutations and rotations, CIFAR-100, T = 20) are read but not relevant here.

**Mapping to our metrics [ANALYSIS; a proposal for the FR1-4 pre-registration, which A5, A7 and A9 must ratify].**

Our costs are *lower-is-better*, so each GEM quantity is sign-flipped.

| GEM element | Our counterpart | Fit and required adaptation |
|---|---|---|
| Tasks t | Regimes r (families i–iii); visits are piecewise-stationary and **recur** | GEM allows recurrence but its formulas assume each task is visited once. We must index by **visit** (entry e into regime j), not by task. |
| R_{i,j}, a test on *all* tasks after each task | **Estimator-layer probe:** E_{e,j} = ‖X̂(end of visit e) − X_j‖₂ / ‖X₀‖₂, with X_j the AC-truth sensitivity of regime j (FR X2 norm) | This is feasible offline at no closed-loop cost: freeze the estimate and compare it with every regime's truth. It is **impossible on-trajectory in closed loop**, because only the current regime is "tested". The full R analogue therefore exists only at the estimator layer, which is secondary (E_rev). |
| b̄_j (random initialisation) | b̄_j = ‖X₀ − X_j‖₂ / ‖X₀‖₂, using the nominal LinDistFlow/AC X₀ | The reference is the nominal model, not random. "Transfer" means better than nominal. |
| BWT (forgetting) | (a) **Estimator BWT:** mean over re-entries e into j of E_{e−1,j} − E_{prev(j),j}, the error drift since j was last left. <br>(b) **Closed-loop counterpart:** **J_rev**, the excess cost over the oracle-regime bank in W = 2 h after re-entry (A4 §1; FR X8). | J_rev measures forgetting *plus* re-acquisition speed on-trajectory. GEM's BWT measures the forgetting only. Report both, and keep J_rev primary (FR1-9: mean revisit cost secondary to violation metrics). |
| FWT (zero-shot) | (a) **Estimator FWT:** for first entries, E_{e−1,j} − b̄_j. <br>(b) **J_mix**, on held-out mixture regimes never seen. <br>(c) **First-occurrence post-event cost:** excess cost and violation-minutes in W = 2 h after an event whose post-fault configuration has not been seen before. | J_mix is the closest analogue: unseen tasks, transfer from structure. Post-event metrics split in two:<ul><li>a **first** occurrence is FWT-type;</li><li>a **recurring** configuration is BWT/retention-type.</li></ul>The protocol must tag each event as first or repeat. |
| ACC | **J_ss** (last 50 % of each visit) and the final-state estimator-error average (1/R) Σ_j E_{N,j} | GEM ranks on ACC first. Our primary ranking is on adaptation-period metrics (FR1-9), so ACC-type quantities are secondary. |
| Fine-grained R, i.e. learning curves | **T_ε**, the time to come within 10 % of the oracle closed-loop cost (FR X8) | GEM only plots curves. T_ε is our scalar summary of them, an extension rather than a GEM metric. |
| *(no GEM analogue)* | Violation-minutes and the violation integral during adaptation; certificate breaches (KR-5) | These are ours alone. Safety during adaptation has no counterpart in a classification protocol. |
| Task descriptor t_i observed | "Regime label observable/unobservable (to whom, with source)" (FR1-11) | GEM is a **task-aware** protocol. Its setting is our **labelled bank** comparator (FR1-7); our label-free cells are task-free continual learning, which is stricter than GEM. Say so when citing. |
| Memory budget M, equal hyper-parameter grids, CPU time | Matched-budget rule: ±5 % on floats, updates and offline configurations, equal tuning trials on disjoint schedules, compute per step (FR1-4, FR1-9) | Same spirit, but ours is stricter. GEM fixes the memory budget and gives every method a tuning grid. It does not match update counts, and it reports the best grid result, which uses the test data. Our disjoint-schedule tuning avoids that. |
| "Independent" baseline / iid oracle | Labelled bank (one estimator per regime) / oracle-regime bank and true X (upper bounds) | The roles correspond directly. |

**Citation wording [ANALYSIS].**
> "We adapt the backward/forward-transfer metrics of Lopez-Paz and Ranzato [GEM] to closed-loop control with recurring regimes: forgetting and transfer are measured at the estimator layer against AC-truth sensitivities, and their closed-loop counterparts (J_rev, J_mix, post-event cost) are measured on-trajectory together with violation-minutes."

No novelty is claimed for forgetting metrics. The adaptation is part of the *proposed* protocol (§6.1 item 1).

### 3.4 (c) Energies/MDPI works for the paper (≥ 8 required; 14 proposed)

All 14 were verified in this phase: title and issue year by Crossref, abstract by OpenAlex.

| Row | Work | Use in the paper [ANALYSIS] |
|---|---|---|
| G1-036 | Kim et al., Energies 2026, 10.3390/en19102393 (Anchor-LS voltage-sensitivity estimation, partially observable feeders) | Related work: sensitivity estimation |
| G1-038 | Yadav, Liao, Cramer, Energies 2025, 10.3390/en18154061 (model-free cooperative VVC, no network model) | Related work: model-free Volt-Var |
| G1-037 | Toubeau et al., Energies 2020, 10.3390/en13153928 (DRL voltage control under model uncertainty) | Related work: learning under parameter uncertainty |
| G1-039 | Qin et al., Energies 2026, 10.3390/en19041036 (physics-regularised safe RL with a **sensitivity-based safety projection**) | Closest Energies work to "projection onto a safe set". Contrast it with our learner-independent stability certificate. |
| G1-040 | Hein et al., Energies 2026, 10.3390/en19112609 (physics-informed (PI) LSTM voltage regulation in active distribution networks) | SI "physics-informed/hybrid AI" link |
| G1-043 | Jadhav, Sevak, Bui, Energies 2026, 10.3390/en19071789 (XRL-LLM, IEEE-33) | SI "trustworthy AI" link; the same 33-bus feeder |
| G0-122 | Hua et al., Energies 2025, 10.3390/en18020333 (safe DRL VVC with demand response, CMDP/Lagrangian) | Related work: safe learning for VVC |
| G1-041 | Chen et al., Energies 2026, 10.3390/en19246065 (topology-adaptive DSSE under repeated feeder reconfiguration) | Topology-regime family (ii); estimator-layer adaptation to reconfiguration |
| G1-042 | Wei et al., Energies 2026, 10.3390/en19173943 (AC-screened restoration with time-varying topology) | Family (iii) premise: restoration creates changing topologies |
| G1-048 | Dissanayaka et al., Energies 2026, 10.3390/en19112619 (restoration plus DER control in low-voltage networks) | Family (iii); SI "service restoration" |
| G0-129 | Khediri et al., Energies 2026, 10.3390/en19133087 (self-healing via restoration islands) | SI "self-healing" link (cite only if KR-1 passes) |
| P3-006 | Saleh et al., Energies 2019, 10.3390/en12152926 (ICT limitations) | Degraded-communication premise. Not a label-latency source (§3.2). |
| P3-007 | Alleug et al., Energies 2026, 10.3390/en19235922 (benchmarking protocol; explicit prior beats the learned policy) | Article-type precedent for an outcome-neutral benchmark with reported nulls |
| G1-044 | Shui, Li, Qiu, *Electronics* (MDPI) 2026, 10.3390/electronics15102081 (PINN-based V-Q OFO) | The only MDPI OFO work found |

**Conditional on KR-1:** the resilience-framed rows (G1-042, G1-048, G0-129) drop to related-work mentions if KR-1 fails. Without them there are still **10** verified Energies/MDPI works, so FR1-2 holds either way.

### 3.5 (d) Positioning table for the 14 FR1-2 anchors

**Basis.** Abstract level throughout (D-006): every abstract was read through OpenAlex in this phase, except Forssell–Ljung (§3.2).

**Columns:**
- **S:** online/estimated sensitivity feeding a controller.
- **E:** designed or persistent excitation.
- **L:** library, multiple-model or memory.
- **T:** unknown or changing topology.
- **C:** stated stability or safety guarantee.
- **R:** retention across *recurring* regimes is evaluated.
- **P:** protocol, meaning revisit or post-event metrics against matched-budget classical baselines.

**Cell values:** ● = stated in the abstract; ◐ = partly; – = not stated in the abstract. A dash does not mean "absent from the paper".

| # | Anchor (row) | S | E | L | T | C | R | P | Role in our paper | Claim it forbids (§6.2) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Picallo et al., EPSR 2022 (G1-024) | ● | – | – | – | ● | – | – | Base architecture: OFO plus RLS sensitivity, with convergence "analytically certified"; IEEE-123; compared with constant-sensitivity OFO. RLS-OFO is a Tier-1 baseline. | "First estimated sensitivity in certified OFO" |
| 2 | Xu, Domínguez-García, Veeravalli, Sauer, TPWRS 2020 (G1-049) | ● | – | ● | ● | – | – | – | Known library of feasible topologies; few-measurement identification. **Tier-1 "Xu-style library identifier"**; KR-4 predicted null on library-modelled regimes. | Label-free retrieval from a pre-modelled library |
| 3 | Yeh et al., TSG 2024 (C7-13) | ◐ | – | ● | ● | ● | – | – | Set of consistent topologies (nested convex body chasing) with finite-time convergence to safe voltages; SCE 56-bus | "Certified multiple-model safety" |
| 4 | Amuda & Domínguez-García, TPWRS 2026 (G1-008) | ● | ● | – | – | – | – | – | RLS sensitivities with PE built into the regulator (PSGD); IEEE-123. **Tier-1 Amuda-style baseline.** | Dither, IV or PE as novel |
| 5 | Li et al., TCST 2026 (G1-027) | ● | ● | – | ● | – | – | – | Distributed OFO with real-time sensitivity estimation and a PE strategy under topology changes | As #1 and #4 |
| 6 | Zheng et al., Sci. Rep. 2026 (G1-013) | ● | ● | – | ● | ◐ | – | – | Residual trigger, safety controller, then a one-sided perturbation to re-estimate the sensitivity after reconfiguration (SOP, two-feeder). An event-triggered re-estimation rival for family (iii). | "Detect-and-re-estimate after reconfiguration" as novel |
| 7 | Jena et al., TSG 2025 (G1-002) | ◐ | – | ● | ● | – | – | – | LLM in-context topology-adaptive surrogate inside MPC; adapts to unknown topologies; IEEE-123 | In-context topology adaptation |
| 8 | Liu et al., icSmartGrid 2024 (G1-001) | – | – | ◐ | ● | ◐ | ● | – | Incremental-learning MADRL that "retain[s] the memory of old topologies" (catastrophic forgetting). A policy-shielding layer restricts updates; this is not a stability certificate. | Continual or retention learning in voltage control |
| 9 | Ma et al., TSG 2021 (G1-003) | ◐ | – | ● | – | ● | – | – | Multiple-model adaptive secondary voltage control (microgrid); switching with BIBO stability | Multiple-model or library approaches |
| 10 | Zagorowska et al., JPC 2023 (G1-005) | ● | – | ◐ | – | – | – | – | GP regression of plant–model mismatch inside OFO (compressor station, not grid). Precedent for the sparse-GP M1 twin. | — |
| 11 | Chan et al., CDC 2025 (G1-006) | – | – | – | – | ● | – | – | Robust FO against sensitivity uncertainty *sets* via regularisation; distribution-grid simulation, non-stationary. Certificate source (Prop. CERT applied); A5 sets the exact wording from the full text. | "New certificate" unless A5 shows it is absent |
| 12 | Colombino, Simpson-Porco, Bernstein, CDC 2019 (G1-007) | – | – | – | – | ● | – | – | Robust stability tests for feedback-based optimisation under model uncertainty (monotone operators, variational inequalities, classical robust control); distribution case study. Certificate source. | As #11 |
| 13 | Talkington et al., TPWRS 2024 (G1-004) | ● | ◐ | – | – | – | – | – | Conditions for unique estimation of \|V\| sensitivities from measurements (power factors, eigenvalues); matrix completion. **K0 identifiability background.** | — |
| 14 | Forssell & Ljung, Automatica 1999 (G1-035) | n/a | n/a | n/a | n/a | n/a | n/a | n/a | Closed-loop identification. Our "the estimator identifies −1/k" finding is an instance of it (§6.1 item 5). **Abstract not read.** | Presenting −1/k identification as new |

**Corrections to the A3 Gate 1 table [FACT]:**
- Picallo 2022 was marked C = "–". Its abstract says "We analytically certify the convergence of the proposed OFO with sensitivity estimation", so C = ●.
- This *strengthens* the §6.2 ban on "first estimated sensitivity in certified OFO".

**Reading the table [ANALYSIS]:**
1. Each of S, E, L, T and C is filled by at least two anchors.
2. R is stated only by Liu 2024, at the policy layer.
3. **P is stated by none.** No anchor abstract describes revisit, post-event or safety-during-adaptation metrics under a matched-budget rule.
4. This supports only the §6.1 item 1 template: "To our knowledge, based on OpenAlex, Crossref, arXiv and Semantic Scholar searches (no IEEE Xplore) and abstract-level comparison, no prior study evaluates …". It does not support "first" or "novel".
5. Of the Gate 2 items:
   - EECSI 2026 and Henry & Gupta 2024 add to S;
   - Yuan 2024 adds a C-type learned-controller guarantee;
   - PowerGym adds a Volt-VAR benchmark that is not P-type: it has RL policies, no revisit metrics and no matched-budget estimator baselines.

   None of them changes this reading.

---

## 4. Verdict / recommendation

1. **FR1-2 (a), (c) and (d) are met:**
   - the master CSV is ready (342 rows, all re-checked or flagged);
   - there are 14 verified Energies/MDPI works (≥ 10 without the KR-1-dependent ones);
   - the anchor table is done.
2. **FR1-3 (GEM part) is met.** Use the §3.3 mapping in the FR1-4 pre-registration metrics table.
   - Proposed new secondary metrics: estimator-layer BWT and FWT on the E_{e,j} probe.
   - Proposed tag: first-occurrence vs repeat on every event.
   - A5, A7 and A9 must ratify both.
3. **Still open under FR1-2, for the orchestrator:**
   - The pre-submission IEEE Xplore search and mdpi.com site search (D-006 (c)). Not done here; they need the user's go-ahead if the session is refused.
   - The Forssell–Ljung text. Someone with access should read it before any section of it is cited.
4. **No blocker for G1 or G2.**
   - KR-1 still needs a citable label-latency source (A7).
   - Saleh 2019 is **not** sufficient for that premise.

## Issues identified
- **L8 (new):** the A3 Gate 1 table under-reported Picallo 2022's guarantee (C = ● per its abstract).
- **L9 (new):** Yuan et al. appears as "2024" (A4) and "online 2023" (FR). The Crossref issue year is 2024 (vol. 39). Cite it as 2024 (L3 convention).
- **Saleh 2019** cannot support the switch-state label-latency premise for KR-1 (§3.2).
- **GEM is task-aware.** Citing it for label-free cells needs the caveat in §3.3.

## Open questions
1. Should the estimator-layer BWT/FWT be added to the frozen metrics table, or kept as diagnostics only? (A9 and FR)
2. How should "first occurrence vs repeat" post-event cells be counted in KR-1 and K2 cells? (A7 and A5)

## What I could not do
- **Forssell–Ljung 1999 abstract or text.** ScienceDirect returned 403. OpenAlex and Semantic Scholar elide the abstract. The DiVA open copy (urn.kb.se) is blocked by the proxy. The hosts needed were urn.kb.se and liu.diva-portal.org.
- **Chan 2025 and Colombino 2019 full texts.** Not read by me; this is A5's FR1-3 assignment. My table uses their abstracts.
- **No IEEE Xplore or mdpi.com site search** (D-006).
- **GEM Appendix B** (the full R matrices) was skimmed, not transcribed. It is not needed for the metric definitions.

## Sources consulted (verification status)
- **Crossref** `/works` batch (273 DOIs, 2026-12-18): 271 VERIFIED (title and issue year); 2 DataCite, not in Crossref.
- **Crossref** `/works/DOI`, individually: the 4 new DOIs (incl. Forssell–Ljung), the other 13 anchors and 17 Energies/MDPI DOIs. All VERIFIED; HTTP 429 retries succeeded.
- **arXiv API:** batch of 60 ids (VERIFIED); 2109.03970 and 1706.08840 (VERIFIED).
- **OpenAlex:** abstracts for all new items, all 14 anchors except Forssell–Ljung, and the 14 Energies/MDPI works; also W3197610447 and W2734314755 (venues).
- **Landing pages:**
  - proceedings.mlr.press/v168/fan22a.html (PowerGym, L4DC 2022, pp. 21–33);
  - proceedings.neurips.cc (GEM, NeurIPS 30).
- **Full text:** arXiv 1706.08840v6 PDF (GEM), main text and Appendix A.
