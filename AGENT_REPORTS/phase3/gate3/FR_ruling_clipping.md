# FR ruling: clipping of the dithered input (A5 Gate 3 C1, I-051)

| Field | Value |
|---|---|
| Date/time | 2026-12-22, 18:20 UTC |
| HOD status | **PENDING HOD APPROVAL** |

**What I had seen.** Only A5's Gate 3 review, C1, and the prompt. That covers:
- 56 of 64 clip masks give contraction ≥ 1; the worst is 1.0658;
- λ_min over the masks is −0.637;
- the frozen controller is (ρ̄, α) = (0.25, 0.15);
- inverter-minutes at the limit: 3–4 % (33-ii), 13–14 % (33-iii), 9 % (MV-rural (iii)), 0–2 % (urban, comm).

**No re-run value exists, and I have seen none.** This ruling is final before such values exist. Switching to (b) after the re-run is not allowed.

**Ruling: option (a), the orchestrator's view, accepted.**
- **Reason:** the approved title claims "Stability-Certified" (D-011), and FR2-3 limits that claim to what is covered. Under (b), 13–14 % of the post-fault inverter-minutes would sit outside the certificate. That is exactly where a reviewer looks.
- **Cost:** about one hour of re-run, and no computed value is lost silently.
- **Charge:** the 10 % loss of usable Q is a real cost of probing. It is charged to the dithered architecture and disclosed. It is not hidden.

**Boxes (one rule: an arm that carries dither a_d gets the set-point box |q_c,i| ≤ (1 − a_d)·Q_max,i(t)).**

| Arm or run | Box | Why |
|---|---|---|
| Every dithered OFO arm: B0, B2–B10, N0–N3, U1, U2, and the **unprojected secondary** | (1 − a_d)·Q_max | The same box for all of them, so the certified-vs-uncertified contrast isolates the projection only. |
| a_d = 0.20 secondary | 0.80·Q_max | Its cost includes the 20 % headroom; stated as such. |
| **B1 droop** (no dither) | Full ±Q_max,i(t) | This is the real inverter capability. The OFO-vs-droop contrast (F4) becomes conservative for OFO; disclosed. |
| No-dither probe-cost secondary | Full ±Q_max,i(t) | The measured probe cost then includes the headroom loss, reported in two parts: headroom and excitation. |

**PV-ramp minutes.**
- Q_max,i(t) = min(0.44 S, √(S² − p²)) is recomputed every tick from the locally measured p.
- q_c is re-projected onto the current shrunken box **before** the dither is added. In the quasi-static 1-min model the dither therefore never clips (D = I).
- A tick in which the box shrinks below the previous q_c is a moving-constraint step, outside the fixed-set contraction statement. These ticks are logged as "box-change minutes", per arm and cell, in the KR-5 log, and they are reported.
- **Certificate sentence:** "contraction is certified for every minute with an unchanged box; box-change minutes are logged and reported."

**Violation-minutes.** The VM non-inferiority test against B0 is unaffected, because B0 has the same box. The VM ceilings and the absolute VM are re-measured and reported as they come out, including any rise against droop.

**Eligibility.** The codes are re-derived by the **unchanged** rule, whatever the re-run gives. The rule is:
- K0 ∧ KR-2 on the pre-declared unit;
- mean ceiling ≥ 0.5 % J_nc;
- draws disjoint from the K2 runs.

K0 itself does not change, because a_d is unchanged.
- **If a cell becomes eligible,** it enters F1 by rule, with its already-declared arm set and draws, and with Holm applied across F1. The disclosure says: "eligibility changed under the shrunken box".
- **If a cell loses eligibility,** it leaves F1, with the same disclosure.
- **33-ii-T5 stays exploratory** in either case (selected after its G2 value; blind ruling Q-2).
- **For 33-iii, KR-1's wording ban stays** even if 33-iii becomes eligible.
- **urban-ii** is admitted or not on its ring-288 unit at the frozen controller with the shrunken box.
