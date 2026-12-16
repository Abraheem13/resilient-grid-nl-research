# A2 — Special Issue Analysis Report and Journal Strategy Report

| Field | Value |
|---|---|
| Agent | AGENT 2 |
| Role | Special Issue and Journal Specialist |
| Date | 2026-12-16 |
| Deliverable(s) covered | Deliverable 1 "Special Issue Analysis Report", plus the journal strategy report (Energies / MDPI) |
| Status | COMPLETE. Two limits: (a) SJR quartiles could not be read because SCImago blocks automation (HTTP 403, per brief; not re-tested); (b) the Clarivate JCR category behind MDPI's "Highest JCR: Q3" is not shown by MDPI and could not be checked at Clarivate. |

Labels used in this report:
- **[FACT]**: read from a named source in this session. The URL is given.
- **[ANALYSIS]**: my interpretation of facts.
- **[HYPOTHESIS]**: a plausible guess that has not been verified.

All MDPI pages were fetched on 2026-12-16 with curl (browser User-Agent). API calls (OpenAlex, Crossref) used `research-client/1.0`.

---

## 1. Special Issue facts

Primary sources:
- `_inputs/special_issue_page.txt` and `_inputs/special_issue_page.html`, a capture of https://www.mdpi.com/journal/energies/special_issues/5IZ7K31JVV.
- The structured data embedded in that HTML (Nuxt payload).

