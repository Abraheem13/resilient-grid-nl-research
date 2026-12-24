# Zero variance and empty metrics (A5; A8 for the end-to-end test), 2026-12-24. No git; synthetic data only.

Findings (orchestrator, reproduced with synthetic data):
1. If two arms have identical values in every run (the expected case: 0 violation-minutes for both), the draw-level t interval has se = 0 and stats.p_ni, p_diff (and p_tost by the same formula) raise ZeroDivisionError. Reproduced in 5-draw windows, 3-draw windows and whole-run cells. The driver would crash on real data. A8's end-to-end test avoided it by giving every arm distinct violation-minutes.
2. J_rev needs repeat windows. In the schedule of the timing draw (2000), MV-mix (iii) has 12 first events and no repeat; s_all_column would raise "no data" there if the evaluation draws are alike.

## A5
1. se = 0: use the limit of the t p-value. Non-inferiority: 0 if the estimate is below the margin, 1 otherwise. TOST: 0 if inside the margin, 1 otherwise. Difference: 1 if the estimate is 0; if it is not 0, say what the limit is and whether it is safe with 3 or 5 draws. Check every other division by se or by a sum of squares (power rule, required margin, autocorrelation, best marks). Print "identical in every run" beside such a row.
2. Metrics that need repeat windows: if the drawn schedules contain none, the column reads "not defined: no repeat windows in the drawn schedules". If repeat windows exist but the data are missing, it still raises.
3. Tests: 0 violation-minutes for every certified arm in all cells through the whole driver (F2 to F5, E, abstract, wording, Tab. S-ALL); one cell without repeat windows.
4. Look for further inputs that are ordinary in practice but absent from the synthetic data: ties in cost (B7 with L = 0 against U1), an arm identical to its comparator, a comparator that equals B0 (then N3 - C and N3 - B0 coincide). List what you tried.

## A8
In the end-to-end test: B0 and the certified arms with 0 violation-minutes, as expected in the real runs, instead of distinct values for every arm.
