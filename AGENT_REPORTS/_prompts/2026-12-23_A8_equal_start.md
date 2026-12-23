# A8: equal start for every arm with an F_IV front-end (I-070, 2026-12-23)
Clause: A6 specification §3.1 line 146; A6_tuning_schedules.md §7 (RL-1, RL-5). Checked by the orchestrator: `hp["gamma0"]` is set only in runner/offline.py `make_offline_state`; B5, B6, B7, B8 and U1 therefore start at Γ = I while B4, B9, B10 and N0–N3 start at the pooled estimate.

1. Pass the pooled Γ̂₀ of the feeder's REC recording to EVERY arm with `uses_fiv`, in tuning and evaluation. Same recording, same bytes.
2. Fail closed: the runner refuses to start an arm with `uses_fiv` without a Γ̂₀ whose recording SHA and draw class match (as for offline states). Timing draw 2000 uses the timing recording.
3. Record `gamma0_sha256` in every manifest, and make the matrix or the summary check assert that all arms of a cell share one value.
4. Tests: refusal for B5–B8 and U1; same Γ̂₀ hash across all F_IV arms; arms without F_IV are unaffected; golden hashes unchanged for B0, B1, B_nc, U2.
5. RL-1: state whether the MV timings in `budget_v4` used the 97-entry bank, with the file and line that shows it. If it cannot be shown, say so; the checkpoint re-times it.
6. Run only the tests you touch plus the runner tests, in parallel parts.

FR is ruling on RL-2, RL-6, RL-10 and RL-11; a short follow-up may come. Before the freeze: no learning arm on feeder data, no outcome printed. No git. Reply <120 words.
