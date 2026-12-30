# Headroom pilot 2: Volt/VAR between central commands (2026-12-30)

**Status: exploratory, development data only. No claim of the paper rests on it; it decides whether the planned
age-aware local rule (design contract `docs/COMMLOSS_DESIGN.md`, section 7) has room over strong baselines.**
It replaces the first pilot (`../commloss_headroom/`), whose optimum, droop search, ages and topology handling were weak.

A follow-up on a second task (reactive-power exchange at the substation, files with suffix `_pcc`) is at the end of this file.

## Data split (binding, design section 3)

Week `w = day // 7` of the 366-day profile year. `w % 5 == 4` is TEST and **is never sampled here**
(`hr2.sample_minutes` asserts it for the evaluation instant and for the oldest command instant; there is no code
path with a test split). `w % 5 == 3` is validation, split in two halves:

| set | weeks | use |
|---|---|---|
| training | all weeks with `w % 5` in {0, 1, 2} (33 weeks) | fitting every tuned rule |
| selection | validation weeks 3, 13, 23, 33, 43 | choosing among the candidates of each rule; choosing the "best baseline" per age |
| report | validation weeks 8, 18, 28, 38, 48 | **every number in the tables below** |

The first day of each week is excluded as an evaluation instant so that the oldest command (24 h earlier) lies in
the same week, hence in the same set.

## Setup

- Feeder `case33bw` with the 6 declared PV inverters; six topologies (base + the five family-(ii) tie-switch
  configurations T1..T5), equal number of snapshots each. PV scale 1.0 and 1.5 (multiplies PV power and rating).
  `qmax_i = min(0.44 S_i, sqrt(S_i^2 - p_i^2))`.
- AC truth: the Z-bus fixed point of `cvvbench.plants.fixed_point_ac.ACPlant` (same matrices, batched), tolerance
  1e-11; exact sensitivities by implicit differentiation, checked against finite differences (`selftest.py`:
  relative error of cost gradients 1e-6, of rule-parameter gradients 1e-8).
- Time: evaluation instant `t` (uniform over the minutes of the set's weeks); the command was computed at `t - age`
  for age in {0, 5, 14, 30, 60, 120, 240, 720, 1440 min}, plus age = infinity (no command ever: `q0 = 0`, `p0 = 0`,
  `v0 = 1`). Same snapshot `t` for every age, so ages are paired. Profiles: SimBench 2016 aggregate shapes,
  15-min values linearly interpolated to 1 min; multiplicative Ornstein-Uhlenbeck noise per element, sampled exactly
  at the needed instants (load SD 3 %, time constant 15 min; PV SD 10 %, 5 min; PV clipped to [0, S]), as in
  `cvvbench.data.exo`.
- Central command: `q0 = argmin J` over the box, `J = loss_MW + 1000 * sum_buses max(|V-1| - 0.045, 0)^2`
  (LAM 1000, MARGIN 0.005), solved by a batched sequential box-QP with exact gradients and a Gauss-Newton Hessian
  (agrees with multi-start SciPy L-BFGS-B to 1e-11 in cost; the last QP step is at most 5.3e-6 MVAr in every case; some batches stop at the cap of 120 iterations or at a line search that can no longer improve at numerical precision, counts in the tables). The
  inverter stores `q0_i`, its PV power `p0_i` and its voltage `v0_i` at that instant.
- References on every report snapshot: (a) **hard-constrained optimum**: minimum losses subject to 0.95-1.05 at
  every bus and the box, SLSQP with exact gradients from five starts (the two penalised optima, zero, two random);
  when no feasible point exists the largest excess is minimised first (phase 1) and losses are then minimised
  subject to that excess; (b) the minimiser of `J_eval` (penalty without margin); (c) the fresh central command
  (what every command rule gives at age 0).
- Rules (all are static fixed points of the local loop `q <- q + 0.35 (clip(target, +-qmax) - q)`, iterated from
  q = 0 until the step is below 1e-10 MVAr, at most 400 steps; a snapshot whose residual exceeds 1e-6 MVAr is
  counted as not converged). Units inside rules: q and p divided by the rating S, v in p.u., age in minutes.

| name | target / S | tuned parameters |
|---|---|---|
| `none` | 0 | 0 |
| `default1547` | curve 0.92/0.98/1.02/1.08, saturation at qmax | 0 |
| `droop_shared` | `-k dz(v - vc; d)`, one curve for all | 3 |
| `droop_local` | the same per inverter | 18 |
| `affine_local` | `a_i + c_i p_i - k_i (v_i - 1)` | 18 |
| `hold` | `q0` (clipped to the current limit) | 0 |
| `setpoint` | `q0 + c_i (p_i - p0_i) - k_i (v_i - v0_i)` | 12 |
| `aware` (proposed) | `w (q0 + c1 (p - p0) - k1 (v - v0)) + (1 - w) (a + c2 p - k2 dz(v - vc; d))`, `w = exp(-age/T - abs(p - p0)/P)` | 54 |
| `affdz_local` | `aware` with `w = 0` (ablation "no command": affine rule with dead band) | 30 |
| `aware_noage`, `aware_nodrift`, `aware_noanchor` | ablations `T = inf`, `P = inf`, `c1 = k1 = 0` | 48, 48, 42 |

  Every voltage gain (`k`, `k1`, `k2`) is bounded by the same cap, enforced by the box of the parameter, never by
  a penalty. Main cap: twice the default-curve slope, `2 * 0.44 S / 0.06` (10.5 MVAr per p.u. at PV 1.0, 15.7 at
  PV 1.5). Sensitivity: x1, x4, and 19.1 MVAr per p.u. for every rule at both PV scales (the uniform slope the
  stability certificate allows at PV 1.5; at PV 1.0 it allows 21.8).
- Training, **identical for every tuned rule**: cost = mean `J` (with margin) on 1440 training snapshots (240 per
  topology), one age per snapshot with equal counts over the ten ages. Search per rule: four L-BFGS-B runs with
  exact gradients, 100 iterations each (start 0 a fixed structured default; start 1 a nested warm start from the
  simpler trained rule it contains, or a perturbed default when there is none; start 2 a perturbed default; start 3
  uniform in the box), plus one differential-evolution run (population 30, 25 generations = 780 cost evaluations
  for every rule, on a fixed 240-snapshot subset) polished by a fifth L-BFGS-B run of the same length. The
  candidate with the lowest mean `J` on the selection set (1200 snapshots x 10 ages) is kept. The cap-sensitivity
  runs x1 and x4 use a shorter search for every rule (three L-BFGS-B runs of 60 iterations, no DE).
- Report set: 1800 snapshots per PV scale (300 per topology), the same snapshots at every age.
- Intervals: percentile bootstrap, 2000 resamples of snapshots, stratified by topology; paired differences use the
  same resamples. "Best baseline" at an age = the baseline (none, default1547, droop_shared, droop_local,
  affine_local, hold, setpoint) with the lowest `J_eval` at that age **on the selection half**. The "ideal switch"
  row compares the proposed rule with the per-age best baseline at every age (a baseline family that holds the
  command or the setpoint rule up to a time-out and then switches to the best local rule).
- Base-topology-command condition: for report snapshots on T1..T5 the command (and `v0`) is computed on the base
  topology for the same loads and PV, and applied on the actual topology. Rules are not retrained for it.
- Second table: local rules tuned (same search) on the voltage-regulation objective of the existing OFO controller,
  `0.5 * sum_6 (V_i - 1)^2 + 0.5 * 0.2828 * ||q / 10 MVA||^2`, against its central optimum on the same snapshots.

## Seeds

`numpy.random.SeedSequence(20261231, spawn_key=(100 * pv_scale, set code {train 1, selection 2, report 3},
topology index))` for instants, noise and the training age assignment; start points `default_rng([20261231, 7,
rule index])`; DE seeds `1000 + rule index`; SLSQP random starts `default_rng([20261231, 99, 100000 * topology +
snapshot])`; bootstrap `default_rng(20261231)` (20261232 for the T1..T5 subset). Not the Part 1 seed tree and not
`COMMLOSS_ROOT`.

## Commands (Git Bash, from the repository root; one call per phase; 3 to 16 minutes each on this 8-thread laptop, which was shared with other jobs)

```
export PYTHONPATH="src;AGENT_REPORTS/phase4/pilot_code/commloss_headroom2"
P=AGENT_REPORTS/phase4/pilot_code/commloss_headroom2
.venv/Scripts/python $P/selftest.py                       # gradient and optimiser checks (slow, optional)
for pv in 1.0 1.5; do
  for ph in train ablate ofo eval; do .venv/Scripts/python $P/run_main.py $pv 2.0 $ph; done       # main cap
  for ph in train eval; do .venv/Scripts/python $P/run_main.py $pv abs19.1 $ph; done              # certified cap
  for cap in 1.0 4.0; do for ph in train eval; do
    HR2_R=3 HR2_MAXIT=60 HR2_GENS=0 .venv/Scripts/python $P/run_main.py $pv $cap $ph; done; done  # cap sensitivity
done
.venv/Scripts/python $P/analyze.py                         # results/tables.json, results/tables.md
```

Scenario sets and the SimBench shapes are cached outside the repository (`HR2_CACHE`, default the system temp
directory; SimBench-derived data are never written into the repository).

Files: `hr2.py` (plant, costs, optimisers, scenarios, rules, fixed point, gradients), `pipeline.py` (worker pool,
training search, references), `run_main.py`, `analyze.py`, `selftest.py`, `common.py`;
`results/main_pv*_cap*.json` (configuration, every candidate's training and selection cost, trained parameters,
diagnostics), `results/main_pv*_cap*.npz` (per-snapshot metrics on the report half), `results/tables.json` (every
number of the tables), `results/tables.md` (the tables below).

## Variants run (all of them; nothing was dropped)

| PV scale | slope cap | rules trained | search | phases |
|---|---|---|---|---|
| 1.0, 1.5 | x2 (10.5 / 15.7 MVAr per p.u.), **main** | 6 core rules + 3 ablations; 4 local rules on the OFO objective | full (4 L-BFGS-B + DE) | train, ablate, ofo, eval |
| 1.0, 1.5 | 19.1 MVAr per p.u. for every rule (certified at both scales) | 6 core rules | full | train, eval |
| 1.0, 1.5 | x1 (5.2 / 7.9) and x4 (21.0 / 31.5; the PV 1.5 value is above the certified 19.1) | 6 core rules | short (3 L-BFGS-B x 60 iterations, no DE) | train, eval |

Before these, one full-size run of PV 1.0 x2 was stopped during training because it would have exceeded the time
limit (no result was read from it), and several smoke runs with 20-24 snapshots per topology were made to test the
code; their outputs were deleted.

## Plain-language reading

All numbers are from the report half, main cap (x2) unless stated; `J_eval` and losses in kW, 95 % intervals in
brackets. "Local-only" means a rule that never uses a command.

**1. How much room is there at all?** Very little at PV 1.0, a few per cent at PV 1.5.

| PV | hard-constrained optimum | fresh central command | best local-only rule (`affdz_local`) | per-inverter droop | per-inverter affine | shared droop | default curve | no control |
|---|---|---|---|---|---|---|---|---|
| 1.0 | 20.29, 0 % violations | 20.31, 0 % | 20.54, 0.11 % | 21.19, 0.17 % | 20.81, 0.17 % | 23.19, 0.17 % | 29.93, 0.28 % | 49.06, 7.06 % |
| 1.5 | 24.36, 0 % | 24.58, 0 % | 26.03, 0.28 % | 26.85, 0.33 % | 27.81, 0.28 % | 29.94, 0.33 % | 36.00, 1.00 % | 119.50, 7.94 % |

(`J_eval`, share of snapshots with any bus outside limits.) The best local-only rule is within 0.20 kW (1.0 %) of the
hard-constrained optimum in losses at PV 1.0 and within 1.66 kW (6.8 %) at PV 1.5, with a small residual violation
share that the optimum does not have. So the whole prize for any use of central commands, at age 0, is about 0.23 kW
(1.1 %) at PV 1.0 and 1.45 kW (5.6 %) at PV 1.5, and it shrinks with the age of the command.

**2. Proposed rule against the best baseline of the design list** (none, default curve, shared droop,
per-inverter droop, per-inverter affine, hold, setpoint + correction). Averaged over the ten ages it is better at
both PV scales: -0.36 [-0.47, -0.29] kW (1.7 %) against the affine rule at PV 1.0 and -1.34 [-1.54, -1.19] kW
(5.0 %) against the per-inverter droop at PV 1.5. Against the per-age best baseline (an ideal "hold or setpoint
rule until a time-out, then the best local rule"): -0.20 [-0.28, -0.14] and -0.68 [-1.03, -0.47]. By age:

- age 0: identical to every command rule (by construction).
- age 5: **does not win.** PV 1.0: +0.007 [0.003, 0.012] against hold (loses, negligible size). PV 1.5: +0.09
  [-0.19, 0.28] against the setpoint rule (tie in `J_eval`; losses 0.19 kW worse, violation share 0.22 points better).
- age 14: PV 1.0 -0.11 [-0.28, -0.02] (wins, small); PV 1.5 -0.80 [-2.77, 0.22] (**tie**; losses 0.16 kW worse,
  violation share 0.33 points better).
- age 30: -0.07 and -0.40 [-1.00, -0.04] (wins; at PV 1.5 losses tie, fewer violations).
- age 60 to infinity: wins by 0.25-0.38 kW at PV 1.0 and 0.5-1.2 kW at PV 1.5, losses lower with intervals
  excluding zero and violation share equal or lower. From 120 min on the baselines are local-only rules, so this margin is
  the difference between the proposed rule's own fallback and the listed local rules, not a benefit of the command.

**3. The per-inverter droop does not erase the advantage, but the per-inverter affine rule with a dead band nearly
does.** `affdz_local` is the proposed rule with the command removed (`w = 0`, 30 parameters); it is not in the
design's baseline list, but a referee would count it as one. Against it:

| PV, cap | proposed minus `affdz_local`, age mixture | in % | proposed minus the per-age best of all other rules (ideal switch) |
|---|---|---|---|
| 1.0, x2 | -0.09 [-0.12, -0.06] | 0.4 % | -0.035 [-0.058, -0.007] (0.2 %) |
| 1.0, 19.1 | -0.06 [-0.08, -0.04] | 0.3 % | -0.030 [-0.052, -0.005] |
| 1.5, x2 | -0.52 [-0.64, -0.39] | 2.0 % | -0.27 [-0.48, -0.13] (1.0 %) |
| 1.5, 19.1 | -0.39 [-0.46, -0.32] | 1.5 % | -0.18 [-0.44, -0.04] (0.7 %) |

By age against the best of all other rules, PV 1.5 x2: 5 min tie; 14 min tie; 30 min -0.40; 60 min -1.22 against
the setpoint rule (-0.52 against `affdz_local`); 120 min -0.37; 240 min -0.25; **720 min +0.28 [0.20, 0.38]
(loses)**; 1440 min -0.36 (yesterday's command at the same hour still helps); **never commanded +0.32 [0.24, 0.43]
(loses)**. PV 1.0 x2: loses by 0.007 kW at 5 min, wins of 0.01-0.15 kW at 14, 30 and 120-1440 min, tie at 60 min, **loses by 0.02 kW when never
commanded**. The losses at 12 h and "never" have one cause: the fallback part of the jointly trained rule is worse
than the same rule trained alone. The mixture advantage has the same sign in each of the five report weeks
(-0.25 to -0.98 kW at PV 1.5, -0.06 to -0.12 at PV 1.0), but against the ideal switch it comes mostly from one
week (week 28: -0.89 of the mean -0.27 at PV 1.5). The intervals resample snapshots, not weeks, so they are too
narrow for a claim about other weeks.

**4. Ablations (age-mixture `J_eval`, full rule minus ablation).** No age term: +0.013 [0.010, 0.017] at PV 1.0
and +0.017 [-0.05, 0.09] at PV 1.5, so **the age term adds nothing** (the rule without it is as good or
marginally better). No drift term: -0.02 [-0.04, 0.01] and -0.13 [-0.24, -0.04]. No anchor correction: -0.07 and
-0.16 [-0.25, -0.10]. The trust weight is driven by the local PV drift `|p - p0|`, not by the age.

**5. Slope cap.** Almost every trained voltage gain sits at the cap, so the cap binds for every rule. Raising it
helps the local-only rule more than the proposed rule: the advantage over `affdz_local` at PV 1.5 is -1.17 (x1),
-0.52 (x2), -0.39 (19.1 MVAr per p.u.), -0.22 (x4, outside the certificate); at PV 1.0 -0.30, -0.09, -0.06, -0.06.
Against the listed baselines the mixture advantage is stable (PV 1.0 -0.36 to -0.47; PV 1.5 -1.34 to -1.68).

**6. Distance to the hard-constrained optimum.** Losses above the optimum, PV 1.5: proposed rule 0.55 kW at
14 min, 0.91 at 60 min, 1.35 at 240 min, 1.92 never commanded; `affdz_local` 1.66; per-inverter droop 2.26; every
rule keeps 0.2-0.3 % of snapshots with a (small) violation, the optimum none. PV 1.0: 0.04, 0.10, 0.17, 0.22;
`affdz_local` 0.20; droop 0.89. The penalised central optimum of the design contract is 0.016 kW (PV 1.0) and
0.22 [0.16, 0.29] kW (PV 1.5, 0.9 %) above the hard-constrained optimum in losses with no violation: that is the
price of the 0.005 margin. Without the margin the penalty minimiser has lower losses than the hard optimum by
0.05 kW but leaves 3.1 % of PV 1.5 snapshots slightly outside the limits (at most 0.0022 p.u.).

**7. Command computed on the base topology, network on T1..T5.** Holding such a command is bad (PV 1.5: `J_eval`
32-36 in the first 30 min against 23-25 matched, violation share 1.5-1.9 %). The proposed rule degrades gracefully
(+1.3 kW at age 0, +0.6 at 5-14 min, +0.03 at 12 h, violation share unchanged), but then its advantage over the
local-only rule is mostly gone: PV 1.5 tie at age 0, -0.3 to -0.4 kW at 5-30 min, ties at 60-240 min, +0.31 at
12 h; **PV 1.0: worse than `affdz_local` at every age** (+0.20 at age 0, +0.26 at 14 min, +0.02 to +0.07 later).
The rule has no way to notice that the command belongs to another topology.

**8. OFO voltage-regulation objective (second table).** The central optimum reaches 33.2 % (PV 1.0) and 30.9 %
(PV 1.5) of the no-control objective; the best per-inverter affine rule 34.4 % and 31.8 %. The gap is 1.17
[1.12, 1.23] % and 0.94 [0.90, 0.97] % of the no-control objective (per-inverter droop 1.9 %, shared tuned droop
2.9 %, default curve 46 % and 41 %). Under that objective a central controller has about 1 % of the no-control
cost over a well-tuned local rule.

**Suspicious behaviour checked.** No snapshot failed to converge under the damped local loop, in any run and any
cap (including x4 at PV 1.5, which is above the certified slope). No report snapshot is infeasible; all SLSQP
starts were accepted and agree to below 1 W. The `J_eval` of `hold` and `setpoint` at 5-60 min and of "no control"
is dominated by a few large violations (wide intervals). The restarts of the proposed rule at PV 1.5 differ by up
to 1.1 kW in training cost (35.7-36.8), so 100 iterations do not fully converge a 54-parameter rule; the DE
candidate was chosen for 5 of the 62 rule fits. Training and selection costs differ in level (35.7 against 25.3
at PV 1.5) because the weeks differ. `results/*.npz` (19 MB) are regenerable with the `eval` phase and need not be
committed; `results/tables.json` holds every number of every table, including the six sensitivity runs whose full
tables are only in `results/tables.md`.

# Tables (main cap x2; the other six runs are in `results/tables.md`)

## PV scale 1.0, slope cap x2.0 (14.67 q/S per p.u. = 10.49 MVAr per p.u.), report set: 1800 snapshots (300 per topology)

### References and rules that never use a command

| rule | n par | J_eval | losses kW | any-viol % | viol integral | worst excess p.u. | mean abs q/S | not converged |
|---|---|---|---|---|---|---|---|---|
| hard-constrained optimum (min losses s.t. 0.95-1.05 at every bus) | 0 | 20.29 [19.53, 21.00] | 20.29 [19.53, 21.00] | 0.00 [0.00, 0.00] | 0.000 [0.000, 0.000] | 0.0000 | 0.204 | 0 |
| argmin J_eval (penalised, no margin) | 0 | 20.29 [19.53, 21.00] | 20.29 [19.53, 21.00] | 0.39 [0.17, 0.72] | 0.001 [0.000, 0.003] | 0.0006 | 0.204 | 0 |
| central command, fresh (argmin J, LAM 1000, MARGIN 0.005) = every command rule at age 0 | 0 | 20.31 [19.55, 21.02] | 20.31 [19.55, 21.02] | 0.00 [0.00, 0.00] | 0.000 [0.000, 0.000] | 0.0000 | 0.205 | 0 |
| none | 0 | 49.06 [44.01, 54.65] | 34.30 [33.27, 35.26] | 7.06 [5.89, 8.22] | 1.876 [1.412, 2.343] | 0.0271 | 0.000 | 0 |
| default1547 | 0 | 29.93 [29.10, 30.71] | 29.90 [29.09, 30.67] | 0.28 [0.06, 0.56] | 0.012 [0.003, 0.025] | 0.0040 | 0.030 | 0 |
| droop_shared | 3 | 23.19 [22.40, 24.00] | 23.12 [22.34, 23.88] | 0.17 [0.00, 0.39] | 0.012 [0.000, 0.036] | 0.0080 | 0.186 | 0 |
| droop_local | 18 | 21.19 [20.45, 21.91] | 21.18 [20.44, 21.89] | 0.17 [0.00, 0.39] | 0.005 [0.000, 0.012] | 0.0030 | 0.202 | 0 |
| affine_local | 18 | 20.81 [20.01, 21.61] | 20.69 [19.93, 21.41] | 0.17 [0.00, 0.39] | 0.020 [0.000, 0.052] | 0.0089 | 0.207 | 0 |
| affdz_local | 30 | 20.54 [19.77, 21.31] | 20.49 [19.73, 21.21] | 0.11 [0.00, 0.28] | 0.009 [0.000, 0.026] | 0.0069 | 0.201 | 0 |

Penalised central optimum (the planned controller) minus hard-constrained optimum, losses: 0.016 [0.006, 0.029] kW; its J_eval minus the J_eval minimum: 0.017 [0.006, 0.030]; hard-constrained optimum J_eval minus the J_eval minimum: 0.001 [0.000, 0.001].
Hard-constrained reference: 0 of 1800 snapshots infeasible even at the best q (largest unavoidable excess 0.0000 p.u.), 0 fell back to a start point, 0 of 9000 SLSQP starts rejected, 0 snapshots where accepted starts differ by more than 1 W (largest 0.0000 kW), worst excess at the solution 2.21e-11 p.u.

### J_eval, kW-equivalent (loss_MW + 1000 * sum excess^2, no margin, x1000)

| rule | age 0 | age 5 | age 14 | age 30 | age 60 | age 120 | age 240 | age 720 | age 1440 | age inf | age mixture |
|---|---|---|---|---|---|---|---|---|---|---|---|
| none | same | same | same | same | same | same | same | same | same | 49.06 [44.01, 54.65] | 49.06 [44.01, 54.65] |
| default1547 | same | same | same | same | same | same | same | same | same | 29.93 [29.10, 30.71] | 29.93 [29.10, 30.71] |
| droop_shared | same | same | same | same | same | same | same | same | same | 23.19 [22.40, 24.00] | 23.19 [22.40, 24.00] |
| droop_local | same | same | same | same | same | same | same | same | same | 21.19 [20.45, 21.91] | 21.19 [20.45, 21.91] |
| affine_local | same | same | same | same | same | same | same | same | same | 20.81 [20.01, 21.61] | 20.81 [20.01, 21.61] |
| affdz_local | same | same | same | same | same | same | same | same | same | 20.54 [19.77, 21.31] | 20.54 [19.77, 21.31] |
| hold | 20.31 [19.55, 21.02] | 20.31 [19.55, 21.03] | 20.44 [19.65, 21.24] | 20.92 [19.83, 22.31] | 22.31 [20.22, 25.46] | 24.64 [20.85, 29.90] | 25.26 [21.89, 30.10] | 26.71 [23.66, 31.06] | 24.73 [20.66, 30.32] | 49.06 [44.01, 54.65] | 25.47 [23.27, 28.50] |
| setpoint | 20.31 [19.55, 21.02] | 20.34 [19.58, 21.05] | 20.41 [19.64, 21.17] | 20.46 [19.70, 21.20] | 20.94 [20.00, 21.94] | 21.43 [20.42, 22.58] | 21.98 [21.09, 22.88] | 22.57 [21.79, 23.36] | 21.29 [20.30, 22.43] | 21.92 [21.05, 22.79] | 21.16 [20.34, 22.00] |
| aware | 20.31 [19.55, 21.02] | 20.32 [19.56, 21.03] | 20.33 [19.57, 21.04] | 20.39 [19.63, 21.14] | 20.55 [19.72, 21.37] | 20.49 [19.72, 21.25] | 20.51 [19.75, 21.28] | 20.53 [19.77, 21.30] | 20.50 [19.73, 21.26] | 20.56 [19.80, 21.33] | 20.45 [19.69, 21.21] |
| aware_noage | 20.31 [19.55, 21.02] | 20.33 [19.57, 21.04] | 20.34 [19.58, 21.05] | 20.40 [19.62, 21.17] | 20.52 [19.69, 21.34] | 20.44 [19.68, 21.20] | 20.49 [19.73, 21.25] | 20.53 [19.77, 21.29] | 20.43 [19.67, 21.19] | 20.56 [19.80, 21.32] | 20.44 [19.67, 21.19] |
| aware_nodrift | 20.31 [19.55, 21.02] | 20.33 [19.57, 21.04] | 20.35 [19.59, 21.07] | 20.41 [19.64, 21.14] | 20.51 [19.74, 21.28] | 20.54 [19.78, 21.32] | 20.55 [19.79, 21.33] | 20.56 [19.79, 21.33] | 20.55 [19.79, 21.33] | 20.56 [19.79, 21.33] | 20.47 [19.70, 21.22] |
| aware_noanchor | 20.31 [19.55, 21.02] | 20.32 [19.56, 21.04] | 20.36 [19.60, 21.08] | 20.47 [19.69, 21.27] | 20.66 [19.80, 21.52] | 20.57 [19.79, 21.36] | 20.62 [19.84, 21.40] | 20.67 [19.89, 21.45] | 20.54 [19.76, 21.32] | 20.62 [19.85, 21.41] | 20.52 [19.75, 21.29] |

### Mean losses, kW

| rule | age 0 | age 5 | age 14 | age 30 | age 60 | age 120 | age 240 | age 720 | age 1440 | age inf | age mixture |
|---|---|---|---|---|---|---|---|---|---|---|---|
| none | same | same | same | same | same | same | same | same | same | 34.30 [33.27, 35.26] | 34.30 [33.27, 35.26] |
| default1547 | same | same | same | same | same | same | same | same | same | 29.90 [29.09, 30.67] | 29.90 [29.09, 30.67] |
| droop_shared | same | same | same | same | same | same | same | same | same | 23.12 [22.34, 23.88] | 23.12 [22.34, 23.88] |
| droop_local | same | same | same | same | same | same | same | same | same | 21.18 [20.44, 21.89] | 21.18 [20.44, 21.89] |
| affine_local | same | same | same | same | same | same | same | same | same | 20.69 [19.93, 21.41] | 20.69 [19.93, 21.41] |
| affdz_local | same | same | same | same | same | same | same | same | same | 20.49 [19.73, 21.21] | 20.49 [19.73, 21.21] |
| hold | 20.31 [19.55, 21.02] | 20.31 [19.55, 21.03] | 20.35 [19.58, 21.06] | 20.40 [19.64, 21.12] | 20.53 [19.77, 21.25] | 20.91 [20.14, 21.62] | 21.84 [21.09, 22.57] | 23.57 [22.82, 24.28] | 20.58 [19.81, 21.29] | 34.30 [33.27, 35.26] | 22.31 [21.52, 23.04] |
| setpoint | 20.31 [19.55, 21.02] | 20.34 [19.57, 21.05] | 20.37 [19.61, 21.09] | 20.43 [19.67, 21.14] | 20.58 [19.82, 21.29] | 21.00 [20.24, 21.72] | 21.71 [20.95, 22.45] | 22.46 [21.74, 23.16] | 20.85 [20.10, 21.56] | 21.72 [20.94, 22.45] | 20.98 [20.22, 21.69] |
| aware | 20.31 [19.55, 21.02] | 20.32 [19.56, 21.03] | 20.33 [19.57, 21.04] | 20.35 [19.59, 21.07] | 20.39 [19.63, 21.10] | 20.44 [19.67, 21.15] | 20.46 [19.70, 21.18] | 20.49 [19.72, 21.20] | 20.45 [19.68, 21.16] | 20.51 [19.75, 21.23] | 20.40 [19.64, 21.12] |
| aware_noage | 20.31 [19.55, 21.02] | 20.33 [19.57, 21.04] | 20.33 [19.57, 21.05] | 20.34 [19.58, 21.05] | 20.36 [19.60, 21.07] | 20.40 [19.64, 21.12] | 20.45 [19.69, 21.17] | 20.50 [19.73, 21.21] | 20.39 [19.62, 21.11] | 20.53 [19.77, 21.24] | 20.39 [19.63, 21.11] |
| aware_nodrift | 20.31 [19.55, 21.02] | 20.33 [19.57, 21.04] | 20.35 [19.59, 21.06] | 20.39 [19.62, 21.10] | 20.44 [19.68, 21.16] | 20.48 [19.72, 21.20] | 20.49 [19.73, 21.21] | 20.50 [19.73, 21.21] | 20.49 [19.73, 21.21] | 20.50 [19.73, 21.21] | 20.43 [19.66, 21.14] |
| aware_noanchor | 20.31 [19.55, 21.02] | 20.32 [19.56, 21.04] | 20.36 [19.59, 21.07] | 20.39 [19.63, 21.11] | 20.44 [19.67, 21.15] | 20.49 [19.73, 21.21] | 20.54 [19.78, 21.26] | 20.60 [19.83, 21.31] | 20.47 [19.70, 21.18] | 20.55 [19.79, 21.26] | 20.45 [19.68, 21.16] |

### Share of snapshots with any bus outside 0.95-1.05 by more than 1e-4 p.u., %

| rule | age 0 | age 5 | age 14 | age 30 | age 60 | age 120 | age 240 | age 720 | age 1440 | age inf | age mixture |
|---|---|---|---|---|---|---|---|---|---|---|---|
| none | same | same | same | same | same | same | same | same | same | 7.06 [5.89, 8.22] | 7.06 [5.89, 8.22] |
| default1547 | same | same | same | same | same | same | same | same | same | 0.28 [0.06, 0.56] | 0.28 [0.06, 0.56] |
| droop_shared | same | same | same | same | same | same | same | same | same | 0.17 [0.00, 0.39] | 0.17 [0.00, 0.39] |
| droop_local | same | same | same | same | same | same | same | same | same | 0.17 [0.00, 0.39] | 0.17 [0.00, 0.39] |
| affine_local | same | same | same | same | same | same | same | same | same | 0.17 [0.00, 0.39] | 0.17 [0.00, 0.39] |
| affdz_local | same | same | same | same | same | same | same | same | same | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] |
| hold | 0.00 [0.00, 0.00] | 0.17 [0.00, 0.39] | 0.17 [0.00, 0.39] | 0.22 [0.06, 0.44] | 0.28 [0.06, 0.56] | 0.44 [0.17, 0.78] | 0.67 [0.33, 1.06] | 1.06 [0.61, 1.56] | 0.56 [0.28, 0.94] | 7.06 [5.89, 8.22] | 1.06 [0.84, 1.30] |
| setpoint | 0.00 [0.00, 0.00] | 0.06 [0.00, 0.17] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.17 [0.00, 0.39] | 0.17 [0.00, 0.39] | 0.17 [0.00, 0.39] | 0.17 [0.00, 0.39] | 0.17 [0.00, 0.39] | 0.12 [0.00, 0.28] |
| aware | 0.00 [0.00, 0.00] | 0.06 [0.00, 0.17] | 0.11 [0.00, 0.28] | 0.06 [0.00, 0.17] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.09 [0.00, 0.22] |
| aware_noage | 0.00 [0.00, 0.00] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.10 [0.00, 0.24] |
| aware_nodrift | 0.00 [0.00, 0.00] | 0.06 [0.00, 0.17] | 0.17 [0.00, 0.39] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.10 [0.00, 0.24] |
| aware_noanchor | 0.00 [0.00, 0.00] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.11 [0.00, 0.28] | 0.10 [0.00, 0.24] |

### Violation integral: sum over buses of the excess, 1e-3 p.u. per snapshot (= 1e-3 p.u.*min per minute)

| rule | age 0 | age 5 | age 14 | age 30 | age 60 | age 120 | age 240 | age 720 | age 1440 | age inf | age mixture |
|---|---|---|---|---|---|---|---|---|---|---|---|
| none | same | same | same | same | same | same | same | same | same | 1.876 [1.412, 2.343] | 1.876 [1.412, 2.343] |
| default1547 | same | same | same | same | same | same | same | same | same | 0.012 [0.003, 0.025] | 0.012 [0.003, 0.025] |
| droop_shared | same | same | same | same | same | same | same | same | same | 0.012 [0.000, 0.036] | 0.012 [0.000, 0.036] |
| droop_local | same | same | same | same | same | same | same | same | same | 0.005 [0.000, 0.012] | 0.005 [0.000, 0.012] |
| affine_local | same | same | same | same | same | same | same | same | same | 0.020 [0.000, 0.052] | 0.020 [0.000, 0.052] |
| affdz_local | same | same | same | same | same | same | same | same | same | 0.009 [0.000, 0.026] | 0.009 [0.000, 0.026] |
| hold | 0.000 [0.000, 0.000] | 0.001 [0.000, 0.002] | 0.020 [0.000, 0.053] | 0.046 [0.001, 0.126] | 0.112 [0.004, 0.262] | 0.197 [0.022, 0.418] | 0.209 [0.048, 0.415] | 0.225 [0.072, 0.425] | 0.225 [0.039, 0.465] | 1.876 [1.412, 2.343] | 0.291 [0.188, 0.425] |
| setpoint | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.001] | 0.011 [0.000, 0.031] | 0.006 [0.000, 0.019] | 0.042 [0.000, 0.110] | 0.048 [0.000, 0.115] | 0.041 [0.000, 0.095] | 0.024 [0.000, 0.061] | 0.052 [0.000, 0.121] | 0.033 [0.000, 0.079] | 0.026 [0.000, 0.060] |
| aware | 0.000 [0.000, 0.000] | 0.001 [0.000, 0.002] | 0.001 [0.000, 0.003] | 0.007 [0.000, 0.020] | 0.027 [0.000, 0.073] | 0.009 [0.000, 0.027] | 0.008 [0.000, 0.025] | 0.008 [0.000, 0.025] | 0.009 [0.000, 0.026] | 0.008 [0.000, 0.025] | 0.008 [0.000, 0.022] |
| aware_noage | 0.000 [0.000, 0.000] | 0.002 [0.000, 0.006] | 0.002 [0.000, 0.007] | 0.009 [0.000, 0.028] | 0.027 [0.000, 0.073] | 0.008 [0.000, 0.025] | 0.008 [0.000, 0.023] | 0.007 [0.000, 0.022] | 0.009 [0.000, 0.027] | 0.007 [0.000, 0.022] | 0.008 [0.000, 0.023] |
| aware_nodrift | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.001] | 0.003 [0.000, 0.009] | 0.006 [0.000, 0.018] | 0.012 [0.000, 0.036] | 0.010 [0.000, 0.031] | 0.010 [0.000, 0.031] | 0.010 [0.000, 0.031] | 0.010 [0.000, 0.031] | 0.010 [0.000, 0.031] | 0.007 [0.000, 0.022] |
| aware_noanchor | 0.000 [0.000, 0.000] | 0.001 [0.000, 0.002] | 0.003 [0.000, 0.009] | 0.011 [0.000, 0.034] | 0.032 [0.000, 0.085] | 0.012 [0.000, 0.035] | 0.011 [0.000, 0.034] | 0.011 [0.000, 0.034] | 0.011 [0.000, 0.034] | 0.011 [0.000, 0.034] | 0.010 [0.000, 0.031] |

