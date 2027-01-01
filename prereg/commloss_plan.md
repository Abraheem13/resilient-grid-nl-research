# Study plan: Volt/VAR optimisation under intermittent communication

| Field | Value |
|---|---|
| Status | **LOCKED.** v1.0, 2027-01-01, text of v0.3 approved by the user (D-040) (v0.2, 2026-12-31; v0.1, 2026-12-30). The hashes are written by the lock step on the workstation (§13); every run before that step is exploratory. Changes from now on follow §14. |
| Design contract | `docs/COMMLOSS_DESIGN.md` ("DC"). It is binding for every technical definition. This plan does not repeat its equations; it cites its sections as DC §n. If the two disagree, one of them is corrected before the lock and the correction is logged. |
| Approval | Working direction adopted by the lead on the user's instruction of 2026-12-30 (D-031). Approved by the supervising professor as reported by the user on 2027-01-01 (D-038); no written approval was seen. |
| Relation to Part 1 | Part 1 is the gated benchmark of adaptive sensitivity estimation (`prereg/preregistration.md`, draft v2.17, not frozen, not run). This study is separate: own code (`src/cvvbench/commloss/`), own seed tree (DC §2), own split (DC §3), own lock. It uses no Part 1 learner, tuning draw or evaluation draw. |
| Results so far | Validation weeks only (§12). The hypotheses of §4.3, the proposed rule and the smallest effects of §10.4 were fixed after these results had been seen. Test weeks have not been read by the new code. |
| Open slots | None (§16). |

## 1. Question

A central Volt/VAR controller sends each PV inverter a reactive-power command every 15 minutes. Commands can arrive
late, irregularly or not at all. What should each inverter do between commands, using only its own measurements and
the last command it received?

One variable orders all cases: the age of the last command (DC §1). The study compares fixed and fitted local rules
along this axis, on AC power flow, and tests one proposed rule that lowers its trust in the last command as the
command ages and as local conditions drift (DC §7, method `aware_sharp`).

## 2. Scope

- Feeder: `case33bw` with six PV inverters, base topology and five tie-switch configurations (DC §2). A second
  feeder is a stated extension (§8.4), not part of the primary claim.
- Simulation only, quasi-static, 1-minute ticks. No hardware in the loop, no inverter dynamics below one minute, no
  real-time claim.
- Communication model: a two-state Markov chain per link, plus a common-mode chain (DC §6). Message delay shorter
  than one command period, corrupted commands and attacks are outside the scope.
- The central controller is given full observability and an exact model (DC §5). This is its best case. A degraded
  central controller is studied only in the topology-mismatch condition (§8.3).
- Load and PV shapes are real (SimBench 2016). PV placement, PV scale, sub-15-minute variability and the outage
  process are synthetic and declared.

## 3. What is claimed and what is not

Claims that the confirmatory run may support, each only if its test passes:

1. A measured comparison of twelve local policies (eleven baselines and the proposed rule `aware_sharp`) across link availability,
   outage duration, PV scale and topology, with the same data and the same fitting budget for every fitted method.
2. The statements R1 to R3 of §4.3: a lower pre-declared cost than ten of the eleven baselines; against the strongest one,
   `switch_setpoint`, a lower cost in `pcc0`, a cost that is not worse in `loss` and `pccreq`, and fewer violation minutes.
   All on the mean over the primary set of §7.3.
3. That one numerical contraction check covers every subset of disconnected inverters and arbitrary switching
   between them, on a sampled set of AC sensitivities with a stated margin (DC §9).

Not claimed, whatever the result:

- That the proposed rule is better in every cell, at every command age or on every metric. §4.2 lists where a
  non-win is predicted.
- Stability at all operating points, or for dynamics faster than one minute.
- Satisfaction of voltage limits. Violations are measured, not guaranteed. Local control alone cannot guarantee
  feasibility (lead: Bolognani et al., IEEE TCNS 2019; to verify).
- That the rule is a new learning method. It is a local rule with a small number of fitted parameters. The fitting
  procedure (unrolled local loop with constraints on the slope) follows a published class of methods (see
  `docs/PAPER_CONCEPT.md` §3).
- Priority. Our literature check was abstract-level and without IEEE Xplore (D-006). "First" is not used.
- Any statement about hardware, field deployment or cyber-security.

## 4. Hypotheses and predictions

**§4.1 and §4.2 are kept as written in v0.1 and v0.2, for `aware`. The hypotheses tested by the confirmatory run are those of
§4.3, for `aware_sharp`.** Where both speak about the same thing, §4.3 holds.

All directions of §4.1 and §4.2 were written before any run of the new code. "Δ" values are the smallest effects of interest of §10.4.
"Primary set" is defined in §7.3. Method names are those of DC §7.

### 4.1 Hypotheses

