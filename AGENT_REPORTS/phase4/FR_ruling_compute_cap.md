# FR — Compute cap, ladder and escalation at the measured cost (I-073)

| Field | Value |
|---|---|
| Author | Final Researcher (FR) |
| Written | 2026-12-23, 09:46–09:48 UTC (system clock) |
| Read | `_prompts/2026-12-23_FR_budget.md`; `phase4/A8_wave2_report.md` §12 (12.1–12.4); D-019 item 3 and the ladder in A1 §A6.3; D-024 (§9 of `FR_ruling_outcome_rules.md`) |
| Blinding | No tuning or evaluation run exists, and no learner outcome is known. The only inputs are CPU timings of no-learning arms on timing draw 2000. |
| HOD status | **PENDING HOD APPROVAL** |

## 1. The cap: raised once, now, to a cap in two parts

### 1.1 The critic's case against raising it

The case was argued in full before deciding.

**(a) It rewards bad estimation.** The budget has been wrong three times (124 → 140 → 180 CPU-h). A guard that is raised whenever it binds is no guard.

**(b) It is a change made after seeing data.** Cost data, but still data. Earlier design choices were made under 150:
- 3 draws in 33-i and MV-mix;
- set R, not F, in the predicted-null cells;
- the refusal of A10's seed cut;
- the refusal of λ_ev 24 × 6 draws.

Raising the cap without revisiting those choices is selective.

**(c) The cut it avoids costs little.** Seeds 10 → 8 widens only the within-draw (seed) part of the SE, by at most √(10/8) = 1.12. The draw-level t-interval in the 5-draw cells does not depend on the seed count at all. In label cells the upper side of the TOST is structural anyway.

**(d) More precision is not neutral here.** Narrower CIs make T easier to obtain when the truth is near 0, and the predicted outcome is near 0.

### 1.2 Why I raise it anyway

These points answer (a) to (d) in turn.

**Answer to (b).** The cap (Gate 1, X7) is a **resource guard, not an inferential rule**. No test, margin, code or claim refers to it. Changing it before the freeze, with no learner outcome known and only no-learning timings as input, is a legitimate pre-freeze design change. The ladder's seed cut, by contrast, changes the **inferential design** of every cell. Between the two, I change the resource guard and keep the inferential design.

**Answer to (b), the selective part.** I make the raise **non-expansive**. It funds only the frozen design at its measured cost. Nothing is added or reallocated: no extra draws, no F in R-cells, and λ_ev is unchanged. The earlier refusals rested on their own reasons (power, physics, post-hoc risk), not only on cost, and they stand. (b)'s charge of selectivity therefore does not apply: no earlier choice is revisited in either direction.

**Answer to (c).** The cut is cheap, but so is the raise: about 1–2 extra days of wall time, far inside KR-6. The raise keeps D-019's design exactly. It also keeps the power of the tests that can **contradict** "learning is harmless": the harm side of the TOST, VM non-inferiority, and the half-ceiling TOST in E.

**Answer to (d).** In label cells the extra precision acts mainly on those contradicting tests, because the upper side is structural. Overall it favours whatever is true, not the null.

### 1.3 Ruling

**The cap is 250 CPU-h for C**, where C is the core plus tuning, with the definition unchanged. **A wall-time condition is added:** C must run in ≤ 72 h of workstation time on the production host. That figure uses the measured worker count; the count is RAM-limited at 32 GB, with memory per worker measured at the checkpoint. The time may be split into resumable sessions, because the runner resumes at run level. Both limits must hold. MV-mix stays 12 months and seeds stay 10.

**What stops a second raise:**
- **This is the only change to the cap.** It is made before the learning-arm timing, the last unknown input, so it cannot be tuned to it.
- **From the checkpoint on, only the ladder (§2) acts.** After the freeze nothing acts: if real runs are slower than C, they simply take longer within KR-6, and no cell is cut.
- **Any further change to the cap before the freeze is an amendment.** It must be logged with FR's reason, must name this paragraph, and is reported in Methods.

**Methods text:**
> "The compute limit was raised from 150 to 250 CPU-h (with a 72-h wall-time condition) before the freeze, after the measured cost of the no-learning arms exceeded it; no learner had been run, and the design was not changed."

**Whom it favours.** Neutral in expectation. It preserves D-019's design, and in label cells the extra power falls mainly on the tests that work against the null.