### Paired differences: proposed rule (aware) minus the best baseline (negative = proposed better)

Best baseline per age chosen on the selection half by J_eval; numbers from the report half. 'Extended' adds `affdz_local` (per-inverter affine rule with dead band, the proposed rule without any command) to the baseline list.

| age | best baseline | d J_eval | d losses kW | d any-viol %-points | d viol integral | best extended baseline | d J_eval vs extended | d any-viol vs extended |
|---|---|---|---|---|---|---|---|---|
| 0 | hold | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 [0.00, 0.00] | 0.0000 [0.0000, 0.0000] | hold | 0.000 [0.000, 0.000] | 0.00 [0.00, 0.00] |
| 5 | hold | 0.007 [0.003, 0.012] | 0.007 [0.003, 0.012] | -0.11 [-0.28, 0.00] | -0.0005 [-0.0021, 0.0008] | hold | 0.007 [0.003, 0.012] | -0.11 [-0.28, 0.00] |
| 14 | hold | -0.112 [-0.277, -0.015] | -0.016 [-0.025, -0.007] | -0.06 [-0.17, 0.00] | -0.0184 [-0.0500, 0.0000] | hold | -0.112 [-0.277, -0.015] | -0.06 [-0.17, 0.00] |
| 30 | setpoint | -0.070 [-0.085, -0.055] | -0.075 [-0.088, -0.062] | -0.06 [-0.17, 0.00] | 0.0004 [-0.0002, 0.0015] | affdz_local | -0.151 [-0.179, -0.132] | -0.06 [-0.17, 0.00] |
| 60 | setpoint | -0.383 [-0.688, -0.182] | -0.190 [-0.216, -0.165] | 0.00 [0.00, 0.00] | -0.0145 [-0.0375, 0.0000] | affdz_local | 0.016 [-0.104, 0.242] | 0.00 [0.00, 0.00] |
| 120 | affine_local | -0.321 [-0.415, -0.254] | -0.258 [-0.280, -0.238] | -0.06 [-0.17, 0.00] | -0.0112 [-0.0298, 0.0000] | affdz_local | -0.052 [-0.061, -0.041] | 0.00 [0.00, 0.00] |
| 240 | affine_local | -0.297 [-0.397, -0.226] | -0.229 [-0.251, -0.210] | -0.06 [-0.17, 0.00] | -0.0119 [-0.0317, 0.0000] | affdz_local | -0.028 [-0.032, -0.024] | 0.00 [0.00, 0.00] |
| 720 | affine_local | -0.276 [-0.375, -0.205] | -0.209 [-0.229, -0.189] | -0.06 [-0.17, 0.00] | -0.0120 [-0.0318, 0.0000] | affdz_local | -0.007 [-0.010, -0.003] | 0.00 [0.00, 0.00] |
| 1440 | affine_local | -0.312 [-0.409, -0.242] | -0.246 [-0.266, -0.227] | -0.06 [-0.17, 0.00] | -0.0117 [-0.0310, 0.0000] | affdz_local | -0.043 [-0.047, -0.038] | 0.00 [0.00, 0.00] |
| inf | affine_local | -0.250 [-0.350, -0.178] | -0.182 [-0.203, -0.163] | -0.06 [-0.17, 0.00] | -0.0120 [-0.0318, 0.0000] | affdz_local | 0.019 [0.017, 0.022] | 0.00 [0.00, 0.00] |
| mixture, best single rule | affine_local | -0.359 [-0.473, -0.286] | -0.289 [-0.314, -0.266] | -0.08 [-0.20, 0.00] | -0.0125 [-0.0311, 0.0000] | affdz_local | -0.090 [-0.124, -0.058] | -0.02 [-0.07, 0.01] |
| mixture, per-age best rule (ideal switch) | per age | -0.201 [-0.282, -0.141] | -0.140 [-0.151, -0.129] | -0.05 [-0.13, -0.01] | -0.0092 [-0.0218, -0.0001] | per age | -0.035 [-0.058, -0.007] | -0.02 [-0.04, -0.01] |

