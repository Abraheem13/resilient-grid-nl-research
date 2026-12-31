# Paper concept: Volt/VAR optimisation under intermittent communication

Status: working concept, 2026-12-30. Written by an AI agent on the lead's brief. Not reviewed by a human expert. The
supervising professor has not yet approved this direction (D-031). No result of the new study exists; every
statement about outcomes below is a plan or a prediction. Binding documents: `docs/COMMLOSS_DESIGN.md` (design
contract, "DC") and `prereg/commloss_plan.md` (study plan, draft, "plan").

No acceptance probability can be promised. The route to a positive paper is a problem where a better rule has real
room, baselines tuned as hard as the proposed rule, and a report of whatever the confirmatory run shows.

## 1. One-sentence message

Intended message, valid only if hypotheses H1 to H3 of the plan hold on the test weeks:

> When the link to a central Volt/VAR controller is intermittent, an inverter should neither hold its last command
> nor fall back to a fixed local curve; a small fitted local rule that trusts the last command less as it ages and as
> local conditions drift gives a lower cost than both over a range of link availabilities, and one contraction check
> covers every pattern of lost links.

Fallback message, if the proposed rule does not beat the best baseline (plan, stop rules S-2 and S-6):

> A measured comparison of what inverters should do between central commands, across link availability and outage
> duration, with a stability check that covers every pattern of lost links; holding the last command and tuned local
> rules each win in a stated part of the range.

Both messages start from the same motivating fact, already computed in Part 1: under feedback, perfect knowledge of
the voltage sensitivity is worth under 0.5 % of the no-control cost in all 15 feeder–regime cells. The weak point of
a central controller is its link, not its model.

## 2. Title options

1. Age-Aware Local Fallback Rules for Centralised Volt/VAR Optimisation in PV-Rich Distribution Networks under
   Intermittent Communication
2. Hold, Drop or Adapt? Physics-Informed Fitting of Local Inverter Rules for Volt/VAR Control When Central Commands
   Arrive Intermittently
3. Stability-Certified Local Fallback for Central Volt/VAR Control under Communication Outages: A Benchmark and a
   Command-Age-Aware Rule

Notes. Earlier rulings still apply: "PV-rich", not "inverter-dominated"; "stability-certified", never "safe"
(D-010). The Gate 2 review found a desk-check risk when a title for an "AI-Enabled" special issue has no learning
word (A2, Gate 2). Option 2 carries "physics-informed fitting"; options 1 and 3 would carry the learning aspect in
the abstract and keywords. The literature check judged the work weak if sold as a learning method, so the title
should not lead with "learning". The fallback message fits option 3 without "and a Command-Age-Aware Rule". The
options have 15, 18 and 16 words; Energies Volt/VAR titles surveyed in Phase 2 had 9 to 18.

## 3. Contributions, closest prior work and stated difference

Reference status. "VERIFIED (repo)" means the row is marked verified in
`AGENT_REPORTS/phase3/A3_bibliography_master.csv` or in its later additions file
`AGENT_REPORTS/phase3/A3_wave3_additions.csv` (Crossref or arXiv record; in most cases the abstract, not the full
text, was read). Every other reference is **TO VERIFY (abstract-level lead)**: it comes from a web search by an
AI agent on 2026-12-30 and has not been checked at source. Authors, venue, year and content must all be confirmed
before any of them is cited.

**Update 2026-12-31.** The leads were checked in Crossref, OpenAlex and arXiv; the result, with corrected records and new close
papers, is `AGENT_REPORTS/phase4/commloss_literature_2026-12-31.md` and replaces the "TO VERIFY" marks below. Two papers on local
control under cyber failures (IJEPES 135:107569 and 142:108320, 2022) are closer than anything listed here and have not been
read; C1 and C2 stay provisional until they are. Local control after a lost link is not claimed as new.

### C1. A measured comparison across link availability
What: eleven baseline policies and the proposed rule, compared on AC power flow across availability (1.0 to 0.0),
mean outage duration (1 h to 24 h), two PV scales and six topologies, with the same fitting budget, test weeks read
once, and paired intervals.

Closest prior work:
- Liu, Shi, Zhu, arXiv 1707.07094: hybrid Volt/VAR control that degrades to a local rule when a link is out; no
  learning, no command age. TO VERIFY (abstract-level lead).
