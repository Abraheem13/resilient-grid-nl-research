# Design contract: Volt/VAR optimisation under intermittent communication

Status: working design, 2026-12-30. Exploratory until `prereg/commloss_plan.md` is locked. This file is the shared
contract for the code in `src/cvvbench/commloss/`. If code and this file disagree, fix one of them and say which.

## 1. Question

Feedback makes model learning nearly worthless for Volt/VAR (Part 1: perfect sensitivity knowledge is worth under
0.5 % of the no-control cost). The weak point of a central controller is its communication link. What should each
inverter do between central commands, when commands arrive late, irregularly, or not at all?

One axis covers everything: the age of the last command an inverter received (0 min = fresh, 15 min = one period,
hours = outage, infinity = never).

## 2. Plant and time

- Feeder: `case33bw` with the 6 declared PV inverters (`cvvbench.grid.feeders.build("case33bw")`), base topology plus
  the five family-(ii) tie-switch configurations (`cvvbench.grid.configs.load`). Second feeder later: `mvrural_x2`.
- PV scale `pv_scale` in {1.0, 1.5} multiplies PV power and inverter rating (as in the 30 Dec pilot).
- Reactive limit per inverter: `qmax_i = min(0.44 S_i, sqrt(S_i^2 - p_i^2))`.
- AC truth: fixed-point Z-bus power flow, batched, in PyTorch (`complex128`), validated against
  `cvvbench.plants.fixed_point_ac.ACPlant` to 1e-9 p.u.
- Tick: 1 min. Central command period `T_c = 15 min`. Profiles: SimBench 2016 aggregate shapes
  (`simbench_io.aggregate_shapes`), linear interpolation to 1 min, multiplicative OU noise per element
  (load SD 3 %, tau 15 min; PV SD 10 %, tau 5 min), as in `cvvbench.data.exo`.
- Random numbers: own `numpy.random.SeedSequence(COMMLOSS_ROOT, spawn_key=...)` tree with
  `COMMLOSS_ROOT = 20261230`. Never call `cvvbench.data.seeds.root()` (it belongs to the Part 1 freeze).

## 3. Data split (fixed now)

Week index `w = day // 7` of the 366-day profile year. `w % 5 == 3` is validation, `w % 5 == 4` is test, the rest is
training. Whole weeks, so neighbouring days do not leak across splits.

**Test weeks are not read by any development run.** They are used once, by the confirmatory run on the workstation,
after the plan is locked. Code enforces this: `scenarios.sample(split="test")` raises unless
`allow_test=True`, and only `scripts/commloss_run.py --confirm` passes it.

No sample and no rollout crosses from one split into another: a command and the state it is applied to always come
from the same block of weeks, and a rollout covers whole weeks of one split.

## 4. Objective and metrics

Physical quantities, on AC truth, over all energised buses:

- `loss_kw`: feeder active losses.
- `viol_i = max(|V_i| - 1.05, 0) + max(0.95 - |V_i|, 0)` per bus.
- Training and control cost: `J = loss_MW + LAM * sum_i max(|V_i - 1| - (0.05 - MARGIN), 0)^2`,
  `LAM = 1000` MW per p.u.^2, `MARGIN = 0.005` p.u. (the controller aims 0.005 inside the limits).
- Reported: mean `loss_kw`; share of bus-minutes with `viol > 1e-4`; share of minutes with any such bus;
  violation integral (p.u.·min); worst excess; mean |q| use; and `J_eval = loss_MW + LAM * sum viol^2`
  (no margin) as the single pre-declared scalar.

Primary comparison: `J_eval` and the pair (losses, any-bus violation share). A method "dominates" another only if it
is no worse on both members of the pair and better on at least one, with a paired confidence interval.

## 5. Central controller (reference)

Every `T_c` the central controller computes `q*(t) = argmin_q J` over the box `|q_i| <= qmax_i(t)` for the state at
that instant (full observability: its best case), by a batched, damped, projected Gauss-Newton method on the exact
AC model (`central.optimum`; two starts; extra random restarts with three times the iterations improved none of 200
test states per PV scale). It assumes
every inverter follows the command. Because `q*` depends only on exogenous quantities, it can be computed for all
command instants in one batch.

A command message to inverter i at time `t_c` carries two numbers: the set-point `q0_i = q*_i(t_c)` and the voltage
the central controller expects at that bus under its solution, `v0_i`. The inverter stores with them its own PV
power at that instant, `p0_i`. (`v0_i` is the central prediction, not a local measurement: when some inverters do
not follow their commands the realised voltage differs, and the local rule has to cope with that.)

