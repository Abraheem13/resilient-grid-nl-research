# Validation pilot of the intermittent-communication study (2026-12-30)

Exploratory. Training weeks and validation weeks only; no test week was read (the code refuses without a lock).
Purpose: check that the whole pipeline runs and see whether the proposed rule has room against fairly tuned
baselines, before the plan is locked. Nothing here is a confirmatory result.

## What was run

Branch `commloss-fallback`, CPU (8 cores, shared with other jobs), `case33bw`, PV scales 1.0 and 1.5, noise seed 0.

```
python scripts/commloss_run.py certificate
python scripts/commloss_run.py train   --tag pilot --pv <PV> --steps 150 --restarts 2 --pool 30 --val-batches 6 --val-every 50 --methods <M>
python scripts/commloss_run.py static  --tag pilot --pv <PV> --n-static 1500 --methods <M>
python scripts/commloss_run.py rollout --tag pilot --pv <PV> --weeks 3 --methods <M>
python scripts/commloss_run.py report  --tag pilot
```

`<M>` = hold unity default1547 hold_timeout droop_local affine_local setpoint_droop aware aware_nocommand aware_noage.
`affdz_local` was added as a baseline after the headroom run showed it is the strongest local rule; it was trained
and evaluated afterwards with the same commands, seeds, samples and trajectories, and merged into the result files.
`droop_shared`, `aware_nodrift` and `aware_noanchor` were not run in this pilot.

Slope cap for every method: 19.11 MVAr per p.u. (certificate, margin included).

## Limits of this pilot

- Short training (150 steps, 2 restarts) for every method. The planned budget is 600 steps and 6 restarts.
- Week-long runs use the first 3 of the 10 validation weeks (weeks 3, 8, 13: winter and early spring), so the
  intervals resample 3 blocks only and are crude; several Holm-adjusted p-values are above 0.05 for that reason.
- The restart of each method is chosen on validation weeks and the tables are on validation weeks.
- One noise realisation.

## Reading (validation weeks; cost J_eval in kW, lower is better)

Training objective on the outage mixture (validation, with the 0.005 p.u. margin):

| method | PV 1.0 | PV 1.5 |
|---|---|---|
| hold | 23.55 | 65.04 |
| default1547 | 24.30 | 32.26 |
| droop_local | 20.30 | 27.78 |
| affine_local | 20.16 | 27.85 |
| affdz_local | 20.13 | 27.62 |
| setpoint_droop | 20.08 | 28.37 |
| aware (proposed) | 19.78 | 26.24 |
| aware_noage | 19.76 | 26.27 |

Week-long runs, 14 communication settings and 6 topologies pooled (3 weeks):

| method | PV 1.0 cost | PV 1.0 violation minutes % | PV 1.5 cost | PV 1.5 violation minutes % |
|---|---|---|---|---|
| hold | 27.51 | 0.889 | 29.57 | 1.540 |
| default1547 | 26.71 | 0.441 | 27.31 | 0.411 |
| droop_local | 23.12 | 0.103 | 24.78 | 0.215 |
| affine_local | 23.03 | 0.102 | 24.87 | 0.218 |
| affdz_local | 23.01 | 0.103 | 24.70 | 0.223 |
| setpoint_droop | 22.96 | 0.076 | 24.86 | 0.124 |
| aware (proposed) | 22.81 | 0.077 | 24.22 | 0.011 |
| aware_noage | 22.82 | 0.084 | 24.04 | 0.050 |

1. The proposed rule has the lowest pooled cost of all baselines at both PV scales, in the by-age evaluation, in the
   week-long runs and under the topology-mismatch stress test. The margin over the best baseline is small:
   0.15 kW (0.7 %) at PV 1.0 and 0.48 kW (1.9 %) at PV 1.5 in the week-long runs; 1.5 % and 5.0 % on the training
   objective.
2. Where it does not win: with a perfect link (a = 1.0) at PV 1.5 it is 0.08 kW worse than `setpoint_droop`
   (interval 0.01 to 0.20); with short outages (1 h) at PV 1.5 the differences from `setpoint_droop` are not
   distinguishable from zero.
3. The age term does not help: `aware_noage` is as good at PV 1.0 and 0.08 to 0.19 kW better at PV 1.5. The rule
   that should be carried forward is the one whose trust in the last command decays with the local change of PV
   power only. This choice is made on validation data.
4. Holding the last command is the worst trained choice once outages are long: by-age cost at PV 1.5 rises from 27
   (fresh) to above 80 after two hours, and violation minutes are 1.5 % against 0.01 % for the proposed rule.
5. Under the stress test (commands computed for the wrong topology) the rules that keep following the command
   blindly inside the period lose most; the proposed rule and `setpoint_droop` correct with the local voltage.

Full tables with intervals: `report_val_3weeks.md`. Independent NumPy measurement with a global optimiser and a
hard-constrained reference: `../pilot_code/commloss_headroom2/README.md` (same direction and size of the effects).