- Saleh, Esa, El Hariri, Mohamed, "Impact of Information and Communication Technology Limitations on Microgrid
  Operation", Energies 2019, doi 10.3390/en12152926: review of degraded communication in microgrid control with a
  latency case study. VERIFIED (repo, row P3-006; abstract read). It supports the premise, not the comparison.
- Not found by the check: a paper that compares holding the last command with local rules for a central controller
  under outage. This is a statement about one abstract-level search, not about the literature.

Stated difference: the comparison itself, with hold-last-command and timeout as explicit baselines beside standard,
tuned and fitted local rules, over the whole availability axis.

### C2. A command-age-aware local rule
What: a blend of an anchored rule (the last command, corrected by local changes in voltage and PV power) and an
absolute local rule, with a trust weight that decays with command age and with local drift (DC §7). Fitted through
the fixed point of the local loop on AC power flow (DC §8).

Closest prior work:
- Gupta, Kekatos, Chatzivasileiadis, "Optimal Design of Volt/VAR Control Rules of Inverters Using Deep Learning",
  IEEE Trans. Smart Grid 15 (2024), doi 10.1109/tsg.2024.3381984, arXiv 2211.09557. Record VERIFIED (repo, additions
  row P3W3-003); read for the IEEE 1547 curve constraints only ("rest of the paper not read"). Its content on
  learned rules and stability, as reported by the check, is TO VERIFY.
- Learned local rules with stability constraints, trained through unrolled dynamics: Gupta, Mehrizi-Sani,
  Chatzivasileiadis, Kekatos, arXiv 2301.01440; Cui, Li, Zhang, arXiv 2110.01126. TO VERIFY (abstract-level leads).
- Yuan, Cavraro, Singh, Cortés, "Learning Provably Stable Local Volt/Var Controllers for Efficient Network
  Operation", IEEE Trans. Power Systems 39 (2024), doi 10.1109/tpwrs.2023.3268684. VERIFIED (repo, row P3-003;
  Crossref record and abstract). The arXiv number 2209.12956 given by the check is TO VERIFY.
- Set-point plus local recourse: Jabr, linear decision rules, IEEE Trans. Power Systems 2018; Lin and Bitar, arXiv
  1611.00093; a hierarchically coordinated Volt/VAR paper in IEEE Trans. Smart Grid 2020 (authors to verify);
  Stanojev, Guo, Hug, arXiv 2204.02837. TO VERIFY (abstract-level leads).

Stated difference: in those works the local rule either stands alone or assumes that the central set-point arrives
on schedule. Here the weight given to the last set-point depends on its age and on local drift. The difference is
narrow and is stated as narrow: with full trust the rule is a set-point-plus-recourse rule, with zero trust it is a
fitted local rule. The fitting method is taken from the published class and is not claimed.

### C3. One stability check for every pattern of lost links
What: a sufficient contraction condition in one common norm, checked numerically over sampled AC sensitivities and
all 64 on/off patterns of the six slopes, with a stated margin (DC §9). Because every inverter always runs a rule of
the same form, the check covers every subset of disconnected inverters and arbitrary switching between subsets.

Closest prior work:
- Yuan, Feng, Shi, Cortés, arXiv 2507.18158: stability for any fixed communication graph; the check reports that
  the paper explicitly excludes failures and switching. TO VERIFY (abstract-level lead).
- Theory base for local Volt/VAR stability: Zhou, Farivar, Liu, Chen, Low, IEEE Trans. Automatic Control 2021
  (arXiv 1801.02015); Baker, Bernstein, Dall'Anese, Zhao, IEEE Trans. Power Systems 2018 (arXiv 1702.02969).
  TO VERIFY (abstract-level leads).
- Already in the repository for the same theory base: Farivar, Chen, Low, "Equilibrium and dynamics of local
  voltage control in distribution systems", CDC 2013, doi 10.1109/CDC.2013.6760555 (VERIFIED, repo, additions row
  P3W3-022; abstract read); Zhu and Liu, "Fast Local Voltage Control Under Limited Reactive Power: Optimality and
  Stability Analysis", IEEE Trans. Power Systems 2016, doi 10.1109/TPWRS.2015.2504419 (VERIFIED, repo, additions row
  P3W3-023; abstract read).