| ID | Hypothesis (falsifiable form) | Predicted | Basis, stated honestly |
|---|---|---|---|
| H1 (room) | With availability 0.7 or lower, `hold` and `unity` each have a higher `J_eval` than the always-connected reference, by more than Δ_J. | Holds | Exploratory pilot only: at PV 1.5 and a command age of 60 min, `hold` was far from the optimum and `none` further still (README of the pilot). The pilot used snapshots, another cost and no intervals. H1 is the premise of the study; it is checked on validation weeks before the lock (stop rule S-1) and tested on test weeks. |
| H2 (main) | On the primary set, `aware` has a lower mean `J_eval` than each of the eleven baselines. Each of the eleven comparisons must be a win by the rule of §10.5. | Holds, with the smallest margins against `switch_setpoint`, `affdz_local` and `setpoint_droop` | Design argument: the rule contains the anchored rule (trust 1) and an absolute local rule (trust 0) as special cases, so with equal fitting it should not be worse in sample. Out of sample this is an open question. **The pilot gives mixed support:** at PV 1.0 its hybrid arm had the lowest cost of the non-oracle arms; at PV 1.5 the tuned droop and the fixed local rule had a lower cost than the hybrid at both ages. The proposed rule differs from that hybrid, so the pilot neither confirms nor refutes H2. |
| H3 (pair) | On the primary set, `aware` dominates `hold` on the pair (losses, any-bus violation share) by the rule of §7.2, and no baseline dominates `aware`. | Holds against `hold`. Against `droop_local`: lower losses predicted, no advantage on violations predicted (see N3) | Pilot, PV 1.5: `hold` had the lowest losses and the highest violation share of the local arms other than `none`; tuned droop had the lowest violation share and higher losses. Indicative only. |
| H4 (age) | Under common-mode outage, the paired difference `aware` − `hold` in `J_eval` is more negative for ages above 4 h than for ages up to 15 min. The full rule has a lower `J_eval` on the primary set than its "no age term" and "no command" ablations (DC §7). | Holds for the age contrast and for "no command"; uncertain for "no age term", because the drift term may already carry most of the effect | The trust weight is the element that separates the rule from published classes. If the "no age term" ablation is not worse, the paper says so and the age term is not presented as the source of any gain. |
| H5 (stability) | For every fitted method, after the slope cap, the certificate rate of DC §9 is below 1 on the sampled sensitivity set, with the margin (set: 13,344 sensitivities per PV scale; margin: the largest distance of 2,880 independent hold-out sensitivities to that set, 0.0024 and 0.0033 p.u. per MVAr at PV scale 1.0 and 1.5; one uniform cap of 19.1 MVAr per p.u.), for all 64 link patterns. No test rollout shows a sustained oscillation of reactive power (detector: 20 successive one-minute steps of an inverter that change direction each time, each above 1 % of its rating; threshold: at most 0.01 % of inverter-minutes, mean over the primary set). | Holds | The cap is applied before fitting (DC §8), so the first part holds by construction on the sampled set and is a verification, not a finding. The second part is empirical: rollouts visit operating points outside the sampled set. |

### 4.2 Predicted non-wins

These are predictions with the same standing as H1–H5. Each is reported in the main text whether or not it comes
true. A "tie" means that the paired interval lies inside ±Δ; otherwise the result is "inconclusive", not a tie.

| ID | Condition | Prediction |
|---|---|---|
| N1 (very short ages) | Availability 1.0, and ages below one command period in any cell | `hold` is close to the reference. `aware` ties with `hold` on `J_eval`. |
| N2 (very long outages) | Availability 0.0, and ages above 24 h | The trust weight is near zero, so `aware` reduces to its absolute rule. It ties with `droop_local` and `affine_local`. |
| N3 (violations at high PV) | PV scale 1.5, any-bus violation share and violation integral taken alone | Tuned droop is already strong. `droop_local` is no worse than `aware`, and may be better. Any gain of `aware` is in losses. |
| N4 (topology change during an outage) | The command was computed for the base topology and the network is on another configuration (§8.3) | The anchor loses value. `aware` is not better than `droop_local` or `affine_local`, and at short ages it may be worse, because it trusts a command that no longer fits. |
| N5 (non-local information) | Availability 0.5 or lower | No local rule, `aware` included, reaches the always-connected reference: the gap stays above Δ_J for every local method. Part of the central optimum needs information that one inverter does not have. |

### 4.3 Hypotheses of the confirmatory run (v0.3, written after the validation results)

