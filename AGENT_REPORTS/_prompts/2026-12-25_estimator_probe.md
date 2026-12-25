# Diagnostics D1 to D3 (2026-12-25; A7_confirmation.md, D-1)
Plan §A9 promises D1 (estimator probe), D2 (BWT_X, FWT_X) and D3 (excitation audit). Nothing computes them and nothing stores their inputs. D1 and D2 show whether an estimator remembers a regime, which is the question of the paper, so they are kept. All three stay diagnostic: outside every family, never in a code or in the abstract.
Limits: synthetic data; draw 2000 with non-learning arms; no estimate of a learning arm stored or printed before the freeze; golden hashes unchanged; no prereg/SHA256SUMS; no git.

## A8 (after n_osc, before R-2 if both are open)
1. Per run one small file `probe.npz`: the raw estimate and the projected estimate at the end of every visit (or window or event, as the frozen schedule defines them for the cell) and just before the next one starts, with tick, day, visit number and regime or configuration. Also at the start and end of the run.
2. Hourly lambda_min and lambda_max of the instrument matrix where the arm has one (F_IV arms); nothing for the others.
3. Kept in the checkpoint, so that a resumed run gives the same file; read by loader.read_probe. Report MB per run and CPU time per simulated day; target below 1 % of the run.
## A5
1. D1: E_{e,j} against the AC truth of every regime j, for raw and projected estimates, with the compression ratio; truth from the frozen feeder code, not from the runs.
2. D2: BWT_X and FWT_X as in A3 §3.3 (a). Per arm and cell, with the draw-level spread. Synthetic test with a known answer (an estimator that keeps, one that forgets).
3. D3: hourly summary of lambda_min/lambda_max per arm.
4. Output under "diagnostics" in codes.json and one CSV; a run without a probe file reads "not stored", never 0.
## FR (§9.12)
Proposal: keep D1 and D2 as planned; reduce D3 to lambda_min/lambda_max per hour, because the IV error and the dither signature cannot be obtained at small cost; all diagnostic.
## A1: §A9 rows D1 to D3 after FR.
