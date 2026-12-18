# A10 — Gate 1 review: independent critical reviewer (external TSG-reviewer stance)

| Field | Value |
|---|---|
| Agent | A10, Independent Critical Reviewer (does not defend the team) |
| Date | 2026-12-18 |
| Deliverable | Gate 1 review of `A1_gate1_packet.md` (primary C-AC, backup C-O2) |
| Status | **COMPLETE.** All re-runs were done on copies in `/tmp/claude-0/s/127954732872/scratchpad/a10g1/`, not in the repo. |

**Coverage (D-006).** My novelty checks use OpenAlex, Crossref and arXiv only. I did not search IEEE Xplore and compared papers at abstract level only. "Not cited" means not found by grep in `AGENT_REPORTS/`.

## 1. Scope and independent re-checks

**What I read.** The Phase 0 and Phase 1 briefs, `GATE1_INSTRUCTIONS.md` and the A1 packet in full. I also read the relevant sections of A4 (§1, §2, §4, §5), A5 (§3.3, Table P1, Thm C-2) and A7 (§3.1, §3.2).

**Numbers re-checked.** I re-ran the pilot code in `pilot_code/a5` with pandapower 3.5.6 in a fresh virtual environment.

| # | Packet claim | How I checked | Result |
|---|---|---|---|
| N1 | Single inverter: LS gives −2.273 = −1/k; the truth is 0.570 | Recomputed the `diag.py` single-inverter case | **Confirmed:** 0.570 / −2.273 / −2.273 |
| N2 | AC sensitivity drifts 8.8 % between full and half load; the LinDistFlow error is 6.6–15.3 % | Re-ran `acvar.py` | **Confirmed:** 0.088; 0.153 at full load (V_min 0.913) and 0.066 at half load |
| N3 | Dither plus IV gives 2.9–9.9 % error at s ≤ 1 and 13.2–31.6 % at s = 4 (D2). Without dither, RLS error is 432–551 % | Re-simulated 3 configurations; they match `results.json` to 4 decimals. Re-ran `summ2.py` | **Confirmed** |
| N4 | IV error over a 24 h window is 16 % at a = 0.05 and 8.2 % at a = 0.10 | Re-ran `extra.py` | **Confirmed:** 0.164 and 0.082. Over a 6 h window: **0.313 and 0.158** |
| N5 | δ*(ρ) is 4.6 %, 20 % and 44 % of ‖X‖₂; r < 22 % at ρ = 0.05 | Independent grid minimisation | **Confirmed:** 4.6 / 19.7 / 44.1 / 62.4 %, so r < 22.0 % and r < 31.2 % |
| N6 | Decision-matrix scores 3.53 / 3.45 / 3.10 / 3.10 / 2.00, and variants W1–W5 | Recomputed the weighted sums | **Arithmetic correct** |
| N7 | 63–91 % of revisits come after ≥ 2 d; dV/dQ p95/p5 is 1.010 / 1.023 | Compared with the A7 tables (not re-run; SimBench is not installed) | Match the A7 tables |

**No transcription errors found.** My objections concern interpretation, not arithmetic.

## 2. Would C-AC survive a serious IEEE TSG review?

**Short answer: not in its current form.** I expect a first-round reject, or a major revision with poor odds.

C-AC has three parts:
- an estimated sensitivity feeding a certified online feedback optimisation (OFO) controller, which is **Picallo et al. 2022**;
- a regularisation radius for sensitivity mismatch, which is **close to Chan et al. 2025** (uncited, see M1);
- a keyed bank of regime models with label-free retrieval, which is **multiple-model adaptive estimation (MMAE) / IMM**, plus a meta-learned initialisation, which is **meta-adaptive control**.

What remains new is the *combination*, evaluated on recurring regimes. A combination is enough for TSG only if it wins clearly on a realistic problem. The evidence already collected says the realistic problem is missing (C1).

The "nested learning" link is vocabulary only:
- M0 (period separation) is already conceded to be classical.
- M1 is a scheduled or multiple-model estimator.
- M2 is a meta-learned prior.
- Nothing in the hypothesis uses anything specific to Behrouz et al. (nested associative-memory optimisers, chunked continuum memory, self-modification).

A TSG reviewer will read "NL" as rebranding.

## 3. Issues (classified)

### CRITICAL

**C1 — There are no physically recurring estimand regimes to remember. [ANALYSIS on confirmed numbers]**
- *Continuous regimes.* With real profiles, dV/dQ varies by only 1.0–2.3 % (A7). Even A5's stressed half-to-full-load swing is 8.8 % (N2). Both are at or below the IV error of one visit: 16 % at 24 h and 31 % at 6 h with ±5 % dither (N4). Memory cannot separate regimes that the estimator cannot resolve.
- *Discrete regimes.* The regimes that do move X (topology, OLTC tap) are normally **known to the DSO** from SCADA switch and tap states. I did not verify this against a source for this case; it is my assessment. If it holds, the "oracle" labelled bank is the realistic baseline, and M1's label-free retrieval has no job. This is the same argument the packet used to park C-B (commitment status is known).
- *PV penetration.* It changes over months and does not recur.
- *The packet's "why it matters".* The 63–91 % figure counts revisits of **net-load** regimes, not of **sensitivity** regimes. The packet therefore uses recurrence of a quantity that barely drives the estimand to justify the estimand memory.
- *Consequence.* The regime set must be synthetic **and** label-hidden, which invites a "constructed benchmark" rejection.