References (not baselines): "always connected" (every inverter receives every command and holds it for the period)
and "continuous" (a command every minute).

## 6. Communication model

Per inverter, a two-state Markov chain sampled at command instants: availability `a` (long-run share of commands
received) and mean outage duration `D` (in periods). Plus an optional common-mode chain that takes every link down.
Grid: `a` in {1.0, 0.9, 0.7, 0.5, 0.2, 0.0}, `D` in {1 h, 4 h, 24 h}. `a = 0` means the inverter has never received a
command (`q0 = 0`, age = infinity).

Common-mode condition (evaluation only): one chain switches all six links together, so every inverter has the same
command age and the cost can be split by age.

Stress condition (evaluation only, not used in training): the central controller computes its commands for the base
topology while the network is on one of the five other topologies.

Rollouts: one trajectory is one whole week. Every link is up at the first command instant of the week (except at
`a = 0`), the chain then runs freely, and day 0 of the week is burn-in and excluded from the reported numbers.

## 7. Local policy interface

Every method, ours and every baseline, is one function evaluated by each inverter every minute from local data only:

```
target_i = f_i(q0_i, v0_i, p0_i, age_i, v_i, p_i, qmax_i)        # MVAr
q_i(t+1) = q_i(t) + GAMMA * (clip(target_i, -qmax_i, qmax_i) - q_i(t))   # GAMMA = 0.35 per min
```

Units inside policies: `q` and `p` divided by the inverter rating `S_i`; voltages in p.u.; age in minutes.

PyTorch class contract (`cvvbench.commloss.policies`):

```
class Policy(torch.nn.Module):
    name: str
    def target(self, q0, v0, p0, age, v, p, qmax, S) -> Tensor     # all (B, 6) float64; returns (B, 6) MVAr
    def slope_bound(self, S) -> Tensor                              # (6,) max |d target_i / d v_i| in MVAr per p.u.
    def n_params(self) -> int
```

`slope_bound` must be a true bound for every input, enforced by the parametrisation (for example a sigmoid times a
cap), never by a penalty.

### Methods

| Name | Rule | Role |
|---|---|---|
| `unity` | 0 once a command is missed (age >= T_c); hold inside the period | baseline (the fallback of one published field deployment, arXiv 2305.06702) |
| `hold` | `q0` for any age | baseline |
| `hold_timeout` | `q0` until a tuned timeout, then 0 | baseline |
| `default1547` | hold inside the period; after a missed command the default curve 0.92/0.98/1.02/1.08 | baseline (fallback under IEEE 2030.5 / CSIP as reported by others; to be checked at source) |
| `droop_shared` | as above with one tuned curve (dead band, slope width, centre) | baseline |
| `droop_local` | as above with a tuned curve per inverter | baseline (strong) |
| `affine_local` | hold inside the period; then `a_i + c_i p_i - k_i (v_i - 1)` per inverter | baseline (published class) |
| `affdz_local` | hold inside the period; then `a_i + c_i p_i - k_i dz(v_i - vc_i; d_i)` per inverter | baseline (strongest local rule; added after the headroom run of 2026-12-30) |
| `switch_local` | hold until a tuned timeout per inverter, then the rule of `affdz_local` | baseline (added after the substation headroom run of 2026-12-30) |
| `switch_setpoint` | the rule of `setpoint_droop` until a tuned timeout per inverter, then the rule of `affdz_local` | baseline (strongest switch rule; added 2026-12-31, before any result of it) |
| `setpoint_droop` | `q0 + c_i (p_i - p0_i) - k_i (v_i - v0_i)` for any age, no age term | baseline and ablation |
| `aware` (ours) | blend below with `n_i = 1` | ablation (proposed until 2027-01-01) |
| `aware_sharp` (ours) | blend below with a fitted exponent `n_i` per inverter | proposed (D-037, D-039) |

Proposed rule:

```
anchor_i = q0_i + c1_i (p_i - p0_i) - k1_i (v_i - v0_i)        # local linearisation around the last command
rule_i   = a_i + c2_i p_i - k2_i * dz(v_i - vc_i; d_i)          # absolute local rule, dead band d_i
w_i      = exp(-(age_i / T_i)^n_i - |p_i - p0_i| / P_i)          # trust: decays with age and with local drift
target_i = w_i * anchor_i + (1 - w_i) * rule_i
```

`n_i = 1` is a steady fade; a large `n_i` is a switch at the age `T_i`. So the rule contains `aware` and, as a limit, `switch_setpoint`.