Stated difference: coverage of all subsets and switching by one check. The argument itself (a common contraction
norm) is standard. The claim is "on a sampled set of sensitivities with a stated margin", never "all operating
points".

### C4. Motivating evidence: model learning has little room under feedback
What: the value gate of Part 1, computed before any learner was run. Perfect sensitivity knowledge is worth under
0.5 % of the no-control cost in all 15 cells (33-bus switching 0.19 %, 95 % CI 0.03–0.47; rural MV after faults
0.37 %, not identifiable). This is a short section built from existing numbers; it needs no learner run.

Closest prior work:
- Robustness of online feedback optimisation to model error: Colombino, Simpson-Porco, Bernstein, CDC 2019, doi
  10.1109/cdc40024.2019.9029953 (VERIFIED, repo, row G1-007); Colombino, Dall'Anese, Bernstein, IEEE Trans. Control
  of Network Systems 2020, doi 10.1109/tcns.2019.2906916 (VERIFIED, repo, row G0-058); Picallo, Ortmann, Bolognani
  et al., Electric Power Systems Research 2022, doi 10.1016/j.epsr.2022.108405 (VERIFIED, repo, row G1-024; read in
  full from arXiv per RESEARCH_LOG); Ortmann, Hauswirth, Caduff, Dörfler, Bolognani, Electric Power Systems Research
  2020, doi 10.1016/j.epsr.2020.106782 (VERIFIED, repo, additions row P3W3-001; arXiv full text read).
- A limit that bounds every fallback rule: Bolognani et al., "On the need for communication…", IEEE Trans. Control
  of Network Systems 2019: local-only control cannot guarantee feasibility. TO VERIFY (abstract-level lead).

Stated difference: the size of the effect, measured with gates on two feeders. It is expected in principle from the
cited theory. If the Part 1 runs are not executed (D-033), this section reports the gate only and says so.

## 4. Section outline and word counts

Target: an Energies article of about 9,500 words of main text (range 9,000–10,000), abstract of at most about 200
words in addition. MDPI section names in brackets.

| # | Section | Words | Content |
|---|---|---|---|
| 1 | Introduction [Introduction] | 1,000 | Central Volt/VAR optimisation and its dependence on a link; the question; the age axis; contributions; what is not claimed |
| 2 | Related work [Introduction] | 900 | Local rules and their stability; learned local rules; set-point plus recourse; hybrid schemes under link outage; standards on default behaviour; positioning table |
| 3 | Motivating evidence [Materials and Methods] | 600 | Part 1 value gate, 15 cells, reasons; why the link matters more than the model |
| 4 | Problem setting [Materials and Methods] | 1,000 | Plant, time scales, cost and metrics, central controller, communication model, local policy interface (DC §2, §4–§7) |
| 5 | Local policies [Materials and Methods] | 1,200 | The eleven baselines; the proposed rule; fitting through the local fixed point; equal budget (DC §7, §8) |
| 6 | Stability [Materials and Methods] | 800 | Closed loop, sufficient condition, coverage of subsets and switching, what the sampled check does and does not show (DC §9) |
| 7 | Experimental design [Materials and Methods] | 1,000 | Split and test-week rule, grid, endpoints, statistics, pre-specification and its limits, disclosure of earlier runs |
| 8 | Results [Results] | 1,900 | Room (H1); primary comparison (H2, H3); age (H4); ablations; certificate (H5); predicted non-wins N1–N5; stress conditions; second feeder if run |
| 9 | Discussion [Discussion] | 800 | Where each baseline wins; what a utility could deploy; limits (one feeder, quasi-static, ideal central controller, outage model); computing cost at the inverter |
| 10 | Conclusions [Conclusions] | 300 | Findings with denominators; open points |
|  | Total | 9,500 |  |

Back matter as MDPI requires, including the AI-use statement drawn from `AI_PROVENANCE_LOG.md`.

## 5. Planned figures and tables

Figures:
1. The setting: central controller, links, inverters; the age of the last command as one axis from fresh to never.
2. Part 1 value gate: ceiling and interval in each of the 15 cells against the 0.5 % floor.
3. Main result: `J_eval` against availability for every method and both references; panels by outage duration and
   PV scale.