The intervals resample snapshots, not weeks; the report half has only five weeks. Mixture d J_eval per report week (weeks 8, 18, 28, 38, 48): against affine_local -0.24, -0.41, -0.75, -0.18, -0.25; against affdz_local -0.08, -0.12, -0.08, -0.06, -0.11; against the extended ideal switch -0.04, -0.04, -0.01, -0.03, -0.05.

In per cent of the best extended single rule's mixture J_eval (20.54): against it -0.44 [-0.60, -0.28] %, against the extended ideal switch -0.17 [-0.28, -0.04] %.

Mixture d J_eval, proposed rule minus its ablations and special cases (negative = the full rule is better): aware_noage 0.013 [0.010, 0.017]; aware_nodrift -0.019 [-0.040, 0.007]; aware_noanchor -0.067 [-0.116, -0.041]; affdz_local -0.090 [-0.124, -0.058]; setpoint -0.717 [-0.921, -0.570]; hold -5.022 [-7.584, -3.274].

### Distance to the references (paired, report half)

| rule, age | losses minus hard-constrained optimum, kW | any-viol minus hard optimum, %-points | J_eval minus J_eval minimum |
|---|---|---|---|
| droop_local, inf | 0.889 [0.836, 0.946] | 0.17 [0.00, 0.39] | 0.900 [0.845, 0.960] |
| affine_local, inf | 0.403 [0.367, 0.440] | 0.17 [0.00, 0.39] | 0.517 [0.398, 0.708] |
| affdz_local, inf | 0.202 [0.178, 0.226] | 0.11 [0.00, 0.28] | 0.248 [0.192, 0.351] |
| aware, 5 | 0.030 [0.021, 0.040] | 0.06 [0.00, 0.17] | 0.031 [0.022, 0.042] |
| aware, 14 | 0.041 [0.032, 0.052] | 0.11 [0.00, 0.28] | 0.043 [0.034, 0.053] |
| aware, 60 | 0.098 [0.078, 0.118] | 0.11 [0.00, 0.28] | 0.264 [0.101, 0.529] |
| aware, 240 | 0.174 [0.150, 0.199] | 0.11 [0.00, 0.28] | 0.220 [0.164, 0.324] |
| aware, 1440 | 0.158 [0.133, 0.182] | 0.11 [0.00, 0.28] | 0.205 [0.148, 0.311] |
| aware, inf | 0.221 [0.197, 0.246] | 0.11 [0.00, 0.28] | 0.267 [0.210, 0.372] |
| hold, 14 | 0.058 [0.046, 0.070] | 0.17 [0.00, 0.39] | 0.155 [0.056, 0.322] |
| setpoint, 14 | 0.084 [0.070, 0.100] | 0.11 [0.00, 0.28] | 0.122 [0.077, 0.200] |

### Command computed on the base topology, network on T1-T5 (report half, T1-T5 snapshots only)

| rule | condition | age 0 | age 5 | age 14 | age 30 | age 60 | age 120 | age 240 | age 720 | age 1440 |
|---|---|---|---|---|---|---|---|---|---|---|
| hold | matched: J_eval | 20.15 [19.36, 20.93] | 20.15 [19.37, 20.94] | 20.30 [19.47, 21.18] | 20.86 [19.66, 22.57] | 21.94 [19.80, 25.56] | 23.80 [20.37, 29.83] | 24.52 [21.34, 30.08] | 26.10 [23.18, 31.27] | 23.82 [20.17, 30.24] |
| hold | matched: any-viol % | 0.00 [0.00, 0.00] | 0.13 [0.00, 0.33] | 0.20 [0.00, 0.47] | 0.27 [0.07, 0.53] | 0.27 [0.07, 0.53] | 0.47 [0.13, 0.80] | 0.73 [0.33, 1.20] | 0.93 [0.47, 1.47] | 0.60 [0.27, 1.00] |
| hold | base command: J_eval | 23.98 [20.97, 28.13] | 24.41 [21.18, 28.74] | 25.74 [21.29, 32.22] | 25.33 [21.26, 31.28] | 26.83 [21.30, 36.55] | 26.60 [21.81, 34.15] | 27.30 [22.64, 34.50] | 27.57 [24.06, 33.60] | 28.64 [22.49, 37.76] |
| hold | base command: any-viol % | 0.53 [0.20, 0.93] | 0.53 [0.20, 0.93] | 0.60 [0.27, 1.00] | 0.67 [0.27, 1.13] | 0.60 [0.27, 1.00] | 0.73 [0.33, 1.20] | 0.80 [0.40, 1.27] | 1.00 [0.53, 1.60] | 0.80 [0.40, 1.27] |
| setpoint | matched: J_eval | 20.15 [19.36, 20.93] | 20.18 [19.40, 20.96] | 20.26 [19.46, 21.06] | 20.30 [19.50, 21.09] | 20.57 [19.71, 21.54] | 21.20 [20.14, 22.52] | 21.69 [20.84, 22.63] | 22.32 [21.56, 23.12] | 21.07 [20.05, 22.35] |
| setpoint | matched: any-viol % | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.13 [0.00, 0.33] | 0.13 [0.00, 0.33] | 0.07 [0.00, 0.20] | 0.13 [0.00, 0.33] | 0.13 [0.00, 0.33] | 0.13 [0.00, 0.33] | 0.13 [0.00, 0.33] |
| setpoint | base command: J_eval | 20.58 [19.67, 21.61] | 20.59 [19.68, 21.63] | 20.93 [19.71, 22.59] | 20.86 [19.77, 22.28] | 20.81 [19.91, 21.83] | 21.14 [20.29, 22.05] | 21.75 [20.93, 22.60] | 22.43 [21.68, 23.22] | 21.03 [20.15, 21.98] |
| setpoint | base command: any-viol % | 0.13 [0.00, 0.33] | 0.07 [0.00, 0.20] | 0.20 [0.00, 0.47] | 0.20 [0.00, 0.47] | 0.13 [0.00, 0.33] | 0.20 [0.00, 0.47] | 0.13 [0.00, 0.33] | 0.13 [0.00, 0.33] | 0.13 [0.00, 0.33] |
| aware | matched: J_eval | 20.15 [19.36, 20.93] | 20.16 [19.38, 20.95] | 20.17 [19.39, 20.96] | 20.23 [19.42, 21.03] | 20.30 [19.48, 21.13] | 20.34 [19.52, 21.16] | 20.37 [19.55, 21.18] | 20.39 [19.58, 21.20] | 20.35 [19.54, 21.17] |
| aware | matched: any-viol % | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.13 [0.00, 0.33] | 0.07 [0.00, 0.20] | 0.07 [0.00, 0.20] | 0.07 [0.00, 0.20] | 0.07 [0.00, 0.20] | 0.07 [0.00, 0.20] | 0.07 [0.00, 0.20] |
| aware | base command: J_eval | 20.60 [19.70, 21.62] | 20.51 [19.67, 21.44] | 20.65 [19.67, 21.84] | 20.47 [19.63, 21.37] | 20.44 [19.61, 21.27] | 20.43 [19.61, 21.24] | 20.42 [19.61, 21.24] | 20.42 [19.61, 21.24] | 20.41 [19.60, 21.23] |
| aware | base command: any-viol % | 0.13 [0.00, 0.33] | 0.07 [0.00, 0.20] | 0.07 [0.00, 0.20] | 0.07 [0.00, 0.20] | 0.07 [0.00, 0.20] | 0.07 [0.00, 0.20] | 0.07 [0.00, 0.20] | 0.07 [0.00, 0.20] | 0.07 [0.00, 0.20] |

Local rules on the same T1-T5 snapshots, J_eval: none 47.76 [42.10, 54.76]; default1547 29.82 [28.93, 30.68]; droop_shared 22.99 [22.15, 23.86]; droop_local 21.01 [20.25, 21.79]; affine_local 20.62 [19.79, 21.50]; affdz_local 20.40 [19.58, 21.21].

Best baseline under the base-topology command = lowest J_eval on these same report snapshots (chosen after the fact, which favours the baseline).

| age | best baseline under base command | aware (base command) minus it, d J_eval | d any-viol %-points | aware (base command) minus affdz_local, d J_eval | aware: base command minus matched, d J_eval |
|---|---|---|---|---|---|
| 0 | setpoint | 0.020 [0.007, 0.028] | 0.00 [0.00, 0.00] | 0.204 [0.043, 0.505] | 0.455 [0.252, 0.843] |
| 5 | setpoint | -0.077 [-0.218, -0.005] | 0.00 [0.00, 0.00] | 0.117 [0.020, 0.290] | 0.351 [0.211, 0.616] |
| 14 | affine_local | 0.034 [-0.187, 0.447] | -0.07 [-0.20, 0.00] | 0.258 [0.005, 0.745] | 0.482 [0.185, 1.064] |
| 30 | affine_local | -0.151 [-0.184, -0.118] | -0.07 [-0.20, 0.00] | 0.073 [0.011, 0.183] | 0.235 [0.164, 0.368] |
| 60 | affine_local | -0.177 [-0.240, -0.134] | -0.07 [-0.20, 0.00] | 0.047 [0.021, 0.088] | 0.145 [0.132, 0.164] |
| 120 | affine_local | -0.193 [-0.291, -0.135] | -0.07 [-0.20, 0.00] | 0.031 [0.023, 0.038] | 0.089 [0.073, 0.100] |
| 240 | affine_local | -0.197 [-0.293, -0.141] | -0.07 [-0.20, 0.00] | 0.027 [0.023, 0.031] | 0.056 [0.052, 0.061] |
| 720 | affine_local | -0.200 [-0.295, -0.146] | -0.07 [-0.20, 0.00] | 0.024 [0.021, 0.027] | 0.032 [0.028, 0.036] |
| 1440 | affine_local | -0.209 [-0.300, -0.156] | -0.07 [-0.20, 0.00] | 0.015 [0.011, 0.020] | 0.060 [0.055, 0.065] |

### Training record (cost J in kW-equivalent: training set | selection set, per candidate; last candidate = DE + L-BFGS-B)

| rule | n par | training J per candidate | selection J per candidate | chosen |
|---|---|---|---|---|
| droop_shared | 3 | 24.611, 24.611, 24.611, 27.569, 24.611 | 21.078, 21.078, 21.078, 23.398, 21.078 | 1 |
| droop_local | 18 | 22.373, 22.373, 22.359, 22.373, 22.373 | 19.205, 19.205, 19.103, 19.205, 19.205 | 2 |
| affine_local | 18 | 21.883, 21.882, 21.883, 21.966, 21.887 | 18.672, 18.673, 18.673, 18.749, 18.673 | 0 |
| affdz_local | 30 | 21.550, 21.552, 21.603, 21.676, 21.874 | 18.392, 18.394, 18.446, 18.464, 18.567 | 0 |
| setpoint | 12 | 22.304, 22.341, 22.304, 22.304, 22.304 | 19.258, 19.217, 19.254, 19.258, 19.258 | 1 |
| aware | 54 | 21.405, 21.400, 21.414, 21.448, 21.523 | 18.373, 18.311, 18.338, 18.428, 18.393 | 1 |
| aware_noage | 48 | 21.408, 21.397, 21.406, 21.448, 21.474 | 18.368, 18.350, 18.363, 18.420, 18.436 | 1 |
| aware_nodrift | 48 | 21.429, 21.422, 21.536, 21.487, 21.610 | 18.328, 18.324, 18.391, 18.369, 18.531 | 1 |
| aware_noanchor | 42 | 21.429, 21.434, 21.465, 21.464, 21.508 | 18.408, 18.370, 18.449, 18.355, 18.423 | 3 |

Snapshots where the damped local loop did not reach a fixed point (residual > 1e-6 MVAr after 400 steps): none.
Central commands: largest last QP step 2.3e-06 MVAr; line searches that stopped at numerical precision: {'train': 11, 'sel': 102, 'rep': 108}.

### Voltage-regulation objective of the existing OFO controller (0.5 * sum_6 (V_i - 1)^2 + 0.5 * 0.2828 * ||q / 10 MVA||^2), x1000

| rule (tuned on this objective) | n par | mean objective | % of no control | minus central optimum (paired) |
|---|---|---|---|---|
| none | 0 | 1.9722 [1.8982, 2.0441] | 100.00 [100.00, 100.00] | 1.3177 [1.2678, 1.3665] |
| default1547 | 0 | 1.5621 [1.5131, 1.6086] | 79.21 [78.59, 79.87] | 0.9077 [0.8830, 0.9313] |
| droop_shared | 3 | 0.7118 [0.6859, 0.7361] | 36.09 [35.88, 36.31] | 0.0574 [0.0548, 0.0601] |
| droop_local | 18 | 0.6930 [0.6672, 0.7169] | 35.14 [34.91, 35.36] | 0.0385 [0.0358, 0.0414] |
| affine_local | 18 | 0.6775 [0.6533, 0.7013] | 34.36 [34.12, 34.58] | 0.0231 [0.0222, 0.0241] |
| affdz_local | 30 | 0.6775 [0.6533, 0.7013] | 34.36 [34.12, 34.58] | 0.0231 [0.0222, 0.0241] |
| central optimum | 0 | 0.6544 [0.6298, 0.6782] | 33.18 [32.95, 33.42] | 0.0000 [0.0000, 0.0000] |

Best local rule on the selection half: affdz_local. Its gap to the central optimum is 1.17 [1.12, 1.23] % of the no-control objective, i.e. 1.75 [1.68, 1.84] % of the distance between no control and the central optimum.


## PV scale 1.5, slope cap x2.0 (14.67 q/S per p.u. = 15.73 MVAr per p.u.), report set: 1800 snapshots (300 per topology)

### References and rules that never use a command

| rule | n par | J_eval | losses kW | any-viol % | viol integral | worst excess p.u. | mean abs q/S | not converged |
|---|---|---|---|---|---|---|---|---|
| hard-constrained optimum (min losses s.t. 0.95-1.05 at every bus) | 0 | 24.36 [22.79, 26.01] | 24.36 [22.79, 26.01] | 0.00 [0.00, 0.00] | 0.000 [0.000, 0.000] | 0.0000 | 0.142 | 0 |
| argmin J_eval (penalised, no margin) | 0 | 24.33 [22.78, 25.95] | 24.31 [22.76, 25.92] | 3.11 [2.33, 3.94] | 0.025 [0.017, 0.033] | 0.0022 | 0.142 | 0 |
| central command, fresh (argmin J, LAM 1000, MARGIN 0.005) = every command rule at age 0 | 0 | 24.58 [22.95, 26.27] | 24.58 [22.95, 26.27] | 0.00 [0.00, 0.00] | 0.000 [0.000, 0.000] | 0.0000 | 0.143 | 0 |
| none | 0 | 119.50 [85.68, 159.62] | 37.67 [36.16, 39.15] | 7.94 [6.72, 9.22] | 4.138 [3.002, 5.327] | 0.0671 | 0.000 | 0 |
| default1547 | 0 | 36.00 [33.37, 38.97] | 34.03 [32.39, 35.70] | 1.00 [0.56, 1.50] | 0.212 [0.084, 0.362] | 0.0169 | 0.026 | 0 |
| droop_shared | 3 | 29.94 [28.11, 31.75] | 29.91 [28.09, 31.71] | 0.33 [0.11, 0.61] | 0.010 [0.002, 0.023] | 0.0047 | 0.107 | 0 |
| droop_local | 18 | 26.85 [25.03, 28.73] | 26.62 [24.89, 28.35] | 0.33 [0.11, 0.61] | 0.040 [0.007, 0.088] | 0.0108 | 0.137 | 0 |
| affine_local | 18 | 27.81 [25.97, 29.67] | 27.76 [25.95, 29.54] | 0.28 [0.06, 0.56] | 0.016 [0.001, 0.043] | 0.0052 | 0.149 | 0 |
| affdz_local | 30 | 26.03 [24.28, 27.77] | 26.02 [24.28, 27.75] | 0.28 [0.06, 0.56] | 0.008 [0.002, 0.015] | 0.0024 | 0.137 | 0 |

Penalised central optimum (the planned controller) minus hard-constrained optimum, losses: 0.222 [0.158, 0.289] kW; its J_eval minus the J_eval minimum: 0.251 [0.174, 0.333]; hard-constrained optimum J_eval minus the J_eval minimum: 0.029 [0.014, 0.049].
Hard-constrained reference: 0 of 1800 snapshots infeasible even at the best q (largest unavoidable excess 0.0000 p.u.), 0 fell back to a start point, 0 of 9000 SLSQP starts rejected, 0 snapshots where accepted starts differ by more than 1 W (largest 0.0000 kW), worst excess at the solution 1.29e-10 p.u.

### J_eval, kW-equivalent (loss_MW + 1000 * sum excess^2, no margin, x1000)

| rule | age 0 | age 5 | age 14 | age 30 | age 60 | age 120 | age 240 | age 720 | age 1440 | age inf | age mixture |
|---|---|---|---|---|---|---|---|---|---|---|---|
| none | same | same | same | same | same | same | same | same | same | 119.50 [85.68, 159.62] | 119.50 [85.68, 159.62] |
| default1547 | same | same | same | same | same | same | same | same | same | 36.00 [33.37, 38.97] | 36.00 [33.37, 38.97] |
| droop_shared | same | same | same | same | same | same | same | same | same | 29.94 [28.11, 31.75] | 29.94 [28.11, 31.75] |
| droop_local | same | same | same | same | same | same | same | same | same | 26.85 [25.03, 28.73] | 26.85 [25.03, 28.73] |
| affine_local | same | same | same | same | same | same | same | same | same | 27.81 [25.97, 29.67] | 27.81 [25.97, 29.67] |
| affdz_local | same | same | same | same | same | same | same | same | same | 26.03 [24.28, 27.77] | 26.03 [24.28, 27.77] |
| hold | 24.58 [22.95, 26.27] | 25.63 [23.56, 27.84] | 26.70 [23.80, 30.75] | 26.61 [24.32, 29.02] | 33.10 [27.11, 40.86] | 82.04 [51.97, 118.41] | 141.19 [90.90, 198.62] | 139.70 [94.47, 191.61] | 139.49 [90.58, 193.16] | 119.50 [85.68, 159.62] | 75.85 [54.58, 100.24] |
| setpoint | 24.58 [22.95, 26.27] | 24.87 [23.13, 26.74] | 25.84 [23.36, 29.30] | 25.64 [23.70, 27.64] | 26.74 [24.77, 28.81] | 31.03 [27.95, 34.39] | 35.45 [32.39, 38.80] | 39.75 [37.71, 41.85] | 30.02 [27.18, 33.18] | 32.48 [30.49, 34.47] | 29.64 [27.48, 32.05] |
| aware | 24.58 [22.95, 26.27] | 24.96 [23.22, 26.77] | 25.03 [23.30, 26.84] | 25.24 [23.48, 27.07] | 25.51 [23.71, 27.39] | 25.67 [23.91, 27.47] | 25.78 [24.02, 27.56] | 26.31 [24.56, 28.09] | 25.68 [23.91, 27.45] | 26.36 [24.60, 28.13] | 25.51 [23.77, 27.30] |
| aware_noage | 24.58 [22.95, 26.27] | 24.89 [23.19, 26.63] | 24.96 [23.27, 26.70] | 25.21 [23.47, 27.07] | 25.28 [23.55, 27.02] | 25.60 [23.86, 27.38] | 25.85 [24.10, 27.57] | 26.54 [24.81, 28.27] | 25.47 [23.73, 27.20] | 26.59 [24.86, 28.33] | 25.50 [23.76, 27.24] |
| aware_nodrift | 24.58 [22.95, 26.27] | 24.97 [23.23, 26.83] | 25.81 [23.60, 28.60] | 25.56 [23.79, 27.36] | 25.71 [23.97, 27.48] | 25.90 [24.16, 27.75] | 25.93 [24.21, 27.68] | 26.07 [24.35, 27.79] | 25.84 [24.11, 27.58] | 26.02 [24.29, 27.77] | 25.64 [23.88, 27.46] |
| aware_noanchor | 24.58 [22.95, 26.27] | 25.15 [23.34, 27.01] | 25.28 [23.47, 27.19] | 25.41 [23.61, 27.33] | 25.87 [23.88, 28.02] | 25.83 [24.01, 27.73] | 25.96 [24.20, 27.75] | 26.47 [24.71, 28.25] | 25.73 [23.97, 27.51] | 26.47 [24.72, 28.24] | 25.67 [23.90, 27.50] |

