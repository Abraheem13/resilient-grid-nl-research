# Extension note: the same study on a second feeder (69 buses)

| Field | Value |
|---|---|
| Status | **DRAFT.** v0.1, 2027-01-01. Written before any control rule, ours or a baseline, was fitted or simulated on this feeder. |
| Parent plan | `prereg/commloss_plan.md` v1.0. Everything not named here is as in that plan: rules, parameters, fitting budget, split by weeks, communication model, tasks, endpoints, primary set, statistics, wording rules. |
| Role | Extension E1 (parent plan §8.4). Reported separately. It changes no statement about `case33bw` and is not pooled with it. |

## 1. Feeder

- 69 buses, 12.66 kV, 3.80 MW and 2.69 MVAr nominal load (Baran and Wu 1989, 10.1109/61.19265; data as in MATPOWER `case69`) with
  five tie lines (R. Parasher, arXiv 1403.4702, Table A). Check: 224.99 kW and 0.9092 p.u. in the base topology (225.07 kW and
  0.9092 p.u. in Energies 2026, 19, 4681) and 99.62 kW in the best switching state (99.59 kW there).
- Six PV inverters of 0.65 MW and 0.715 MVA, as on `case33bw`, at buses 11, 18, 27 (main feeder and its end) and 49, 61, 65 (loaded
  laterals). PV scales 1.0 and 1.5.
- Six topologies, chosen by rule: the base; for the four ties with the lowest losses, the tie closed and the line of its loop
  opened that gives the lowest losses at nominal load without PV; and the switching state with the lowest losses (lines 14, 58, 61 and ties 69, 70 open).
- The feeder replaces `mvrural_x2` (unsuitable, D-035). What was looked at before this note: 500 random states of training
  weeks without any local rule. Without control 6.0 % and 8.8 % of them have a bus outside the limits (`case33bw`: 5.4 % and
  10.6 %), with the central optimum 0.6 % and 1.4 %. Also seen: voltages with full
  reactive absorption in low load (PV scale 1.5 stays above 1.05 p.u.: no reactive-power rule can remove every violation). PV places
  and topologies were not changed after these looks. No other feeder was compared on results of a control rule.

## 2. What is tested

The statements R1 to R6 of the parent plan §4.3, unchanged, with `aware_sharp` as the proposed rule. All rules are fitted again on
this feeder with the same budget; nothing about a rule or its settings is changed. This makes the second feeder a test of whether the
findings carry over, not a second round of development.

Slope cap: from the same certificate computed on this feeder, one cap for all rules.

## 3. Smallest effects

The rule of the parent plan §10.4, applied to this feeder: Δ_J and Δ_loss are 1 % of the mean cost and of the mean losses of the
baseline with the lowest mean cost on validation weeks; Δ_viol = 0.05 percentage points; Δ_q = 0.005 MVAr. The numbers are written to
`prereg/commloss_case69_analysis.json` after the validation run and before the lock. The rule is fixed now.

## 4. Runs

1. Fit and validation run: `FEEDER=case69 bash scripts/commloss_full.sh g2` (training and validation weeks, one seed).
2. Lock with an own lock file and log (`prereg/commloss_case69_lock.json`, `prereg/commloss_case69_confirm_log.jsonl`).
3. One run on the test weeks with three seeds: `FEEDER=case69 bash scripts/commloss_confirm.sh g2`.

The weeks are those of the parent study. If the test results on `case33bw` are known before step 2, this is stated in the paper;
they cannot change anything here, because rule, hypotheses and smallest-effect rule stand in this note.

## 5. Stop rules

- A rule that fails the fitting check (parent plan §6, items 6 and 7) is fitted again with a larger budget, together with all others.
- There is no redesign on this feeder. If a statement of R1 to R6 fails here, the paper reports it as a limit of the finding.