| Item | Value (quoted from source) | Source |
|---|---|---|
| Title | "AI-Enabled Resilient Power Grids: Intelligent Control, Grid-Forming Technologies, and Coordinated Energy Management" | SI page |
| Journal | *Energies* (MDPI), "ISSN 1996-1073". "Energies is an international peer-reviewed open access semimonthly journal published by MDPI." | SI page |
| Section | "This Special Issue belongs to the section 'Featured Section: Artificial Intelligence and Smart Energy'." (payload: section id 1801, `artificial_intelligence_smart_energy`) | SI page + HTML payload |
| Internal IDs | SI id 299659 (short URL https://www.mdpi.com/si/299659). Submission form: `susy.mdpi.com/user/manuscripts/upload?journal=energies&form[special_issue_id]=299659` | HTML payload |
| Guest Editor | "Dr. Razzaqul Ahshan, Guest Editor" (the only GE) | SI page |
| GE affiliation | "Department of Electrical and Computer Engineering, College of Engineering, Sultan Qaboos University, Al-Khoud, Muscat 123, Oman" | SI page |
| GE website | ORCID https://orcid.org/0000-0001-8047-1125 | HTML payload ("Website" link) |
| GE interests (verbatim) | "artificial intelligence applications in renewable energy and smart grids; machine learning and deep learning for power generation and load forecasting, power systems optimization and control; intelligent energy management of microgrids; multi-agent reinforcement learning for active distribution networks; renewable energy integration; optimal sizing, placement, and scheduling of energy storage systems; virtual synchronous generators and inverter-based resource control; smart grid stability and resilience; AI-driven demand-side management; green hydrogen generation using renewable energy" | SI page |
| Submission deadline | "Submission deadline 15 July 2027". Payload: `submissionDeadline` = `abstractDeadline` = `2027-07-15T00:00:00+02:00` | SI page + payload |
| APC | "The Article Processing Charge (APC) for publication in this open access journal is 2600 CHF (Swiss Francs)." Also confirmed on https://www.mdpi.com/journal/energies/apc ("CHF 2600 (Swiss francs)") | SI page, APC page |
| Review type | "All manuscripts are thoroughly refereed through a single-anonymized peer-review process." | SI page |
| Article types | "Research articles, review articles as well as short communications are invited." The closing paragraph also welcomes "original research articles, comprehensive review papers, and application-oriented studies" | SI page |
| Pre-submission option | "For planned papers, a title and short abstract (about 250 words) can be sent to the Editorial Office for assessment." | SI page |
| Publication mode | "Accepted papers will be published continuously in the journal (as soon as accepted) and will be listed together on the Special Issue website." | SI page |
| Prior-publication rule | "Submitted manuscripts should not have been published previously, nor be under consideration for publication elsewhere (except conference proceedings papers)." | SI page |
| Published papers so far | 0. Payload `totalArticlesPublished: 0`; the "Published Papers" list is empty. The 2026-12-16 re-fetch of the SI search listing shows no article count, only "Viewed by 25". | HTML payload; https://www.mdpi.com/journal/energies/special_issues?q=resilience+power&status=open |
| Views | "Views 25" (payload `views: 25`) | SI page |
| Language | "Submitted papers should be well formatted and use good English." | SI page |

---

## 2. Thematic decomposition

### 2.1 The 14 listed topics (verbatim, numbered as on the page)

1. "AI-enabled autonomous monitoring, supervisory control, self-adaptive operation, and real-time decision-making in future electricity networks."
2. "Advanced reinforcement learning and safe learning frameworks for dynamic grid operation, adaptive control, and sequential decision-making under uncertainty."
3. "Physics-informed and hybrid AI for power systems: Integration of physical power system models with data-driven learning for reliable, interpretable, and computationally efficient grid applications."
4. "Explainable, trustworthy, and safe AI for power grid operation: Explainability, uncertainty quantification, robustness, and safety-constrained AI frameworks for mission-critical power system applications."
5. "Digital twins for autonomous grid monitoring and control: AI-integrated digital twins for real-time system representation, operational assessment, predictive control, and decision support."
6. "AI-driven resilience and self-healing power networks: Intelligent fault recovery, adaptive network reconfiguration, service restoration, and autonomous resilience enhancement under disturbances and extreme events."
7. "AI-based adaptive virtual inertia estimation, synthetic inertia coordination, and grid-support functions for converter-interfaced energy resources."
8. "Coordinated intelligence for energy storage and flexible resources: Autonomous and hierarchical control of battery energy storage, hybrid storage, flexible loads, and distributed energy resources for grid-support services."
9. "AI-based coordination of electric vehicles and vehicle-to-grid systems-intelligent aggregation, bidirectional power flow management, coordinated grid services, and autonomous charging control."
10. "Intelligent grid integration of hydrogen-based energy systems: AI-enabled coordination of electrolyzers, hydrogen storage, fuel cells, and power-to-hydrogen systems for flexible and resilient grid operation."
11. "Edge AI, federated learning, and cyber–physical grid intelligence: Privacy-preserving distributed learning, low-latency intelligent control, and secure autonomous decision-making across interconnected grid assets."
12. "AI-assisted control, synchronization, virtual inertia, and dynamic performance enhancement of inverter-dominated power networks."
13. "Intelligent approaches for frequency stability, voltage stability, oscillation damping, and transient stability assessment and control."
14. "Real-time validation and deployment of AI-based grid technologies: Hardware-in-the-loop testing, experimental microgrids, embedded AI controllers, digital substations, and field demonstrations of autonomous power grid applications."

### 2.2 The 12 keywords (verbatim, in page order)

1. artificial intelligence (AI) in energy systems
2. machine learning and deep learning
3. reinforcement learning and multi-agent systems
4. explainable AI (XAI) and physics-informed machine learning
5. transfer learning and meta learning
6. AI-based renewable energy forecasting, intelligent smart grids and microgrids
7. AI-driven energy management and optimization
8. renewable energy integration and energy storage systems
9. digital twins and predictive analytics
10. intelligent control
11. stability
12. resilience of power systems

### 2.3 Theme clusters [ANALYSIS]

The topics and keywords group into six clusters. Each cluster lists the evidence the call asks for, quoted from the call text. The call's general evidence sentence applies to every cluster: "experimentally validated approaches, hardware-in-the-loop studies, digital twin implementations, and real-world demonstrations" and "measurable improvements in stability, resilience, operational security, computational efficiency, and energy management performance".

| # | Cluster | Topics | Keywords | Kind of contribution the call explicitly asks for |
|---|---|---|---|---|
| C1 | **Grid-forming / inverter-dominated dynamics and stability control** (the "Grid-Forming Technologies" part of the title) | 7, 12, 13 | 10, 11 | Topic text: "adaptive virtual inertia estimation", "synthetic inertia coordination", "grid-support functions", "synchronization", "dynamic performance enhancement", "frequency stability, voltage stability, oscillation damping, and transient stability assessment and control". Intro: "adaptive control of inverter-dominated networks", "grid-forming converter coordination, adaptive stability enhancement". The evidence asked for is measurable stability improvement (e.g., frequency nadir/RoCoF, damping, settling, voltage deviation; these metrics are my reading, not quoted). |
| C2 | **Learning-based autonomous control and decision-making under uncertainty** (RL, safe RL, multi-agent, adaptive/self-adaptive operation) | 1, 2 | 3, 5, 10 | "real-time decision-making", "self-adaptive operation", "safe learning frameworks", "adaptive control", "sequential decision-making under uncertainty", "distributed decision-making". Keyword 5 ("transfer learning and meta learning") is the only explicit opening for learning-to-adapt or continual-adaptation methods. |
| C3 | **Trustworthy / physics-integrated AI** (physics-informed, hybrid, explainable, safe, UQ) | 3, 4 | 4 | "reliable, interpretable, and computationally efficient grid applications"; "Explainability, uncertainty quantification, robustness, and safety-constrained AI frameworks for mission-critical power system applications". Intro names the open problem as "trustworthiness, scalability, interoperability, and practical deployment". |
| C4 | **Resilience, self-healing and restoration** | 6 (+ 5, 11 for monitoring and cyber–physical) | 12 | "Intelligent fault recovery, adaptive network reconfiguration, service restoration, and autonomous resilience enhancement under disturbances and extreme events"; intro: "resilient system restoration". Evidence: measurable resilience and operational-security improvement. |
| C5 | **Coordinated energy management of flexible resources** (storage, EV/V2G, hydrogen, DER; the "Coordinated Energy Management" part of the title) | 8, 9, 10 | 6, 7, 8 | "Autonomous and hierarchical control", "grid-support services", "intelligent aggregation, bidirectional power flow management", "AI-enabled coordination of electrolyzers…"; intro: "intelligent coordination among distributed energy resources". Evidence: "energy management performance". |
| C6 | **Validation, deployment and cyber–physical infrastructure** (digital twins, edge/federated AI, HIL, embedded) | 5, 11, 14 | 9 | "AI-integrated digital twins for real-time system representation, operational assessment, predictive control"; "low-latency intelligent control"; "Hardware-in-the-loop testing, experimental microgrids, embedded AI controllers, digital substations, and field demonstrations". This is the cluster that names experimental evidence most explicitly. |

Note [ANALYSIS]: keyword 6 includes "AI-based renewable energy forecasting", but the intro says "**Beyond traditional forecasting and optimization applications**". Forecasting is therefore formally in scope but is not the emphasis (see §8).

---

## 3. Evaluation expectations

### 3.1 Explicit expectations (quoted from the SI page)

| Expectation | Quote |
|---|---|
| Bridge theory and practice | "encourages research that bridges theoretical AI advancements and practical power engineering applications" |
| Preferred validation modes | "experimentally validated approaches, hardware-in-the-loop studies, digital twin implementations, and real-world demonstrations" |
| Quantified benefit | "Contributions demonstrating measurable improvements in stability, resilience, operational security, computational efficiency, and energy management performance are particularly welcome." Closing paragraph repeats: "studies that demonstrate measurable technical improvements" |
| AI must be coupled to physics | "the integration of AI with physical power system dynamics" (stated as a "Particular emphasis") |
| Named open challenges | "ensuring the trustworthiness, scalability, interoperability, and practical deployment of such technologies remains a significant research challenge" |
| Real-time / autonomy | "real-time autonomous control", "real-time decision-making under uncertainty", "low-latency intelligent control" |
| Novelty type | "original research and innovative engineering developments" |

### 3.2 Journal-level explicit expectations (Energies)

- "Full experimental details must be provided so that results can be reproduced. For numerical simulations, an accurate description of methods and mesh sensitivity is mandatory." (https://www.mdpi.com/journal/energies/about)
- "Energies requires that authors publish all experimental controls and make full datasets available where possible." (https://www.mdpi.com/journal/energies/instructions)
- "For work where novel computer code was developed, authors should release the code either by depositing in a recognized, public repository such as GitHub or uploading as supplementary information." (instructions page)

### 3.3 Implicit expectations [ANALYSIS]

1. **Baselines a power-engineering reviewer will expect.** An AI controller should be compared with at least one conventional controller, such as fixed-parameter VSG/droop, PI-based LFC, or MPC. Comparing only against other ML methods is likely to draw criticism. Grounds: the "bridges … practical power engineering" framing and the GE's own VSG/fuzzy-PID work (§4).
2. **Standard or reproducible test systems.** Examples: IEEE benchmark feeders and systems, multi-machine test systems, a microgrid with named parameters. Reviewers will expect full parameter tables. The about-page clause on "mesh sensitivity" is the analogue of solver and time-step sensitivity in dynamic simulation.
3. **Safety and robustness evidence under disturbances outside training.** Topic 4 names robustness and safety constraints. Topic 6 names "extreme events". A paper that tests only nominal scenarios will look weak.
4. **Computational-cost reporting.** "computational efficiency" is listed as a measurable benefit, and topics 11/14 mention "low-latency" and "embedded AI controllers". Inference latency and training cost are likely expected.
5. **Statistical rigour for learning-based claims.** Multiple seeds, confidence intervals and ablations are needed. This is not stated on the SI page but is standard for RL papers. The MDPI abstract rule ("must not … exaggerate the main conclusions") supports it.
6. **Hardware validation is preferred, not mandatory.** The text says validation modes are "encouraged" and "particularly welcome", not required. A simulation-only paper is therefore not excluded. It will be weaker than one with HIL or real-time evidence, though, and a simulation-only design should include a credible real-time-feasibility argument.

---

## 4. Guest editor profile analysis

### 4.1 Verified bibliometric record

OpenAlex author record `A5048469665`, resolved via ORCID 0000-0001-8047-1125 (https://api.openalex.org/authors/orcid:0000-0001-8047-1125):
- [FACT] 113 works, 2,269 citations, h-index 26 (OpenAlex summary_stats), last-known institution Sultan Qaboos University.
- [FACT] OpenAlex top topics: Microgrid Control and Optimization (43), Wind Turbine Control Systems (22), Power Systems and Renewable Energy (22), Optimal Power Flow Distribution (15), Power Systems Fault Detection (15).
- Caveat: OpenAlex author disambiguation can mis-assign works. Only the works below were cross-checked at Crossref, where "Ahshan" appears in the author list.

### 4.2 Recent works actually retrieved and verified (Crossref, author list contains "Ahshan")

| Year | Title | Venue | DOI | Relevance to the SI |
|---|---|---|---|---|
| 2026 | Virtual Inertia deployment for Oman's grid system using a type 2 fuzzy-PID controller | Int. J. Sustainable Energy | 10.1080/14786451.2026.2670834 | Virtual inertia (topics 7, 12) |
| 2026 | Frequency Response Assessment in an Isolated Power Network: Musandam Case Study | J. Phys.: Conf. Ser. | 10.1088/1742-6596/3191/1/012086 | Frequency stability (topic 13) |
| 2026 | Quantum-inspired multi-objective optimization framework for virtual power plant planning with techno-economic-environmental assessment | Sustainable Energy, Grids and Networks | 10.1016/j.segan.2026.102451 | Optimization / VPP |
| 2026 | Image-based prediction of soiling-induced power loss in solar panels: A novel neural architecture search method via reinforcement learning | Applied Energy | 10.1016/j.apenergy.2026.127637 | RL as a meta-optimizer |
| 2026 (issue Jan 2026; OpenAlex year 2025) | Multi-modal multi-task artificial intelligence model for active distribution network scheduling with multi-agent reinforcement learning | Electric Power Systems Research | 10.1016/j.epsr.2025.112091 | MARL for active distribution networks (topic 2) |
| 2025 | A deep learning based framework for solar panel segmentation and fault classification enhanced with explainable AI | Solar Energy | 10.1016/j.solener.2025.114058 | XAI (topic 4) |
| 2025 | Geospatial Mapping of Large-Scale Electric Power Grids: A Residual Graph Convolutional Network-Based Approach with Attention Mechanism | Energy and AI | 10.1016/j.egyai.2025.100486 | GNN for grids |
| 2025 | Optimal planning and stochastic energy management of a smart microgrid for green transportation and ammonia production with demand response | Int. J. Hydrogen Energy | 10.1016/j.ijhydene.2025.150912 | Hydrogen/EMS (topics 8–10) |
| 2024 | A Framework-Based Multi-Agent Coordination for Enhanced Microgrid Energy Management at the Secondary Control Layer | IEEE Trans. Appl. Supercond. | 10.1109/tasc.2024.3468074 | Multi-agent secondary control |
| 2024 (issue Jan 2024; OpenAlex year 2023) | A novel multi-objective optimization based multi-agent deep reinforcement learning approach for microgrid resources planning | Applied Energy | 10.1016/j.apenergy.2023.122029 | MADRL (OpenAlex cites: 112) |
| 2024 (issue Jan 2024) | Techno-economic and environmental assessment of renewable energy sources, virtual synchronous generators, and electric vehicle charging stations in microgrids | Applied Energy | 10.1016/j.apenergy.2023.122028 | VSG planning |
| 2023 | Multi-Objective Optimal Planning of Virtual Synchronous Generators in Microgrids With Integrated Renewable Energy Sources | IEEE Access | 10.1109/access.2023.3289813 | VSG planning |
| 2023 | Interval Type-2 Fuzzy logic virtual inertia control | IEEE ETFG 2023 | 10.1109/etfg55873.2023.10407516 | Virtual inertia control |
| 2022 | A Comprehensive Review on a Virtual-Synchronous Generator: Topologies, Control Orders and Techniques, Energy Storages, and Applications | **Energies** | 10.3390/en15228406 | VSG review in the target journal (OpenAlex cites: 112) |

### 4.3 Implications for relevance [ANALYSIS]

- **Strongest overlap between interests, recent output and SI title:** VSG / virtual inertia / inverter-based-resource control (topics 7, 12, 13), and multi-agent RL for microgrids and active distribution networks (topic 2). A paper that couples an adaptive learning method to VSG or grid-forming inertia/damping control, with a frequency-stability evaluation, would sit at the centre of his stated interests and recent publications.
- **Methodological habits visible in his record:**
  - Fuzzy and fuzzy-PID virtual-inertia controllers. These are natural baselines and likely reference points for the GE.
  - Multi-objective optimization and metaheuristics.
  - Techno-economic assessment and Oman-specific case studies (Musandam isolated network, Oman grid).
  - The record shows no deep theoretical ML work. A heavily ML-theoretical paper therefore needs a clear power-engineering payoff to read as relevant to him.
- **Same-institution prior work in Energies:** "Physics-Informed Neural Networks in Grid-Connected Inverters: A Review" (Energies 18(20):5441, 2025; 10.3390/en18205441) has all five authors at Sultan Qaboos University per OpenAlex. The GE is not an author. It is a directly relevant, verified recent review for topic 3 and should be read in a later phase. It should be cited only if substantively used: MDPI's citation policy forbids preferential citing of "friends', peers', or institution's publications" (https://www.mdpi.com/journal/energies/instructions).
- **Decision-making caveat (fact):** "Decisions to accept or reject manuscripts are made exclusively by the assigned Academic Editor", and reviewers are drawn from author-suggested and Editorial-Office-proposed lists (instructions page). The GE's preferences matter but do not decide the outcome on their own.

---

## 5. Journal analysis: Energies

### 5.1 Aims and scope [FACT] (https://www.mdpi.com/journal/energies/about)

- "Energies (ISSN 1996-1073) is an open access journal and publishes papers on scientific research, technology development, engineering policy, and management studies related to the general field of energy…"
- "Acceptable paper types are reviews, regular research papers, and communications."
- "Our aim is to encourage scientists to publish their experimental, numerical, and theoretical results in as much detail as possible. There is no restriction on the maximum length of the papers. Full experimental details must be provided so that results can be reproduced. For numerical simulations, an accurate description of methods and mesh sensitivity is mandatory."
- Relevant scope items (verbatim): "Smart grids and microgrids", "Power electronics", "Electrical power systems", "Distributed energy systems", "Energy storage and applications", "Artificial intelligence in energy systems design and control", "Monitoring and control systems".
- Licence: "Creative Commons Attribution License (CC BY). The copyright is retained by the author(s)."
- Plagiarism screening: "we use iThenticate to check submissions against previous publications."

### 5.2 Featured Section "Artificial Intelligence and Smart Energy" [FACT] (https://www.mdpi.com/journal/energies/sections/artificial_intelligence_smart_energy)

- "…the AI and Smart Energy Section aims to provide a platform for showcasing the front-line research at the crossing point between AI applications, smart approaches, and energy systems."
- "This Section considers full-length, short communications, perspective, and review articles."
- Listed focal points include energy topics ("Energy storage and saving; Energy management; Smart grids; … Energy modeling"), a "Statistic approach" (Taguchi, RSM, ANOVA, linear regression), "Artificial intelligence and evolutionary computation" (GA, PSO, Nelder–Mead, MOGA), and "Machine learning and data analysis" (NN, CNN, MARS, decision tree, K-means).
- [ANALYSIS] The section scope text is generic and fairly dated. It does not mention RL, grid-forming or digital twins. The SI text is far more specific and is the relevant scope document. The section text does not exclude anything the SI asks for.

### 5.3 Instructions for Authors [FACT] (https://www.mdpi.com/journal/energies/instructions unless stated)

| Requirement | What the source says |
|---|---|
| Templates | "Use the Microsoft Word template or LaTeX template." Word: https://mdpi-res.com/files/word-templates/energies-template.dot. LaTeX: https://www.mdpi.com/authors/latex offers "MDPI ACS Citation Style" (also APA and Chicago) zip packages containing `template.tex` and a `Definitions` folder ("last updated 15 December 2026"), plus Overleaf. Direct zip linked from instructions: https://res.mdpi.com/data/MDPI_template_ACS.zip |
| LaTeX submission | "Manuscripts prepared in LaTeX must be collated into one ZIP folder (including all source files and images, so that the Editorial Office can recompile the submitted PDF)." |
| Template use restriction | "Usage of these templates is exclusively intended for submission to the journal for peer review … it cannot be used for posting online on preprint servers or other websites." |
| File size | "The total amount of data for all files must not exceed 120 MB." |
| Free-format submission | Allowed at first submission; "all manuscripts must contain the required sections: Author Information, Abstract, Keywords, Introduction, Materials & Methods, Results, Conclusions, Figures and Tables with Captions, Funding Information, Author Contributions, Conflicts of Interest and other Ethics Statements." Journal formatting is required at revision. |
| Article structure | "Abstract, Keywords, Introduction, Materials and Methods, Results, Discussion, and Conclusions (optional) sections." |
| Front matter | Title, Author list, Affiliations, Abstract, Keywords |
| Back matter (research) | "Supplementary Materials, Author Contributions, Funding, Data Availability Statement, Acknowledgments, Conflicts of Interest, References." |
| Abstract | "about 200 words maximum", "a single paragraph", structured without headings (Background, Methods, Results, Conclusion); "must not contain results which are not presented and substantiated in the main text and should not exaggerate the main conclusions." |
| Keywords | "Three to ten pertinent keywords" |
| References | "numbered in order of appearance", in square brackets "[1], [1–3] or [1,3]", placed before punctuation; ACS-style list ("Author 1, A.B.; Author 2, C.D. Title of the article. Abbreviated Journal Name Year, Volume, page range."); "DOI numbers … are not mandatory but highly encouraged" (free-format section) |
| Author Contributions | CRediT taxonomy statement required for multi-author research articles |
| Funding | "This research received no external funding" or "This research was funded by [name of funder], grant number [xxx]" |
| Data Availability Statement | "It is mandatory for the authors to include a 'Data Availability Statement (DAS)'…" Template statements are given, e.g., "The original data presented in the study are openly available in [repository name] at [DOI/URL]…" |
| Conflicts of Interest | "If there is no conflicts of interest, please state 'The authors declare no conflicts of interest.'" |
| Code | "authors should release the code either by depositing in a recognized, public repository such as GitHub or uploading as supplementary information … Please include all the parameters used to run software/programs analyses." |
| Research data | "publication of your manuscript implies that you must make all materials, data, and protocols associated with the publication available to readers." Large data (>250 MB) goes to external repositories. Data should be FAIR. |
| Figures | "preferably no less than 600 dpi) in PNG, JPEG or TIFF"; colour is free; "figures should contain only English text"; tables via Word "Table" option, font "no smaller than 8 pt." |
| Equations | Must be editable (Word Equation Editor/MathType), "not appear in a picture format" |
| Units / acronyms | SI units; acronyms defined at first use in the abstract, the main text, and the first figure/table |
| Graphical abstract | Optional. Minimum "560 × 1100 pixels (height × width)"; must not duplicate a body figure |
| Cover letter | Required. Must state: "We confirm that neither the manuscript nor any parts of its content are currently under consideration for publication with or published in another journal." and "All authors have approved the manuscript and agree with its submission to Energies." It must explain the scope fit. |
| Reviewer suggestions | "please suggest three potential reviewers"; they must not have co-published with the authors "within the last three years" and must be at different institutions |
| Length | No maximum ("There is no restriction on the maximum length of the papers", about page; also "No restriction on the maximum length of the papers, number of figures or colors", flyer). No minimum is stated on the instructions or article-types pages I read. |
| English | "The APC includes only minor English editing." Papers needing extensive editing may be returned. |
| Peer review process | Single-anonymized; "At least two review reports"; reviewers "generally given 7–10 days"; revision windows "five days for minor revision and ten days for major revision" (extensions on request); "Up to two rounds of major revision are usually allowed" |
| Open peer review | Optional for authors |

**Generative-AI policy [FACT]**
- Instructions page:
  - "Generative artificial intelligence (GenAI) tools and other large language models (LLMs) cannot be listed as authors."
  - In Methods: "authors are required to disclose in this section details of how GenAI has been used in the paper (e.g., to generate text, data or graphics or assist in study design or data collection, analysis or interpretation). The use of GenAI for superficial text editing … does not need to be declared."
  - In Acknowledgments: "During the preparation of this manuscript/study, the author(s) used [tool name, version information] for the purposes of [description of use]. The authors have reviewed and edited the output and take full responsibility for the content of this publication."
- MDPI ethics page (https://www.mdpi.com/ethics, "Artificial Intelligence" section) is **stricter**:
  - "Authors are expected to declare all use of AI tools* (generative and others) during the conduct and reporting of the research."
  - "Any AI tools that were used must be declared in the cover letter on submission."
  - The Acknowledgments statement should include "The prompts used were [include the prompts that were given to the AI tool]".
  - Unacceptable uses: "To generate, alter, or manipulate research data, results, or images in a way that could misrepresent the underlying research."
  - Authors are "strongly encouraged to maintain a record of the provenance of their manuscripts", including "Time-stamped previous versions of the manuscript … preferably in a third-party repository, such as the Open Science Framework."

**Preprint policy [FACT]** (instructions page): "Energies accepts submissions that have previously been made available as preprints provided that they have not undergone peer review." MDPI operates Preprints.org. Caveat (fact): the MDPI template itself "cannot be used for posting online on preprint servers".

**Conference papers [FACT]:** "Expanded and high-quality conference papers can be considered as articles" if they are expanded to full article size, the original is cited, and the changes are stated in the cover letter.

---

## 6. Indexing and ranking

| Metric | Value | Source and how read |
|---|---|---|
| Impact Factor | **3.9, "2025 Impact Factor"**, "(Journal Citation Reports - Clarivate, 2026)" | MDPI journal flyer https://mdpi-res.com/journals/7/flyer.pdf (dated "July 2026"). The value 3.9 also appears on https://www.mdpi.com/journal/energies (header and payload `impactFactor: "3.9"`). As reported by MDPI. |
| CiteScore | **8.3** (the year is not stated on the MDPI page; it links to https://www.scopus.com/sourceid/62932) | Journal home header and payload `citeScore: "8.3"`. As reported by MDPI. |
| Scopus CiteScore quartile | Visible text: "Journal Rank: CiteScore - Q1 (Control and Optimization)." Page payload field `citeScoreCategoryRank`: **"Q1 (Control and Optimization \| Engineering (miscellaneous) \| Electrical and Electronic Engineering \| Energy Engineering and Power Technology)"** | https://www.mdpi.com/journal/energies (text + embedded data); flyer repeats the "Control and Optimization" line. As reported by MDPI, CiteScore year unstated. |
| JCR (Web of Science) quartile | **"Highest JCR: Q3"** (payload `quartileRanking: "Q3"` for ISSN 1996-1073) | MDPI journal list https://www.mdpi.com/about/journals (column headers: "IF, CiteScore, Highest JCR, Launched, Articles"). As reported by MDPI. The JCR category name is not shown. |
| SJR (SCImago) quartile | **Not verified.** www.scimagojr.com refuses automated requests (HTTP 403, per brief; I did not re-test). | n/a |
| Indexing | "indexed within Scopus, SCIE (Web of Science), Ei Compendex, RePEc, Inspec, CAPlus / SciFinder, and other databases"; Indexing page also lists DOAJ, Current Contents – Engineering, Computing & Technology, among others | https://www.mdpi.com/journal/energies and https://www.mdpi.com/journal/energies/indexing |
| Speed | "first decision … approximately 16.7 days after submission; acceptance to publication … 3.5 days (median values for papers published in this journal in the first half of 2026)" | Journal home |
| Volume | Total articles 66,161 (journal home payload) / 66,179 (journal list); OpenAlex counts: 6,744 works in 2025, 5,877 in 2026 to date | MDPI pages; OpenAlex source S198098182 (https://api.openalex.org/sources/issn:1996-1073) |
| OpenAlex source record | 2-yr mean citedness 6.1; h-index 268; is_in_doaj true; APC 2600 CHF | OpenAlex source record. OpenAlex does not provide quartiles. |

### 6.1 Is "Q1" realistic for Energies? [ANALYSIS, with the facts above]

- **Scopus/CiteScore: yes, as reported by MDPI.** MDPI's own page claims CiteScore Q1 in "Control and Optimization". The embedded data also lists Q1 in Engineering (miscellaneous), Electrical and Electronic Engineering, and Energy Engineering and Power Technology. I could not open Scopus to confirm the categories or the CiteScore year, so this rests on MDPI's self-report.
- **Web of Science / JCR: no.** MDPI's own journal list reports Energies' *highest* JCR quartile as **Q3**. Any requirement of "Q1 in JCR/WoS" or "Q1 by Impact Factor" is **not met** by Energies, by the publisher's own statement.
- **SJR: unknown.** SJR quartiles were not checked (site blocked). No SJR quartile should be claimed until a human checks scimagojr.com manually.
- **Recommendation for the orchestrator:** if the project's goal is defined as "a Q1 journal", define it as "Scopus CiteScore Q1 (Control and Optimization), as reported by MDPI" and record that JCR is Q3. Also note that CiteScore quartiles are recalculated every year and can change before the July 2027 deadline or the publication date.

---

## 7. Competitive landscape inside Energies

Method:
- Searched OpenAlex (`/works?search=…&filter=primary_location.source.id:S198098182,from_publication_date:2023-01-01`) with 16 queries: grid-forming RL, virtual inertia DRL, VSG adaptive NN, DRL LFC, RL voltage control, continual learning, online learning/catastrophic forgetting, digital twin control, self-healing/restoration RL, PINN dynamics, meta-learning control, safe RL inverter, inertia estimation ML, continual RL non-stationary, HIL RL, transfer learning frequency control.
- Every DOI below was then fetched from `https://api.crossref.org/works/<DOI>` and its title matched to the OpenAlex title. Three were also checked at `https://doi.org/<DOI>`, which redirected to mdpi.com/1996-1073/….

| # | Title | Authors | Year | DOI | Verified | Relevance (one line) |
|---|---|---|---|---|---|---|
| 1 | Data-Driven Fault Ride-Through Operation of Distributed Grid-Forming Inverters Using Multi-Agent Reinforcement Learning | Chand, Ali, Ali, Cirrincione, Hredzak | 2026 | 10.3390/en19174228 | VERIFIED (Crossref title match; doi.org→mdpi 19/17/4228) | MARL on grid-forming inverters under faults; the closest prior art for topic 12 + 2 |
| 2 | Hybrid Adaptive Learning-Based Control for Grid-Forming Inverters: Real-Time Adaptive Voltage Regulation, Multi-Level Disturbance Rejection, and Lyapunov-Based Stability | Akwasi, Chen, Liu, Duku | 2025 | 10.3390/en18164296 | VERIFIED (Crossref) | Adaptive learning + Lyapunov stability for GFM; sets the bar for "learning + stability guarantee" claims |
| 3 | Multi-Objective Reinforcement Learning for Virtual Impedance Scheduling in Grid-Forming Power Converters Under Nonlinear and Transient Loads | Ma, Peng, Qin, Xu | 2025 | 10.3390/en18246621 | VERIFIED (Crossref) | RL tuning a GFM control parameter online |
| 4 | A Novel Reinforcement Learning Algorithm-Based Control Strategy for Grid-Configured Inverters | Yang, Wang | 2025 | 10.3390/en18030597 | VERIFIED (Crossref) | RL control for grid-configured inverters |
| 5 | Adaptive Control of VSG Inertia Damping Based on MADDPG | Zhang, Zhang, He, Shen, Liu | 2024 | 10.3390/en17246421 | VERIFIED (Crossref; doi.org→mdpi 17/24/6421) | Multi-agent DRL tuning VSG inertia and damping; direct prior art for topic 7 |
| 6 | Deep and Reinforcement Learning in Virtual Synchronous Generator: A Comprehensive Review | Ding, Cao | 2024 | 10.3390/en17112620 | VERIFIED (Crossref) | Review of DL/RL for VSG; maps what is already done |
| 7 | Review of Deep Reinforcement Learning and Its Application in Modern Renewable Power System Control | Li, Lin, Yu, Du, Li, Fu | 2023 | 10.3390/en16104143 | VERIFIED (Crossref) | Broad DRL-for-control review (OpenAlex cites 96) |
| 8 | Reinforcement Learning Model-Based and Model-Free Paradigms for Optimal Control Problems in Power Systems: Comprehensive Review and Future Directions | Ginzburg-Ganz, Segev, Balabanov, et al. (10 authors) | 2024 | 10.3390/en17215307 | VERIFIED (Crossref, on retry) | Taxonomy of model-based vs model-free RL in power systems |
| 9 | Coordinated Volt/VAR Control in Distribution Networks Considering Demand Response via Safe Deep Reinforcement Learning | Hua, Peng, Liu, Lin, Fan, Li | 2025 | 10.3390/en18020333 | VERIFIED (Crossref) | Safe DRL (topic 2/4) for voltage control |
| 10 | Physics-Regularized and Safety-Enhanced Bi-GAT Reinforcement Learning Framework for Voltage Control | Qin, Zhong, Wang, Zhang, Wang | 2026 | 10.3390/en19041036 | VERIFIED (Crossref) | Physics-regularized + safe RL (topics 3, 4) |
| 11 | XRL-LLM: Explainable Reinforcement Learning Framework for Voltage Control | Jadhav, Sevak, Bui | 2026 | 10.3390/en19071789 | VERIFIED (Crossref) | Explainable RL (topic 4) |
| 12 | Physics-Informed Neural Networks in Grid-Connected Inverters: A Review | Al Mahdouri, Al-Abri, Yousef, Al-Naimi, Obeid (all SQU per OpenAlex) | 2025 | 10.3390/en18205441 | VERIFIED (Crossref; doi.org→mdpi 18/20/5441) | PINNs for inverters (topic 3); same institution as the GE |
| 13 | A Residual Physics-Informed Neural Network Approach for Identifying Dynamic Parameters in Swing Equation-Based Power Systems | Zeng, Li, Dai, et al. (8 authors) | 2025 | 10.3390/en18112888 | VERIFIED (Crossref) | PINN inertia/damping identification (topic 7 "inertia estimation") |
| 14 | Computational-Intelligence-Based Optimization of Missing Inertia in Low-Inertia Power Systems Using Real-Time Digital Simulation | Escobar, Betancur, Lara-Vargas, et al. (10 authors) | 2026 | 10.3390/en19235859 | VERIFIED (Crossref) | Inertia + real-time digital simulation; shows the real-time validation level being published |
| 15 | Real-Time Microgrid Energy Scheduling Using Meta-Reinforcement Learning | Shen, Shen, Chen | 2024 | 10.3390/en17102367 | VERIFIED (Crossref) | Meta-RL (keyword 5) for fast adaptation |
| 16 | AI-Powered Digital Twin Co-Simulation Framework for Climate-Adaptive Renewable Energy Grids | Addo, Kabeya, Ojo | 2025 | 10.3390/en18215593 | VERIFIED (Crossref) | AI + digital-twin co-simulation (topic 5) |
| 17 | Leveraging the Synergy of Digital Twins and Artificial Intelligence for Sustainable Power Grids: A Scoping Review | Ranawaka, Alahakoon, Sun, Hewapathirana | 2024 | 10.3390/en17215342 | VERIFIED (Crossref) | DT + AI review (topic 5) |
| 18 | Towards an Efficient Self-Healing Strategy for Smart Grids | Khediri, Boughougal, Bendjenna, Roose, Alkhrijah | 2026 | 10.3390/en19133087 | VERIFIED (Crossref) | Self-healing (topic 6) |
| 19 | Degradation-Aware Deep Reinforcement Learning for Battery Energy Storage Dispatch in Industrial Microgrids and Its Real-Time Deployment Validation | Zhang, He, Ma, Huang, E | 2026 | 10.3390/en19204997 | VERIFIED (Crossref) | DRL with real-time deployment validation (topics 8, 14) |
| 20 | A Systematic Review of Grid-Forming Control Techniques for Modern Power Systems and Microgrids | Arévalo, Ramos, Rocha | 2025 | 10.3390/en18143888 | VERIFIED (Crossref, on retry) | GFM control review; conventional baselines |

Observations [ANALYSIS]:
- RL/DRL applied to VSG, GFM inverters, voltage control and frequency control is **already well represented in Energies (2023–2026)**. "RL tunes VSG inertia/damping" on its own is not novel (see #5, #6, #3, #4).
- The queries "continual learning power system", "online learning catastrophic forgetting grid" and "continual reinforcement learning non-stationary power" returned **no Energies paper that applies continual or lifelong learning to grid control**. Results were off-topic (load forecasting, data-centre CL, reviews). This suggests an under-served niche, but it rests on OpenAlex relevance search and is **not proof of absence**. A broader literature check is needed (Agent responsible for Deliverable 5).
- Explicit physics regularization, safety layers and explainability are now appearing in Energies RL papers (#10, #11, #9). A new paper is expected to address at least one of these.
- Real-time/RTDS/deployment validation appears in recent Energies papers (#14, #19). This raises the evidence bar for simulation-only work.
- OpenAlex hit counts (e.g., n=1,417 for "deep reinforcement learning load frequency control") come from fuzzy full-text relevance search and overstate the truly on-topic papers. They are not used as evidence.

### 7.1 Other open Energies Special Issues with overlapping scope [FACT]

Read on 2026-12-16 from https://www.mdpi.com/journal/energies/special_issues?q=<query>&status=open (pages 1–2 per query). Article counts and views are as listed there.

| SI title | Slug (https://www.mdpi.com/journal/energies/special_issues/<slug>) | Guest Editor(s) | Deadline | Articles / views |
|---|---|---|---|---|
| Stability and Control of Grid-Forming Devices in Modern Power Systems | NI9F53WYC4 | Dr. Yunhui Huang, Dr. Wanning Zheng | 30 Jan 2027 | 0 / 248 |
| Grid-Forming Converters in Renewable-Based Microgrids | 31ZG471BFK | Dr. Li Sun | 10 Jun 2027 | 1 / 948 |
| Grid-Following and Grid-Forming | B5T0K920MA | Prof. Dr. Ying Zhu | 5 Jan 2027 | 2 / 1,632 |
| Simulation, Stability, and Control in Inverter-Dominated Power Grids | 9ZMV0C4I40 | Dr. Tong Liu | 10 Jun 2027 | 4 / 3,860 |
| Planning and Operation of Converter-Dominated Power System | AG5A214N03 | Prof. Dr. Minxiao Han | 25 Jan 2027 | 4 / 1,670 |
| Artificial Intelligence and Advanced Algorithms for Power Electronics and Converter-Dominated Power Systems | B3084T8049 | Prof. Dr. Iwona Grobelna, Prof. Dr. Frede Blaabjerg, Dr. Ning Wang | 25 Jun 2027 | 0 / 70 |
| Artificial Intelligence-Enabled Power Electronics and Intelligent Power Systems | 57N713NZSR | Prof. Dr. Isabel Jesus | 31 Oct 2027 | 0 / 105 |
| Advances in Machine Learning Applications in Stability Analysis and Optimal Operation of Power Systems | RN34ZR9HZE | Dr. Wanjun Huang, Prof. Dr. Lipeng Zhu | 25 Mar 2027 | 7 / 7,594 |
| Artificial Intelligence in Modern Power and Energy Systems | Z8TXJU7YTV | Dr. Amedeo Buonanno, Dr. Salvatore Fabozzi, Dr. Maria Valenti, Prof. Dr. Giorgio Graditi | 25 Jan 2027 | 4 / 3,936 |
| Applications of Optimization and Artificial Intelligence in Power Grids | 3Y4NS08540 | Dr. Guolong Liu, Prof. Dr. Gaoqi Liang | 10 May 2027 | 3 / 1,889 |
| Artificial Intelligence for Smart Grids and Sustainable Energy Systems | U1X8N2OVA4 | Dr. Linfei Yin | 31 Jan 2027 | 2 / 1,461 |
| Artificial Intelligence and Machine Learning Applications in Electric Power and Energy Systems | 104HO9EQ50 | Prof. Dr. Jun Liu, Dr. Xiaoming Liu | 25 Dec 2026 | 5 / 4,003 |
| Application of Machine Learning in Modern Power Systems | B974OL9AX2 | Dr. Mohamed Sadok Massaoudi | 10 Mar 2027 | 2 / 2,077 |
| Transforming Power Systems and Smart Grids with Deep Learning—2nd Edition | CD916K4QQ5 | Dr. Gajendra Singh Chawda | 25 Mar 2027 | 2 / 1,193 |
| Deep Learning for Renewable Energy and Intelligent Power Systems | 4STYG09MOR | Prof. Dr. Atef Abdrabou, Dr. Addy Wahyudie | 5 May 2027 | 0 / 110 |
| Power Systems: Stability Analysis and Control | 2EGCEJMG1C | Dr. Jianyu Zhou | 5 Jan 2027 | 10 / 6,316 |
| Resilient Microgrids: Strategies and Technologies for Power System Restoration and Recovery | B7338A2D86 | Prof. Dr. Mo-Yuen Chow, Dr. Shichao Liu | 15 Apr 2027 | 1 / 1,054 |
| Resilience and Evolution of Power Distribution Networks | 58J38123PM | Dr. Mohammed Wadi | 20 Apr 2027 | 0 / 165 |
| Cyber-Physical Protection and Resilience for Critical Energy Infrastructure | TQY3YI2Q76 | Dr. Fengling Han, Dr. Yanmin Wang | 31 Mar 2027 | 2 / 1,349 |
| Advanced Control and Coordinated Optimization of Distributed Power Systems | X2DU901E8I | Dr. Guanguan Zhang, Prof. Dr. Cheng Fu | 25 Dec 2026 | 5 / 4,666 |

Note: entries with no article count in the listing are shown as 0 articles.

[ANALYSIS]
- The target SI is the one in this set that **names all of the following together**: AI, grid-forming, resilience, coordinated energy management, digital twins, and HIL validation. Its deadline (15 Jul 2027) is later than most overlapping SIs.
- With 0 papers and 25 views, it is at an early stage. Visibility benefits are uncertain, but a submission is not competing against many already-accepted papers in the SI.
- Backup SIs if scope fit is questioned:
  - "Artificial Intelligence-Enabled Power Electronics and Intelligent Power Systems" (deadline 31 Oct 2027).
  - "Artificial Intelligence and Advanced Algorithms for Power Electronics and Converter-Dominated Power Systems" (deadline 25 Jun 2027).

---

## 8. Competitive and out-of-scope contribution types [ANALYSIS]

### 8.1 Likely competitive

Evidence base: §2–§7.
1. **AI control/estimation that acts on converter dynamics.** Scope: grid-forming / VSG / virtual inertia / frequency-voltage stability (cluster C1). This must be **coupled** to an AI method that addresses a named open challenge: trustworthiness, safety, adaptation under changing conditions, or computational efficiency (clusters C2/C3). This is where the SI title, the topic list (7, 12, 13, 2, 4) and the GE's interests (VSG, inverter-based resource control, MARL, stability and resilience) overlap most.
2. **Adaptation to non-stationary operating conditions.** Examples: changing inertia, renewable share, topology after faults, extreme events. Evidence should show quantified gains over (a) a conventional controller (fixed VSG/droop, PI, fuzzy-PID), and (b) a standard learning baseline (e.g., fixed-policy DRL, or DRL with fine-tuning). The keyword "transfer learning and meta learning" and the observed thinness of continual-learning work in Energies (§7, a hypothesis pending Deliverable 5) make this a plausible gap.
3. **Explicit evaluation along the call's five measurable axes.** Stability (nadir, RoCoF, settling, damping ratio), resilience (recovery time, energy-not-served, performance after N-1/fault), operational security (constraint violations), computational efficiency (training cost, inference latency), and energy-management performance where relevant.
4. **Real-time feasibility evidence.** Feasible in this project's environment: inference timing on CPU, a software-in-the-loop or digital-twin co-simulation loop, and fixed-step simulation at controller sampling rates. Not feasible here: physical HIL. This gap should be stated honestly as a limitation.
5. **Reproducibility package.** Open code (GitHub/Zenodo), standard test systems, full parameter tables, multiple seeds. This meets MDPI's code/data policy and the about-page reproducibility clause.

### 8.2 Likely desk-rejected or judged weak/out of scope

- **Pure ML papers with only token grid relevance.** An example is a new sequence model or optimizer benchmarked only on generic or ML datasets, with power-system data as a minor case. This conflicts with "the integration of AI with physical power system dynamics". [ANALYSIS]
- **A direct transfer of a language-model architecture (e.g., the reference paper's HOPE/Titans) to a grid task without a power-engineering problem statement.** Relevant for this project. Such a paper would fail the "bridges theoretical AI advancements and practical power engineering" test and risks integrity concerns if the novelty is superficial. [ANALYSIS]
- **Forecasting-only or offline-optimization-only papers.** These are formally in scope via keyword 6 but are explicitly de-emphasized ("Beyond traditional forecasting and optimization applications"). They would be weak in this SI. [ANALYSIS]
- **Building-energy, thermal or HVAC control** without grid-support functions. These are better suited to other SIs. [ANALYSIS]
- **Incremental "RL tunes VSG parameters" papers** without a new angle (prior art #3–#6). These are likely judged non-novel in review rather than desk-rejected. [ANALYSIS]
- **Narrative reviews without a declared search strategy.** MDPI's ethics page states that for reviews "authors are expected to define the question …, the search strategy, and the criteria used for selecting the included articles". [FACT]

---

## 9. Submission requirements checklist (for later phases)

Sources: https://www.mdpi.com/journal/energies/instructions, https://www.mdpi.com/ethics, https://www.mdpi.com/authors/latex.

**Formatting**
- [ ] MDPI LaTeX template (ACS citation style package; `template.tex` + `Definitions/`) or Energies Word template. LaTeX goes in one ZIP with all sources and images; total size 120 MB or less.
- [ ] Do not post the MDPI-template-formatted version on a preprint server. Use a neutral format for any preprint.
- [ ] Figures at 600 dpi or higher (PNG/JPEG/TIFF), RGB, English-only text, decimal points, no editable parts. Tables as real tables, font 8 pt or larger.
- [ ] Equations editable, not images. SI units. Acronyms defined at first use in the abstract, the main text and the first figure/table.
- [ ] References numbered in order of appearance, in square brackets before punctuation, ACS style, with DOIs (encouraged). Every reference verified per the brief's integrity rules.

**Front matter**
- [ ] Concise, specific title with no running title.
- [ ] Full author names; affiliations with full address; corresponding author marked. Note that all author emails are displayed.
- [ ] Abstract of about 200 words maximum: one paragraph with implicit Background/Methods/Results/Conclusion, and no claims beyond the main text.
- [ ] 3–10 keywords, ideally aligned with the SI keywords (§2.2).

**Body**
- [ ] Introduction, Materials and Methods, Results, Discussion, Conclusions (optional).
- [ ] Methods: software names and versions, code availability, all run parameters, and GenAI-use disclosure if GenAI was used for anything beyond superficial editing.

**Back matter (in this order)**
- [ ] Supplementary Materials (if any: "Figure S1: title…")
- [ ] Author Contributions (CRediT)
- [ ] Funding ("This research received no external funding" or funder + grant)
- [ ] Data Availability Statement (mandatory; use an MDPI template sentence with repository DOI/URL)
- [ ] Acknowledgments, including the GenAI statement with tool name/version, purpose, **and prompts** (the ethics-page version)
- [ ] Conflicts of Interest ("The authors declare no conflicts of interest.")
- [ ] References
- [ ] Optional: graphical abstract (≥560×1100 px, not a copy of a body figure), video abstract, author biography (300–1500 characters, SciProfiles)

**Submission package**
- [ ] Cover letter with both mandatory statements, a scope-fit explanation naming the SI, any prior MDPI submission ID, and **declaration of all AI tools used** (ethics page).
- [ ] Three suggested reviewers: no co-publication with the authors in the last 3 years, different institutions. Exclusions entered in the system, not in the letter.
- [ ] Select the SI on the submission form (special_issue_id 299659) before 15 July 2027.
- [ ] Optional: send a title + ~250-word abstract to the Editorial Office for pre-assessment.
- [ ] Code and data deposited publicly (GitHub + archival DOI recommended); large data (>250 MB) in an external repository.
- [ ] Keep time-stamped manuscript versions (e.g., OSF) for provenance, as the MDPI ethics page recommends.
- [ ] Budget: APC 2600 CHF (extensive English editing not included).

---

## Issues identified

1. **The Q1 goal conflicts with JCR.** MDPI itself reports Energies' highest JCR quartile as **Q3**. "Q1" holds only for Scopus CiteScore categories (per MDPI). Any project claim of a "Q1 journal" must name the index and category. SJR is unverified.
2. **Inconsistent MDPI GenAI-disclosure rules.** The Energies instructions page gives an Acknowledgments template without prompts. The MDPI ethics page requires disclosure in the cover letter and in Acknowledgments **including the prompts**. Recommendation: follow the stricter ethics-page version. This matters because this project is produced with AI agents; the disclosure must be planned now, not at submission.
3. **Abstract length differs.** The SI's pre-assessment abstract is "about 250 words"; the manuscript abstract is "about 200 words maximum". These are different artifacts and should not be confused.
4. **Validation gap.** The call favours experimental/HIL/real-world evidence. The project environment (cloud CPU plus a user RTX 5080 workstation) has no HIL or RTDS. Recent Energies competitors report real-time validation (#14, #19). A simulation-plus-digital-twin/SIL design with timing evidence is the realistic ceiling, and the limitation must be stated openly.
5. **Prior-art density.** DRL/MARL for VSG/GFM inertia, damping and impedance tuning is already published in Energies (2024–2026). Novelty cannot rest on applying RL to VSG.
6. **CiteScore year not stated** on the MDPI page, so the CiteScore value and quartile cannot be dated precisely.

## Open questions

1. What exactly is the project's "Q1" requirement: Scopus CiteScore, SJR, or JCR? This decides whether Energies satisfies it.
2. Can a non-anonymous pre-assessment abstract be sent to the Editorial Office before full submission? This is allowed by the SI page but is a user decision.
3. Will the user's institution/funding cover the 2600 CHF APC, or are institutional IOAP discounts available? Not checked.
4. Is any physical HIL/RTDS or OPAL-RT access available to the user? This would materially strengthen fit with topic 14.
5. Which authors and affiliations will appear? This affects reviewer suggestions (3-year co-authorship rule) and conflict-of-interest checks with the GE.

## What I could not do

- **SCImago (SJR quartile):** not accessed. The brief states www.scimagojr.com returns HTTP 403 to automation; I did not re-test, following the instruction not to probe blocked hosts.
- **Scopus source page** (https://www.scopus.com/sourceid/62932) and **Clarivate JCR:** not accessed (hosts not on the allowed list). CiteScore categories and the JCR Q3 category name therefore rest on MDPI's self-report.
- **GE's previous Special Issues / editorial roles:** the Energies SI search by name ("Ahshan") returned no results, because the search appears to cover titles. I could not enumerate his other MDPI editorial roles.
- **Empirical page/word-length norms** for Energies papers in this area were not measured. No minimum length is stated by MDPI.
- **Completeness of the competitive landscape:** based on OpenAlex relevance search limited to Energies since 2023. It is not a systematic review. Other venues (IEEE TPWRS/TSG, Applied Energy) were out of scope for this deliverable.
- The OpenAlex author profile for the GE may contain mis-attributed works. Only the 14 works listed in §4.2 were cross-checked at Crossref.

## Sources consulted

**MDPI pages** (all fetched 2026-12-16 via curl; status VERIFIED = content read directly):

| Source | URL | Status |
|---|---|---|
| SI page (input capture + payload) | https://www.mdpi.com/journal/energies/special_issues/5IZ7K31JVV | VERIFIED (input files) |
| Energies home | https://www.mdpi.com/journal/energies | VERIFIED |
| Aims & Scope | https://www.mdpi.com/journal/energies/about | VERIFIED |
| Instructions for Authors | https://www.mdpi.com/journal/energies/instructions | VERIFIED |
| Section page | https://www.mdpi.com/journal/energies/sections/artificial_intelligence_smart_energy | VERIFIED |
| Indexing & Archiving | https://www.mdpi.com/journal/energies/indexing | VERIFIED |
| APC | https://www.mdpi.com/journal/energies/apc | VERIFIED |
| MDPI journal list ("Highest JCR") | https://www.mdpi.com/about/journals | VERIFIED |
| Energies flyer (2025 IF, JCR 2026) | https://mdpi-res.com/journals/7/flyer.pdf | VERIFIED |
| MDPI ethics (AI policy) | https://www.mdpi.com/ethics | VERIFIED |
| MDPI LaTeX page | https://www.mdpi.com/authors/latex | VERIFIED |
| MDPI article types | https://www.mdpi.com/about/article_types | VERIFIED |
| Energies SI listings | https://www.mdpi.com/journal/energies/special_issues?q=…&status=open | VERIFIED |

**APIs:**

| Source | Query | Status |
|---|---|---|
| OpenAlex author | https://api.openalex.org/authors/orcid:0000-0001-8047-1125 | VERIFIED |
| OpenAlex author works | `/works?filter=author.id:A5048469665,from_publication_date:2022-01-01` | VERIFIED (attribution caveat above) |
| OpenAlex Energies source | https://api.openalex.org/sources/issn:1996-1073 | VERIFIED |
| OpenAlex Energies works searches | 16 queries listed in §7 | VERIFIED (relevance search, not exhaustive) |
| OpenAlex authorships for 10.3390/en18205441 | `/works/doi:10.3390/en18205441` | VERIFIED |
| Crossref | `https://api.crossref.org/works/<DOI>` for all 20 DOIs in §7 and the 14 GE DOIs in §4.2 | VERIFIED (title match; "Ahshan" in author list for GE works) |
| doi.org | 10.3390/en19174228, 10.3390/en17246421, 10.3390/en18205441 (302 → mdpi.com) | VERIFIED |

**Not consulted (blocked or not attempted):** scimagojr.com (403 per brief), scopus.com, Clarivate JCR.

**Local files read:** `docs/PHASE0_BRIEF.md`, `_inputs/special_issue_page.txt`, `_inputs/special_issue_page.html`, and the abstract of `_inputs/nested_learning_neurips2025.txt` (used only for the §8 scope-risk note).