**C2 — The novelty stack leaves only an unvalidated combination, and two directly relevant papers are uncited.** Both are VERIFIED via Crossref and neither appears in `AGENT_REPORTS/`:
- Ma et al., "Nonlinear Multiple Models Adaptive Secondary Voltage Control of Microgrids", *IEEE TSG* 2021 (10.1109/tsg.2020.3023307). This is multiple-model adaptive voltage control **in the target journal**.
- Talkington et al., "Conditions for Estimation of Sensitivities of Voltage Magnitudes to Complex Power Injections", *IEEE TPWRS* 2024 (10.1109/tpwrs.2023.3237505). It overlaps the K0 identifiability result.

C-AC's novelty rating should be at most C-C's (2), not 2.5. The merge adds no new search evidence; it only drops the inertia instance.

### MAJOR

**M1 — The K3 certificate is close to prior art.** Chan, He, Moffat, Bolognani, Muehlebach and Dörfler, "Robust Feedback Optimization with Model Uncertainty: A Regularization Approach" (arXiv 2503.24151, VERIFIED, uncited) handles sensitivity mismatch in feedback optimisation by regularisation, on a distribution grid. Colombino, Simpson-Porco and Bernstein 2019 (arXiv 1905.07363, VERIFIED) give robust-convergence tests. Thm C-2 may still be a clean special case, but it **cannot be a contribution** without a delta against these papers.

**M2 — The certificate removes most of what an estimator could gain. [my calculation]** At the working point ρ = 0.05, regularisation is about 23 times σ_min² of X, so the fixed point is insensitive to sensitivity error. Relative sub-optimality of the regularised fixed point under random relative errors on `case33bw`'s X (2000 draws, median):

| Estimate error | Sub-optimality (median) |
|---|---|
| 5 % | 0.8 % |
| 10 % | 3.2 % |
| 15 % | 7.3 % |
| 20 % | 12.9 % |

Reducing the error from 15 % to 10 % saves about 4 % of cost. The δ = 15 % relative J_rev threshold may therefore be unreachable by construction, or reachable only on near-zero absolute costs. Caveat: this is the static objective, not the closed-loop J_rev^V.

**M3 — Realistic measurement noise closes the regime window.** At a = 0.05, the dither's voltage signature is 3.5·10⁻⁴ p.u. RMS, which is below the pilot's own σ_n = 5·10⁻⁴. With σ_n = 2·10⁻³, the IV error over 3 days is 23–28 % (re-run, N3 set). That is far above the packet's window ceiling of about 13 %. Inverter voltage-sensing accuracy is likely coarser than 2·10⁻³ p.u. [UNVERIFIED; IEEE 1547 accuracy tables not checked]. Pre-check 5 must use realistic noise and AC truth, not LinDistFlow.

**M4 — The primary/backup choice is fragile and self-scored.**
- The proposer scored the matrix.
- C-AC's +0.43 lead over C-C comes from re-labelling (TSG fit, page fit, K2-null), not from new evidence.
- Setting C-AC's novelty to 2 (as C-C) and TSG fit to 3 gives **C-AC 3.35 < C-O2 3.45**.

**M5 — The 10-page cap does not fit the scope.** The planned paper contains:
- method (M1, M2, joint implicit update);
- certificate;
- K0 closed-loop identification;
- the O2 protocol as a co-contribution;
- two feeders, about 10 baselines, ablations, mixture regimes and ≥ 10 seeds with CIs.

That is two papers. One contribution must be primary and the other reduced to a section.

**M6 — The evidence is simulation-only on a weak testbed.**
- All pilots use `case33bw`, a heavily loaded feeder (V_min 0.913), and LinDistFlow.
- The AC K0 test is not done.
- IEEE-123, the feeder Picallo used, is unchecked.
- There are no measured sensitivity or field data, and no HIL.

TSG accepts simulation-only Volt/VAR papers, but not against a 2022 baseline that already used IEEE-123.

### MINOR

- **m1.** "Excited block" errors exclude the inverter at bus 24, which always sits in the deadband (slope share 0.0). Report the full-matrix error as well: it is 0.186 against 0.164 at 24 h.
- **m2.** The regime window mixes Frobenius and spectral norms (the packet admits this). The lower bound should compare the regime distance with the error of a **pooled multi-visit** estimate and with the retrieval error, not with the error of a single visit.
- **m3.** Feng–Shi–Deka EPSR 2026 (10.1016/j.epsr.2026.113622) is **not in Crossref** (no record returned). It is listed as PARTIALLY VERIFIED: it resolves at doi.org (HTTP 302), and OpenAlex gives title, year and venue.
- **m4.** The C-O2 "TSG fit 2" score rests on no evidence either way (the TSG scope is unread, I-003).

## 4. Conditions before Phase 2/3 (blocking)

