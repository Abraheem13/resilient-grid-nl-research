# Final Researcher — blind rulings on I-039 / I-040 (B-1, Q-1…Q-4, A-3, multiplicity)

| Field | Value |
|---|---|
| Date/time | 2026-12-22, 10:30 UTC |
| Prompt | `AGENT_REPORTS/_prompts/2026-12-22_FR_blind_rulings.md` |
| Read | `A1_preregistration_v2.md` (§A4.4, §A5, §A10, Part B), `A7_G_screen.md`, my `FR_phase3_interim_rulings.md`. I did **not** open A5's scratchpad or A5's updated G2 report, and I computed nothing. |
| HOD status | **PENDING HOD APPROVAL** |

**Values I had already seen (disclosure).** On 2026-12-19, while A5's jobs were running, I read A5's interim scratchpad files. They showed:
- the controller certificate passing at about ρ̄ = 0.12 and failing at ρ̄ = 0.088;
- an MV-rural ×2 interim G2: (iii) mean ceiling 0.29 %, (ii) ≈ 0.

From A5's report v1 I know the 33-ii per-topology ceilings (T5 0.93 %) and the 33-iii per-configuration means (largest 0.35–0.37 %, f31 c35 ≈ 0.35 %). I have seen **no** urban, comm or semiurb G2 value. A7's K0 numbers were read as required.

---

**B-1. Which hull does K0's "certified at ρ̄ ≤ 0.1" mean?**
- **Ruling:** the **G1 identifiability hull**, exactly as A7 executed it: the vertex-pair test on the family's AC vertices ∪ the (i) vertices, at ρ̄ ≤ 0.1. It is not the controller certificate.
- **Reason:** K0 asks whether a regime set is both learnable and fits one certified set. It was applied identically to every cell before any value was known.
- **If the controller certificate needs ρ̄ > 0.1:**
  - K0 is unchanged.
  - The certified ρ̄ is reported as is (R3).
  - Every G2 ceiling and the KR-2 eligibility are recomputed with the frozen controller (SLOT-A5-3).
  - The paper states that the Gate-1 bound 0.1 was a design target that the frozen controller exceeds.
- **Direction of bias:** the literal alternative (controller hull) would make every cell K0-inactive and empty F1, i.e. it would rule out a learning win. My reading keeps the measured K0 set, so relative to that alternative it is favourable to learning. The larger ρ still enters every arm equally through G2, where its effect on the ceilings is weak and downward (A10 static check).
- **Insert in §A10.1:** "'Certified at ρ̄ ≤ 0.1' refers to the G1 identifiability hull (family vertices ∪ (i) vertices, q = 0, vertex-pair test). The controller's certified ρ̄ (§A5) is a separate frozen parameter, reported as is; it enters K2 eligibility only through the G2 ceilings recomputed with the frozen controller."

**Q-1. DER-bus rule.**
- **Ruling: rule (a)** — the buses of the six largest individual PV-type sgens, unique, tie-break by sgen index. It is binding on every feeder, including the **already frozen MV-rural set (28, 17, 80, 12, 74, 82)**, which stays.
- **Reason:** (a) is G1's implementation, and A7 declared it before any candidate number existed.
- Rule (b) (largest total PV per bus) is a non-admitting G1 sensitivity, reported for semiurb, comm **and MV-rural** (G1 only).
- **Insert in §A4.4:** "DER buses: the buses of the six largest individual PV-type units (rule a; tie-break by sgen index). The largest-total-PV-per-bus rule (b) is reported as a non-admitting G1 sensitivity wherever its set differs (semiurb, comm, MV-rural)."

**Q-2. Unit of the G2 entry test, and 33-ii-T5.**
- **Principle:** the unit of the value gate must be fixed by information available **before** any G2 value of that cell is known. K0 identifiability qualifies, because G1 carries no value information. Ranking sub-units by their G2 value does not.
- **Rule:** the unit is the family's **K0-identifiable configurations** (those with residual > the pooled IV error). It is the whole family when all of them pass.
- **urban-ii:** the entry test is the **ring-288 sub-cell** (its windows only). This is declared now, blind to its G2. The family mean is reported alongside. This choice raises the admission chance compared with the family mean, and must be disclosed.
- **33-ii:** all 5 configurations are K0-identifiable, so the unit is the family. Its mean ceiling, 0.31 %, is below the floor.
  - **The T5 sub-cell was selected after its G2 value (0.93 %) was known. That is a post-hoc element.**
  - T5 leaves F1. OC-3 becomes a pre-specified **exploratory** contrast: same test, reported, never called a confirmatory win.
- **33-iii:** the K0 unit is f31 c35 only, whose G2 value I have seen (≈ 0.35 % < floor). It stays predicted-null and KR-1 applies.
- **Insert in §A10.2 item 4:** "The eligibility unit is the set of K0-identifiable configurations of the family, fixed by G1 before any G2 value. 33-ii-T5 was selected after its G2 value was known (G2 v1); it is reported as a pre-specified exploratory contrast (OC-3) outside F1. Any positive result there is labelled exploratory and needs replication."
- **Insert in Methods/Limitations:** the same sentence, in plain words.

**Q-3. comm-ii (K0 ratio 0.994).**
- **Ruling:** not admitted. The frozen rule uses the mean of 3 seeds, and no extra seeds may be added.
- **Run G2:** yes, as a **reported, non-admitting row**, on the family (no K0-identifiable configuration exists), with ring 221 shown descriptively. It cannot enter whatever its value.
- **Insert:** "comm-ii: K0-inactive by 0.6 % (inside the seed spread; flips under rule b). G2 reported for transparency; non-admitting."

**Q-4. Which switches are ties.**
- **Ruling:** every open **line** switch (et = 'l') whose closure creates exactly one cycle. This includes comm's remote-station CB line switches, consistent with the frozen counts 8/11/7. Bus–bus couplers are excluded.
- A loop_line_switch-only sensitivity is reported for comm (ii), where no configuration then exceeds 0.01.

**A-3. Transformer-loop fallback.**
- **Ruling: acceptable.** Reasons:
  - The fix was made after a crash and before any (ii) number existed for urban.
  - It is mechanical and applies to all rings.
  - Only lines are opened.
  - Load transfer between HV/MV transformers is a physical branch exchange.
- **Disclosure required:**
  - Methods state that 6 of 11 urban rings close only through the HV/MV transformers, and that the rule was amended mid-run, before results.
  - The sole K0-active configuration (ring 288) is such a ring.
  - A sensitivity "MV-only loops" is reported (urban-ii then K0-inactive).
  - Every fallback configuration is AC-validated (done, A7 §2).

**Multiplicity and reporting.**
- **One table reports all 15 feeder × family cells**, with K0 ratio, G2 (where computed) and admission status, near-threshold cells flagged. The 15 cells are: `case33bw` 3, MV-rural 3, screen 9.
  - K0-active: 3 of 15 (33-ii, 33-iii, urban-ii).
  - Eligible: 0 so far; urban-ii is pending.
- **F1** holds only confirmatory admitted cells, with Holm applied across them.
- **Any K2 result is quoted with its denominator**, e.g. "in 1 of 15 screened cells, resting on one configuration of 11". It is scoped to that cell and never generalised to a feeder class.
- **Insert in §A10.3 and the abstract template:** "Cells were admitted by pre-registered gates; results are reported for all 15 cells; an admitted-cell result is conditional on the gate and is not evidence about unscreened feeders."