4. The pair plane: losses against any-bus violation share, one point per method with paired intervals; one panel
   per PV scale.
5. Age: paired difference in `J_eval` of the proposed rule to `hold` and to `droop_local`, by age bin, under
   common-mode outage.
6. Inside the rule: fitted trust time constants and drift scales per inverter; one example day with an outage,
   showing command, trust weight, reactive power and voltage.
7. Certificate: contraction rate over the sampled sensitivities and link patterns; slope caps; margin.
8. Ablations: the four ablations and `setpoint_droop` against the full rule.

Tables:
1. Positioning against prior work (what each class assumes about the link, whether it is fitted, what stability
   statement it has).
2. Methods: rule, information used, number of parameters, tuned or fitted.
3. Experimental grid, split and seeds.
4. Primary comparisons: paired differences, both intervals, Holm-adjusted p, win / tie / loss / inconclusive.
5. Per-cell summary: in how many cells each method is lowest; for each baseline, in how many cells it is lower than
   the proposed rule.
6. Stress conditions: common-mode outage and topology mismatch.
7. Computing cost per inverter and tick; fitting cost.

Supplement: all 168 cells; sensitivity runs; disclosure list; deviations.

## 6. Fit to the special issue

Emphases as recorded from the call (D-007; `AGENT_REPORTS/phase0/A2_special_issue_journal.md`).

| Emphasis of the call | What the paper offers | Limit to state |
|---|---|---|
| Safe learning | Fitted rules whose slope bound is enforced by the parametrisation, not by a penalty; a stability check that holds for every pattern of lost links | "Safe" is not used: the check concerns loop stability, not voltage limits |
| Physics-informed and hybrid AI | Fitting through the AC power flow and the fixed point of the local loop; a central optimiser combined with fitted local rules | The rule is small and interpretable; it is not presented as a learning algorithm |
| AI-driven resilience | Graceful degradation when the communication link fails, measured from full to zero availability | No "resilience guarantee". Whether "resilient" may enter title or keywords is a decision for the lead; KR-1 barred it for Part 1 for another reason |
| Adaptive control of inverter-dominated networks | Each inverter adapts its reliance on the central command to the command's age and to local drift | Testbed wording stays "PV-rich" (D-010) |
| Measurable improvements | Losses in kW, violation shares, a pre-declared scalar, paired intervals, smallest effect of interest fixed before the test weeks are read | Improvements are reported where measured; cells where a baseline wins are shown |
| Edge AI, low-latency local control | The rule runs at the inverter from local measurements, with a few arithmetic operations per minute; computing cost is reported | No hardware test; no real-time claim (I-002) |

## 7. The ten hardest reviewer objections and the planned answers

1. **"This is a droop curve with extra terms. Where is the AI?"** Agreed in substance. The paper says the rule is a
   fitted local rule with a stated number of parameters. The contributions are the question, the measured comparison
   and the stability check. The learning content is the physics-informed fitting, which is credited to prior work.
2. **"The baselines are weak or less tuned."** Every fitted method gets the same data, loss, optimiser, steps and
   restarts. The baselines include a droop per inverter, an affine local rule from a published class and the
   anchored rule without trust weight. An under-fitting check raises the budget for all. Parameter counts are
   reported. Cells where a baseline wins are listed.
3. **"One 33-bus feeder with synthetic PV placement; quasi-static simulation."** Six topologies and two PV scales
   are tested. A second feeder is a stated extension, not yet chosen (`mvrural_x2` was measured and is unsuitable, plan §8). The limit is stated in the abstract-level summary and in the
   Discussion. No claim is made for dynamics below one minute.
4. **"You tuned on the evaluation feeder and saw the data before."** The split, the test-week rule and the hash
   lock are described. The disclosure list states that an exploratory pilot sampled the whole profile year,
   including what later became test weeks, before the split was fixed.
5. **"The stability result is a standard contraction argument checked on samples."** Agreed. The claim is worded as
   a sufficient condition on a sampled set with a stated margin and a stated cover distance. What is added is the
   coverage of all subsets and switching by one check, and its use as a cap during fitting.
