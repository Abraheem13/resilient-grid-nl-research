# PHASE 3 BRIEF — Proposal & methodology (shared by all Phase 3 agents)

Read first: docs/PHASE0_BRIEF.md (integrity rules, environment, report format), docs/PHASE1_BRIEF.md (venue: Energies SI, binding scope; D-006 search limits), AGENT_REPORTS/phase1/FR_gate1_decision.md (direction C-O2R; binding conditions FR1-1..FR1-12; kill/redirect rules KR-1..KR-6; claim rules §6; disagreement resolutions §3.2 X1–X12), AGENT_REPORTS/phase2/FR_gate2_decision.md (title shortlist; working title FR-A; testbed share conditions).

## Status
- Gate 1 PASS WITH CONDITIONS (D-009): direction **C-O2R** — outcome-neutral, pre-registered benchmark of adaptive sensitivity estimation feeding a fixed, learner-independent stability-certified Volt/VAR controller (projected OFO) in PV-rich distribution feeders, under (i) recurring load/PV regimes, (ii) declared AC-modelled topology regimes, (iii) post-fault reconfiguration/restoration regimes with late/absent labels (subject to G1). NL-derived design point (M1 keyed slow memory + M2 scheduled-reset meta-prior) is one method among classical twins; a null K2 is a reported result.
- Gate 2 PASS WITH CONDITIONS (D-010). Working title FR-A: "Benchmarking Adaptive Sensitivity Learning for Stability-Certified Volt/VAR Control in PV-Rich Distribution Networks under Recurring Operating Regimes". Final title after G1.
- Venue Energies SI (D-007), Scopus Q1 (D-008). MDPI GenAI disclosure → keep prompts (AGENT_REPORTS/_prompts/) and AI_PROVENANCE_LOG.md current.

## Hard dates (KR-6)
G1 regime gate + G2 value gate results by **2027-02-12**; pre-registration frozen (SHA-256 in DECISION_LOG) by **2027-02-26**; core matrix ≤ 150 CPU-h done by 2027-04-30; draft 2027-05-31; audit/QA/FR 2027-06-25; SI deadline 2027-07-15.

## Rules for Phase 3
- **No project code in the repo before Gate 3.** Pilots run in the scratchpad (/tmp/claude-0/s/127954732872/scratchpad/<agent>p3/); the orchestrator preserves small scripts/outputs under AGENT_REPORTS/phase3/pilot_code/ as evidence.
- Reuse existing venvs where possible (scratchpad a7/venv_grid, a8g1/venv — simbench, pandapower, opendss engines installed). 1 BLAS thread per process (OMP_NUM_THREADS=1 etc.); record versions.
- AC truth: fixed-point/BFS AC solver validated against pandapower (≤ 1e-8 p.u.) on every feeder × topology. **X₀ := AC voltage-magnitude sensitivity ∂|V|/∂Q at the DER buses, base topology, annual-mean snapshot, per feeder × PV scaling (FR ruling R3, D-013); it is the only norm reference, the B0 model and a vertex of the certified hull. LinDistFlow is not a core arm.**
- Norm convention (FR X2, A9 TV): spectral norm, relative to ‖X₀‖₂ as defined above (FR R3). Notation freeze FR1-11 (Δ_K2, a_d, w(t), N_b, s_v, "regime label observable/unobservable (to whom, with source)").
- Terminology (A9 glossary): update period τ_ℓ, chunk length C_ℓ, step size η_ℓ; never "frequency" for an update rate. Write "SIL", never "HIL". Never "Safe" for the certificate — "stability-certified". "PV-rich", not "inverter-dominated".
- Every number: source file/script; every reference: verified (Crossref/arXiv/OpenAlex) or marked.
