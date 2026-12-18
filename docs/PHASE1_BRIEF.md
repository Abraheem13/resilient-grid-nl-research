# Phase 1 Brief — Research Discovery and Novelty Investigation

Read this together with `docs/PHASE0_BRIEF.md` (integrity rules, environment, report format — all still binding).

## 1. Status
- Gate 0 PASSED (2026-12-18): `AGENT_REPORTS/phase0/FR_gate0_decision.md`. Its errata register (§4) is binding: cite corrected statements only.
- Use the A9 glossary/notation (`AGENT_REPORTS/phase0/A9_review.md`): update period τ_ℓ (s), chunk length C_ℓ (ticks), step size η_ℓ; never "frequency" for update rate; never "learning rate" for update period.
- Target venue: IEEE Transactions on Smart Grid, regular paper, **10-page submission cap** (I-019). Topical scope: the Energies SI themes.
- **User waiver D-006**: no IEEE Xplore search, no paywalled full texts (C4-17, N4-03, C3-12, N-03), TSG JCR quartile unverified. Consequently every novelty statement must say it rests on OpenAlex / Crossref / arXiv / Semantic Scholar searches (no IEEE Xplore) and abstract-level comparison for paywalled works. Do not attempt to bypass blocked hosts or session permissions.

## 2. Gate 1 candidates (no choice made yet)
- **C-A = O5 + O2**: exploration-free multi-rate continual Volt/VAR control on distribution feeders + a continual-learning evaluation protocol for grid control (A4).
- **C-B = O1 + O2**: narrowed grid-forming / adaptive inertia-damping multi-rate adaptation at microgrid scale (A4 backup; RD D2 demoted to conditional backup).
- **C-C = RD model-layer option**: keyed multi-rate adaptation inside an estimator (e.g. voltage sensitivity dV/dQ, inertia) feeding a fixed, certifiable controller.

## 3. Phase 1 entry conditions (FR §7) to satisfy
1. One falsifiable NL-specific hypothesis per candidate, with kill criteria K0 (identifiability/excitation), K2 (matched-budget ablation of NL-specific mechanisms) and K3 (weight-independent stability certificate), and mandatory baselines: multi-forgetting-factor RLS, an NLMS/regime bank, an oracle regime bank (upper bound), plus tuned fixed-gain/classical control.
2. A real dataset with recurring regimes, with recurrence quantified — or an explicit declaration that sequences are synthetic.
3. One validated GFM case (parameters, fine step) before C-B can be ranked; diagnosis of the IEEE-39 AndesEnv crash.
4. Stability guards follow FR-E1 (strict contraction or implicit update; convention-specific).
5. Literature searches per candidate with recorded query strings and hit counts.

## 4. Phase 1 outputs
Reports go in `AGENT_REPORTS/phase1/`. Throwaway code goes in `/tmp/claude-0/s/127954732872/scratchpad/<agent>/` (never in the repo at this phase; no project code before Gate 3). Keep reports concise (2–5 pages). No git. Do not edit other agents' files or tracking files.

## 5. Usage discipline
The project has repeatedly hit the account's 5-hour usage limit. Work efficiently: read only the sections of earlier reports you need, avoid re-deriving settled results, keep tool output small.
