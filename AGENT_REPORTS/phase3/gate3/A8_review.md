# A8 — Gate 3 review: implementability, run plan and reproducibility

| Field | Value |
|---|---|
| Reviewer | A8, Software Engineering and Reproducibility Scientist |
| Date | 2026-12-22 |
| Object | `A1_preregistration_v2.md` v2.2 (§A5, §A6, §A8, §A10.4, §A17), with D-009…D-018 and I-035…I-052 (titles and status only) |
| Independence | I read no other reviewer's Gate 3 file (A5, A6, A7, A10). I read `gate3/FR_ruling_clipping.md` (it is a ruling, D-018). No git. No learning arm was run. My timing runs print CPU time only. |
| Evidence | `A8_software_architecture_and_runplan.md` §7.6 (e) (v4); scratchpad `/tmp/claude-0/s/127954732872/scratchpad/a8p3/` (`budget_v4.txt`, `test_conditions.json`, `w3b.jsonl`, `speedups.json`) |
| HOD status | PENDING HOD APPROVAL |

**Verdict: APPROVE WITH CONDITIONS.** Five conditions block the freeze (C1–C5); two do not (C6–C7). Every arm and cell in §A6 can be implemented and run within 150 CPU-h, but only if C3 and C4 are adopted.

**What I checked, and how.**
- **By calculation:**
  - all timings (36 closed-loop 7-day runs, identical trajectory hash within each arm);
  - the core budget, secondaries and ladder (`budget_v4.py`);
  - the wolfe2 v2 and wolfe3 unit tests on the 613- and 874-vertex sets;
  - the SHA-256 of the projection files;
  - the §A10.4 TOST arithmetic: factors 2.926 / 3.665; 33-iii 0.088 / 0.11; MV-mix 0.376 / 0.866; windows needed 81.3 / 431.8. All agree with A1, up to rounding.
- **By reading only:** B-1 and the statistical side of B-8.

## Conditions

| # | Severity | Exact edit wanted | Blocks freeze |
|---|---|---|---|
| C1 | Major | §A5 item 1: replace "`wpatch/wolfe2.py`" with "`wolfe2.py` v2, SHA-256 `47963a600a3c9cab1f600f6be83947307066979205bf58d5e2975189c29a102a`, implementing A5 (a) gap/KKT cold restart for exterior points and (b) output Σ w_s v_s with w ≥ 0 and \|Σw − 1\| ≤ 1e-12 asserted". The orchestrator archives that file (scratchpad `a8p3/wpatch/wolfe2.py`). The copy now in `pilot_code/a8p3_v2/wolfe2.py` (SHA-256 `e8885d09…`) is the **pre-ratification** v1 without (a)/(b), so §A5's description is not true of the archived file (consistent with I-052). | **Yes** |
| C2 | Major | Replace the §A6.2 budget columns, the source note and R-A8-2 (135.9 / 167.1, MV "carried") with A8 §7.6 (e4)/(e6). **Ratified code, median timing: 150.3 central / 170.8 conservative.** With C4: **116.8 / 123.6**, envelope at maxima 143.6 / 159.9 (→ 144.3 after ladder step 4). This closes I-045 on facts. | **Yes** |
| C3 | Major | §A6.3 step 1: replace "at the measured maxima" with "at the **median of 3 repeated 7-day timing runs per arm** (1 seed, timing draw 2000) **on the production host** (WSL2 workstation, no other user load, D-014); the maximum is reported beside it". Reason: bit-identical runs vary 1.35–1.84× in CPU time here, and a maximum keeps rising with the number of runs (159.9 → 177.1 as runs were added). As written, the ladder would decide on noise. | **Yes** |
| C4 | Major | §A17 item 2 (implementation) add: "Before the 7-day checkpoint the runner applies, to every arm that has the cost: (1) a per-worker build cache; (2) no projection call for B0 (X₀ ∈ 𝒱, exact); (3) wolfe3 (Gram/KKT affine step), if A5 ratifies it under the §A5 unit tests, otherwise wolfe2; (4) the broadcast form of the exact sensitivity. None changes an arm's specification; trajectory change ≤ 5·10⁻¹² Q_max. No implementation change after the freeze." Saving −33.5 CPU-h (median, central), −47.2 (conservative). Without C4 the ladder is **exhausted** in 3 of 4 timing/N3 cases (151.5, 157.9 and 186.3 after step 4). FR would then have to rule (§A6.3 step 4), and the 32 → 16 step disadvantages learners (I-050). Blocks unless FR raises the cap instead. | **Yes** |
| C5 | Major | §A17 item 4 / C-5: the SHA-256 recorded at freeze must also cover **the Phase 4 code tree, including the analysis scripts** (TOST, bootstrap, outcome-code mapping), **`uv.lock` and the golden hashes**, not only Part A and `thresholds.yaml`. After the freeze, a change to analysis code is an amendment under §A14. | **Yes** |
| C6 | Minor | D-018: add to the A8 §6 log schema a per-tick `box_change` flag and the re-projection of q_c onto (1 − a_d)·Q_max(t) before the dither is added. Implementation item; my timing runs do not include it, and I estimate its cost as negligible (an elementwise clip). | No |
| C7 | Minor | §A10.4: label the MV-mix "0.38 / 0.87" entries as urban / comm proxies (both normal), not "normal / t". The windows needed are 82 (81.3 rounded up), not 81. | No |

