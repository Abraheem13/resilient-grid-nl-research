# Paper draft, outcome-free sections (2026-12-25)
Target: Energies (MDPI), the special issue in the plan. Title FR-A (D-013). Source of truth: prereg/preregistration.md v2.14, thresholds.yaml, and the reports they cite. If a sentence cannot be traced to one of these, leave it out.
Folder: /tmp/claude-0/s/127954732872/scratchpad/paper/ (not in the repository, which is public). Markdown, one file per section, British English, plain short sentences.

Rules
- No result of a learning arm exists. Leave a visible [slot] for every number that comes from the runs, the tuning or the timing; never an expected value or a guess.
- G1 and G2 values fixed before any learner ran may be quoted, exactly as the plan states them with their required caveats.
- "Pre-specified (hash-recorded)", not "pre-registered". SIL, never HIL. All banned words of the plan apply; no "resilience", "reconfiguration" or "restoration" in title, abstract or keywords.
- Every reference comes from AGENT_REPORTS/phase3/A3_bibliography_master.csv or A3_wave3_additions.csv, cited by its key. No new reference without a checked DOI. If the source was read only as an abstract, do not state more than the abstract shows.
- Work marked PENDING HOD APPROVAL stays pending; do not write that anything was approved.

A9 (lead): 03_methods.md (system and data, controller and certificate, estimators, gates, protocol, statistics, software and reproducibility, all disclosures the plan makes mandatory), 00_outline.md (sections, which figure or table goes where, open slots), 04_results_skeleton.md (headings, table shells and the plan's fixed sentences with their slots).
A3: 01_introduction.md (problem, gap, one primary contribution sentence verbatim from plan §A1, supporting points) and 02_related_work.md (OFO, sensitivity estimation, learning-based Volt/VAR, continual and nested learning, benchmarking practice), references.md with key, full reference and DOI.
Not now: abstract, discussion, conclusions.
At the end: a list of statements for which no source was found, and the word count. No git, no heavy computation (other tests are running).
