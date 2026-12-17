# Phase 0 Brief — shared instructions for every agent

This brief is the common context for all agents working on Phase 0. Read it fully before starting.

## 1. Project

Build a genuinely novel, reproducible, publication-ready research paper for the following Special Issue, using the supplied reference paper as scientific inspiration (never as a template to copy).

### Target Special Issue (read the full text in `_inputs/special_issue_page.txt`)
- Journal: *Energies* (MDPI), ISSN 1996-1073, open access, semimonthly.
- Special Issue: "AI-Enabled Resilient Power Grids: Intelligent Control, Grid-Forming Technologies, and Coordinated Energy Management".
- URL: https://www.mdpi.com/journal/energies/special_issues/5IZ7K31JVV
- Section: Featured Section "Artificial Intelligence and Smart Energy".
- Guest Editor: Dr. Razzaqul Ahshan, Sultan Qaboos University, Oman.
- Deadline: 15 July 2027. APC 2600 CHF. Single-anonymised peer review. Article types: research articles, review articles, short communications. No papers published yet (as of 2026-12-16).

### Reference paper (read the full text in `_inputs/nested_learning_neurips2025.txt`; the PDF is `_inputs/nested_learning_neurips2025.pdf`)
- Behrouz, Razaviyayn, Zhong, Mirrokni. "Nested Learning: The Illusion of Deep Learning Architectures". NeurIPS 2025, camera-ready version (35 pages incl. checklist and Appendices A–F). The full version is arXiv:2512.24695.

### Venue update (decision D-004, 2026-12-17)
- The user requires a JCR (Web of Science) Q1 venue. MDPI reports Energies as highest JCR Q3, so the **target venue is now IEEE Transactions on Smart Grid (regular paper)**; its JCR quartile could not be verified from this session.
- The Energies Special Issue themes above remain the **topical scope reference**; its deadline is no longer binding.
- Phase 0 reports are in `AGENT_REPORTS/phase0/`; issues in `ISSUE_TRACKER.md`; decisions in `DECISION_LOG.md`.

## 2. Non-negotiable integrity rules
- No fabricated results, references, DOIs, datasets, or metrics. No invented novelty claims.
- A reference counts as verified only if you checked it against an authoritative record (Crossref `https://api.crossref.org/works/<DOI>`, `https://doi.org/<DOI>`, arXiv `https://export.arxiv.org/api/query?id_list=<id>`, OpenAlex `https://api.openalex.org/works/...`, Semantic Scholar API, or the publisher page). A web search snippet or your own memory is NOT verification. Mark every reference as VERIFIED (with source and how) or UNVERIFIED.
- Distinguish clearly: established fact (with source) / your analysis / hypothesis.
- If you could not do something (site blocked, paywall, time), say so explicitly. Never claim work you did not do.
- Do not copy the reference paper's methodology, equations, figures or narrative with superficial changes.

## 3. Environment facts
- Working repository: `/home/user/resilient-grid-nl-research` (branch `phase-0`). Write ONLY your own report file(s) under `AGENT_REPORTS/phase0/`. Do not edit other agents' files or the tracking files; the orchestrator maintains those. Do not run git commands.
- Machine for development: cloud Linux container, 4 CPU cores, 15 GB RAM, no GPU, Python 3.13. Later heavy runs: the user's workstation with an NVIDIA RTX 5080 (16 GB VRAM), run by the user from the GitHub repo.
- Reachable hosts: package registries (PyPI, npm, conda, GitHub), arxiv.org, export.arxiv.org, api.crossref.org, doi.org, api.openalex.org, api.semanticscholar.org, www.mdpi.com, mdpi-res.com, ieeexplore.ieee.org, www.sciencedirect.com, link.springer.com, onlinelibrary.wiley.com, dl.acm.org, openreview.net, proceedings.neurips.cc, proceedings.mlr.press, data.open-power-system-data.org. www.scimagojr.com refuses automated requests (HTTP 403). Other hosts are blocked by the proxy; report which ones you needed.
- Use a polite User-Agent such as `research-client/1.0` for API calls. Do not put any personal information in requests.

## 4. Phase 0 scope (no title, no paper writing, no project code yet)
Phase 0 deliverables:
1. Special Issue Analysis Report
2. Reference Paper Technical Analysis
3. Mathematical and Architectural Breakdown
4. Research Theme Mapping
5. Initial Literature Map
6. Preliminary Research Opportunity Report
7. Research Feasibility Assessment

Do NOT propose a final paper title in Phase 0. Candidate research directions are allowed only as "preliminary opportunities" in deliverable 6 and in the R&D Director's recommendations.

## 5. Report format (every report)
- Markdown, file named as instructed in your task.
- Header: agent name, role, date (2026-12-16), deliverable(s) covered, status (COMPLETE / PARTIAL with reasons).
- Sections as instructed, then: "Issues identified", "Open questions", "What I could not do", "Sources consulted" (with verification status).
- Be specific and evidence-based. No generic filler. Prefer tables where they help.