### Mean losses, kW

| rule | age 0 | age 5 | age 14 | age 30 | age 60 | age 120 | age 240 | age 720 | age 1440 | age inf | age mixture |
|---|---|---|---|---|---|---|---|---|---|---|---|
| none | same | same | same | same | same | same | same | same | same | 37.67 [36.16, 39.15] | 37.67 [36.16, 39.15] |
| default1547 | same | same | same | same | same | same | same | same | same | 34.03 [32.39, 35.70] | 34.03 [32.39, 35.70] |
| droop_shared | same | same | same | same | same | same | same | same | same | 29.91 [28.09, 31.71] | 29.91 [28.09, 31.71] |
| droop_local | same | same | same | same | same | same | same | same | same | 26.62 [24.89, 28.35] | 26.62 [24.89, 28.35] |
| affine_local | same | same | same | same | same | same | same | same | same | 27.76 [25.95, 29.54] | 27.76 [25.95, 29.54] |
| affdz_local | same | same | same | same | same | same | same | same | same | 26.02 [24.28, 27.75] | 26.02 [24.28, 27.75] |
| hold | 24.58 [22.95, 26.27] | 24.57 [22.95, 26.31] | 24.66 [23.02, 26.42] | 24.77 [23.14, 26.52] | 25.10 [23.43, 26.89] | 25.35 [23.84, 26.90] | 26.06 [24.73, 27.38] | 27.67 [26.31, 28.95] | 24.64 [23.26, 26.02] | 37.67 [36.16, 39.15] | 26.51 [25.05, 28.05] |
| setpoint | 24.58 [22.95, 26.27] | 24.64 [23.02, 26.37] | 24.75 [23.13, 26.44] | 25.09 [23.47, 26.78] | 26.08 [24.47, 27.73] | 28.19 [26.60, 29.80] | 33.04 [31.24, 34.87] | 39.69 [37.64, 41.83] | 27.51 [25.83, 29.24] | 32.40 [30.45, 34.39] | 28.60 [26.90, 30.30] |
| aware | 24.58 [22.95, 26.27] | 24.84 [23.16, 26.58] | 24.91 [23.22, 26.62] | 25.09 [23.39, 26.84] | 25.27 [23.58, 26.98] | 25.53 [23.83, 27.24] | 25.71 [23.98, 27.42] | 26.24 [24.52, 27.95] | 25.60 [23.89, 27.33] | 26.28 [24.57, 28.00] | 25.40 [23.71, 27.12] |
| aware_noage | 24.58 [22.95, 26.27] | 24.86 [23.17, 26.61] | 24.94 [23.25, 26.67] | 25.07 [23.36, 26.82] | 25.20 [23.51, 26.93] | 25.50 [23.77, 27.22] | 25.84 [24.09, 27.56] | 26.53 [24.81, 28.26] | 25.46 [23.72, 27.19] | 26.58 [24.85, 28.32] | 25.46 [23.75, 27.18] |
| aware_nodrift | 24.58 [22.95, 26.27] | 24.83 [23.16, 26.59] | 25.15 [23.45, 26.90] | 25.45 [23.75, 27.19] | 25.68 [23.95, 27.44] | 25.78 [24.10, 27.50] | 25.86 [24.15, 27.54] | 26.02 [24.33, 27.71] | 25.74 [24.05, 27.44] | 25.93 [24.23, 27.62] | 25.50 [23.79, 27.21] |
| aware_noanchor | 24.58 [22.95, 26.27] | 24.95 [23.24, 26.73] | 25.02 [23.33, 26.75] | 25.16 [23.45, 26.91] | 25.31 [23.63, 27.02] | 25.55 [23.85, 27.26] | 25.86 [24.14, 27.57] | 26.40 [24.68, 28.13] | 25.66 [23.92, 27.39] | 26.40 [24.68, 28.13] | 25.49 [23.79, 27.21] |

### Share of snapshots with any bus outside 0.95-1.05 by more than 1e-4 p.u., %

| rule | age 0 | age 5 | age 14 | age 30 | age 60 | age 120 | age 240 | age 720 | age 1440 | age inf | age mixture |
|---|---|---|---|---|---|---|---|---|---|---|---|
| none | same | same | same | same | same | same | same | same | same | 7.94 [6.72, 9.22] | 7.94 [6.72, 9.22] |
| default1547 | same | same | same | same | same | same | same | same | same | 1.00 [0.56, 1.50] | 1.00 [0.56, 1.50] |
| droop_shared | same | same | same | same | same | same | same | same | same | 0.33 [0.11, 0.61] | 0.33 [0.11, 0.61] |
| droop_local | same | same | same | same | same | same | same | same | same | 0.33 [0.11, 0.61] | 0.33 [0.11, 0.61] |
| affine_local | same | same | same | same | same | same | same | same | same | 0.28 [0.06, 0.56] | 0.28 [0.06, 0.56] |
| affdz_local | same | same | same | same | same | same | same | same | same | 0.28 [0.06, 0.56] | 0.28 [0.06, 0.56] |
| hold | 0.00 [0.00, 0.00] | 1.22 [0.72, 1.72] | 1.33 [0.83, 1.89] | 1.67 [1.11, 2.28] | 1.72 [1.11, 2.39] | 2.61 [1.89, 3.39] | 3.67 [2.83, 4.56] | 4.89 [3.89, 5.89] | 3.39 [2.56, 4.22] | 7.94 [6.72, 9.22] | 2.84 [2.31, 3.37] |
| setpoint | 0.00 [0.00, 0.00] | 0.50 [0.17, 0.83] | 0.61 [0.28, 1.00] | 0.89 [0.44, 1.33] | 1.00 [0.56, 1.50] | 1.28 [0.78, 1.78] | 0.89 [0.50, 1.33] | 0.06 [0.00, 0.17] | 1.50 [0.94, 2.06] | 0.28 [0.06, 0.56] | 0.70 [0.46, 0.95] |
| aware | 0.00 [0.00, 0.00] | 0.28 [0.06, 0.56] | 0.28 [0.06, 0.56] | 0.17 [0.00, 0.39] | 0.22 [0.06, 0.50] | 0.33 [0.11, 0.61] | 0.33 [0.11, 0.61] | 0.33 [0.11, 0.61] | 0.33 [0.11, 0.61] | 0.33 [0.11, 0.61] | 0.26 [0.07, 0.49] |
| aware_noage | 0.00 [0.00, 0.00] | 0.33 [0.11, 0.61] | 0.22 [0.06, 0.44] | 0.22 [0.06, 0.50] | 0.28 [0.06, 0.56] | 0.28 [0.06, 0.56] | 0.28 [0.06, 0.56] | 0.28 [0.06, 0.56] | 0.28 [0.06, 0.56] | 0.28 [0.06, 0.56] | 0.24 [0.07, 0.46] |
| aware_nodrift | 0.00 [0.00, 0.00] | 0.28 [0.06, 0.56] | 0.06 [0.00, 0.17] | 0.22 [0.06, 0.44] | 0.22 [0.06, 0.44] | 0.39 [0.11, 0.72] | 0.28 [0.06, 0.56] | 0.28 [0.06, 0.56] | 0.28 [0.06, 0.56] | 0.28 [0.06, 0.56] | 0.23 [0.06, 0.43] |
| aware_noanchor | 0.00 [0.00, 0.00] | 0.22 [0.06, 0.44] | 0.28 [0.06, 0.56] | 0.17 [0.00, 0.39] | 0.22 [0.06, 0.50] | 0.39 [0.11, 0.67] | 0.33 [0.11, 0.61] | 0.33 [0.11, 0.61] | 0.33 [0.11, 0.61] | 0.33 [0.11, 0.61] | 0.26 [0.08, 0.49] |

### Violation integral: sum over buses of the excess, 1e-3 p.u. per snapshot (= 1e-3 p.u.*min per minute)

| rule | age 0 | age 5 | age 14 | age 30 | age 60 | age 120 | age 240 | age 720 | age 1440 | age inf | age mixture |
|---|---|---|---|---|---|---|---|---|---|---|---|
| none | same | same | same | same | same | same | same | same | same | 4.138 [3.002, 5.327] | 4.138 [3.002, 5.327] |
| default1547 | same | same | same | same | same | same | same | same | same | 0.212 [0.084, 0.362] | 0.212 [0.084, 0.362] |
| droop_shared | same | same | same | same | same | same | same | same | same | 0.010 [0.002, 0.023] | 0.010 [0.002, 0.023] |
| droop_local | same | same | same | same | same | same | same | same | same | 0.040 [0.007, 0.088] | 0.040 [0.007, 0.088] |
| affine_local | same | same | same | same | same | same | same | same | same | 0.016 [0.001, 0.043] | 0.016 [0.001, 0.043] |
| affdz_local | same | same | same | same | same | same | same | same | same | 0.008 [0.002, 0.015] | 0.008 [0.002, 0.015] |
| hold | 0.000 [0.000, 0.000] | 0.148 [0.059, 0.261] | 0.213 [0.092, 0.373] | 0.241 [0.127, 0.374] | 0.606 [0.296, 1.017] | 2.295 [1.307, 3.450] | 3.889 [2.529, 5.402] | 4.139 [2.816, 5.550] | 4.019 [2.638, 5.506] | 4.138 [3.002, 5.327] | 1.969 [1.347, 2.648] |
| setpoint | 0.000 [0.000, 0.000] | 0.038 [0.007, 0.082] | 0.078 [0.010, 0.199] | 0.081 [0.025, 0.154] | 0.118 [0.038, 0.243] | 0.323 [0.138, 0.548] | 0.236 [0.086, 0.410] | 0.013 [0.000, 0.040] | 0.297 [0.140, 0.480] | 0.020 [0.000, 0.057] | 0.120 [0.055, 0.199] |
| aware | 0.000 [0.000, 0.000] | 0.022 [0.002, 0.054] | 0.026 [0.001, 0.062] | 0.023 [0.000, 0.060] | 0.043 [0.004, 0.105] | 0.030 [0.007, 0.061] | 0.019 [0.004, 0.041] | 0.019 [0.004, 0.042] | 0.019 [0.004, 0.042] | 0.019 [0.004, 0.042] | 0.022 [0.004, 0.047] |
| aware_noage | 0.000 [0.000, 0.000] | 0.012 [0.001, 0.028] | 0.008 [0.000, 0.020] | 0.018 [0.000, 0.053] | 0.022 [0.003, 0.048] | 0.023 [0.002, 0.060] | 0.005 [0.001, 0.009] | 0.005 [0.001, 0.009] | 0.005 [0.001, 0.011] | 0.005 [0.001, 0.009] | 0.010 [0.002, 0.020] |
| aware_nodrift | 0.000 [0.000, 0.000] | 0.025 [0.001, 0.060] | 0.038 [0.000, 0.115] | 0.024 [0.001, 0.057] | 0.011 [0.001, 0.029] | 0.033 [0.005, 0.075] | 0.024 [0.004, 0.050] | 0.020 [0.003, 0.040] | 0.027 [0.003, 0.061] | 0.026 [0.003, 0.059] | 0.023 [0.004, 0.048] |
| aware_noanchor | 0.000 [0.000, 0.000] | 0.026 [0.001, 0.069] | 0.040 [0.002, 0.095] | 0.032 [0.000, 0.081] | 0.074 [0.005, 0.195] | 0.050 [0.013, 0.099] | 0.024 [0.005, 0.051] | 0.018 [0.003, 0.040] | 0.018 [0.003, 0.040] | 0.018 [0.003, 0.040] | 0.030 [0.005, 0.063] |

### Paired differences: proposed rule (aware) minus the best baseline (negative = proposed better)

Best baseline per age chosen on the selection half by J_eval; numbers from the report half. 'Extended' adds `affdz_local` (per-inverter affine rule with dead band, the proposed rule without any command) to the baseline list.

| age | best baseline | d J_eval | d losses kW | d any-viol %-points | d viol integral | best extended baseline | d J_eval vs extended | d any-viol vs extended |
|---|---|---|---|---|---|---|---|---|
| 0 | hold | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 [0.00, 0.00] | 0.0000 [0.0000, 0.0000] | hold | 0.000 [0.000, 0.000] | 0.00 [0.00, 0.00] |
| 5 | setpoint | 0.092 [-0.186, 0.284] | 0.194 [0.130, 0.263] | -0.22 [-0.44, -0.06] | -0.0162 [-0.0444, 0.0044] | setpoint | 0.092 [-0.186, 0.284] | -0.22 [-0.44, -0.06] |
| 14 | setpoint | -0.804 [-2.767, 0.223] | 0.160 [0.063, 0.269] | -0.33 [-0.67, -0.06] | -0.0522 [-0.1488, 0.0003] | setpoint | -0.804 [-2.767, 0.223] | -0.33 [-0.67, -0.06] |
| 30 | setpoint | -0.395 [-0.999, -0.038] | 0.004 [-0.108, 0.119] | -0.72 [-1.17, -0.33] | -0.0577 [-0.1199, -0.0139] | setpoint | -0.395 [-0.999, -0.038] | -0.72 [-1.17, -0.33] |
| 60 | setpoint | -1.221 [-1.762, -0.840] | -0.810 [-0.995, -0.615] | -0.78 [-1.22, -0.39] | -0.0752 [-0.1440, -0.0249] | setpoint | -1.221 [-1.762, -0.840] | -0.78 [-1.22, -0.39] |
| 120 | droop_local | -1.186 [-1.362, -1.051] | -1.094 [-1.178, -1.013] | 0.00 [0.00, 0.00] | -0.0098 [-0.0274, 0.0019] | affdz_local | -0.368 [-0.482, -0.219] | 0.06 [0.00, 0.17] |
| 240 | droop_local | -1.067 [-1.278, -0.919] | -0.912 [-0.979, -0.843] | 0.00 [0.00, 0.00] | -0.0212 [-0.0458, -0.0038] | affdz_local | -0.249 [-0.327, -0.151] | 0.06 [0.00, 0.17] |
| 720 | droop_local | -0.538 [-0.753, -0.396] | -0.386 [-0.447, -0.323] | 0.00 [0.00, 0.00] | -0.0208 [-0.0453, -0.0036] | affdz_local | 0.280 [0.198, 0.382] | 0.06 [0.00, 0.17] |
| 1440 | droop_local | -1.175 [-1.385, -1.032] | -1.022 [-1.090, -0.953] | 0.00 [0.00, 0.00] | -0.0208 [-0.0453, -0.0036] | affdz_local | -0.356 [-0.439, -0.256] | 0.06 [0.00, 0.17] |
| inf | droop_local | -0.495 [-0.703, -0.353] | -0.342 [-0.403, -0.283] | 0.00 [0.00, 0.00] | -0.0208 [-0.0453, -0.0036] | affdz_local | 0.323 [0.236, 0.425] | 0.06 [0.00, 0.17] |
| mixture, best single rule | droop_local | -1.339 [-1.541, -1.188] | -1.219 [-1.316, -1.123] | -0.07 [-0.17, 0.00] | -0.0181 [-0.0421, -0.0012] | affdz_local | -0.521 [-0.638, -0.389] | -0.02 [-0.13, 0.13] |
| mixture, per-age best rule (ideal switch) | per age | -0.679 [-1.025, -0.470] | -0.421 [-0.465, -0.371] | -0.21 [-0.31, -0.11] | -0.0295 [-0.0557, -0.0107] | per age | -0.270 [-0.480, -0.134] | -0.18 [-0.29, -0.07] |

The intervals resample snapshots, not weeks; the report half has only five weeks. Mixture d J_eval per report week (weeks 8, 18, 28, 38, 48): against droop_local -0.85, -1.69, -2.27, -0.90, -1.05; against affdz_local -0.25, -0.98, -0.66, -0.25, -0.45; against the extended ideal switch -0.03, -0.19, -0.89, -0.05, -0.24.

In per cent of the best extended single rule's mixture J_eval (26.03): against it -2.00 [-2.45, -1.49] %, against the extended ideal switch -1.04 [-1.84, -0.52] %.

Mixture d J_eval, proposed rule minus its ablations and special cases (negative = the full rule is better): aware_noage 0.017 [-0.046, 0.090]; aware_nodrift -0.126 [-0.235, -0.043]; aware_noanchor -0.162 [-0.250, -0.096]; affdz_local -0.521 [-0.638, -0.389]; setpoint -4.126 [-4.836, -3.536]; hold -50.341 [-73.018, -30.471].

### Distance to the references (paired, report half)

| rule, age | losses minus hard-constrained optimum, kW | any-viol minus hard optimum, %-points | J_eval minus J_eval minimum |
|---|---|---|---|
| droop_local, inf | 2.263 [2.048, 2.490] | 0.33 [0.11, 0.61] | 2.521 [2.217, 2.871] |
| affine_local, inf | 3.399 [3.071, 3.711] | 0.28 [0.06, 0.56] | 3.484 [3.152, 3.817] |
| affdz_local, inf | 1.658 [1.450, 1.880] | 0.28 [0.06, 0.56] | 1.702 [1.485, 1.927] |
| aware, 5 | 0.475 [0.323, 0.640] | 0.28 [0.06, 0.56] | 0.627 [0.422, 0.885] |
| aware, 14 | 0.550 [0.418, 0.699] | 0.28 [0.06, 0.56] | 0.702 [0.526, 0.901] |
| aware, 60 | 0.909 [0.738, 1.087] | 0.22 [0.06, 0.50] | 1.184 [0.923, 1.502] |
| aware, 240 | 1.351 [1.163, 1.550] | 0.33 [0.11, 0.61] | 1.454 [1.251, 1.668] |
| aware, 1440 | 1.241 [1.051, 1.441] | 0.33 [0.11, 0.61] | 1.346 [1.138, 1.562] |
| aware, inf | 1.921 [1.728, 2.121] | 0.33 [0.11, 0.61] | 2.026 [1.819, 2.239] |
| hold, 14 | 0.302 [0.130, 0.494] | 1.33 [0.83, 1.89] | 2.364 [0.787, 5.146] |
| setpoint, 14 | 0.390 [0.282, 0.502] | 0.61 [0.28, 1.00] | 1.506 [0.422, 3.581] |

### Command computed on the base topology, network on T1-T5 (report half, T1-T5 snapshots only)

