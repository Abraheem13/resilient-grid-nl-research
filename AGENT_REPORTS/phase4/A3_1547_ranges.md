# A3 — IEEE 1547-2018 Category B Volt/VAR ranges vs the ruled B1 droop ranges (FR B-23 §6.2)

| Field | Value |
|---|---|
| Agent | A3, Literature and Citation Intelligence Scientist |
| Date | 2026-12-23 |
| Task | `AGENT_REPORTS/_prompts/2026-12-23_D026_apply.md`, section A3 |
| Status | **COMPLETE, with a gap.** **The standard itself (IEEE Std 1547-2018) was NOT read.** It is paywalled, and every open summary from NREL, OSTI, DOE, utilities or Mass.gov was refused by this session's network (§4). The values below come from three accessible secondary sources, which I read myself. Two items (default V_ref adaptation state; default open-loop response time) have no readable source. |
| Scratch | `/tmp/claude-0/s/127954732872/scratchpad/a3p4/` (downloaded sources in their own folders; `code/olrt_map.py` → `olrt_map.log`) |

Tags: [READ] read by me in the named file, page or line. [ANALYSIS] my reasoning. [NOT READ] seen only as a search-engine snippet, or blocked; **not used**.

---

## 0. Bottom line

1. **Not verified against the standard.** IEEE 1547-2018 Table 8 itself was not accessible.
   - The secondary sources agree with each other. One of them (Gupta et al., TSG 2024) explicitly transcribes "Table 8 of IEEE 1547".
   - **The Methods text should therefore say:** "ranges checked against secondary sources that transcribe IEEE 1547-2018 Table 8 (Gupta et al. 2024; SunSpec/Sandia SVP); the standard itself was not consulted."