1. **Regime realism audit (resolves C1).** Name at least one regime family with all three properties:
   - (a) it moves the AC sensitivity by more than the pooled-estimate error;
   - (b) it recurs within the data horizon;
   - (c) its label is **not** available to the operator, with a source.

   If none exists, C-AC is dead as a method paper.
2. **Mandatory baselines.**
   - A labelled (operator-known topology/tap) bank as a *realistic* baseline, not an oracle.
   - An LPV / gain-scheduled RLS on loading and PV.
   - IV-RLS with dither.
   - The Chan et al. 2025 robust OFO.
3. **Define K2 on excess cost over the oracle**, with an absolute floor. Before any K2 run, compute the ceiling on control-level gain under ρ (M2).
4. **Re-run pre-check 5** with AC truth, σ_n ∈ {5·10⁻⁴, 2·10⁻³, 5·10⁻³} and visit lengths of 6–24 h.
5. **Literature delta.** Add Ma 2021, Talkington 2024, Chan 2025 and Colombino 2019 to the matrix. State the delta of Thm C-2 against Chan 2025, or drop it as a contribution.
6. **Framing.** Remove "nested learning" from the claims unless an NL-specific mechanism beyond M0–M2 is identified and tested. Cite NL as motivation only.
7. **Pick one primary contribution** for the 10 pages.
8. **Ask the user now** whether a null result goes to TSG or to another venue (packet §4.3).

## 5. Verdict

**APPROVE WITH CONDITIONS, narrowly. Conditions 1–3 are blocking.** I approve the direction only as a short kill-test programme (packet §4.1, steps 1–3, as amended above). I do not approve it as the paper's committed direction.

If condition 1 fails, my verdict becomes **REJECT C-AC**. The fallback would then be C-O2, re-scored by someone other than the proposer, together with a venue decision. That fallback is weaker than the packet suggests, because its TSG fit is unverified.

As currently framed, C-AC would **not** survive a serious TSG review.

---

## Issues identified
C1–C2 (critical), M1–M6 (major) and m1–m4 (minor), as in §3. **New to the project:** four uncited prior works (Ma 2021, Talkington 2024, Chan 2025, Colombino 2019), the noise sensitivity of the regime window (M3), and the certificate's suppression of estimator value (M2).

## Open questions
1. **DSO:** are topology and tap states observable in the target feeders? If so, C1 is confirmed. Needs a source.
2. **FR:** can a protocol-only paper (C-O2) meet TSG scope? This is still unverified (I-003).

## What I could not do
- No IEEE Xplore (D-006).
- Did not read the full texts of Chan 2025, Ma 2021 or Talkington 2024 (abstracts only).
- Did not re-run the A7 SimBench sweep (simbench is not installed; the run would take about 9 min).
- My sub-optimality check is a static analysis with random error directions, not a closed-loop simulation.
- Inverter sensing accuracy is not verified.

## Sources consulted

| Source | Status |
|---|---|
| 10.1016/j.epsr.2022.108405 (Picallo et al., EPSR 2022; abstract read via OpenAlex) | VERIFIED, Crossref: title, venue, 2022, first author |
| 10.1109/9.1299 (Blom and Bar-Shalom, TAC 1988) | VERIFIED, Crossref |
| 10.1016/S0005-1098(99)00022-9 (Forssell and Ljung, Automatica 1999) | VERIFIED, Crossref |
| 10.1109/tsg.2026.3737797 (Yuan et al., TSG 2026) | VERIFIED, Crossref |
| 10.1109/tpwrs.2023.3309536 (Zhao et al., TPWRS 2023) | VERIFIED, Crossref |
| 10.1109/tcst.2026.3692709 (Alduaij et al., TCST 2026) | VERIFIED, Crossref |
| 10.1109/tsg.2020.3023307 (Ma et al., TSG 2021) | VERIFIED, Crossref |
| 10.1109/tpwrs.2023.3237505 (Talkington et al., TPWRS 2024) | VERIFIED, Crossref |
| arXiv 2602.10355 (Feng, Shi, Deka) | VERIFIED, arXiv API |
| arXiv 2512.24695 (Behrouz et al.) | VERIFIED, arXiv API |
| arXiv 2503.24151 (Chan et al. 2025) | VERIFIED, arXiv API (abstract) |
| arXiv 1905.07363 (Colombino et al. 2019) | VERIFIED, arXiv API (abstract) |
| 10.1016/j.epsr.2026.113622 (Feng, Shi, Deka, EPSR 2026) | PARTIALLY VERIFIED: no Crossref record; doi.org 302; OpenAlex metadata |
| OpenAlex searches, 2026-12-18, from 2018 on | "feedback optimization sensitivity estimation distribution grid" (73,187 hits); "multiple model adaptive estimation voltage sensitivity distribution" (70,888); "continual learning volt/var control" (348, none on retention). Counts are relevance-ranked and noisy; only the top 6 were inspected. |
| Pilot re-runs | Scripts in `/tmp/claude-0/s/127954732872/scratchpad/a10g1/` (`chk.py`, `rerun.py`, plus copies of `a5/`) |