| rule | condition | age 0 | age 5 | age 14 | age 30 | age 60 | age 120 | age 240 | age 720 | age 1440 |
|---|---|---|---|---|---|---|---|---|---|---|
| hold | matched: J_eval | 23.00 [21.48, 24.62] | 23.63 [21.78, 25.80] | 25.07 [22.03, 29.15] | 25.03 [22.73, 27.54] | 31.54 [24.81, 40.14] | 63.95 [36.66, 99.91] | 97.38 [57.22, 146.75] | 96.70 [59.15, 143.99] | 95.01 [55.88, 142.99] |
| hold | matched: any-viol % | 0.00 [0.00, 0.00] | 0.93 [0.47, 1.40] | 0.93 [0.47, 1.47] | 1.20 [0.67, 1.73] | 1.40 [0.87, 2.00] | 1.73 [1.13, 2.33] | 3.00 [2.20, 3.80] | 3.60 [2.73, 4.53] | 2.47 [1.73, 3.20] |
| hold | base command: J_eval | 32.14 [26.66, 38.83] | 36.33 [28.15, 46.16] | 34.02 [27.33, 41.35] | 35.21 [28.33, 43.01] | 40.42 [29.97, 53.98] | 71.90 [42.45, 111.41] | 106.24 [63.65, 160.86] | 106.16 [65.44, 158.12] | 115.63 [68.00, 175.27] |
| hold | base command: any-viol % | 1.47 [0.93, 2.07] | 1.67 [1.07, 2.27] | 1.73 [1.13, 2.33] | 1.87 [1.27, 2.53] | 1.87 [1.27, 2.53] | 2.07 [1.40, 2.80] | 3.00 [2.13, 3.87] | 3.87 [2.87, 4.87] | 2.87 [2.07, 3.67] |
| setpoint | matched: J_eval | 23.00 [21.48, 24.62] | 23.25 [21.60, 25.05] | 24.41 [21.78, 27.98] | 23.75 [22.10, 25.53] | 25.05 [23.12, 27.26] | 28.75 [25.83, 32.38] | 32.40 [29.89, 35.27] | 37.34 [35.41, 39.44] | 27.58 [25.00, 30.58] |
| setpoint | matched: any-viol % | 0.00 [0.00, 0.00] | 0.33 [0.07, 0.67] | 0.40 [0.13, 0.73] | 0.67 [0.27, 1.13] | 0.87 [0.47, 1.33] | 0.80 [0.40, 1.27] | 0.60 [0.27, 1.00] | 0.07 [0.00, 0.20] | 1.07 [0.53, 1.60] |
| setpoint | base command: J_eval | 24.31 [22.53, 26.19] | 24.80 [22.78, 27.02] | 27.89 [22.95, 36.09] | 24.78 [23.05, 26.65] | 25.97 [23.92, 28.41] | 29.38 [26.56, 32.64] | 33.02 [30.58, 35.67] | 38.36 [36.39, 40.46] | 28.56 [25.71, 32.07] |
| setpoint | base command: any-viol % | 0.60 [0.27, 1.00] | 0.60 [0.27, 1.00] | 0.53 [0.20, 0.93] | 0.80 [0.40, 1.27] | 0.67 [0.27, 1.13] | 0.67 [0.27, 1.07] | 0.60 [0.27, 1.00] | 0.07 [0.00, 0.20] | 0.87 [0.40, 1.33] |
| aware | matched: J_eval | 23.00 [21.48, 24.62] | 23.29 [21.69, 24.99] | 23.39 [21.77, 25.08] | 23.56 [21.93, 25.31] | 23.84 [22.15, 25.68] | 23.97 [22.36, 25.70] | 24.06 [22.45, 25.76] | 24.57 [22.98, 26.26] | 23.97 [22.36, 25.67] |
| aware | matched: any-viol % | 0.00 [0.00, 0.00] | 0.27 [0.07, 0.53] | 0.27 [0.07, 0.53] | 0.20 [0.00, 0.47] | 0.27 [0.07, 0.53] | 0.27 [0.07, 0.53] | 0.27 [0.07, 0.53] | 0.27 [0.07, 0.53] | 0.27 [0.07, 0.53] |
| aware | base command: J_eval | 24.34 [22.55, 26.24] | 23.87 [22.27, 25.54] | 24.00 [22.37, 25.78] | 23.95 [22.39, 25.62] | 24.19 [22.55, 26.00] | 24.25 [22.64, 25.96] | 24.24 [22.62, 25.93] | 24.60 [23.00, 26.28] | 24.04 [22.42, 25.73] |
| aware | base command: any-viol % | 0.60 [0.27, 1.00] | 0.27 [0.07, 0.53] | 0.47 [0.20, 0.80] | 0.40 [0.13, 0.73] | 0.27 [0.07, 0.53] | 0.33 [0.07, 0.67] | 0.27 [0.07, 0.53] | 0.27 [0.07, 0.53] | 0.27 [0.07, 0.53] |

Local rules on the same T1-T5 snapshots, J_eval: none 93.42 [64.12, 131.14]; default1547 33.75 [31.42, 36.45]; droop_shared 27.95 [26.28, 29.71]; droop_local 25.12 [23.42, 26.94]; affine_local 25.92 [24.23, 27.73]; affdz_local 24.28 [22.70, 25.96].

Best baseline under the base-topology command = lowest J_eval on these same report snapshots (chosen after the fact, which favours the baseline).

| age | best baseline under base command | aware (base command) minus it, d J_eval | d any-viol %-points | aware (base command) minus affdz_local, d J_eval | aware: base command minus matched, d J_eval |
|---|---|---|---|---|---|
| 0 | setpoint | 0.038 [-0.003, 0.094] | 0.00 [0.00, 0.00] | 0.062 [-0.409, 0.709] | 1.340 [0.855, 2.022] |
| 5 | setpoint | -0.924 [-1.852, -0.196] | -0.33 [-0.60, -0.07] | -0.411 [-0.562, -0.250] | 0.585 [0.309, 0.798] |
| 14 | droop_local | -1.120 [-1.280, -0.965] | 0.20 [0.00, 0.47] | -0.280 [-0.469, -0.026] | 0.615 [0.442, 0.792] |
| 30 | setpoint | -0.836 [-1.346, -0.451] | -0.40 [-0.73, -0.13] | -0.335 [-0.453, -0.215] | 0.389 [0.196, 0.524] |
| 60 | droop_local | -0.933 [-1.273, -0.666] | 0.00 [0.00, 0.00] | -0.093 [-0.309, 0.226] | 0.348 [0.200, 0.452] |
| 120 | droop_local | -0.876 [-1.083, -0.723] | 0.07 [0.00, 0.20] | -0.036 [-0.151, 0.109] | 0.275 [0.237, 0.311] |
| 240 | droop_local | -0.887 [-1.130, -0.719] | 0.00 [0.00, 0.00] | -0.047 [-0.140, 0.058] | 0.174 [0.147, 0.201] |
| 720 | droop_local | -0.527 [-0.767, -0.370] | 0.00 [0.00, 0.00] | 0.313 [0.223, 0.422] | 0.027 [0.018, 0.036] |
| 1440 | droop_local | -1.088 [-1.326, -0.929] | 0.00 [0.00, 0.00] | -0.248 [-0.333, -0.148] | 0.068 [0.056, 0.081] |

### Training record (cost J in kW-equivalent: training set | selection set, per candidate; last candidate = DE + L-BFGS-B)

| rule | n par | training J per candidate | selection J per candidate | chosen |
|---|---|---|---|---|
| droop_shared | 3 | 41.655, 41.655, 41.655, 41.655, 41.655 | 30.547, 30.547, 30.547, 30.547, 30.547 | 3 |
| droop_local | 18 | 38.054, 38.059, 38.059, 39.515, 38.092 | 27.169, 27.165, 27.176, 26.957, 27.164 | 3 |
| affine_local | 18 | 40.314, 40.328, 40.724, 40.226, 40.739 | 28.965, 28.984, 28.677, 28.978, 28.706 | 2 |
| affdz_local | 30 | 37.180, 37.162, 37.169, 37.163, 39.618 | 26.234, 26.397, 26.223, 26.405, 27.701 | 2 |
| setpoint | 12 | 44.691, 44.685, 44.674, 44.653, 44.657 | 30.546, 30.543, 30.575, 30.542, 30.530 | 4 |
| aware | 54 | 35.697, 35.722, 35.979, 36.806, 36.018 | 25.372, 25.322, 25.623, 26.026, 25.784 | 1 |
| aware_noage | 48 | 35.941, 35.996, 36.237, 36.523, 37.882 | 25.441, 25.462, 25.629, 25.716, 25.901 | 0 |
| aware_nodrift | 48 | 36.034, 36.139, 36.035, 37.295, 36.280 | 25.481, 25.502, 25.472, 26.409, 25.462 | 4 |
| aware_noanchor | 42 | 35.862, 36.042, 36.216, 36.556, 36.758 | 25.476, 25.527, 25.674, 26.285, 26.063 | 0 |

Snapshots where the damped local loop did not reach a fixed point (residual > 1e-6 MVAr after 400 steps): none.
Central commands: largest last QP step 5.3e-06 MVAr; line searches that stopped at numerical precision: {'train': 26, 'sel': 184, 'rep': 169}.

### Voltage-regulation objective of the existing OFO controller (0.5 * sum_6 (V_i - 1)^2 + 0.5 * 0.2828 * ||q / 10 MVA||^2), x1000

| rule (tuned on this objective) | n par | mean objective | % of no control | minus central optimum (paired) |
|---|---|---|---|---|
| none | 0 | 1.9676 [1.8814, 2.0547] | 100.00 [100.00, 100.00] | 1.3603 [1.2950, 1.4256] |
| default1547 | 0 | 1.4202 [1.3750, 1.4679] | 72.18 [71.18, 73.22] | 0.8128 [0.7894, 0.8366] |
| droop_shared | 3 | 0.6644 [0.6394, 0.6911] | 33.77 [33.37, 34.16] | 0.0571 [0.0546, 0.0596] |
| droop_local | 18 | 0.6448 [0.6200, 0.6709] | 32.77 [32.42, 33.13] | 0.0374 [0.0348, 0.0401] |
| affine_local | 18 | 0.6258 [0.6023, 0.6505] | 31.80 [31.38, 32.22] | 0.0184 [0.0178, 0.0191] |
| affdz_local | 30 | 0.6258 [0.6023, 0.6505] | 31.80 [31.38, 32.22] | 0.0184 [0.0177, 0.0191] |
| central optimum | 0 | 0.6073 [0.5842, 0.6317] | 30.87 [30.45, 31.27] | 0.0000 [0.0000, 0.0000] |

Best local rule on the selection half: affdz_local. Its gap to the central optimum is 0.94 [0.90, 0.97] % of the no-control objective, i.e. 1.35 [1.31, 1.40] % of the distance between no control and the central optimum.


## Sensitivity to the slope cap (age-mixture mean J_eval, report half)

| PV | cap | droop_shared | droop_local | affine_local | affdz_local | hold | setpoint | aware | aware minus best single baseline | aware minus per-age best baseline | aware minus best single extended | aware minus per-age best extended |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | x1.0 (5.2 MVAr/p.u.) | 23.19 [22.40, 24.00] | 21.35 [20.59, 22.10] | 20.97 [20.16, 21.79] | 20.88 [20.09, 21.69] | 25.47 [23.27, 28.50] | 21.25 [20.44, 22.08] | 20.59 [19.81, 21.35] | -0.380 [-0.527, -0.298] (affine_local) | -0.161 [-0.279, -0.092] | -0.295 [-0.413, -0.225] (affdz_local) | -0.101 [-0.171, -0.063] |
| 1.0 | x2.0 (10.5 MVAr/p.u.) | 23.19 [22.40, 24.00] | 21.19 [20.45, 21.91] | 20.81 [20.01, 21.61] | 20.54 [19.77, 21.31] | 25.47 [23.27, 28.50] | 21.16 [20.34, 22.00] | 20.45 [19.69, 21.21] | -0.359 [-0.473, -0.286] (affine_local) | -0.201 [-0.282, -0.141] | -0.090 [-0.124, -0.058] (affdz_local) | -0.035 [-0.058, -0.007] |
| 1.0 | x4.0 (21.0 MVAr/p.u.) | 23.19 [22.40, 24.00] | 21.17 [20.43, 21.88] | 20.79 [19.99, 21.58] | 20.46 [19.70, 21.21] | 25.47 [23.27, 28.50] | 21.14 [20.32, 21.97] | 20.40 [19.64, 21.15] | -0.384 [-0.498, -0.305] (affine_local) | -0.233 [-0.323, -0.169] | -0.061 [-0.082, -0.036] (affdz_local) | -0.028 [-0.049, -0.004] |
| 1.0 | abs19.1 (19.1 MVAr/p.u.) | 23.19 [22.40, 24.00] | 21.16 [20.43, 21.88] | 20.87 [20.01, 21.73] | 20.46 [19.69, 21.19] | 25.47 [23.27, 28.50] | 21.14 [20.32, 21.98] | 20.40 [19.63, 21.14] | -0.473 [-0.772, -0.291] (affine_local) | -0.280 [-0.471, -0.158] | -0.061 [-0.079, -0.037] (affdz_local) | -0.030 [-0.052, -0.005] |
| 1.5 | x1.0 (7.9 MVAr/p.u.) | 30.19 [28.25, 32.18] | 27.79 [25.97, 29.65] | 28.16 [26.34, 29.98] | 27.27 [25.49, 29.06] | 75.85 [54.58, 100.24] | 29.87 [27.60, 32.43] | 26.11 [24.30, 27.98] | -1.682 [-1.913, -1.433] (droop_local) | -0.863 [-1.259, -0.572] | -1.165 [-1.368, -0.913] (affdz_local) | -0.366 [-0.606, -0.215] |
| 1.5 | x2.0 (15.7 MVAr/p.u.) | 29.94 [28.11, 31.75] | 26.85 [25.03, 28.73] | 27.81 [25.97, 29.67] | 26.03 [24.28, 27.77] | 75.85 [54.58, 100.24] | 29.64 [27.48, 32.05] | 25.51 [23.77, 27.30] | -1.339 [-1.541, -1.188] (droop_local) | -0.679 [-1.025, -0.470] | -0.521 [-0.638, -0.389] (affdz_local) | -0.270 [-0.480, -0.134] |
| 1.5 | x4.0 (31.5 MVAr/p.u.) | 30.02 [28.20, 31.83] | 26.70 [25.01, 28.39] | 27.84 [26.00, 29.69] | 25.34 [23.63, 27.06] | 75.85 [54.58, 100.24] | 29.65 [27.38, 32.14] | 25.11 [23.42, 26.84] | -1.587 [-1.663, -1.513] (droop_local) | -1.115 [-1.539, -0.812] | -0.222 [-0.265, -0.177] (affdz_local) | -0.243 [-0.579, -0.032] |
| 1.5 | abs19.1 (19.1 MVAr/p.u.) | 30.01 [28.20, 31.83] | 26.74 [24.93, 28.61] | 27.80 [25.95, 29.64] | 25.75 [24.04, 27.48] | 75.85 [54.58, 100.24] | 29.69 [27.54, 32.08] | 25.36 [23.65, 27.11] | -1.373 [-1.646, -1.196] (droop_local) | -0.765 [-1.173, -0.511] | -0.389 [-0.461, -0.315] (affdz_local) | -0.179 [-0.441, -0.039] |

# Follow-up: reactive-power exchange at the substation (TSO-DSO interface), result files with suffix `_pcc`

**Status: exploratory, development data only, same split as above (training weeks for fitting, validation weeks
3-43 for selection, validation weeks 8-48 for every reported number; test weeks never sampled, same assertion).**
Question: does the command carry information that no inverter can observe, and does the age-aware rule then have
room over the local-only rule?

## Setup of the follow-up

- `Q_sub` = reactive power the upstream grid feeds into the feeder at the slack bus, MVAr,
  `Im(V_s conj(I_slack))`. Sign checked on a load-only case: `Q_sub = +2.435` MVAr for 2.300 MVAr of load
  (positive = import; the difference is the reactive loss of the lines).
- Cost `J2 = loss_MW + 1000 * sum_buses max(|V-1| - 0.045, 0)^2 + 0.5 * (Q_sub - r)^2` (MU = 0.5 MW per MVAr^2);
  `J2_eval` is the same with margin 0 (limits 0.95-1.05). Tables give `J2_eval` in kW-equivalent (x1000).
- Request models. **B1**: `r = 0` at all times. **B2**: `r` piecewise constant over clock-aligned 60-minute
  blocks, each block i.i.d. uniform in [-0.5, +0.5] MVAr (one series for the year,
  `SeedSequence(20261231, spawn_key=(4242,))`). A command issued at `t - age` is the minimiser of `J2` for the
  state **and the request** valid at `t - age`; the cost at `t` uses the request valid at `t`. No rule sees `r`
  except through the command (`q0`, with `p0`, `v0`).
- Same instants, noise paths, training ages, six topologies, PV scales, ages and local loop as the main study
  (same random streams). Slope cap 19.1 MVAr per p.u. for every rule at both PV scales.
- Central reference: `argmin J2` at the present state and present request, sequential box-QP with exact gradients
  from four starts (zero, random, all inverters at +limit, all at -limit); the starts agree to 1e-9 kW. Checked
  against multi-start SciPy L-BFGS-B (`selftest_pcc.py`: 7e-12 MW). Older commands use one start (zero).
  "Unreachable" = the request lies outside the interval of `Q_sub` spanned by all six inverters at their limits.
- Rules: `none`, `default1547`, `droop_local`, `affine_local`, `affdz_local`, `hold`, `setpoint`, `aware`,
  `aware_noage` (definitions above). The six tuned rules are trained on mean `J2` over the same age mixture with
  the same search for every rule: four L-BFGS-B runs of 100 iterations (same start scheme as above), one DE run
  (population 30, 25 generations, on the fixed 240-snapshot subset) polished by L-BFGS-B, and 300 further L-BFGS-B
  iterations from the rule's best candidate (added because several 100-iteration runs from random starts had not
  converged; it changed the best training cost of a rule by at most 0.5 %). The candidate with the lowest mean `J2` on the
  selection half is kept. At most 3 worker processes.
- Intervals: `snap` = bootstrap over snapshots, stratified by topology; `week` = bootstrap over the **five**
  report weeks (blocks = weeks). Five blocks give a coarse interval (it can never be wider than the range of the
  five weekly values), so the number of weeks with a negative difference is given next to it.

Commands (Git Bash, repository root, `PYTHONPATH="src;AGENT_REPORTS/phase4/pilot_code/commloss_headroom2"`,
4 to 6 minutes per call with 3 workers):

```
P=AGENT_REPORTS/phase4/pilot_code/commloss_headroom2
.venv/Scripts/python $P/selftest_pcc.py 1.5                 # sign of Q_sub, gradients, optimiser (optional)
for mode in B1 B2; do for pv in 1.0 1.5; do for ph in sets t1 t2 t3 t4 eval; do
  HR2_NPROC=3 .venv/Scripts/python $P/run_pcc.py $pv $mode $ph; done; done; done
.venv/Scripts/python $P/analyze_pcc.py                      # results/tables_pcc.json, results/tables_pcc.md
```

Files: `pcc.py` (cost, central solver, scenarios, pool tasks), `run_pcc.py`, `analyze_pcc.py`, `selftest_pcc.py`;
`results/main_pv*_B*_pcc.json/.npz`, `results/tables_pcc.json` (every number), `results/tables_pcc.md`.

## Variants run in the follow-up (all of them)

B1 and B2, PV scale 1.0 and 1.5, cap 19.1 MVAr per p.u., full search for all four (no shortened search was
needed). The first training phase of B1 at PV 1.0 showed that 100 L-BFGS-B iterations from random starts had not
converged for some rules, so the 300-iteration phase `t4` was added for every rule and every configuration; B1 at
PV 1.5 was evaluated once before that phase existed and re-evaluated with it (same chosen candidates; the earlier
output was overwritten). Nothing else was run or dropped.

## Plain-language reading of the follow-up

`J2_eval` in kW-equivalent, age mixture, report half; `week` intervals over the five report weeks, `k/5` = weeks
in which the difference is negative.