## 2. The ladder above the new limits (fixed order, applied once at the checkpoint, from timing only)

Steps are taken in order, stopping at the first that satisfies **both** the 250 CPU-h cap and the 72-h condition:

| Step | Action |
|---|---|
| 0 | Apply A8's exact speed-ups (a) and (b), each only if it was validated and ratified before the checkpoint (§4). They cut no information. |
| 1 | U2 every 15 ticks on MV-mix (already applied). |
| 2 | MV-mix shortened to 6 months, with event and switch counts scaled (A7 C5). |
| 3 | Seeds 10 → 8 in every core cell, for every arm. |
| 4 | Seeds 8 → 5 in every core cell, for every arm. |
| 5 | KR-6 applies (redirect). There is **no cap raise inside the ladder**. |

- No step may cut trials, arms or twins (D-019).
- Secondaries (S-T, S2, S3) are outside C. They run after the core and the escalations, under "first misfit ends the list" against 250 CPU-h and the remaining wall time.
- **A1 §A6.3:** replace the step list of D-019 item 3 with this table. Replace "cap 150" with "cap 250 CPU-h and ≤ 72 h on the production host".

**Whom it favours.** Neutral: arm-neutral steps, with the information-free step first.

## 3. Escalation: a rule instead of a number

**Ruling.** Every triggered escalation runs, and no cost ceiling applies to it.
- It is funded outside C and the cap.
- Its only bound is that the **KR-6 dates hold**.
- At the checkpoint, the wall-time projection must include the **worst case**: all three escalations triggered, currently 84.5 CPU-h, about 11–14 h on 6–8 workers.

If that projection fails KR-6, the RL-15 order (33-iii, 33-i, MV-mix; a cell that does not fit is "triggered, not run", and the next is still considered) applies to the part that does not fit. This decision is taken at the checkpoint from timing, never after a trigger.

**A1 §A6.3 Escalation:** replace "ceiling 70 CPU-h" and "ceiling 80 CPU-h" with:
> "Every triggered escalation runs, outside the cap; the worst case (all three) is included in the checkpoint's KR-6 wall-time projection, and only if that projection fails does the RL-15 order apply."

In `thresholds.yaml`, `escalation.ceiling_cpu_h` becomes `null` and `escalation.bound: KR-6`.

**Whom it favours.** It works against the null: no check goes unrun on cost.

## 4. A8's options (a) and (b): deferred, permitted, never required

Neither is needed to fit the new limits. Each changes code on which every result depends. They are therefore **not adopted now**. Each **may** be adopted before the checkpoint, and is then used everywhere and in ladder step 0, only if all of its conditions below are met. Neither may be adopted after the checkpoint.

**(a) Seed-batched plant solve (cut 5).** Conditions:
- per-seed trajectories equal to the unbatched runs to ≤ 5·10⁻¹² Q_max on every arm in the unit suite;
- a seed-permutation test showing that each seed's trajectory does not depend on its batch-mates;
- run-level resume preserved;
- golden hashes regenerated in that mode;
- the CRN test passes.

**(b) Cheaper projection of library outputs (warm start or cached active set).** Conditions:
- it is a **generic projector feature**, using the same code path for every projected arm, not a library-arm special case;
- trajectories equal to wolfe3 to ≤ 5·10⁻¹² Q_max on every arm;
- A5 ratifies it under the §A5 unit tests;
- zero cap hits at the checkpoint, otherwise revert, as D-021 does for wolfe3.

**Whom it favours.** Neutral. Being exact and arm-generic, they leave every result unchanged.

## 5. The learning-arm timing at the checkpoint: confirmed

**It is the last input to C.** The ladder decision of §2 and the escalation projection of §3 are taken once, from the median of 3 timing runs on the production host. The arms are N0–N3, B3, B4, B9 and B10, at the top of their η̃₁ range (A6 Gate 3). They run on draw 2000, using the timing REC recording, which is refused on any other draw.

**Only timing is read:**
- CPU-s per day by part;
- projection calls, cap hits and non-convergences;
- assertion results;
- memory per worker.

No J, VM, J_exc, J_post, box-change or violation field is computed or written, and the runner's timing mode already enforces this.

**After the checkpoint, C is final.** It is logged in DECISION_LOG with the ladder outcome before the freeze. No later cost information changes the design.

*FR — PENDING HOD APPROVAL.*
