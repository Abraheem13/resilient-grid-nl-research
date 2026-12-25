# Apply FR §9.10 (sustained oscillation), 2026-12-25
Source: FR_ruling_B24_B25.md §9.10; A6_tuning_schedules.md §10. Limits: synthetic data; draw 2000 with non-learning arms; no prereg/SHA256SUMS; no git.
## A8 (with n_osc / n_osc_ticks / n_br in run_one)
1. **Event excerpt.** The audit needs q_c around an event and the estimate at the event, but compact traces hold neither. For each event write a small excerpt into the run folder: q_c, q, d and the active box from 120 ticks before the start to 120 ticks after the start (cut at the ends of the run), X̃ and, as diagnostic, the true X at the start tick and at the tick of largest r_hat. At most 20 excerpts per run; the counts always stay complete, and the manifest says how many were not stored. No excerpt and no count is printed or stored for learning arms on draw 2000 before the freeze.
2. **Tuning.** n_osc > 0 in any draw makes the trial infeasible (J_tune = +inf) for every arm, B1 included; the record gives the number of such trials per arm, separate from the other reasons.
3. Tables: columns n_br, n_osc, n_osc_ticks per run; kr5_other rows as well.
## A5
1. Audit of each event of a projected arm from the excerpt: (i) spectral radius of the linearised increment map at the event, (ii) r_hat re-fitted on 120 ticks. KR-5 fires if n_br > 0 or either value is >= 1; otherwise "ringing near the gain limit, certificate not contradicted". An event without excerpt is "not audited", never "ringing".
2. H1(a) line: "holds" only if n_br = 0 and n_osc = 0 in every projected run; otherwise "not shown" with FR's sentence and the counts. Test each branch with synthetic input. Agree the excerpt format with A8 through the reports; A8 leads.
3. Per-arm count of tuning trials removed by n_osc (disclosure).
## A1 (plan v2.13, part 2)
P6 as two columns, KR-5, H1(a), the tuning rule (§A7), Methods disclosures (ringing coverage, blind spot below pi/3, thresholds fixed on synthetic loops before draw 2000 was read), the name "sustained coherent set-point oscillation observed". Never "instability" for an unaudited event.