6. **"The outage model is artificial: independent Markov links, no delay, no packet model, no attack."** The grid
   spans availability and outage duration, and a common-mode condition is included. The scope excludes sub-period
   delay and security. No measured outage statistics are used; if a source is found before submission, it is mapped
   onto the grid.
7. **"The central controller is ideal, which inflates the value of the last command."** Stated as its best case.
   The topology-mismatch condition shows the opposite case, where a non-win is predicted (N4).
8. **"The gains are small in physical terms."** Results are given in kW and in violation shares, with gap closure
   against the continuous reference. The smallest effect of interest is fixed before the test weeks are read. A
   difference below it is not called a win.
9. **"A utility would simply hold for a while and then revert to the default curve."** That policy is a baseline
   (`hold_timeout`, `default1547`), its stronger fitted forms are baselines too (`switch_local`, `switch_setpoint`), and the
   results are reported. The claim that unity power factor or the default
   curve is field practice needs a source (see §9, group G).
10. **"The scalar cost depends on an arbitrary penalty weight."** The pair of physical endpoints does not depend on
    the weight. The dominance rule uses the pair. The scalar is recomputed with the weight ten times smaller and
    larger.

Two further points to prepare: the relation between the negative Part 1 evidence and the new study (why both are in
one paper), and the AI-use disclosure, which must be complete and plain.

## 8. What would weaken the concept, checked early

- Communication loss costs too little on this feeder (plan, stop rule S-1).
- A tuned droop per inverter is as good as the proposed rule on validation weeks (stop rule S-2). The pilot points
  this way at PV scale 1.5.
- The slope cap needed for the certificate removes most of the gain.
- A full-text reading finds that one of the leads already contains the age-dependent trust or the all-subsets
  stability statement.

## 9. Search strings to close the literature gap before submission

Run each group in IEEE Xplore (command search), Scopus (inside `TITLE-ABS-KEY( … )`) and Google Scholar (shortened
to the quoted phrases). Record date, database, string and hit count in `AGENT_REPORTS/`. Read in full every paper
that could contain the hold-versus-local comparison, an age-dependent trust or a switching stability result.

A. Fallback under communication loss
```
("volt/var" OR "volt-var" OR "voltage control" OR "reactive power control")
AND ("communication failure" OR "communication loss" OR "loss of communication" OR "communication outage"
     OR "intermittent communication" OR "unreliable communication" OR "packet loss" OR "link failure")
AND (inverter* OR "distributed energy resource*" OR photovoltaic OR DER)
```

B. Holding the last command, time-outs and default modes
```
("last command" OR "last setpoint" OR "last set-point" OR "hold last" OR "fail-safe" OR "fallback" OR "fall-back"
 OR "default mode" OR "default setting*" OR timeout OR "time-out")
AND ("volt/var" OR "volt-var" OR "voltage regulation" OR "reactive power")
AND (inverter* OR "distributed generation" OR DER)
```

C. Age or staleness of commands
```
("age of information" OR "command age" OR "stale command*" OR "stale setpoint*" OR "outdated setpoint*"
 OR "delayed setpoint*" OR staleness)
AND ("voltage control" OR "volt/var" OR "reactive power" OR "distribution network*" OR "distribution grid*")
```

D. Learned local rules with stability constraints
```
("local volt/var" OR "local voltage control" OR "volt/var rule*" OR "volt/var curve*" OR "control rule*")
AND (learn* OR "neural network*" OR "data-driven" OR "bilevel" OR "unrolled" OR "deep learning")
AND (stabil* OR "contraction" OR "Lipschitz" OR "monotone")
```

E. Stability under switching or failing communication
```
("voltage control" OR "volt/var")
AND ("switching" OR "time-varying" OR "link failure*" OR "communication graph" OR "communication topology"
     OR "arbitrary switching" OR "plug-and-play")
AND (stabil* OR convergence OR contraction)
AND (inverter* OR DER OR "distributed energy")
```

F. Set-point plus local recourse
```
("linear decision rule*" OR "affine polic*" OR "affine control polic*" OR "local recourse" OR "decision rule*"
 OR "hierarchical" OR "two-timescale" OR "two-time-scale")
AND ("volt/var" OR "reactive power" OR "voltage regulation")
AND ("distribution network*" OR "distribution system*" OR inverter*)
```