2. **Two ruled ranges must be widened** (rule: widen where the standard's range is wider):
   - **δ_s (saturation offset):** the standard allows δ + 0.02 ≤ σ ≤ 0.18, so δ_s ≤ **0.18**. The ruling caps δ_s ≤ 0.10 and δ_s − δ_db ≤ 0.08. → Widen to δ_s − δ_db ∈ [0.01, 0.18 − δ_db], with **δ_s ≤ 0.18**. The code check `d_s ≤ 0.10` (droop.py, `DroopParams.__post_init__`) must follow.
   - **δ_c (curve centre):** V_ref is allowed in **0.95–1.05 p.u.** The ruling has δ_c ∈ [−0.03, +0.03]. → Widen to **δ_c ∈ [−0.05, +0.05]**.
3. **Three ranges need no widening:**
   - **δ_db ∈ [0, 0.03]** matches the standard exactly.
   - **T_v ∈ {∞} ∪ [300, 5000] s** matches the SVP-documented Vref adjustment time-constant range 300–5000 s, with "Enable" as a switch.
   - **γ_r ∈ [0.05, 1] per min** already contains the standard's open-loop response-time range 1–90 s. That range maps to γ_r ∈ [0.785, 1] at our 1-min tick.
4. **Two of our values fall outside the standard, in the droop's favour.** FR should decide whether to keep them; I recommend keeping them and disclosing (§3):
   - δ_s − δ_db down to 0.01 (the standard's minimum is 0.02);
   - γ_r below 0.785 (slower than the standard's 90-s maximum response time).

---

## 1. Sources read (all [READ])

| # | Source | Version read | Where (page / line) | Kind |
|---|---|---|---|---|
| S1 | Gupta, Kekatos, Chatzivasileiadis, "Optimal Design of Volt/VAR Control Rules of Inverters Using Deep Learning", IEEE Trans. Smart Grid 15 (2024) 4731–4743, 10.1109/tsg.2024.3381984 (Crossref VERIFIED) | arXiv 2211.09557**v2** (2024-03-26): PDF and LaTeX | **arXiv PDF p. 3, §II, eqs. (3a)–(3d)**: "The IEEE standard constraints the curve parameters as follows (see Table 8 of [4])", where [4] = IEEE 1547-2018. Same text in `TSG-final.tex` l. 121–130. | Open-access peer-reviewed paper that transcribes Table 8 |
| S2 | Murzakhanov, Gupta, Chatzivasileiadis, Kekatos, "Optimal Design of Volt/VAR Control Rules for Inverter-Interfaced Distributed Energy Resources" | arXiv 2210.12805**v2** (2023-05-23); no journal DOI found by a Crossref title query | **arXiv PDF p. 3, eqs. (3a)–(3d) and the paragraph after them**: the same constraints, plus "The standard also specifies default settings as δ = 0.02, σ = 0.08, v̄ = 1, and q̄ = q̂ = 0.44p̄, where p̄ is the per-unit kW rating of the DER." The paper cites IEEE 1547-2018. | Open-access preprint (same group as S1) |
| S3 | Wei, Gupta, Aliprantis, Kekatos, "A Chance-Constrained Optimal Design of Volt/VAR Control Rules for Distributed Energy Resources", NAPS 2023, 10.1109/naps58826.2023.10318535 (Crossref) | arXiv 2306.06467**v2** | **arXiv PDF p. 2, eqs. (2a)–(2d)**: identical constraints | Open-access paper (same group; not independent of S1) |
| S4 | SunSpec Alliance and Sandia National Laboratories, SVP Energy Lab, `Lib/svpelab/der1547.py`, docstring of `get_qv()` ("Get Q(V) parameters. [Volt-Var]"), © 2017 Sandia/SunSpec | GitHub `sunspec/svp_energy_lab`, commit **25b17c2** (2025-09-18) | **lines 487–513**: "Vref (0.95-1.05)"; "Autonomous Vref Adjustment Enable"; "Vref adjustment time Constant (300-5000) … s"; "Q(V) Curve Point V1-4 (list, e.g., [95, 99, 101, 105])"; "Q(V) Open Loop Response Time Setting (1-90) … s"; ranges of adjustability "(RofA not specified in 1547)" | 1547.1 test-harness code (Sandia/SunSpec): a parameter list, not a normative table |

**Independence.** S1–S3 come from one research group. S4 is independent of them, and agrees on V_ref. Neither source family is the standard.

---

## 2. Table: parameter, standard's range per source, ruled range, verdict

Mapping to our parameters (A6 §4.2, `droop.py`): curve points
- V1 = V_c − δ_s, V2 = V_c − δ_db, V3 = V_c + δ_db, V4 = V_c + δ_s;
- V_c = v_ref + δ_c (FR B-23);
- in S1–S3 notation, δ = δ_db, σ = δ_s, v̄ = V_c.

| Item | Value as read | Source, page/line | Ruled range (FR B-23 §6.2) | Verdict |
|---|---|---|---|---|
| V_ref (curve centre) range | 0.95 ≤ v̄ ≤ 1.05 p.u. | S1 p. 3 eq. (3a); S2 p. 3; S3 p. 2; S4 l. 489 "Vref (0.95-1.05)" | δ_c ∈ [−0.03, +0.03], i.e. V_c ∈ [0.97, 1.03] | **WIDEN** to δ_c ∈ [−0.05, +0.05] |
| V_ref default | v̄ = 1 | S2 p. 3 | v_ref = 1.0, δ_c = 0 in the untuned reference | Consistent |
| Deadband half-width (V3 − V_ref = V_ref − V2) | 0 ≤ δ ≤ 0.03; default 0.02 | S1 eq. (3b); S2 p. 3 | δ_db ∈ [0, 0.03] | **Matches** |
| Saturation offset (V4 − V_ref) | δ + 0.02 ≤ σ ≤ 0.18; default 0.08 | S1 eq. (3c); S2 p. 3 | δ_s − δ_db ∈ [0.01, 0.08], δ_s ≤ 0.10 | **WIDEN** upper end to δ_s ≤ 0.18 (δ_s − δ_db ≤ 0.18 − δ_db). Lower end 0.01 is below the standard's 0.02 (§3). |
| Default curve V1–V4 | 0.92 / 0.98 / 1.02 / 1.08 p.u. (from v̄ = 1, δ = 0.02, σ = 0.08) | S2 p. 3 [arithmetic mine] | Untuned reference (A7): 0.92/0.98/1.02/1.08 | Consistent |
| Example V1–V4 in SVP | [95, 99, 101, 105] (% of nominal; marked "e.g.") | S4 l. 501 | — | An example only, not a default. Not used. |
| Q1 / Q4 (saturation reactive power) | 0 ≤ q̄ ≤ q̂; default q̄ = q̂ = 0.44 p̄ | S1 eq. (3d); S2 p. 3 | Not tuned. B1 saturates at ±Q_max (full box, D-018). | No range change. Disclose that a lower q̄ is allowed but not tuned. |
| Curve asymmetry | Rules "do not need to be odd symmetric around the reference voltage" | S2 §II (text after eq. (6)), LaTeX l. 325 | Symmetric about V_c; δ_c gives a shift only | Not a range issue. A limitation to state (favours OFO slightly) [ANALYSIS]. |
| Autonomous V_ref adjustment | "Autonomous Vref Adjustment Enable" (on/off) | S4 l. 492 | T_v = ∞ means off | Matches the switch |
| V_ref adjustment time constant | 300–5000 s | S4 l. 495 | T_v ∈ [300, 5000] s | **Matches** |
| V_ref adjustment default (enabled or disabled; default time constant) | **No readable source** | — | — | Unverified |
| Open-loop response time, Q(V) | setting range 1–90 s | S4 l. 512 | γ_r ∈ [0.05, 1] per min | **Contains it.** 1–90 s ↔ γ_r ∈ [0.785, 1.000] at a 60-s tick [`olrt_map.log`] |
| Open-loop response time default | **No readable source** | — | — | Unverified |

**Response-time mapping** [ANALYSIS, `code/olrt_map.py`]:
- Model: a first-order lag with OLRT = time to 90 %, so τ = OLRT/ln 10 and γ_r = 1 − e^{−60/τ}.
- Results: OLRT 90 s → γ_r 0.785; 60 s → 0.900; 30 s → 0.990; ≤ 10 s → 1.000.
- Our lower end, γ_r = 0.05, corresponds to an OLRT of about 2,690 s.
- At a 1-min quasi-static tick, every compliant OLRT collapses to γ_r ∈ [0.785, 1]. The sub-minute dynamics are not represented (SIL, quasi-static); this should be said once in Methods.

---

## 3. Values in our ranges that are outside the standard [ANALYSIS]
- **δ_s − δ_db ∈ [0.01, 0.02)** is steeper than the standard's minimum slope width of 0.02.
- **γ_r < 0.785 per min** is slower than the standard's 90-s maximum OLRT.

Both only *enlarge* the droop's search space, which can only help the droop. B-23's direction is "favours the droop". I recommend keeping both and disclosing them: "the tuning space includes, and extends beyond, the IEEE 1547-2018 Category B ranges as transcribed in [S1, S4]."

- **If FR prefers strict compliance instead**, restrict to δ_s − δ_db ≥ 0.02 and γ_r ≥ 0.785, and report the tuned-droop result for the compliant subspace. This is one extra line in Tab. S-ALL, and needs no extra runs if the trials are filtered post hoc; but the Sobol design would then not be space-filling on the subspace.
- **The admissibility screen still applies** to the widened space. Larger δ_s gives shallower slopes and is easier to certify; the screen stays at every V_c.

---

## 4. Accessed but not readable (not used)
- **Refused by this session's network (HTTP 403 or DNS):**
  - nrel.gov (NREL TP-5D00-77156; "Guide to IEEE 1547-2018");
  - osti.gov (DOI 10.2172/1821113, Narang et al. 2021, the NREL overview of 1547-2018 voltage and reactive-power requirements; OpenAlex lists it as OA via OSTI only);
  - energy.gov; mass.gov (inverter Source Requirements Document);
  - pplelectric.com; firstenergycorp.com.
- **Search-engine snippets [NOT READ, not used]:** a Tesla installation manual; PPL and Maryland utility settings tables. The snippets disagree with each other (e.g., one utility's required curve is 0.95/0.99/1.05/1.09 with Q1 = 0). These are utility-specific settings, not the standard's defaults, and were not read.
- **IEEE Std 1547-2018 and 1547.1-2020:** paywalled, not read (D-006 scope).

## 5. What to change (for A6 / A1 / FR)
1. `configs/methods/_generate.py` and A6 §4.2:
   - **δ_c ∈ [−0.05, +0.05]**;
   - **δ_s − δ_db ∈ [0.01, 0.18 − δ_db], δ_s ≤ 0.18**;
   - the other ranges unchanged.
   - `DroopParams` check: `d_s <= 0.18`.
2. Methods sentence: "B1 tuning ranges include the IEEE 1547-2018 Category B Volt/VAR ranges as transcribed in Gupta et al. (TSG 2024; Table 8 of the standard) and the SunSpec/Sandia SVP parameter list (V_ref 0.95–1.05 p.u.; V_ref adjustment time constant 300–5000 s; open-loop response time 1–90 s). The standard itself was not consulted. The space extends to steeper slopes and slower responses than the standard allows."
3. Add S1 and S4 to the bibliography (S1: Crossref VERIFIED, 10.1109/tsg.2024.3381984; S4: software citation, commit 25b17c2).

## Issues identified
- **A3-P4-1 (Major for B1, resolved here):** two ruled ranges are narrower than the standard (δ_s, δ_c); widen them.
- **A3-P4-2 (Minor):** the defaults for V_ref adaptation (on/off) and OLRT are unverified. Our untuned reference does not depend on them (T_v = ∞, γ_r = 0.5).

## What I could not do
- Read IEEE 1547-2018 or any NREL, OSTI or utility document (network refusal or paywall). Page numbers above are those of the arXiv PDFs and the SVP source lines, not those of the published versions.