| ID | Hypothesis, on the primary set, separately in each task | Validation result that led to it |
|---|---|---|
| R1 | `aware_sharp` has a lower mean `J_eval` than each of the ten baselines other than `switch_setpoint`: a win by §10.5 in every one. | Lower by 1.4 % to 88 %, all intervals excluding zero |
| R2 | Against `switch_setpoint`: in `pcc0` a win on `J_eval`; in `loss` and `pccreq` the cost is **not worse** (upper limit of both intervals at most Δ_J). | `pcc0` -1.8 %; `loss` -0.3 % and `pccreq` -0.3 %, neither clearly different from zero |
| R3 | Against `switch_setpoint`: fewer minutes with a violation, a win by §10.5 in each task. | -37.5 %, -10.2 % and -9.7 % (0.07 to 0.08 percentage points) |
| R4 | Against `hold`: `aware_sharp` dominates on the physical endpoints (§7.2) in `pcc0` and `pccreq`. In `loss`: a win on violation minutes; no statement on losses. | Cost -32 % to -47 %; losses +0.3 % (`loss`, not significant), -1.5 %, -2.6 % |
| R5 | The age term matters in `pccreq` only: `aware_noage` has a higher `J_eval` there. In `loss` and `pcc0` no gain from the age term is claimed. | `pccreq` -5.7 %; `loss` +0.1 %, `pcc0` -0.4 %, neither clearly different from zero |
| R6 | H5 with `aware_sharp` included. | Certificate met by construction; the oscillation metric was added on 2027-01-01 |

R1, R2 (`pcc0`) and R3 use the win rule and the Holm family of §10. "Not worse" in R2 is a non-inferiority statement with the margin
Δ_J; the largest of the upper limits of the two intervals decides. If a part fails, the paper says so and the claim is reduced to
the parts that hold. **By the stop rule S-2 as drafted in v0.2, a claim of a lower cost than the best baseline is supported on
validation weeks in `pcc0` only.** It is therefore not made for `loss` and `pccreq`.

## 5. Data split and the test-week rule

1. The split is the rule of DC §3, fixed on 2026-12-30 before any run of the new code (D-032). By that rule the
   366-day profile year gives 33 training weeks (226 days), 10 validation weeks (70 days) and 10 test weeks
   (70 days). If the code counts differently, the rule governs and the difference is logged.
2. **Test weeks are read once**, by the confirmatory run, after the lock. No fitting, tuning, model selection,
   headroom measurement, figure, debugging run or sanity check reads them before that. This includes the central
   optimum on test weeks.
3. Enforcement (DC §3): `scenarios.sample(split="test")` raises unless `allow_test=True`, and only
   `scripts/commloss_run.py --confirm` passes it. A test in `tests/` checks both. Every development run writes the
   week indices it read to its log; the lock step checks that none is a test week.
4. No sample and no rollout crosses from one split into another. The command instant and the evaluated instant must
   lie in weeks of the same split; a sample that does not is discarded. *(Addition to DC §3, which fixes the weeks but
   does not state this for long command ages. To be copied into the DC.)*
5. Training weeks are used for fitting. Validation weeks are used for choosing among restarts, for every tuning
   choice, for the headroom measurement, for the smallest effects of interest and for the stop rules. Validation
   results are development results and are reported as such.
6. The test weeks are not untouched data in a strict sense. §12 states exactly how the profile year was used before
   the split existed.

## 6. Methods compared and the equal-budget rule

1. Methods: the policies of DC §7 (eleven baselines and the proposed rule: `unity`, `hold`, `hold_timeout`, `default1547`, `droop_shared`,
   `droop_local`, `affine_local`, `affdz_local`, `switch_local`, `switch_setpoint`, `setpoint_droop`; proposed: `aware_sharp`). `affdz_local`,
   `switch_local` and `switch_setpoint` were added after validation results were seen (§12, items 4, 4a and 4b), each time to make the
   comparison harder for the proposed rule. References, never counted as baselines: "always
   connected" and "continuous" (DC §5). A local rule can do better than "always connected", which holds each command
   for 15 minutes; "continuous" is the reference used for gap closure. Neither is a proven bound for `J_eval`.