| | B1, PV 1.0 | B1, PV 1.5 | B2, PV 1.0 | B2, PV 1.5 |
|---|---|---|---|---|
| central optimum: J2_eval / tracking RMS MVAr | 22.31 / 0.034 | 33.52 / 0.129 | 24.34 / 0.051 | 34.84 / 0.131 |
| aware | 24.93 / 0.074 | 40.77 / 0.152 | 57.58 / 0.265 | 73.94 / 0.295 |
| aware_noage | 25.00 / 0.076 | 40.04 / 0.148 | 68.15 / 0.299 | 85.35 / 0.334 |
| affdz_local | 28.64 / 0.106 | 45.55 / 0.156 | 69.22 / 0.305 | 88.56 / 0.332 |
| affine_local | 31.62 / 0.124 | 49.88 / 0.174 | 71.57 / 0.310 | 92.28 / 0.340 |
| setpoint | 27.93 / 0.102 | 51.25 / 0.184 | 76.17 / 0.323 | 103.22 / 0.370 |
| droop_local | 68.67 / 0.304 | 93.78 / 0.360 | 104.19 / 0.405 | 137.62 / 0.466 |
| hold | 133.61 / 0.460 | 191.51 / 0.471 | 181.23 / 0.550 | 243.08 / 0.567 |
| default1547 | 585.62 / 1.054 | 601.91 / 1.064 | 619.67 / 1.086 | 655.43 / 1.113 |
| none | 763.03 / 1.195 | 825.34 / 1.188 | 794.93 / 1.221 | 878.03 / 1.232 |
| aware minus best single baseline | -3.01 [-4.35, -2.04], 5/5 (setpoint) | -4.78 [-6.03, -3.68], 5/5 (affdz_local) | -11.64 [-12.63, -10.62], 5/5 (affdz_local) | -14.62 [-17.00, -12.35], 5/5 (affdz_local) |
| aware minus affdz_local | -3.72 [-4.86, -2.76], 5/5 | -4.78 [-6.03, -3.68], 5/5 | -11.64 [-12.63, -10.62], 5/5 | -14.62 [-17.00, -12.35], 5/5 |
| aware minus per-age best baseline (ideal switch) | -0.99 [-1.55, -0.64], 5/5 | -1.08 [-2.26, -0.42], 5/5 | -0.10 [-0.76, 0.79], 3/5 | -0.91 [-2.48, -0.01], 4/5 |
| aware minus aware_noage | -0.08 [-0.14, -0.02], 4/5 | +0.73 [0.53, 0.98], 0/5 | -10.57 [-12.68, -8.28], 5/5 | -11.41 [-13.19, -9.95], 5/5 |

**B1 (request 0 at all times).** The local-only rule is no longer close to the centre: `affdz_local` is 6.3 (PV
1.0) and 12.0 (PV 1.5) kW-equivalent above the central optimum, against 0.15 and 1.2 in the loss-only task at the same cap. The
proposed rule removes 59 % and 40 % of that gap over the age mixture and beats the best single baseline by 11 %
at both PV scales, in all five weeks. At PV 1.0 the tracking error falls from 0.106 to 0.074 MVAr RMS; at PV 1.5
the tracking error is unchanged (0.152 against 0.156, difference -0.004 [-0.013, 0.007]) and the gain is in losses
(25.9 against 28.5 kW) and voltage penalty. Against the per-age best baseline the gain is about 1 kW-equivalent
(4 % and 2.5 %), same sign in all weeks. By age, against the best baseline: tie at 5 min at both scales;
PV 1.0 wins from 14 min to 24 h (0.4 to 3.0); PV 1.5 ties at 14, 30 and 720 min (the means at 14 and 30 min are
negative but only 1 and 2 weeks of 5 are) and wins at 60, 120, 240 min and 24 h (1.6 to 3.9). **It loses when
never commanded**: +0.70 [0.36, 1.08] and +3.18 [2.04, 4.52] against `affdz_local`, 0/5 weeks, same cause as
before (the fallback inside the jointly trained rule is worse than the local rule trained alone). **The age term
does not matter in B1**: -0.08 (0.3 %) at PV 1.0 and +0.73 at PV 1.5, where the rule without it is better in
every week. The trained time constants are hours to "never"; the weight is driven by the PV drift.

**B2 (request changes every hour).** Here the command carries what no inverter can observe, and the age of the
command decides whether that information is still true (the request has changed for 8 %, 23 %, 50 % and 100 % of
snapshots at 5, 14, 30 and >= 60 min). The proposed rule beats the best single baseline (`affdz_local`) by 17 %
at both PV scales, all five weeks, tracking RMS 0.265 against 0.305 and 0.295 against 0.332 MVAr. **The age term
now matters**: without it the rule loses 10.6 and 11.4 kW-equivalent (16 % and 13 %), all five weeks, and is
little better than the local-only rule; the trained time constants are 22 to 54 min for five of six inverters at
PV 1.0 (25 to 58 min for three inverters at PV 1.5, 2 to 10 h for the other three). Where it does not win:

- **Against the per-age best baseline (keep the setpoint rule or hold while the command is young, switch to the
  local rule afterwards) the mixture is a tie at PV 1.0** (-0.10 [-0.76, 0.79], 3/5 weeks) and marginal at PV 1.5
  (-0.91 [-2.48, -0.01], 4/5). A plain time-out switch between two existing rules is therefore as good as the
  blend on this age grid. Such a switch also needs the age, so the finding is "age-awareness is needed", not
  "this blend is needed".
- 5 min: tie at both scales (PV 1.5 tracking RMS 0.007 worse, [0.001, 0.012]). 14 min: tie at PV 1.0 (-0.79
  [-1.60, 0.05]), small win at PV 1.5 (-2.51 [-7.08, -0.07], 4/5).
- 30 min, where half of the commands are stale: clear win, -7.1 [-8.5, -5.8] and -9.7 [-14.8, -6.0], 5/5.
- 60 min and older, and never commanded: ties or small losses against `affdz_local` (PV 1.0: +1.40, +0.15,
  +0.97, +1.14 [0.21, 2.24], +0.92, +2.20 [1.59, 3.20]; PV 1.5: +0.88, -0.48, +1.05, +0.47, +0.48, +0.47, all
  intervals including zero).
- The distance to the centre stays large (33 and 39 kW-equivalent): once the request has changed, no rule that
  only sees the old command can track it; the local-only rules sit at 0.31-0.33 MVAr RMS, which is the spread of
  the request itself (0.29) combined with their B1 error.

**Does this task give the method real room?** Yes over local-only rules: 11 % (B1) and 17 % (B2) of `J2_eval`,
in every report week, against about 0.3 % to 2 % in the loss-only task. But the part of the method that produces
it differs. In B1 it is the command with the drift-weighted blend; the age term is useless there. In B2 the age
term is essential, yet an ideal time-out switch between the setpoint rule and the local rule equals the blend on
the mixture; the blend's own advantage is confined to the age where commands are partly stale (30 min), and it
pays 0.5 to 2 kW-equivalent at old ages for its jointly trained fallback. Only one age of the grid (30 min) lies
in the partly-stale zone, so the grid may understate or overstate the blend against a switch.

**Suspicious behaviour checked.** No snapshot failed to converge under the local loop. The four central starts
agree to 1e-9 kW; 610 to 820 of the 16 200 command solves per report set stop at a line search that cannot
improve further (last QP step at most 7e-6 MVAr). The request is unreachable in 0.7 % (B1) and 4.6 % (B2) of
snapshots at PV 1.0 (not enough injection at high load) and never at PV 1.5; at PV 1.5 the central optimum itself
leaves 0.7-0.8 % of snapshots outside the voltage limits and misses the request by more than 0.2 MVAr in about
2 % (largest 2.0 MVAr), because tracking and the upper voltage limit conflict at high PV. `hold`, `default1547`
and `none` are far off (their means are dominated by the tracking term). Runs from random starts differ widely
(e.g. `affdz_local` 31.6 against 617.7 after 100 iterations), so the result rests on the nested warm starts, the
DE run and the 300-iteration polish, the same for every rule. Training and selection costs differ in level
because the weeks differ. Week-level intervals rest on five weeks only.

# Tables of the follow-up (all four configurations)

## Request model B1, PV scale 1.0: report set 1800 snapshots (300 per topology), 5 weeks (8, 18, 28, 38, 48); search per rule: 4 L-BFGS-B x 100 iterations + DE 30x25 with polish + 300 more L-BFGS-B iterations from the rule's best candidate

### Age mixture (mean over the ten ages), snapshot-level 95 % intervals

| rule | n par | J2_eval kW-eq | tracking RMS MVAr | mean abs error MVAr | losses kW | any-viol % |
|---|---|---|---|---|---|---|
| central optimum (argmin J2, present state and request) | 0 | 22.31 [21.40, 23.29] | 0.034 [0.024, 0.044] | 0.012 [0.011, 0.014] | 21.75 [20.94, 22.52] | 0.06 [0.00, 0.17] |
| none | 0 | 763.03 [740.82, 783.79] | 1.195 [1.179, 1.210] | 1.136 [1.119, 1.153] | 34.30 [33.27, 35.26] | 7.06 [5.89, 8.22] |
| default1547 | 0 | 585.62 [569.99, 600.26] | 1.054 [1.040, 1.067] | 1.008 [0.993, 1.021] | 29.90 [29.09, 30.67] | 0.28 [0.06, 0.56] |
| droop_local | 18 | 68.67 [66.09, 71.37] | 0.304 [0.296, 0.313] | 0.252 [0.244, 0.260] | 22.20 [21.46, 22.91] | 0.17 [0.00, 0.39] |
| affine_local | 18 | 31.62 [29.73, 33.82] | 0.124 [0.118, 0.130] | 0.085 [0.082, 0.088] | 22.64 [21.88, 23.36] | 0.17 [0.00, 0.39] |
| affdz_local | 30 | 28.64 [27.39, 29.90] | 0.106 [0.100, 0.112] | 0.073 [0.070, 0.076] | 22.77 [22.01, 23.49] | 0.17 [0.00, 0.39] |
| hold | 0 | 133.61 [129.42, 138.31] | 0.460 [0.455, 0.466] | 0.262 [0.258, 0.266] | 23.74 [22.94, 24.49] | 1.21 [0.95, 1.48] |
| setpoint | 12 | 27.93 [26.49, 29.56] | 0.102 [0.097, 0.106] | 0.056 [0.054, 0.058] | 22.05 [21.25, 22.80] | 0.19 [0.05, 0.38] |
| aware | 54 | 24.93 [23.83, 26.07] | 0.074 [0.069, 0.080] | 0.041 [0.039, 0.043] | 21.92 [21.13, 22.67] | 0.14 [0.00, 0.33] |
| aware_noage | 48 | 25.00 [23.92, 26.19] | 0.076 [0.070, 0.081] | 0.042 [0.040, 0.044] | 21.89 [21.10, 22.65] | 0.15 [0.00, 0.34] |

### J2_eval, kW-equivalent, by age of the command (means; intervals in tables_pcc.json)

| rule | age 0 | age 5 | age 14 | age 30 | age 60 | age 120 | age 240 | age 720 | age 1440 | age inf | mixture |
|---|---|---|---|---|---|---|---|---|---|---|---|
| hold | 22.31 | 22.78 | 25.25 | 29.27 | 38.28 | 60.94 | 113.74 | 213.64 | 46.88 | 763.03 | 133.61 |
| setpoint | 22.31 | 22.70 | 23.47 | 23.78 | 25.14 | 28.05 | 32.22 | 37.19 | 27.70 | 36.78 | 27.93 |
| affdz_local | 28.64 | 28.64 | 28.64 | 28.64 | 28.64 | 28.64 | 28.64 | 28.64 | 28.64 | 28.64 | 28.64 |
| aware | 22.31 | 22.70 | 23.10 | 23.41 | 24.01 | 25.14 | 26.63 | 27.92 | 24.70 | 29.34 | 24.93 |
| aware_noage | 22.31 | 22.69 | 23.12 | 23.45 | 24.04 | 25.22 | 26.83 | 28.36 | 24.70 | 29.31 | 25.00 |
| central | 22.31 | 22.31 | 22.31 | 22.31 | 22.31 | 22.31 | 22.31 | 22.31 | 22.31 | 22.31 | 22.31 |

### Tracking RMS error, MVAr, by age of the command (means; intervals in tables_pcc.json)

| rule | age 0 | age 5 | age 14 | age 30 | age 60 | age 120 | age 240 | age 720 | age 1440 | age inf | mixture |
|---|---|---|---|---|---|---|---|---|---|---|---|
| hold | 0.034 | 0.044 | 0.081 | 0.115 | 0.165 | 0.260 | 0.413 | 0.607 | 0.185 | 1.195 | 0.460 |
| setpoint | 0.034 | 0.044 | 0.057 | 0.063 | 0.075 | 0.098 | 0.131 | 0.164 | 0.093 | 0.158 | 0.102 |
| affdz_local | 0.106 | 0.106 | 0.106 | 0.106 | 0.106 | 0.106 | 0.106 | 0.106 | 0.106 | 0.106 | 0.106 |
| aware | 0.034 | 0.043 | 0.051 | 0.057 | 0.065 | 0.076 | 0.092 | 0.102 | 0.071 | 0.112 | 0.074 |
| aware_noage | 0.034 | 0.042 | 0.050 | 0.058 | 0.064 | 0.077 | 0.094 | 0.108 | 0.072 | 0.113 | 0.076 |
| central | 0.034 | 0.034 | 0.034 | 0.034 | 0.034 | 0.034 | 0.034 | 0.034 | 0.034 | 0.034 | 0.034 |

### Paired differences, proposed rule (`aware`) minus ... (negative = `aware` better). Best baseline chosen on the selection half among none, default1547, droop_local, affine_local, affdz_local, hold, setpoint. `snap` / `week` = 95 % interval over snapshots / over the five weeks; `w<0` = weeks (of 5) in which the difference is negative

| age | best baseline | d J2_eval snap | d J2_eval week | w<0 | d RMS MVAr week | minus affdz_local: d J2_eval week | w<0 | d RMS week | minus aware_noage: d J2_eval week | w<0 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | setpoint | 0.00 [-0.00, 0.00] | 0.00 [-0.00, 0.00] | 2 | -0.000 [-0.000, -0.000] | -6.33 [-8.28, -4.97] | 5 | -0.072 [-0.099, -0.047] | -0.00 [-0.00, -0.00] | 4 |
| 5 | hold | -0.09 [-0.17, 0.01] | -0.09 [-0.28, 0.13] | 3 | -0.001 [-0.005, 0.002] | -5.95 [-7.95, -4.52] | 5 | -0.063 [-0.086, -0.039] | 0.01 [-0.01, 0.02] | 2 |
| 14 | setpoint | -0.37 [-0.91, -0.07] | -0.37 [-0.89, -0.06] | 4 | -0.006 [-0.015, 0.000] | -5.54 [-7.43, -4.13] | 5 | -0.055 [-0.075, -0.034] | -0.02 [-0.08, 0.02] | 2 |
| 30 | setpoint | -0.37 [-0.55, -0.23] | -0.37 [-0.43, -0.32] | 5 | -0.005 [-0.007, -0.004] | -5.23 [-6.86, -4.01] | 5 | -0.049 [-0.064, -0.032] | -0.04 [-0.10, -0.00] | 4 |
| 60 | setpoint | -1.12 [-1.71, -0.67] | -1.12 [-2.06, -0.62] | 5 | -0.011 [-0.015, -0.007] | -4.63 [-6.17, -3.44] | 5 | -0.042 [-0.054, -0.028] | -0.03 [-0.07, 0.02] | 4 |
| 120 | setpoint | -2.91 [-4.52, -1.86] | -2.91 [-5.23, -1.47] | 5 | -0.021 [-0.028, -0.014] | -3.51 [-4.76, -2.39] | 5 | -0.030 [-0.039, -0.019] | -0.08 [-0.18, 0.01] | 3 |
| 240 | affdz_local | -2.02 [-2.40, -1.64] | -2.02 [-2.70, -1.24] | 5 | -0.014 [-0.018, -0.010] | -2.02 [-2.70, -1.24] | 5 | -0.014 [-0.018, -0.010] | -0.20 [-0.29, -0.11] | 5 |
| 720 | affdz_local | -0.73 [-1.10, -0.36] | -0.73 [-1.19, -0.22] | 4 | -0.004 [-0.007, -0.001] | -0.73 [-1.19, -0.22] | 4 | -0.004 [-0.007, -0.001] | -0.44 [-0.61, -0.23] | 5 |
| 1440 | setpoint | -2.99 [-4.92, -1.61] | -2.99 [-6.54, -0.90] | 5 | -0.022 [-0.034, -0.012] | -3.94 [-5.48, -2.66] | 5 | -0.035 [-0.046, -0.023] | 0.00 [-0.06, 0.08] | 3 |
| inf | affdz_local | 0.70 [0.49, 0.94] | 0.70 [0.36, 1.08] | 0 | 0.006 [0.004, 0.008] | 0.70 [0.36, 1.08] | 0 | 0.006 [0.004, 0.008] | 0.02 [-0.21, 0.29] | 3 |
| mixture, best single rule | setpoint | -3.01 [-3.72, -2.46] | -3.01 [-4.35, -2.04] | 5 | -0.027 [-0.033, -0.022] | -3.72 [-4.86, -2.76] | 5 | -0.032 [-0.041, -0.021] | -0.08 [-0.14, -0.02] | 4 |
| mixture, per-age best rule (ideal switch) | per age | -0.99 [-1.44, -0.72] | -0.99 [-1.55, -0.64] | 5 | -0.008 [-0.011, -0.005] | -3.72 [-4.86, -2.76] | 5 | -0.032 [-0.041, -0.021] | -0.08 [-0.14, -0.02] | 4 |

Mixture d J2_eval per report week (8, 18, 28, 38, 48): against setpoint -2.10, -3.27, -5.73, -1.79, -2.42; against the ideal switch -0.71, -0.99, -2.14, -0.66, -0.58; against affdz_local -4.18, -2.76, -2.44, -3.29, -5.76; against aware_noage -0.08, -0.16, -0.02, 0.01, -0.13.
Distance to the central optimum, mixture J2_eval (week intervals): none 740.71 [636.89, 870.07]; default1547 563.31 [529.62, 603.87]; droop_local 46.36 [38.91, 53.62]; affine_local 9.30 [7.19, 11.62]; affdz_local 6.33 [4.97, 8.28]; hold 111.30 [96.51, 130.30]; setpoint 5.62 [4.30, 6.98]; aware 2.61 [2.00, 3.41]; aware_noage 2.69 [2.04, 3.53].

Request and reference: request outside the range the six inverters can span at their limits in 0.72 % of report snapshots (below the range, i.e. not enough injection: 0.72 %); all six inverters at a limit in the central optimum: 0.39 %; central optimum misses the request by more than 0.05 MVAr in 2.3 % and by more than 0.2 MVAr in 0.6 % of snapshots (it trades tracking against losses and voltage limits; largest miss 0.65 MVAr). Request differs between command instant and evaluation instant: age 0: 0 %, age 5: 0 %, age 14: 0 %, age 30: 0 %, age 60: 0 %, age 120: 0 %, age 240: 0 %, age 720: 0 %, age 1440: 0 %.
Central solver: largest last QP step 6.8e-06 MVAr; line-search stops {'train': 94, 'sel': 564, 'rep': 620}; four starts at the evaluation instant differ by at most 6.4e-10 kW in cost and 6.9e-06 MVAr in q.
Snapshots where the damped local loop did not reach a fixed point (residual > 1e-6 MVAr after 400 steps): none.

### Training record (cost = mean J2 with margin, kW-equivalent; candidates in order: L-BFGS-B starts, then DE + polish)

| rule | n par | training cost per candidate | selection cost per candidate | chosen |
|---|---|---|---|---|
| droop_local | 18 | 81.999 86.340 73.200 90.365 72.473 72.473 | 71.618 74.837 63.254 77.609 63.443 63.443 | 2 (lbfgs) |
| affine_local | 18 | 33.918 35.505 33.888 44.513 33.417 33.417 | 27.228 28.724 27.186 32.742 27.242 27.242 | 2 (lbfgs) |
| affdz_local | 30 | 32.041 31.605 617.704 54.113 32.346 31.517 | 26.066 25.780 609.820 47.525 26.483 25.681 | 5 (polish) |
| setpoint | 12 | 31.945 31.945 31.945 31.945 31.945 31.945 | 25.252 25.252 25.253 25.252 25.250 25.250 | 5 (polish) |
| aware | 54 | 27.687 27.420 27.998 30.380 28.397 27.393 | 22.528 22.579 22.861 24.487 23.370 22.576 | 0 (lbfgs) |
| aware_noage | 48 | 27.576 27.520 27.643 28.756 27.674 27.515 | 22.737 22.663 23.124 23.461 22.916 22.652 | 5 (polish) |

