# Last points before the independent review (2026-12-23)
Blinding as before; no prereg/SHA256SUMS; no git.

## A8: time the classical library arms (I-073)
`budget_v4` gave B5, B7, B8 and U1 no library cost, and timed B6 on case33bw with 68 entries instead of 110. Orchestrator's upper bound: +5.6 CPU-h, so C ≈ 146 / 155 against the cap of 150.
1. Time B5, B6, B7, B8 and U1 (not the learning arms) on both feeders with the production libraries (110 / 97), timing draw 2000 only, 3 repeats, a short episode long enough for a stable median; print timing only. Make the timing recording and Γ̂₀ on draw 2000 first.
2. Rebuild C (central and conservative) in one table with every known part: matrix run counts, 64-trial parity, safety pair, D4, offline initialisation, tuning, library cost. Explain the difference between your 92.2 + 35.8 and FR's 140 / 149.
3. State what the D-019 ladder would do at the new C.
4. Keep one process per core free of other load while timing; another agent is running tests, so report the spread.
Portability result for your report: with AVX-512 disabled in NumPy, all 11 golden hashes and the centroid hash are unchanged on this container (orchestrator).
Reply <130 words.

## FR: confirm or change (new §9 of FR_ruling_outcome_rules.md)
1. The reworded sentences in A1 §B2g (I-072), including "equivalence test" in your mandatory sentence, and the reason given in D-019 item 1 for the per-window mean, which A1 found is not supported by X8's text.
2. The 199-word abstract (prereg/preregistration.md §A13 item 6). Check that it does not lose a condition you require (t-interval limit 0.58, ρ̄ dependence).
3. The bootstrap count B for 33-i and MV-mix (blank in thresholds.yaml; B = 10,000 is used elsewhere).
4. RL-15 (strict priority in the escalation) with the new costs 20.3 / 13.3 / 43.9 CPU-h: all three need 77.5, above the ceiling of 70. Raise the ceiling or accept "triggered, not run" for MV-mix?
5. RL-17: U1 has no F_IV, so it needs no Γ̂₀.
Say whom each choice favours. Reply <120 words.

## A5 (after the D-023 work)
RL-16: the runner now counts the 97 real MV-rural buses; before, auxiliary switch buses were included (95 to 101, depending on the configuration). Which buses did your G2 violation counts use, and does ΔVM = 0 or any VM value change? Reply in your report.
