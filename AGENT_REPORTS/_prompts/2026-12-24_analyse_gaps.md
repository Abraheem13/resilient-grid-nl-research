# Gaps in the frozen analysis path (orchestrator's review of A8 §17 and A5 §13, 2026-12-24)
Limits as before (D-019 item 7): synthetic data only, no learner run, no prereg/SHA256SUMS, no git. Tests in parallel parts.

## A8 (scripts/analyse.py, matrix, tuning, loader)
1. **Arm without a feasible configuration** (D-022 item 8; thresholds tuning.all_trials_infeasible). tuning.frozen_hp gives None and matrix.to_runspec stops with TypeError, so the whole analysis crashes. Rule in the plan: the arm's rows read "no feasible configuration" in every cell. Expected: no evaluation rows for that arm (launcher and analysis from the same function), the status passed on to Analysis and arms.csv. B7 and B8 follow B8.
2. **Silent default hp.** to_runspec returns {} for an arm that has no entry, e.g. B9 on mvrural_x2 before the escalation tuning. Only B_nc, B0, U1 and U2 may have {}; every other missing entry must raise.
3. **Escalation, MV-mix.** The eight extra arms are tuned after the core analysis, so the tuning record gains arms. Say where these scores live (a second file is preferred, so that the core record keeps its hash), check that the core part is unchanged, and refuse clearly if they are missing.
4. **"Triggered, not run"** (plan §A6.3, RL-15): the checkpoint may decide that an escalation does not fit. analyse.py then demands the missing runs forever. Read the decision from run_matrix.yaml, as for b1_1547, and finish with the status text.
5. **Audit seeds.** The estimate of audit part (c) is typed into audits.json by hand. Provide audit rows (role audit, branch audit, seeds 0 to 4) by a frozen generator and the loader path, so that Analysis computes it. Parts (a), (b) and (d) may stay in the file, with (b) and (d) computed where possible.
6. **Dry runs through analyse.py** with synthetic folders: escalation triggered and run in 33-i; triggered in MV-mix with the extra tuning; triggered but not run; one infeasible baseline; audit. Use the smallest ladder that the code allows; cut days, not the code path.
7. Folder name: A5's report says audit/audits.json, the script reads audits/audits.json. The script's name holds.

## A5 (analysis.py)
- Item 1: contrasts, comparator choice, families and Tab. S-ALL with an arm whose status is "no feasible configuration" (its hypotheses keep their place in Holm with p = 1, unless FR rules otherwise). Item 5: part (c) from the audit tables. Agree the format with A8's report §17; A8 goes first on items 1 and 5.

## FR (D-028 §9)
1. The case that N3 itself has no feasible configuration in tuning: what do the six F2 slots, Holm and the abstract say? And the same for a baseline in F3 to F5 (proposal: slot kept, p = 1, text "no feasible configuration").
2. A5 §13.6: N1-c (escalation of MV-mix if any of its three slots triggers), §8-a ("1 failed run"), §8-b ("fell in none of [n_d]"), §8-c, §8-d, §8-e, N10-a (BCa for window cells only), and A1's symbol [f_a] for failed audits.

## A1 (small edit after FR §9)
- MV-mix background ceiling: the plan prints 0.000, the regenerated value is -0.003 [-0.004, -0.003] (A5 N1-a). BCa wording. §A17 E to "done" where the code is in the commit.