Trained `aware`: time constants T_i (min) 1e+05, 3.54e+03, 1.23e+04, 5.98e+03, 9.33e+03, 6.49e+03; drift scales P_i (p / S) 0.563, 0.167, 0.0998, 0.0989, 0.0958, 0.0882. Seconds: {"t1": 318, "t2": 284, "t3": 271, "t4": 216, "eval": 67}.

## Request model B2, PV scale 1.0: report set 1800 snapshots (300 per topology), 5 weeks (8, 18, 28, 38, 48); search per rule: 4 L-BFGS-B x 100 iterations + DE 30x25 with polish + 300 more L-BFGS-B iterations from the rule's best candidate

### Age mixture (mean over the ten ages), snapshot-level 95 % intervals

| rule | n par | J2_eval kW-eq | tracking RMS MVAr | mean abs error MVAr | losses kW | any-viol % |
|---|---|---|---|---|---|---|
| central optimum (argmin J2, present state and request) | 0 | 24.34 [23.36, 25.40] | 0.051 [0.042, 0.060] | 0.020 [0.018, 0.022] | 23.03 [22.21, 23.81] | 0.06 [0.00, 0.17] |
| none | 0 | 794.93 [768.71, 820.53] | 1.221 [1.201, 1.241] | 1.135 [1.114, 1.156] | 34.30 [33.27, 35.26] | 7.06 [5.89, 8.22] |
| default1547 | 0 | 619.67 [598.69, 639.88] | 1.086 [1.067, 1.104] | 1.007 [0.988, 1.026] | 29.90 [29.09, 30.67] | 0.28 [0.06, 0.56] |
| droop_local | 18 | 104.19 [99.56, 108.99] | 0.405 [0.393, 0.416] | 0.327 [0.317, 0.338] | 22.14 [21.40, 22.84] | 0.17 [0.00, 0.39] |
| affine_local | 18 | 71.57 [68.66, 74.74] | 0.310 [0.302, 0.318] | 0.260 [0.252, 0.268] | 22.41 [21.65, 23.13] | 0.17 [0.00, 0.39] |
| affdz_local | 30 | 69.22 [66.84, 71.82] | 0.305 [0.297, 0.312] | 0.257 [0.249, 0.265] | 22.60 [21.85, 23.31] | 0.17 [0.00, 0.39] |
| hold | 0 | 181.23 [176.04, 186.98] | 0.550 [0.543, 0.557] | 0.365 [0.359, 0.370] | 24.92 [24.10, 25.66] | 1.29 [1.04, 1.57] |
| setpoint | 12 | 76.17 [73.88, 78.67] | 0.323 [0.317, 0.329] | 0.227 [0.223, 0.232] | 23.07 [22.27, 23.81] | 0.22 [0.07, 0.41] |
| aware | 54 | 57.58 [55.66, 59.73] | 0.265 [0.259, 0.272] | 0.201 [0.195, 0.207] | 22.08 [21.29, 22.81] | 0.14 [0.00, 0.33] |
| aware_noage | 48 | 68.15 [65.79, 70.61] | 0.299 [0.292, 0.305] | 0.218 [0.212, 0.223] | 22.53 [21.73, 23.28] | 0.17 [0.02, 0.36] |

### J2_eval, kW-equivalent, by age of the command (means; intervals in tables_pcc.json)

| rule | age 0 | age 5 | age 14 | age 30 | age 60 | age 120 | age 240 | age 720 | age 1440 | age inf | mixture |
|---|---|---|---|---|---|---|---|---|---|---|---|
| hold | 24.34 | 31.17 | 44.21 | 68.91 | 116.08 | 138.94 | 193.92 | 268.38 | 131.41 | 794.93 | 181.23 |
| setpoint | 24.34 | 31.26 | 42.53 | 63.45 | 100.92 | 104.67 | 105.32 | 103.83 | 107.84 | 77.49 | 76.17 |
| affdz_local | 69.22 | 69.22 | 69.22 | 69.22 | 69.22 | 69.22 | 69.22 | 69.22 | 69.22 | 69.22 | 69.22 |
| aware | 24.34 | 31.27 | 41.74 | 56.36 | 70.62 | 69.37 | 70.19 | 70.35 | 70.13 | 71.41 | 57.58 |
| aware_noage | 24.34 | 34.87 | 45.06 | 62.14 | 90.38 | 90.29 | 90.49 | 77.52 | 92.35 | 74.07 | 68.15 |
| central | 24.34 | 24.34 | 24.34 | 24.34 | 24.34 | 24.34 | 24.34 | 24.34 | 24.34 | 24.34 | 24.34 |

### Tracking RMS error, MVAr, by age of the command (means; intervals in tables_pcc.json)

| rule | age 0 | age 5 | age 14 | age 30 | age 60 | age 120 | age 240 | age 720 | age 1440 | age inf | mixture |
|---|---|---|---|---|---|---|---|---|---|---|---|
| hold | 0.051 | 0.128 | 0.205 | 0.300 | 0.426 | 0.470 | 0.567 | 0.688 | 0.434 | 1.221 | 0.550 |
| setpoint | 0.051 | 0.129 | 0.197 | 0.284 | 0.394 | 0.401 | 0.401 | 0.398 | 0.405 | 0.328 | 0.323 |
| affdz_local | 0.305 | 0.305 | 0.305 | 0.305 | 0.305 | 0.305 | 0.305 | 0.305 | 0.305 | 0.305 | 0.305 |
| aware | 0.051 | 0.131 | 0.196 | 0.261 | 0.311 | 0.306 | 0.309 | 0.309 | 0.309 | 0.313 | 0.265 |
| aware_noage | 0.051 | 0.155 | 0.211 | 0.279 | 0.366 | 0.364 | 0.365 | 0.328 | 0.370 | 0.317 | 0.299 |
| central | 0.051 | 0.051 | 0.051 | 0.051 | 0.051 | 0.051 | 0.051 | 0.051 | 0.051 | 0.051 | 0.051 |

### Paired differences, proposed rule (`aware`) minus ... (negative = `aware` better). Best baseline chosen on the selection half among none, default1547, droop_local, affine_local, affdz_local, hold, setpoint. `snap` / `week` = 95 % interval over snapshots / over the five weeks; `w<0` = weeks (of 5) in which the difference is negative

| age | best baseline | d J2_eval snap | d J2_eval week | w<0 | d RMS MVAr week | minus affdz_local: d J2_eval week | w<0 | d RMS week | minus aware_noage: d J2_eval week | w<0 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | setpoint | 0.00 [-0.00, 0.00] | 0.00 [-0.00, 0.00] | 2 | -0.000 [-0.000, -0.000] | -44.87 [-47.36, -42.79] | 5 | -0.253 [-0.269, -0.242] | 0.00 [-0.00, 0.00] | 2 |
| 5 | hold | 0.10 [-0.21, 0.42] | 0.10 [-0.37, 0.58] | 2 | 0.004 [-0.000, 0.008] | -37.94 [-41.27, -35.00] | 5 | -0.174 [-0.192, -0.160] | -3.60 [-4.99, -2.08] | 5 |
| 14 | setpoint | -0.79 [-1.70, 0.11] | -0.79 [-1.60, 0.05] | 3 | -0.001 [-0.006, 0.004] | -27.48 [-29.90, -25.46] | 5 | -0.108 [-0.117, -0.101] | -3.32 [-4.53, -2.09] | 5 |
| 30 | setpoint | -7.09 [-8.81, -5.17] | -7.09 [-8.45, -5.75] | 5 | -0.023 [-0.029, -0.017] | -12.86 [-14.28, -11.41] | 5 | -0.043 [-0.049, -0.038] | -5.78 [-7.70, -4.22] | 5 |
| 60 | affdz_local | 1.40 [0.01, 2.66] | 1.40 [-0.18, 3.16] | 1 | 0.006 [0.001, 0.011] | 1.40 [-0.18, 3.16] | 1 | 0.006 [0.001, 0.011] | -19.77 [-23.31, -16.97] | 5 |
| 120 | affdz_local | 0.15 [-0.84, 1.17] | 0.15 [-1.16, 1.78] | 2 | 0.002 [-0.002, 0.005] | 0.15 [-1.16, 1.78] | 2 | 0.002 [-0.002, 0.005] | -20.92 [-25.70, -16.76] | 5 |
| 240 | affdz_local | 0.97 [-0.02, 1.97] | 0.97 [-0.66, 2.72] | 2 | 0.004 [-0.000, 0.009] | 0.97 [-0.66, 2.72] | 2 | 0.004 [-0.000, 0.009] | -20.30 [-27.40, -15.23] | 5 |
| 720 | affdz_local | 1.14 [0.38, 2.06] | 1.14 [0.21, 2.24] | 1 | 0.005 [0.003, 0.007] | 1.14 [0.21, 2.24] | 1 | 0.005 [0.003, 0.007] | -7.16 [-12.53, -1.95] | 4 |
| 1440 | affdz_local | 0.92 [0.14, 1.81] | 0.92 [-0.49, 2.43] | 1 | 0.004 [0.000, 0.008] | 0.92 [-0.49, 2.43] | 1 | 0.004 [0.000, 0.008] | -22.21 [-27.29, -17.46] | 5 |
| inf | affdz_local | 2.20 [1.43, 3.00] | 2.20 [1.59, 3.20] | 0 | 0.008 [0.007, 0.009] | 2.20 [1.59, 3.20] | 0 | 0.008 [0.007, 0.009] | -2.66 [-4.53, -0.56] | 4 |
| mixture, best single rule | affdz_local | -11.64 [-12.64, -10.71] | -11.64 [-12.63, -10.62] | 5 | -0.040 [-0.043, -0.037] | -11.64 [-12.63, -10.62] | 5 | -0.040 [-0.043, -0.037] | -10.57 [-12.68, -8.28] | 5 |
| mixture, per-age best rule (ideal switch) | per age | -0.10 [-0.54, 0.38] | -0.10 [-0.76, 0.79] | 3 | 0.001 [-0.000, 0.003] | -11.64 [-12.63, -10.62] | 5 | -0.040 [-0.043, -0.037] | -10.57 [-12.68, -8.28] | 5 |

Mixture d J2_eval per report week (8, 18, 28, 38, 48): against affdz_local -13.07, -10.80, -10.09, -11.17, -12.97; against the ideal switch 0.34, -0.44, 1.54, -0.92, -0.76; against affdz_local -13.07, -10.80, -10.09, -11.17, -12.97; against aware_noage -13.54, -9.17, -12.84, -6.99, -10.87.
Distance to the central optimum, mixture J2_eval (week intervals): none 770.58 [661.55, 894.63]; default1547 595.33 [566.57, 627.87]; droop_local 79.84 [76.73, 83.17]; affine_local 47.23 [43.87, 50.88]; affdz_local 44.87 [42.79, 47.36]; hold 156.88 [143.37, 170.89]; setpoint 51.82 [48.50, 55.55]; aware 33.23 [31.40, 35.23]; aware_noage 43.81 [40.04, 47.91].

Request and reference: request outside the range the six inverters can span at their limits in 4.61 % of report snapshots (below the range, i.e. not enough injection: 4.61 %); all six inverters at a limit in the central optimum: 3.17 %; central optimum misses the request by more than 0.05 MVAr in 6.8 % and by more than 0.2 MVAr in 1.3 % of snapshots (it trades tracking against losses and voltage limits; largest miss 0.68 MVAr). Request differs between command instant and evaluation instant: age 0: 0 %, age 5: 8 %, age 14: 23 %, age 30: 49 %, age 60: 100 %, age 120: 100 %, age 240: 100 %, age 720: 100 %, age 1440: 100 %.
Central solver: largest last QP step 5.0e-06 MVAr; line-search stops {'train': 113, 'sel': 662, 'rep': 820}; four starts at the evaluation instant differ by at most 6.1e-10 kW in cost and 5.1e-06 MVAr in q.
Snapshots where the damped local loop did not reach a fixed point (residual > 1e-6 MVAr after 400 steps): none.

### Training record (cost = mean J2 with margin, kW-equivalent; candidates in order: L-BFGS-B starts, then DE + polish)

| rule | n par | training cost per candidate | selection cost per candidate | chosen |
|---|---|---|---|---|
| droop_local | 18 | 119.198 126.040 112.630 130.515 113.112 112.630 | 108.370 114.006 101.837 116.767 102.766 101.837 | 2 (lbfgs) |
| affine_local | 18 | 74.928 76.134 74.917 75.481 74.922 74.916 | 67.024 69.177 67.027 67.937 66.915 67.042 | 4 (de+lbfgs) |
| affdz_local | 30 | 72.669 73.606 669.063 95.614 82.423 72.642 | 66.641 66.743 652.613 84.722 71.474 66.700 | 0 (lbfgs) |
| setpoint | 12 | 82.667 82.667 82.667 82.667 82.667 82.667 | 73.158 73.150 73.152 73.152 73.159 73.158 | 1 (lbfgs) |
| aware | 54 | 61.182 61.038 63.891 66.130 62.000 60.994 | 55.598 55.321 56.524 57.339 55.047 55.313 | 4 (de+lbfgs) |
| aware_noage | 48 | 70.249 70.331 71.394 72.790 72.457 70.112 | 64.393 64.298 64.980 64.429 64.159 64.416 | 4 (de+lbfgs) |

Trained `aware`: time constants T_i (min) 22.3, 2.02e+03, 30.4, 39.6, 53.9, 27.2; drift scales P_i (p / S) 4.39, 0.265, 1.16, 2.87, 0.124, 5.26. Seconds: {"t1": 199, "t2": 182, "t3": 206, "t4": 198, "eval": 54}.

## Request model B1, PV scale 1.5: report set 1800 snapshots (300 per topology), 5 weeks (8, 18, 28, 38, 48); search per rule: 4 L-BFGS-B x 100 iterations + DE 30x25 with polish + 300 more L-BFGS-B iterations from the rule's best candidate

### Age mixture (mean over the ten ages), snapshot-level 95 % intervals

| rule | n par | J2_eval kW-eq | tracking RMS MVAr | mean abs error MVAr | losses kW | any-viol % |
|---|---|---|---|---|---|---|
| central optimum (argmin J2, present state and request) | 0 | 33.52 [28.35, 39.26] | 0.129 [0.095, 0.158] | 0.021 [0.016, 0.027] | 25.06 [23.49, 26.67] | 0.67 [0.33, 1.06] |
| none | 0 | 825.34 [783.81, 871.89] | 1.188 [1.172, 1.204] | 1.130 [1.113, 1.147] | 37.67 [36.16, 39.15] | 7.94 [6.72, 9.22] |
| default1547 | 0 | 601.91 [580.69, 623.63] | 1.064 [1.045, 1.082] | 1.000 [0.983, 1.016] | 34.03 [32.39, 35.70] | 1.00 [0.56, 1.50] |
| droop_local | 18 | 93.78 [86.79, 101.30] | 0.360 [0.345, 0.376] | 0.281 [0.270, 0.292] | 27.63 [26.10, 29.16] | 1.28 [0.78, 1.78] |
| affine_local | 18 | 49.88 [42.61, 57.80] | 0.174 [0.155, 0.191] | 0.093 [0.087, 0.100] | 29.68 [28.17, 31.20] | 0.89 [0.50, 1.33] |
| affdz_local | 30 | 45.55 [38.54, 53.26] | 0.156 [0.136, 0.175] | 0.077 [0.071, 0.083] | 28.50 [27.02, 30.00] | 1.06 [0.61, 1.56] |
| hold | 0 | 191.51 [166.57, 219.58] | 0.471 [0.464, 0.478] | 0.269 [0.265, 0.274] | 27.05 [25.61, 28.53] | 3.10 [2.52, 3.68] |
| setpoint | 12 | 51.25 [42.95, 60.51] | 0.184 [0.166, 0.202] | 0.081 [0.076, 0.087] | 26.34 [24.82, 27.88] | 1.38 [0.95, 1.82] |
| aware | 54 | 40.77 [34.37, 47.93] | 0.152 [0.130, 0.174] | 0.065 [0.059, 0.070] | 25.89 [24.36, 27.45] | 1.07 [0.66, 1.52] |
| aware_noage | 48 | 40.04 [33.61, 47.22] | 0.148 [0.125, 0.170] | 0.056 [0.051, 0.062] | 25.78 [24.25, 27.33] | 1.04 [0.63, 1.48] |

### J2_eval, kW-equivalent, by age of the command (means; intervals in tables_pcc.json)

| rule | age 0 | age 5 | age 14 | age 30 | age 60 | age 120 | age 240 | age 720 | age 1440 | age inf | mixture |
|---|---|---|---|---|---|---|---|---|---|---|---|
| hold | 33.52 | 36.28 | 39.27 | 45.08 | 61.56 | 132.72 | 242.32 | 324.65 | 174.40 | 825.34 | 191.51 |
| setpoint | 33.52 | 36.61 | 37.69 | 39.43 | 43.81 | 59.95 | 70.53 | 74.39 | 60.32 | 56.23 | 51.25 |
| affdz_local | 45.55 | 45.55 | 45.55 | 45.55 | 45.55 | 45.55 | 45.55 | 45.55 | 45.55 | 45.55 | 45.55 |
| aware | 33.52 | 35.99 | 36.45 | 38.15 | 39.87 | 42.13 | 43.94 | 45.32 | 43.63 | 48.73 | 40.77 |
| aware_noage | 33.52 | 35.92 | 36.59 | 38.02 | 39.48 | 41.58 | 42.98 | 45.63 | 40.85 | 45.87 | 40.04 |
| central | 33.52 | 33.52 | 33.52 | 33.52 | 33.52 | 33.52 | 33.52 | 33.52 | 33.52 | 33.52 | 33.52 |

### Tracking RMS error, MVAr, by age of the command (means; intervals in tables_pcc.json)

| rule | age 0 | age 5 | age 14 | age 30 | age 60 | age 120 | age 240 | age 720 | age 1440 | age inf | mixture |
|---|---|---|---|---|---|---|---|---|---|---|---|
| hold | 0.129 | 0.134 | 0.147 | 0.179 | 0.221 | 0.289 | 0.423 | 0.600 | 0.211 | 1.188 | 0.471 |
| setpoint | 0.129 | 0.139 | 0.142 | 0.152 | 0.165 | 0.178 | 0.219 | 0.283 | 0.164 | 0.212 | 0.184 |
| affdz_local | 0.156 | 0.156 | 0.156 | 0.156 | 0.156 | 0.156 | 0.156 | 0.156 | 0.156 | 0.156 | 0.156 |
| aware | 0.129 | 0.139 | 0.143 | 0.147 | 0.149 | 0.151 | 0.161 | 0.164 | 0.156 | 0.178 | 0.152 |
| aware_noage | 0.129 | 0.136 | 0.143 | 0.147 | 0.150 | 0.146 | 0.153 | 0.165 | 0.145 | 0.160 | 0.148 |
| central | 0.129 | 0.129 | 0.129 | 0.129 | 0.129 | 0.129 | 0.129 | 0.129 | 0.129 | 0.129 | 0.129 |

### Paired differences, proposed rule (`aware`) minus ... (negative = `aware` better). Best baseline chosen on the selection half among none, default1547, droop_local, affine_local, affdz_local, hold, setpoint. `snap` / `week` = 95 % interval over snapshots / over the five weeks; `w<0` = weeks (of 5) in which the difference is negative