2. The list is closed at the lock. No baseline is removed after the lock. A baseline added later (for example at a
   reviewer's request) is fitted on training and validation weeks with the same budget and is labelled post hoc.
3. One parameter set per method for the whole grid. No method is refitted per cell, per topology or per availability
   (reading of DC §8: fitting samples are drawn over topologies, PV scales and the age mixture of DC §6).
4. **Equal budget (DC §8):** every method with parameters gets the same training samples, the same loss, the same
   optimiser and settings, the same number of steps and the same number of random restarts; the restart with the
   lowest validation `J` is kept. The number of parameters of each method is reported.
5. Optimiser settings: Adam, learning rate 0.03, 600 steps, 6 restarts, a pool of 100 batches of 448 samples, 8
   validation batches, validation every 50 steps, best state of each restart kept. They were chosen on training and validation weeks before the lock. If settings are searched, the
   same search with the same number of trials is run for every fitted method, and each method keeps its own best
   setting. Settings are never searched for the proposed rule alone.
6. Under-fitting check for baselines: if the validation `J` of any fitted method is still falling at the last step
   (criterion: the lowest validation `J` of the kept restart improves by more than 0.5 % over the last 50 steps; the
   validation curve of every restart is stored in `train.json`), the number of steps is raised for every method.
7. Time-outs (`hold_timeout`, `switch_local`, `switch_setpoint`) are fitted by gradient like every other parameter:
   training uses a steep sigmoid in the logarithm of the age, evaluation and validation use the hard switch. There is
   no grid search (v0.1 said otherwise; the code never had one). All times are fitted in the logarithm. In addition to the
   criterion of item 6, no rule may cost more than 0.5 % above one of its own special cases on the validation batches
   (`analysis.NESTED`); otherwise the budget is raised for all methods.
8. The slope cap from the certificate is applied to every method alike, before fitting (DC §8, §9).
9. `default1547` and `unity` are untuned by definition. Their role is the fallback used in one published field deployment (unity, arXiv 2305.06702) and the default curve of IEEE 1547-2018. A win over them alone is never
   reported as the result.

## 7. Endpoints

### 7.1 Primary endpoints
- `J_eval` (DC §4): the single pre-declared scalar.
- The pair: mean feeder losses in kW, and the share of minutes with any bus outside 0.95–1.05 p.u. (DC §4).
- In the tasks with a substation target, additionally the mean absolute tracking error in MVAr. Tracking and losses
  pull in opposite directions there, so the pair alone would not show what a rule gives up.

### 7.2 Dominance rule (DC §4, made operational)
Method A dominates method B on the physical endpoints (the pair, or the three endpoints of a substation task) if, for each member, the upper limit of the 95 % paired interval of A − B
is not above that member's Δ ("no worse"), and for at least one member the comparison is a win for A by the rule of
§10.5 ("better"). If A is better on one member and worse on the other, the text names the trade-off and uses neither
"dominates" nor "outperforms".

### 7.3 Primary set
The primary set is the 144 cells with availability in {0.9, 0.7, 0.5, 0.2}, mean outage duration in
{1 h, 4 h, 24 h}, PV scale in {1.0, 1.5} and the six topologies, independent per-link outages, command computed on
the true topology. Each cell has equal weight. The end points of the availability axis (1.0 and 0.0) are limiting
cases with their own predictions (N1, N2); they are reported in the same tables and are not pooled into the primary
mean. This choice is made before any result and is stated in Methods.

### 7.4 Secondary endpoints (reported for every method and cell, descriptive)
Share of bus-minutes in violation, violation integral, worst excess, mean absolute reactive power (DC §4); gap
closure against the "continuous" reference; number of parameters; computing time per inverter and tick.

## 8. Experimental grid

1. **Communication:** availability {1.0, 0.9, 0.7, 0.5, 0.2, 0.0} × mean outage duration {1 h, 4 h, 24 h} (DC §6).
   At availability 1.0 and 0.0 the duration has no meaning, so there are 14 communication settings.
2. **Plant:** PV scale {1.0, 1.5} × six topologies (DC §2). Total 168 cells; 144 of them form the primary set.
3. **Stress conditions (secondary, reported separately, never pooled with the primary set):**
   - Common-mode outage: all six links fail together (DC §6). Settings (availability, mean outage): (0.9, 4 h),
     (0.7, 4 h), (0.5, 4 h), (0.2, 4 h), (0.2, 24 h), all six topologies. The cost is also reported by age of the last
     command (0–15 min, 15–60 min, 1–4 h, 4–24 h, above 24 h). Used for H4.
   - Topology mismatch: the central command is computed for the base topology while the network is on one of the
     five other configurations (DC §6). Settings: (1.0, –), (0.7, 4 h), (0.2, 24 h). Used for N4.
4. **Second feeder (stated extension E1):** refitted with the same budget and split, reported separately. The feeder
   named in v0.1, `mvrural_x2`, was measured on 2026-12-31 on training weeks and is not a useful test: its six inverters
   together can move a voltage by at most 0.005 p.u., while without control the highest voltage reaches 1.06 p.u. and
   16 % of the sampled instants are above 1.05. No rule for these inverters, ours or a baseline, can change that. The
   confirmatory run uses `case33bw` only. A second feeder may be added later as an extension with its own fits and its own
   dated note; it is reported separately and changes no statement of §4.3. If none is run, the paper states that the
   results rest on one feeder.
5. **Rollouts:** every cell is simulated on every test week, minute by minute, for every method and both
   references, with the same noise and the same outage realisation for all methods (common random numbers; seed tree
   of DC §2). Number of seeds per cell: **3** (v0.2 had proposed at least 5; §12 item 4e gives the reason). Start of a weekly rollout: no reactive power, every link up at
   the first command instant (except at availability 0); day 0 of the week is burn-in and is not counted. Identical for
   all methods.
6. All 168 cells and both stress conditions are reported in full, in the supplement at least. No cell is dropped
   after the run.

## 9. Ablations and sensitivity runs

Confirmatory ablations (on the primary set, fitted with the same budget; DC §7), one Holm family of seven: `aware` (trust falls
exponentially, exponent 1), `aware_noage`, `aware_nocommand`, `aware_sharp_nodrift`, `aware_sharp_noanchor`, and for completeness
`aware_nodrift` and `aware_noanchor` (exponent 1). `setpoint_droop` serves as the anchored rule without trust weight.

Sensitivity runs, descriptive, listed before the lock:
- `J_eval` recomputed with the penalty weight ten times smaller and ten times larger, to show whether the ranking
  depends on the weight.
- The cost of the slope cap: each fitted method without the cap, on validation weeks only, to report what the
  certificate costs. An uncapped rule is never a claimed method.
- Number of restarts halved and doubled, for the proposed rule and for the best fitted baseline.
- Measurement noise on the local voltage: not part of this plan; a stated limit. If it is run later, it is exploratory.

Anything else is exploratory and is labelled so.

## 10. Statistics

1. **Unit.** One simulated week (the mean over its six counted days), one cell and one seed. Comparisons are paired:
   same week, same cell, same seed, same noise and outages. The analysis code refuses an unbalanced design.
2. **Dependence.** Days of one week are not independent, because outages and command ages run across midnight.
   Resampling therefore uses whole weeks.
3. **Intervals.** Paired block bootstrap, two stages: test weeks are resampled with replacement, then seeds within
   each drawn week; 10,000 resamples; percentile 95 % intervals. Because there are only ten test weeks, a week-level
   paired t-interval (9 degrees of freedom, seeds averaged within the week) is reported beside every bootstrap
   interval.
4. **Smallest effects of interest (Δ).** One rule for all: a difference below 1 % is not worth reporting as a gain.

   | Task | Δ_J (kW) | Δ_loss (kW) | Δ_viol (percentage points) | Δ_q (MVAr) |
   |---|---|---|---|---|
   | `loss` | 0.22 | 0.22 | 0.05 | – |
   | `pcc0` | 0.30 | 0.23 | 0.05 | 0.005 |
   | `pccreq` | 0.44 | 0.23 | 0.05 | 0.005 |

   Δ_J and Δ_loss: 1 % of the mean cost and of the mean losses of the best baseline on validation weeks. Δ_viol: 1 % of the 5 %
   of time that EN 50160 leaves outside its voltage band; about five minutes a week. Δ_q: 1 % of the largest request
   (0.5 MVAr). Gap between the best baseline and the central optimum, for scale: 0.68, 3.91 and 15.73 kW. The values were set
   on 2027-01-01, **after** the validation differences had been seen. They do not use those differences, but they are not
   blind to them, and the paper says so.
5. **Win.** A comparison is called a win only if (a) the paired 95 % interval excludes zero under both procedures of
   item 3, (b) its Holm-adjusted p-value is below 0.05, and (c) the point difference exceeds the Δ of that endpoint.
   Otherwise it is a tie (interval inside ±Δ under both procedures), a loss (the same three conditions in the other
   direction) or inconclusive.
6. **Multiplicity.** The pre-listed primary comparisons are the proposed rule against each of the eleven baselines on `J_eval`
   and on every physical endpoint, on the primary set pooled over both PV scales: 33 comparisons in the loss task, 44 in
   a substation task, one Holm family per task. R1 and R2 use the `J_eval` rows; R3 and R4 the physical endpoints. The ablation contrasts (seven, on `J_eval`) form a second Holm
   family. H1, H4, H5, N1–N5, per-cell results, stress conditions and the second feeder are reported with
   unadjusted 95 % intervals and are not called confirmatory wins.
7. **Bootstrap p-value.** The smallest level at which the percentile interval excludes zero, two-sided. All of this
   section is implemented in `src/cvvbench/commloss/analysis.py` and tested on data with known answers.
8. **Per-cell reporting.** For each of the 168 cells the table gives every method's `J_eval`, the paired difference
   to the proposed rule with its interval, and the method with the lowest value. The summary states in how many cells the
   proposed rule was lowest, and for each baseline in how many cells it was lower.
9. **Failed runs.** A run that fails for a technical reason is repeated with the same seed. A method that diverges
   in a rollout keeps the cell; its value is reported and it is named as a failure of that method.

## 11. Wording rules

- Not used: "first", "novel", "guarantee" for voltage limits, "resilience guarantee", "safe", "all operating
  points", "optimal" for a local rule, "beats every baseline", "in all cases".
- Stability is always written as: contraction "on a sampled set of sensitivities with a stated margin", with the
  size of the set and the margin given.
- A baseline that wins somewhere is reported where it wins: in the abstract if it wins on a primary endpoint,
  otherwise in the Results text and the per-cell table.
- Every number is quoted with its denominator: which cells, which weeks, how many seeds.
- "Win", "tie", "loss", "inconclusive" and "dominates" are used only with the meanings of §7.2 and §10.5.
- The proposed rule is called a fitted local rule with its number of parameters. It is not called a neural network
  or a learning algorithm.
- Development results (training and validation weeks) are never quoted as results of the study.
- The literature statement carries its limit: searches were abstract-level and without IEEE Xplore until the
  searches of `docs/PAPER_CONCEPT.md` §9 are done.
- "Pre-specified (hash-recorded)" is the default description of this plan. "Pre-registered" needs a public time
  stamp (§13 item 6).

## 12. Disclosure: everything run before the lock

This list goes into Methods. It is complete only when the slots are filled.

1. **Exploratory pilot, 2026-12-30** (`AGENT_REPORTS/phase4/pilot_code/commloss_headroom/`, commit 95f09b9). On
   `case33bw`, base and five tie-switch configurations, PV scale 1.0 and 1.5. It tuned a shared droop curve, a
   local rule and a hold-plus-correction rule and printed losses, violation shares and a cost for command ages of
   15 and 60 minutes. Own seeds, no intervals. The script `headroom.py` also holds arms for 1 h and 4 h holds and
   for a command taken from the base topology; their outputs are not in the pilot's README, and whether they were
   seen is not recorded. **The pilot's snapshots were drawn at random over the whole profile year.**
   The split of §5 did not exist then, so the pilot's fitting and evaluation samples include time steps that now
   lie in test weeks. The lead saw its tables before this direction and the form of the proposed rule were chosen,
   and they are in the public repository. The pilot used no Part 1 learner, tuning draw or evaluation draw.
2. **Part 1 computations on the same feeder and year.** The identifiability and value gates and the timing runs of
   Part 1 used the full profile year on `case33bw`, with no communication loss. Their result (perfect sensitivity
   knowledge is worth under 0.5 % of the no-control cost in all 15 cells) motivated this study.
3. **Second headroom measurement, 2026-12-30** on branch `commloss-fallback`
   (`AGENT_REPORTS/phase4/pilot_code/commloss_headroom2/`, README and `results/tables.md`), NumPy, global search
   with the same budget for every rule, a hard-constrained optimum as reference, training and validation weeks
   only (selection on validation weeks 3 to 43, numbers from weeks 8 to 48). What it showed: on the age mixture the
   proposed rule was below every listed baseline (1.7 % at PV scale 1.0, 5.0 % at 1.5, paired intervals excluding
   zero), but a per-inverter affine rule with dead band that uses no command (`affdz_local`) came within 0.4 % and
   2.0 % of it, the age term added nothing, and holding the last command cost about three times the optimum at PV
   scale 1.5. Variants run: slope caps of 1, 2 and 4 times the default slope and 19.1 MVAr per p.u.; ablations;
   the voltage-regulation objective of Part 1; a follow-up with a substation reactive-power term (suffix `_pcc`).
4. **Development runs** of the new code on training and validation weeks, 2026-12-30
   (`AGENT_REPORTS/phase4/commloss_pilot/`): smoke runs (tag `smoke`, discarded) and one pilot (tag `pilot`: 150
   steps, 2 restarts, 3 validation weeks in the week-long runs). **Changes made after a validation result was
   seen:** (a) `affdz_local` was added to the baselines after item 3; (b) the pilot and item 3 both show that the
   age term does not help, so the rule proposed for the confirmatory run is to be fixed before the lock as either
   `aware` or `aware_noage`, on validation data, and the other is reported as an ablation; (c) the unrolled
   gradient was replaced by the exact implicit gradient for speed (same gradient to 1e-6, tested).
4a. **Follow-up headroom run with a reactive-power target at the substation**, 2026-12-30, validation weeks only
   (`AGENT_REPORTS/phase4/pilot_code/commloss_headroom2/`, files with suffix `_pcc`; NumPy, global search, five
   report weeks). Cost: losses + voltage penalty + 0.5 MW per MVAr² × (exchange − request)². Two request models:
   B1, request zero; B2, request redrawn every hour, uniform in ±0.5 MVAr. Seen: the proposed rule is below the
   best single baseline on the age mixture in all five weeks, by 3.0 kW-equivalent (11 %) and 4.8 (10 %) in B1 and
   by 11.6 (17 %) and 14.6 (16 %) in B2, at PV scales 1.0 and 1.5. Not wins seen: ties at command ages of 5 to 30
   minutes; a loss when no command was ever received (+0.7 and +3.2 against `affdz_local` in B1); in B2 an ideal
   per-age choice between the baselines (hold or `setpoint_droop` while the command is young, a local rule after)
   matches the proposed rule at PV 1.0 and nearly at PV 1.5. The age term is useless in B1 and essential in B2.
   **Changes made after this result was seen:** (a) the task with a substation target was added to the study
   (`--task pcc0`, `--task pccreq`), because the loss-only task leaves almost no room for any command-based rule
   (item 3); (b) the baseline `switch_local` (hold until a tuned per-inverter timeout, then the rule of
   `affdz_local`) was added, because the per-age result shows that a switch can match a blend. Both changes were
   made on validation data and before any confirmatory run. Which tasks enter the primary set was
   decided on 2027-01-01 (item 4d).
4b. **Review of 2026-12-31**, no new result used beyond items 3 to 4a. (a) The baseline `switch_setpoint` (the command with
   its local correction until a tuned per-inverter timeout, then the rule of `affdz_local`; 48 parameters) was added:
   the "ideal per-age choice" of item 4a is this rule, and `switch_local` holds the command without correction, so it was
   weaker than what item 4a had already shown to match the proposed rule. (b) The report of v0.1 pooled all 14
   communication settings; it now uses the primary set of §7.3, both intervals, the Holm family and the win rule of
   §10. The pooled numbers in `AGENT_REPORTS/phase4/commloss_pilot/` include availability 0 and 1 and must not be quoted
   for the primary set. (c) The second feeder was measured before any code was written for it (§8 item 4). (d) The first full development run (code 69a61bd) is replaced by a new one; its first training step showed the reason: `hold_timeout`
   (validation cost 0.1676 MW) had ended above `hold` (0.1601 MW), which it contains, because its time scale was linear and a fit
   could move it by about 18 hours only. The logarithmic scale is applied to the time-outs of the baselines and to the
   trust times of the proposed rule alike. All methods are fitted again.
4c. **First complete development run**, 2027-01-01, workstation, code 5d6394a, tag `full`: 102 fits, 10 validation weeks, one
   seed. `aware` against the best baseline `switch_setpoint`, cost: `loss` -0.3 % (interval includes zero), `pcc0` -1.7 %,
   `pccreq` **+0.8 % (worse)**, tracking +3.7 % worse in `pccreq`; violation minutes -33 %, -12 %, -9 %. The age term
   helped in `pccreq` only. **Change made after this result was seen** (D-037, redesign round 1 of at most 2): the rule
   `aware_sharp`, whose trust falls as exp(-(age/T)^n) with n fitted per inverter (60 parameters instead of 54).
4d. **Development runs of `aware_sharp`**, 2027-01-01: container, tag `dev2` (`pcc0`, `pccreq`), then workstation, tag `full`,
   all tasks and baselines, code ddb6f5c, with two more ablations. Cost against `switch_setpoint`: -0.3 % (not significant),
   -1.8 %, -0.3 % (not significant). Lowest mean cost of all methods in `pcc0` and `pccreq`; in `loss` equal to `aware` within
   0.05 %. **Decisions taken after this result was seen** (D-039): the proposed rule is `aware_sharp`; the hypotheses of §4.3; the
   Δ values of §10.4; all three tasks enter the confirmatory run. The baselines were not fitted again, because nothing about
   them or their budget changed.
4e. **Seed check**, 2027-01-01, container, tag `dev2`, validation weeks, `switch_setpoint`
   and `aware_sharp`. The differences repeat with a second seed (cost in `pcc0` -0.53 and -0.53 kW, in `pccreq` -0.14 and
   -0.15 kW; violation minutes -0.06 to -0.08 percentage points). The uncertainty comes from the weeks: going from three to
   five seeds would lower the standard error of a difference by at most about 11 % (`pccreq` cost), and by 3 % or less for
   the other costs, losses and violation minutes. Hence three seeds.
4f. Added on 2027-01-01 without a change to any rule or cost: the oscillation metric of H5, the "not worse" column, and the
   start of one process per PV scale in the confirmatory run.
5. **Constants.** The constants of the DC (tick, command period, relaxation, penalty weight, margin, PV scales, noise
   levels, availability and duration grids) were set on 2026-12-30 after the pilot and before any run of the new
   code. The PV scales are those of the pilot.
6. **Literature.** The check of 2026-12-30 was a web search by an AI agent, mostly at abstract level. On 2026-12-31 six
   search groups were run in OpenAlex and the leads were checked in Crossref, OpenAlex and arXiv
   (`AGENT_REPORTS/phase4/commloss_literature_2026-12-31.md`). IEEE Xplore and Scopus were not searched.

## 13. Lock procedure

1. Every slot of §16 is filled. Status line reads "LOCKED" with a version and date.
2. All fitting and all model selection are finished. The parameter file of every method is final.
3. The test suite passes, including the tests of the test-week guard (§5 item 3). The logs of all development runs
   show no test week.
4. The professor's approval of the direction is recorded (D-038).
5. The lead records in DECISION_LOG, as one new decision: the git commit; the SHA-256 of this plan, of the DC and of
   every parameter file; and one hash over the code tree of the study. `scripts/commloss_run.py lock`
   computes them: this plan, `prereg/commloss_analysis.json`, the DC, the stability note, the study code and the grid,
   plant and data code it uses, the tests, the feeder files, the lock file of the packages and the installed versions
   (PyTorch included), the certificate, and every trained parameter file. It refuses while a slot or a decision is open,
   a parameter file is missing, a change is uncommitted, a stored development result holds a test week, or a test fails.
   `lock --check` lists what is open and writes nothing. The Part 1 freeze script must not be used: it would create `prereg/SHA256SUMS` and unlock
   the Part 1 draws.
6. A public time stamp (deposit of the hashes on OSF or Zenodo) is made only with the user's go-ahead. Without it
   the wording is "pre-specified (hash-recorded)".
7. The confirmatory run is started once, on the workstation, by `scripts/commloss_run.py --confirm`, with the settings
   recorded in the lock. Every step is logged in `prereg/commloss_confirm_log.jsonl` with the hash of its output. A
   finished step cannot be run again under the same lock; a step cut off by a crash or a power cut may be started again
   with the same seeds, and each attempt stays in the log. The log is a record, not a protection against intent.

## 14. Deviations policy

- After the lock, any change to the plan, the DC, the code tree or a parameter file is an amendment: dated,
  reasoned, logged in DECISION_LOG with old and new hashes, and reported in Methods.
- A bug found after the lock is shown by a failing test on training or validation data before it is fixed. No
  outcome on test weeks is read to decide whether or how to fix it. All methods are re-run for the affected cells.
- If any test-week outcome had been seen before an amendment, the amendment is labelled "post-results" and both
  versions are reported.
- No method is refitted after test results are seen. No endpoint, Δ, cell set or comparison list is changed after
  the lock.
- Analyses not listed in this plan are exploratory and are labelled so.

## 15. Stop rules

| ID | When | Condition | Consequence |
|---|---|---|---|
| S-1 (room) | Validation headroom run, before the lock | H1 fails on validation weeks: at availability 0.7 or lower, `hold` and `unity` are both within Δ_J of the always-connected reference | Communication loss costs too little on this feeder for a method paper. The study is reduced to the benchmark (the availability sweep) and the stability result, or stopped. Decision by the user and the professor. |
| S-2 (method) | Validation, before the lock | On the primary set, on validation weeks, `aware` does not beat the best baseline (the baseline with the lowest validation `J_eval`) by Δ_J | At most two redesign rounds (one was used, D-037). Each round is logged in DECISION_LOG with what changed and why, and every fitted baseline is refitted with the same budget after it. If the condition still fails, **the claim is reduced to the benchmark and the stability result**: `aware` is reported as one of the methods compared, with its measured result, and the paper makes no method claim. |
| S-3 (certificate) | Before the lock | A method cannot meet the certificate at the stated margin | That method is reported as "not certified" and leaves the certified comparison. If `aware` cannot meet it, claim 3 of §3 is withdrawn. |
| S-4 (integrity) | Any time | A development run is found to have read a test week | The fact is disclosed. Results that depend on the affected weeks lose the word "confirmatory". |
| S-5 (time) | 2027-01-31 | The lock has not been made | Scope is cut in this order: second feeder, sensitivity runs, topology-mismatch condition. The split, the baselines, the equal budget and the statistics are never cut. |
| S-6 (after the run) | Confirmatory run done | Any outcome | The outcome is reported as it is. If H2 fails on test weeks, the paper reports that, with the benchmark and the stability result. A changed method run afterwards is exploratory and is labelled so. |

Redesign rounds use validation weeks repeatedly, so validation gains are biased upwards. The test weeks are the
guard against this, which is why they are read once.

## 16. Slots

All filled on 2027-01-01 (v0.3): S-1 (§10.4), S-2 (§8.5), S-3 and S-13 (§15), S-6 (§8.4), S-9 (§4.1, H5), S-10 (§9), S-11 (§12).
Filled on 2026-12-31 (v0.2): S-4, S-5, S-7, S-8, S-12, S-14, S-15. The decisions that the code reads stand in
`prereg/commloss_analysis.json`: the proposed rule, the tasks, the number of seeds and the values of §10.4.