G. Standards and field practice (also outside the three databases)
```
("IEEE 1547" OR "IEEE 2030.5" OR "common smart inverter profile" OR "SunSpec" OR "DNP3")
AND ("loss of communication" OR "communication loss" OR "default" OR "time window" OR "revert")
```
To check at source: what IEEE 1547-2018 and the common DER communication profiles specify when communication is
lost. The DC calls unity power factor the "field practice fallback"; this needs a citable source or a softer
wording. The default curve of `default1547` (0.92 / 0.98 / 1.02 / 1.08) agrees with the default settings quoted in
`AGENT_REPORTS/phase4/A3_1547_ranges.md` (source S2); that report read open papers that transcribe the standard, not
the standard itself.

H. Forward citations. For each lead of §3 that survives verification, list the citing papers (Google Scholar
"cited by", Scopus) and screen titles and abstracts for groups A to C. Priority: Liu, Shi, Zhu (arXiv 1707.07094);
Yuan, Feng, Shi, Cortés (arXiv 2507.18158); Bolognani et al. (IEEE TCNS 2019).

IEEE Xplore was not searched in this project so far (D-006). This is the step that removes that limit; it needs the
user's library access.

## 10. Schedule, January to early June 2027

Proposed dates; weeks start on Monday. Stop points refer to the stop rules of the plan (§15). The special issue
deadline is 15 July 2027, so an early-June submission leaves about five weeks of reserve.

| Week of | Work | Stop point or output |
|---|---|---|
| 4 Jan | Professor's decision on the direction (D-031) and on the Part 1 runs (D-033). Code of the plant, scenarios, policies, fitting and certificate completed and tested. Validation headroom run with strong baselines. | **SP-1 (S-1):** is there room? If not, reduce to the benchmark and the stability result, or stop. |
| 11 Jan | Fitting of all methods on training weeks; under-fitting check; first validation comparison. | Validation table for every method |
| 18 Jan | Smallest effects of interest fixed and logged. Start of the literature searches of §9 (needs library access); full-text reading of the leads. | Δ values in DECISION_LOG; verified reference list |
| 25 Jan | Validation comparison on the primary set. | **SP-2 (S-2):** does the proposed rule beat the best baseline by Δ_J on validation weeks? |
| 1 Feb | Redesign round 1 if needed, with all baselines refitted. Certificate margin fixed. | **SP-3 (S-3):** certificate met? |
| 8 Feb | Redesign round 2 if needed. Rollout code, analysis code, and tests of the test-week guard. | If S-2 still fails: claim reduced, plan and concept rewritten for the fallback message |
| 15 Feb | Independent review of plan and code by two reviewer agents that did not write them; request for a human expert's reading. All slots filled. | Review reports; plan candidate for the lock |
| 22 Feb | **Lock** (hashes in DECISION_LOG, target 26 Feb). Confirmatory run on the workstation. | **SP-4 (S-5):** no lock by 26 Feb → cut scope in the order of the plan |
| 1 Mar | Analysis by the locked code. Results tables and figures. | Outcome reported as it is (S-6) |
| 8 Mar | Second feeder extension, if inside the lock. Sensitivity runs. | Extension results or the statement "one feeder" |
| 15 Mar – 5 Apr | Draft: Methods and Results first, then Introduction, Related work, Discussion. | Full draft v1 by 9 Apr |
| 12 Apr | Internal audit: every number traced to an output file; reference check at source; wording rules. | Audit report |
| 19 Apr – 3 May | Revision; figures final; supplement; AI-use disclosure. | Draft v2 by 7 May |
| 10 May | Final Researcher review; similarity and format checks against the MDPI template. | **SP-5:** approval for the professor's review, or a list of fixes |
| 17 May – 28 May | Review by the supervising professor (HOD); corrections. | Written approval |
| 31 May – 4 Jun | Cover letter, final checks, submission by the user. | Submission in the first week of June |

If the professor's decision of the first week is late, every later date moves with it; the reserve before 15 July
absorbs up to about five weeks. The earlier project dates of KR-6 (pre-registration by 2027-02-26, draft by
2027-05-31) are met by this schedule.