Ablations of ours: exponent fixed at 1 (`aware`), no age term (`T_i = inf`), no drift term (`P_i = inf`), no command (`w = 0`), no anchor
correction (`c1 = k1 = 0`).

Note on the slope bound of `aware` and `aware_sharp`: `w` depends on `p` and age, not on `v`, so
`|d target / d v| <= max(k1, k2)`.

## 8. Training (same for every method with parameters)

Samples: a command instant `t_c` on a training week, a topology, a PV scale, an age drawn from the mixture implied by
section 6, and the state at `t_c + age`. The policy is evaluated at the fixed point of the local loop (damped
iteration with relaxation 0.35, run to a step below 1e-9 MVAr). The gradient with respect to the policy parameters
is exact, from the implicit function theorem at the fixed point (`train.implicit_equilibrium`; it equals the
gradient through the unrolled loop to 1e-6 relative, `tests/test_commloss_implicit.py`). Loss: mean `J`. Optimiser: Adam, the same number
of steps and the same number of random restarts for every method, on the same pre-drawn batches (every batch holds
the same number of samples from each of the 14 communication settings of section 6); the restart with the lowest
validation `J` is kept. Slope bounds are capped by the certificate (section 9) before training, for every method alike.

Time-outs and trust times are fitted in the logarithm of the time, for every method alike, so that the fit can reach any
value from minutes to "never" (D-036). Fitting check: a rule whose validation cost is more than 0.5 % above that of one of
its own special cases (for example `hold_timeout` above `hold`) is reported as under-fitted and is not compared before a
refit.

Equal budget rule: every trained method gets the same data, the same optimiser settings and the same restarts. The
number of parameters is reported for each.

## 9. Stability

Closed loop with all commands as exogenous, piecewise-constant inputs:

```
q(t+1) = q(t) + GAMMA * (clip(f(v(q(t)), ...)) - q(t))
```

Difference of two trajectories: `dq(t+1) = M_t dq(t)`, `M_t = (1 - GAMMA) I - GAMMA D_t K X_t`, where `X_t` is a
voltage sensitivity, `K = diag(slope_bound)` and `D_t` is diagonal with entries in [0, 1] (clipping, dead band and
trust weights only shrink the slope).

Sufficient condition (checked numerically, `cvvbench.commloss.certificate`):

```
rate = max over sampled X_s and over D in {0,1}^6 of || (1 - GAMMA) I - GAMMA D K X_s ||_2  <  1
```

The norm is convex in `D` and in `X`, so the maximum over the convex hull of the samples is attained at the corners.
Because every inverter always runs a rule of this form, whatever its age and whichever links are down, one check
covers every subset of disconnected inverters and arbitrary switching (a common contraction norm). Unsampled
sensitivities within `delta` of a sample add at most `GAMMA * max(K) * delta` to the rate.

Slope caps used by every method: one uniform cap, the smaller of the two PV scales, with the covering margin
included (`results/commloss_certificate.json`, key `K_cap_margin`; 19.1 MVAr per p.u. in the run of 2026-12-30,
about 2.4 times the slope of the default curve at PV scale 1.5). The limits that enter the proof are the static
rating limits (0.44 S); the moving limit `qmax(p)` only shrinks the step further. Details and proof:
`docs/COMMLOSS_STABILITY.md`.

What is claimed: contraction on a sampled set of AC sensitivities with a stated margin. Not claimed: all operating
points, inverter dynamics below one minute, voltage-limit satisfaction (measured, not guaranteed).

## 10. Files and owners

| File | Content |
|---|---|
| `src/cvvbench/commloss/__init__.py` | constants of this file (`COMMLOSS_ROOT`, `T_C`, `GAMMA`, `LAM`, `MARGIN`, `VLIM`) |
| `src/cvvbench/commloss/plant.py` | batched torch AC power flow, losses, sensitivities |
| `src/cvvbench/commloss/scenarios.py` | profiles, splits, outage chains, sample generator |
| `src/cvvbench/commloss/central.py` | batched central optimum |
| `src/cvvbench/commloss/policies.py` | the methods of section 7 |
| `src/cvvbench/commloss/train.py` | fixed-point solver and training loop |
| `src/cvvbench/commloss/certificate.py` | section 9 (NumPy only) |
| `src/cvvbench/commloss/simulate.py` | minute-by-minute rollout and metrics |
| `scripts/commloss_run.py` | command-line entry point |
| `tests/test_commloss_*.py` | tests |

PyTorch is an extra dependency of this sub-package only; the Part 1 code does not import it.