| age | best baseline | d J2_eval snap | d J2_eval week | w<0 | d RMS MVAr week | minus affdz_local: d J2_eval week | w<0 | d RMS week | minus aware_noage: d J2_eval week | w<0 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | setpoint | -0.00 [-0.00, -0.00] | -0.00 [-0.00, -0.00] | 5 | -0.000 [-0.000, -0.000] | -12.03 [-17.63, -7.20] | 5 | -0.027 [-0.081, -0.003] | -0.00 [-0.00, -0.00] | 5 |
| 5 | hold | -0.30 [-1.51, 0.72] | -0.30 [-1.41, 0.68] | 4 | 0.005 [-0.008, 0.015] | -9.56 [-12.60, -6.89] | 5 | -0.017 [-0.063, 0.010] | 0.07 [-0.43, 0.71] | 4 |
| 14 | setpoint | -1.25 [-3.74, 0.26] | -1.25 [-4.89, 0.86] | 1 | 0.001 [-0.008, 0.012] | -9.10 [-12.22, -6.49] | 5 | -0.013 [-0.051, 0.011] | -0.14 [-0.44, 0.07] | 4 |
| 30 | setpoint | -1.28 [-2.86, 0.04] | -1.28 [-4.92, 0.82] | 2 | -0.005 [-0.023, 0.015] | -7.40 [-8.97, -5.81] | 5 | -0.009 [-0.040, 0.016] | 0.13 [-0.19, 0.55] | 1 |
| 60 | setpoint | -3.94 [-5.96, -2.09] | -3.94 [-8.76, -0.75] | 5 | -0.016 [-0.040, 0.009] | -5.68 [-6.84, -4.78] | 5 | -0.007 [-0.025, 0.010] | 0.39 [0.17, 0.68] | 0 |
| 120 | affdz_local | -3.43 [-4.30, -2.56] | -3.43 [-4.56, -1.83] | 5 | -0.005 [-0.013, 0.002] | -3.43 [-4.56, -1.83] | 5 | -0.005 [-0.013, 0.002] | 0.55 [0.16, 0.91] | 1 |
| 240 | affdz_local | -1.61 [-2.02, -1.22] | -1.61 [-2.08, -1.14] | 5 | 0.005 [0.003, 0.011] | -1.61 [-2.08, -1.14] | 5 | 0.005 [0.003, 0.011] | 0.96 [0.64, 1.43] | 0 |
| 720 | affdz_local | -0.23 [-0.53, 0.07] | -0.23 [-1.12, 0.76] | 3 | 0.008 [0.005, 0.011] | -0.23 [-1.12, 0.76] | 3 | 0.008 [0.005, 0.011] | -0.32 [-0.67, 0.04] | 3 |
| 1440 | affdz_local | -1.92 [-2.32, -1.52] | -1.92 [-2.27, -1.52] | 5 | -0.000 [-0.003, 0.002] | -1.92 [-2.27, -1.52] | 5 | -0.000 [-0.003, 0.002] | 2.78 [2.02, 3.48] | 0 |
| inf | affdz_local | 3.18 [2.76, 3.63] | 3.18 [2.04, 4.52] | 0 | 0.022 [0.013, 0.041] | 3.18 [2.04, 4.52] | 0 | 0.022 [0.013, 0.041] | 2.86 [2.01, 3.94] | 0 |
| mixture, best single rule | affdz_local | -4.78 [-5.73, -3.92] | -4.78 [-6.03, -3.68] | 5 | -0.004 [-0.013, 0.007] | -4.78 [-6.03, -3.68] | 5 | -0.004 [-0.013, 0.007] | 0.73 [0.53, 0.98] | 0 |
| mixture, per-age best rule (ideal switch) | per age | -1.08 [-1.55, -0.66] | -1.08 [-2.26, -0.42] | 5 | 0.002 [-0.005, 0.007] | -4.78 [-6.03, -3.68] | 5 | -0.004 [-0.013, 0.007] | 0.73 [0.53, 0.98] | 0 |

Mixture d J2_eval per report week (8, 18, 28, 38, 48): against affdz_local -3.91, -5.99, -6.81, -3.23, -4.06; against the ideal switch -0.70, -0.29, -3.50, -0.61, -0.49; against affdz_local -3.91, -5.99, -6.81, -3.23, -4.06; against aware_noage 0.69, 0.43, 0.70, 0.64, 1.17.
Distance to the central optimum, mixture J2_eval (week intervals): none 791.82 [713.11, 875.22]; default1547 568.39 [515.09, 615.02]; droop_local 60.26 [48.74, 70.85]; affine_local 16.36 [10.03, 23.75]; affdz_local 12.03 [7.20, 17.63]; hold 158.00 [114.86, 206.44]; setpoint 17.73 [6.74, 32.41]; aware 7.25 [3.60, 11.62]; aware_noage 6.52 [2.77, 11.01].

Request and reference: request outside the range the six inverters can span at their limits in 0.00 % of report snapshots (below the range, i.e. not enough injection: 0.00 %); all six inverters at a limit in the central optimum: 0.06 %; central optimum misses the request by more than 0.05 MVAr in 2.4 % and by more than 0.2 MVAr in 1.8 % of snapshots (it trades tracking against losses and voltage limits; largest miss 2.01 MVAr). Request differs between command instant and evaluation instant: age 0: 0 %, age 5: 0 %, age 14: 0 %, age 30: 0 %, age 60: 0 %, age 120: 0 %, age 240: 0 %, age 720: 0 %, age 1440: 0 %.
Central solver: largest last QP step 3.2e-06 MVAr; line-search stops {'train': 80, 'sel': 459, 'rep': 612}; four starts at the evaluation instant differ by at most 1.3e-09 kW in cost and 5.4e-06 MVAr in q.
Snapshots where the damped local loop did not reach a fixed point (residual > 1e-6 MVAr after 400 steps): none.

### Training record (cost = mean J2 with margin, kW-equivalent; candidates in order: L-BFGS-B starts, then DE + polish)

| rule | n par | training cost per candidate | selection cost per candidate | chosen |
|---|---|---|---|---|
| droop_local | 18 | 138.456 160.333 151.440 196.900 137.767 137.767 | 93.641 101.614 102.780 127.890 93.080 93.080 | 4 (de+lbfgs) |
| affine_local | 18 | 98.459 98.458 98.458 243.143 98.468 98.457 | 48.202 48.230 48.204 106.287 48.198 48.218 | 4 (de+lbfgs) |
| affdz_local | 30 | 87.486 90.406 94.731 92.616 92.638 87.481 | 43.409 42.286 45.680 44.668 43.078 43.333 | 1 (lbfgs) |
| setpoint | 12 | 103.644 103.643 103.644 103.644 103.643 103.643 | 50.476 50.460 50.485 50.459 50.460 50.460 | 3 (lbfgs) |
| aware | 54 | 77.791 77.155 77.599 82.386 78.921 77.078 | 37.843 37.869 37.838 41.461 38.451 37.838 | 2 (lbfgs) |
| aware_noage | 48 | 77.373 77.580 78.367 79.126 77.532 77.351 | 37.017 37.883 37.460 38.270 37.141 37.047 | 0 (lbfgs) |

Trained `aware`: time constants T_i (min) 311, 603, 78, 5.38e+04, 437, 9.39e+04; drift scales P_i (p / S) 6.53, 0.0992, 0.251, 0.277, 0.568, 0.11. Seconds: {"t1": 322, "t2": 291, "t3": 309, "t4": 240, "eval": 77}.

## Request model B2, PV scale 1.5: report set 1800 snapshots (300 per topology), 5 weeks (8, 18, 28, 38, 48); search per rule: 4 L-BFGS-B x 100 iterations + DE 30x25 with polish + 300 more L-BFGS-B iterations from the rule's best candidate

### Age mixture (mean over the ten ages), snapshot-level 95 % intervals

| rule | n par | J2_eval kW-eq | tracking RMS MVAr | mean abs error MVAr | losses kW | any-viol % |
|---|---|---|---|---|---|---|
| central optimum (argmin J2, present state and request) | 0 | 34.84 [29.79, 40.40] | 0.131 [0.099, 0.161] | 0.024 [0.019, 0.030] | 26.06 [24.51, 27.68] | 0.78 [0.39, 1.17] |
| none | 0 | 878.03 [834.26, 927.18] | 1.232 [1.211, 1.252] | 1.141 [1.119, 1.162] | 37.67 [36.16, 39.15] | 7.94 [6.72, 9.22] |
| default1547 | 0 | 655.43 [631.04, 681.66] | 1.113 [1.092, 1.135] | 1.011 [0.990, 1.032] | 34.03 [32.39, 35.70] | 1.00 [0.56, 1.50] |
| droop_local | 18 | 137.62 [128.82, 146.32] | 0.466 [0.450, 0.482] | 0.372 [0.359, 0.385] | 27.54 [26.01, 29.06] | 1.28 [0.78, 1.78] |
| affine_local | 18 | 92.28 [84.66, 100.55] | 0.340 [0.328, 0.351] | 0.278 [0.269, 0.287] | 29.45 [27.93, 30.98] | 0.89 [0.50, 1.33] |
| affdz_local | 30 | 88.56 [81.22, 96.48] | 0.332 [0.320, 0.343] | 0.274 [0.266, 0.282] | 28.50 [27.02, 30.00] | 1.17 [0.72, 1.67] |
| hold | 0 | 243.08 [217.70, 271.19] | 0.567 [0.559, 0.574] | 0.376 [0.371, 0.382] | 27.92 [26.49, 29.39] | 3.17 [2.59, 3.77] |
| setpoint | 12 | 103.22 [95.14, 112.10] | 0.370 [0.359, 0.380] | 0.252 [0.246, 0.259] | 27.34 [25.82, 28.88] | 1.39 [0.97, 1.82] |
| aware | 54 | 73.94 [67.25, 81.00] | 0.295 [0.282, 0.307] | 0.215 [0.207, 0.221] | 26.97 [25.45, 28.52] | 1.04 [0.62, 1.48] |
| aware_noage | 48 | 85.35 [78.90, 92.12] | 0.334 [0.323, 0.345] | 0.234 [0.227, 0.240] | 26.38 [24.87, 27.93] | 0.97 [0.56, 1.39] |

### J2_eval, kW-equivalent, by age of the command (means; intervals in tables_pcc.json)

| rule | age 0 | age 5 | age 14 | age 30 | age 60 | age 120 | age 240 | age 720 | age 1440 | age inf | mixture |
|---|---|---|---|---|---|---|---|---|---|---|---|
| hold | 34.84 | 43.51 | 58.60 | 84.73 | 141.61 | 211.53 | 334.64 | 384.36 | 258.94 | 878.03 | 243.08 |
| setpoint | 34.84 | 44.24 | 57.56 | 81.27 | 126.29 | 135.63 | 155.53 | 148.59 | 146.88 | 101.36 | 103.22 |
| affdz_local | 88.56 | 88.56 | 88.56 | 88.56 | 88.56 | 88.56 | 88.56 | 88.56 | 88.56 | 88.56 | 88.56 |
| aware | 34.84 | 43.73 | 55.05 | 71.55 | 89.44 | 88.08 | 89.61 | 89.04 | 89.04 | 89.03 | 73.94 |
| aware_noage | 34.84 | 44.84 | 56.61 | 77.68 | 112.57 | 110.21 | 112.04 | 99.68 | 113.72 | 91.32 | 85.35 |
| central | 34.84 | 34.84 | 34.84 | 34.84 | 34.84 | 34.84 | 34.84 | 34.84 | 34.84 | 34.84 | 34.84 |

### Tracking RMS error, MVAr, by age of the command (means; intervals in tables_pcc.json)

| rule | age 0 | age 5 | age 14 | age 30 | age 60 | age 120 | age 240 | age 720 | age 1440 | age inf | mixture |
|---|---|---|---|---|---|---|---|---|---|---|---|
| hold | 0.131 | 0.174 | 0.241 | 0.330 | 0.456 | 0.486 | 0.592 | 0.689 | 0.459 | 1.232 | 0.567 |
| setpoint | 0.131 | 0.180 | 0.240 | 0.324 | 0.438 | 0.428 | 0.466 | 0.475 | 0.449 | 0.368 | 0.370 |
| affdz_local | 0.332 | 0.332 | 0.332 | 0.332 | 0.332 | 0.332 | 0.332 | 0.332 | 0.332 | 0.332 | 0.332 |
| aware | 0.131 | 0.181 | 0.237 | 0.293 | 0.345 | 0.335 | 0.337 | 0.333 | 0.333 | 0.333 | 0.295 |
| aware_noage | 0.131 | 0.187 | 0.243 | 0.315 | 0.410 | 0.397 | 0.401 | 0.368 | 0.407 | 0.346 | 0.334 |
| central | 0.131 | 0.131 | 0.131 | 0.131 | 0.131 | 0.131 | 0.131 | 0.131 | 0.131 | 0.131 | 0.131 |

### Paired differences, proposed rule (`aware`) minus ... (negative = `aware` better). Best baseline chosen on the selection half among none, default1547, droop_local, affine_local, affdz_local, hold, setpoint. `snap` / `week` = 95 % interval over snapshots / over the five weeks; `w<0` = weeks (of 5) in which the difference is negative

| age | best baseline | d J2_eval snap | d J2_eval week | w<0 | d RMS MVAr week | minus affdz_local: d J2_eval week | w<0 | d RMS week | minus aware_noage: d J2_eval week | w<0 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | setpoint | -0.00 [-0.00, -0.00] | -0.00 [-0.00, 0.00] | 2 | -0.000 [-0.000, 0.000] | -53.72 [-60.86, -47.40] | 5 | -0.200 [-0.284, -0.171] | -0.00 [-0.00, 0.00] | 2 |
| 5 | hold | 0.22 [-0.96, 1.21] | 0.22 [-0.30, 0.85] | 2 | 0.007 [0.001, 0.012] | -44.83 [-49.16, -39.97] | 5 | -0.151 [-0.194, -0.122] | -1.11 [-1.72, -0.55] | 5 |
| 14 | setpoint | -2.51 [-5.38, -0.40] | -2.51 [-7.08, -0.07] | 4 | -0.003 [-0.011, 0.005] | -33.51 [-37.81, -29.02] | 5 | -0.095 [-0.119, -0.074] | -1.56 [-2.99, -0.52] | 5 |
| 30 | setpoint | -9.72 [-12.70, -7.12] | -9.72 [-14.82, -5.96] | 5 | -0.030 [-0.047, -0.014] | -17.01 [-20.57, -12.49] | 5 | -0.039 [-0.053, -0.025] | -6.12 [-8.16, -4.31] | 5 |
| 60 | affdz_local | 0.88 [-1.27, 2.95] | 0.88 [-2.17, 4.57] | 3 | 0.013 [0.003, 0.024] | 0.88 [-2.17, 4.57] | 3 | 0.013 [0.003, 0.024] | -23.13 [-25.79, -20.61] | 5 |
| 120 | affdz_local | -0.48 [-1.68, 0.71] | -0.48 [-1.31, 0.42] | 4 | 0.003 [-0.000, 0.007] | -0.48 [-1.31, 0.42] | 4 | 0.003 [-0.000, 0.007] | -22.13 [-25.71, -18.33] | 5 |
| 240 | affdz_local | 1.05 [0.16, 1.96] | 1.05 [-0.04, 1.99] | 1 | 0.006 [0.002, 0.009] | 1.05 [-0.04, 1.99] | 1 | 0.006 [0.002, 0.009] | -22.43 [-29.57, -16.22] | 5 |
| 720 | affdz_local | 0.47 [-0.08, 1.00] | 0.47 [-0.55, 1.42] | 1 | 0.001 [-0.002, 0.004] | 0.47 [-0.55, 1.42] | 1 | 0.001 [-0.002, 0.004] | -10.64 [-18.22, -4.77] | 5 |
| 1440 | affdz_local | 0.48 [-0.05, 1.00] | 0.48 [-0.51, 1.41] | 1 | 0.001 [-0.002, 0.004] | 0.48 [-0.51, 1.41] | 1 | 0.001 [-0.002, 0.004] | -24.68 [-30.50, -17.68] | 5 |
| inf | affdz_local | 0.47 [-0.04, 0.99] | 0.47 [-0.40, 1.34] | 1 | 0.001 [-0.002, 0.004] | 0.47 [-0.40, 1.34] | 1 | 0.001 [-0.002, 0.004] | -2.29 [-4.11, -0.70] | 4 |
| mixture, best single rule | affdz_local | -14.62 [-15.88, -13.32] | -14.62 [-17.00, -12.35] | 5 | -0.037 [-0.042, -0.032] | -14.62 [-17.00, -12.35] | 5 | -0.037 [-0.042, -0.032] | -11.41 [-13.19, -9.95] | 5 |
| mixture, per-age best rule (ideal switch) | per age | -0.91 [-1.55, -0.33] | -0.91 [-2.48, -0.01] | 4 | -0.000 [-0.004, 0.003] | -14.62 [-17.00, -12.35] | 5 | -0.037 [-0.042, -0.032] | -11.41 [-13.19, -9.95] | 5 |

Mixture d J2_eval per report week (8, 18, 28, 38, 48): against affdz_local -12.49, -15.70, -19.16, -10.61, -15.32; against the ideal switch 0.15, -0.05, -4.15, -0.36, -0.43; against affdz_local -12.49, -15.70, -19.16, -10.61, -15.32; against aware_noage -14.88, -11.43, -11.41, -9.48, -9.82.
Distance to the central optimum, mixture J2_eval (week intervals): none 843.19 [770.07, 923.46]; default1547 620.59 [578.13, 659.36]; droop_local 102.78 [88.99, 116.24]; affine_local 57.44 [49.77, 66.85]; affdz_local 53.72 [47.40, 60.86]; hold 208.24 [164.28, 258.87]; setpoint 68.38 [56.62, 84.82]; aware 39.10 [35.22, 44.19]; aware_noage 50.51 [46.00, 55.55].

Request and reference: request outside the range the six inverters can span at their limits in 0.00 % of report snapshots (below the range, i.e. not enough injection: 0.00 %); all six inverters at a limit in the central optimum: 0.00 %; central optimum misses the request by more than 0.05 MVAr in 2.5 % and by more than 0.2 MVAr in 2.1 % of snapshots (it trades tracking against losses and voltage limits; largest miss 2.02 MVAr). Request differs between command instant and evaluation instant: age 0: 0 %, age 5: 7 %, age 14: 22 %, age 30: 51 %, age 60: 100 %, age 120: 100 %, age 240: 100 %, age 720: 100 %, age 1440: 100 %.
Central solver: largest last QP step 5.5e-06 MVAr; line-search stops {'train': 114, 'sel': 716, 'rep': 681}; four starts at the evaluation instant differ by at most 7.2e-10 kW in cost and 3.3e-06 MVAr in q.
Snapshots where the damped local loop did not reach a fixed point (residual > 1e-6 MVAr after 400 steps): none.

### Training record (cost = mean J2 with margin, kW-equivalent; candidates in order: L-BFGS-B starts, then DE + polish)

| rule | n par | training cost per candidate | selection cost per candidate | chosen |
|---|---|---|---|---|
| droop_local | 18 | 177.298 200.431 190.303 240.532 176.738 176.738 | 138.039 146.889 147.989 178.740 137.185 137.185 | 4 (de+lbfgs) |
| affine_local | 18 | 141.649 141.660 141.654 285.705 141.652 141.649 | 88.677 88.719 88.698 148.151 88.688 88.677 | 0 (lbfgs) |
| affdz_local | 30 | 130.438 132.987 136.298 134.188 134.848 130.328 | 85.029 82.926 86.095 86.173 83.825 84.723 | 1 (lbfgs) |
| setpoint | 12 | 152.308 152.326 152.333 152.344 152.322 152.308 | 100.681 100.674 100.590 100.545 100.623 100.680 | 3 (lbfgs) |
| aware | 54 | 111.285 111.295 111.789 114.003 113.353 110.762 | 71.162 70.799 71.234 74.400 73.261 70.265 | 5 (polish) |
| aware_noage | 48 | 119.965 119.837 121.253 121.413 120.594 119.800 | 79.966 79.804 80.069 81.193 80.202 79.790 | 5 (polish) |

Trained `aware`: time constants T_i (min) 215, 585, 136, 24.7, 58.4, 45.8; drift scales P_i (p / S) 30, 0.127, 0.241, 1.94, 0.21, 0.193. Seconds: {"t1": 344, "t2": 248, "t3": 261, "t4": 268, "eval": 85}.