## Common questions

**1. Can it be frozen as written? What could still change after seeing results?**
- Not yet, within my area: C1–C5 first. After them, no arm, cell, statistic or budget step that I own needs a choice made after results.
- Remaining after-results risks:
  - **(a) Analysis code written after evaluation.** Closed by C5.
  - **(b) The ladder outcome, if the timing statistic is left ambiguous.** Closed by C3. It is timing-only and before the freeze, so it is blind anyway.
  - **(c) wolfe2 vs wolfe3.** This must be settled at the checkpoint, never later (C4).
  - **(d) The reduced-arm escalation**, which reads N3 vs R results by design. It is pre-specified and has priority, and its reserve is 15.4–24.2 CPU-h (§7.6 e6), so it is affordable.
- Determinism:
  - every repeated run here reproduced its trajectory hash;
  - cross-host equality under the Haswell pin is still unverified on the workstation (I-A8-1), and is checked by the golden-hash test before any core run.

**2. B-1 (K0 hull) on its merits** (by reading only).
- **The ruling is right.** K0 is a property of the regime set: identifiability inside one set at ρ̄ ≤ 0.1, by A7's vertex-pair test executed before any value. The controller's ρ̄ is a separate certificate parameter, frozen later at 0.25.
- Reading K0 as the controller hull would make an identifiability gate depend on a controller design choice, mixing two questions.
- The non-blindness is disclosed (§A10.1). Under D-017 F1 is empty, so B-1 currently changes no confirmatory claim; it only decides N-V vs N-I codes. I see no reason to reverse it.

**3. B-8: MV-mix TOST power.**
- **Accept "possibly inconclusive", as §A10.4 already pre-states.**
- Implementation facts:
  - 82 windows need 7 draws at 12 events per draw, i.e. +4 draws. That is **+23.2 CPU-h with C4**, or +27.9 on ratified code. It fits at median timing (≈ 140) but not at maxima, and it displaces the secondaries.
  - The comm proxy (432 windows) is out of reach in any case.
  - A denser event process would cost little CPU, but it changes the cell's physics (A7's objection), so I do not recommend it.

**4. B-2 / B-3 [PROPOSED] items in my area.**
- **Ratify:**
  - "first misfit ends the list" (deterministic; no selection);
  - escalation before secondaries (runner order: core → escalation test → secondaries);
  - timing draw id 2000 (the runner must refuse to write J, V or violation fields for draw ≥ 2000 in timing mode; my pilots already do this);
  - R-A8-6: wolfe2 on every arm.
- **Ladder step 32 → 16: ratify the mechanics only.** With C4 it is not reached at median timing, and it should stay a last resort because of I-050.
- B-3 is outside my area.

## Implementability notes (A8 area)
- Every §A6.1 arm runs through one projected-OFO loop. The `case33bw` and MV-rural per-day costs are measured for B0, B2, B6 and U2 (and U2 every 15 ticks).
- B9, B10 and N0–N3 are not implemented. They are bounded by the central and conservative N3 models.
- Tight-mode Wolfe is **not usable in closed loop**. On MV B6 at abst 1e-12 it costs 18.5 s/day, with 10,075 restarts and 9 non-convergences. §A5's "tight for certificate quantities only" is therefore necessary, not optional.
- Wall time: about 117–160 CPU-h. It needs the workstation core count (OQ-4, still open) before 2027-04-30.
