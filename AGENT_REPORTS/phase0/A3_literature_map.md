# A3 — Initial Literature Map (Phase 0, Deliverable 5)

| Field | Value |
|---|---|
| Agent | AGENT 3 |
| Role | Literature Review and Citation Specialist |
| Date | 2026-12-16 (searches run 2026-12-16; finished 2026-12-17 after an API-limit interruption) |
| Deliverable | 5 — Initial Literature Map |
| Companion file | `AGENT_REPORTS/phase0/A3_literature_map.csv` (machine-readable; one row per entry) |
| Status | **COMPLETE.** Two limits, explained in "What I could not do": Semantic Scholar was only partly usable because of rate limits, and IEEE Xplore and Google Scholar were not searched directly. |

**Target-venue note.** Partway through the task, the coordinator changed the target venue to **IEEE Transactions on Smart Grid (regular paper)**. The Energies Special Issue themes still set the topical scope. The clusters are unchanged, and I added 15 IEEE TSG papers (IDs `T-xx`) as representative works. The map now holds **28 IEEE TSG** papers and **17 IEEE TPWRS** papers.

**Labelling convention.** *[F]* marks an established fact, with its source: a verified record or an abstract I read through OpenAlex. *[A]* marks my own analysis. *[H]* marks a hypothesis. The "Relevance" column in every table is *[A]*. In most cases it is based on the title and the venue record. I read the full abstract only for the novelty-critical items: N-01 to N-04, C5-07, C1-16, C1-17 and N-02.

---

## 0. Method

1. **Discovery.**
   - **OpenAlex** `/works`: I used `title.search` and `title_and_abstract.search` filters with `publication_year` ranges, sorted by citations or by relevance. That came to about 90 queries across the 8 clusters, plus 12 queries limited to IEEE TSG (`primary_location.source.issn:1949-3053`).
   - **OpenAlex citation graph** (`filter=cites:<W-id>`): I scanned every work citing Nested Learning (NL), Titans, Atlas, Miras, TTT-layers and Gated DeltaNet. I then filtered each one's title and abstract with a power-systems keyword regex (details in §10).
   - **arXiv API** `search_query`: 6 fielded queries.
   - **Semantic Scholar** `/paper/search`: 6 queries. Only 3 succeeded; the others hit HTTP 429 even after exponential backoff.
2. **Verification.** I checked every entry against an authoritative record:
   - **Crossref** `/works/<DOI>` for DOIs: 119 entries.
   - **arXiv API** `id_list` for arXiv IDs: 28 entries. For these I also looked up the OpenAlex record `doi:10.48550/arXiv.<id>` to get the published venue.
   - **OpenAlex** for one DataCite DOI that is not in Crossref (N-04).

   An entry counts as VERIFIED only if the record's title matches the expected title (normalised substring match, or difflib ratio > 0.85). The authors, year and venue in this map are **copied from the record**, not from memory.
3. **Raw data.** The JSON and XML returned by every API call are cached in `/tmp/claude-0/s/127954732872/scratchpad/a3/` under `openalex/` (157 files), `crossref/` (119), `arxiv/` (7) and `s2/` (3). The consolidated result is `verification_results.json`. These files are outside the repository, as instructed.

---

## 1. C1 — Nested Learning lineage and follow-ups

**Synthesis.**
- *[F]* NL (C1-01) sits at the end of a line of work that treats sequence-model layers as associative memories trained online. That line runs:
  - fast-weight programmers (C1-13, 1992);
  - the equivalence of linear attention and fast-weight programmers (C1-09, C1-12);
  - delta-rule and gated delta-rule memories (C1-07, C1-08);
  - test-time-training layers (C1-05, C1-06);
  - Titans' surprise-driven neural memory (C1-02), Miras's attentional-bias/retention framework (C1-03) and Atlas (C1-04).
- *[F]* Follow-ups to NL exist, but all are outside power systems:
  - by the same authors (TNT, C1-15) and by a closely related group (Hydra, C1-16, for multivariate time series);
  - a theoretical reading of NL as a clocked neural ODE (C1-18);
  - HOPE-inspired time-series classifiers (C1-19).
- *[F]* C1-20 claims in its title that "TTT with KV binding is secretly linear attention". *[A]* That is a direct tension with the idea that learning at test time adds expressive power beyond linear attention. Any power-systems use of these memories should test against a plain linear-attention or Gated-DeltaNet baseline.
- *[A]* Main open problems for our scope:
  - Every lineage paper is evaluated on language, vision or forecasting benchmarks. None updates a memory *inside a closed control loop*, where those updates change the plant's state distribution.
  - No paper in the lineage gives stability or safety guarantees for test-time weight updates.

| ID | Ref | Title | Venue | Identifier | Relevance (my analysis) |
|---|---|---|---|---|---|
| C1-01 | Behrouz et al. (2025) | Nested Learning: The Illusion of Deep Learning Architectures | arXiv preprint (venue per OpenAlex: neural information processing systems) | arXiv:2512.24695 | Reference paper; defines NL paradigm, CMS multi-frequency memory and HOPE module. |
| C1-02 | Behrouz et al. (2024) | Titans: Learning to Memorize at Test Time | arXiv preprint (venue per OpenAlex: neural information processing systems) | arXiv:2501.00663 | Neural long-term memory updated by surprise-driven gradient steps at inference; direct NL precursor. |
| C1-03 | Behrouz et al. (2025) | It's All Connected: A Journey Through Test-Time Memorization, Attentional Bias, Retention, and Online Optimization | arXiv preprint (venue per OpenAlex: International Conference on Learning Representations) | arXiv:2504.13173 | Miras framework: attentional bias, retention gate, online-optimisation view of sequence models. |
| C1-04 | Behrouz et al. (2025) | ATLAS: Learning to Optimally Memorize the Context at Test Time | arXiv preprint (venue per OpenAlex: International Conference on Machine Learning) | arXiv:2505.23735 | Atlas: context-level (Omega rule) memory optimisation; NL lineage. |
| C1-05 | Sun et al. (2024) | Learning to (Learn at Test Time): RNNs with Expressive Hidden States | arXiv preprint (venue per OpenAlex: International Conference on Machine Learning) | arXiv:2407.04620 | TTT layers: hidden state is a model updated by self-supervised gradient steps. |
| C1-06 | Sun et al. (2019) | Test-Time Training with Self-Supervision for Generalization under Distribution Shifts | arXiv preprint (venue per OpenAlex: International Conference on Machine Learning) | arXiv:1909.13231 | Original test-time training under distribution shift; conceptual root for test-time adaptation. |
| C1-07 | Yang et al. (2024) | Parallelizing Linear Transformers with the Delta Rule over Sequence Length | arXiv preprint (venue per OpenAlex: neural information processing systems) | arXiv:2406.06484 | DeltaNet hardware-efficient training; delta-rule associative memory. |
| C1-08 | Yang et al. (2024) | Gated Delta Networks: Improving Mamba2 with Delta Rule | arXiv preprint (venue per OpenAlex: International Conference on Learning Representations) | arXiv:2412.06464 | Gated DeltaNet: gating + delta rule; strong linear-RNN baseline cited by NL. |
| C1-09 | Schlag et al. (2021) | Linear Transformers Are Secretly Fast Weight Programmers | arXiv preprint (venue per OpenAlex: International Conference on Machine Learning) | arXiv:2102.11174 | Formal equivalence of linear attention and fast weight programmers. |
| C1-10 | Irie et al. (2021) | Going Beyond Linear Transformers with Recurrent Fast Weight Programmers | arXiv preprint (venue per OpenAlex: neural information processing systems) | arXiv:2106.06295 | Recurrent FWPs; NL cites as lineage. |
| C1-11 | Irie et al. (2022) | A Modern Self-Referential Weight Matrix That Learns to Modify Itself | arXiv preprint (venue per OpenAlex: International Conference on Machine Learning) | arXiv:2202.05780 | Self-referential weight matrix; precursor of NL self-modifying modules. |
| C1-12 | Katharopoulos et al. (2020) | Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention | arXiv preprint (venue per OpenAlex: International Conference on Machine Learning) | arXiv:2006.16236 | Linear attention as RNN; foundation of associative-memory view. |
| C1-13 | Schmidhuber (1992) | Learning to Control Fast-Weight Memories: An Alternative to Dynamic Recurrent Networks | Neural Computation | doi:10.1162/neco.1992.4.1.131 | Original fast weight programmer (1992). |
| C1-14 | Wang et al. (2025) | Test-time regression: a unifying framework for designing sequence models with associative memory | arXiv preprint | arXiv:2501.12352 | Unifies sequence models as test-time regression/associative memory. |
| C1-15 | Li et al. (2025) | TNT: Improving Chunkwise Training for Test-Time Memorization | arXiv preprint (venue per OpenAlex: International Conference on Learning Representations) | arXiv:2511.07343 | Follow-up by NL authors: chunkwise training for test-time memorisation models. |
| C1-16 | Meskin et al. (2025) | Hydra: Dual Exponentiated Memory for Multivariate Time Series Analysis | arXiv preprint | arXiv:2511.00989 | Test-time memory module for multivariate time series (cites Titans/Atlas/Miras/NL); closest ML-side work to grid time series. |
| C1-17 | Christou et al. (2024) | Test Time Learning for Time Series Forecasting | arXiv preprint | arXiv:2409.14012 | TTT layers for long-term forecasting incl. Electricity benchmark; forecasting not control. |
| C1-18 | Su et al. (2026) | Nested Learning as a Clocked Neural ODE: Convergence and Sparse Updates | arXiv preprint | arXiv:2612.14959 | Theoretical follow-up to NL (convergence, sparse updates); possible critique/analysis. |
| C1-19 | Balderas et al. (2026) | KairosHope: A Next-Generation Time-Series Foundation Model for Specialized Classification via Dual-Memory Architecture | arXiv preprint | arXiv:2605.18657 | Applies HOPE/dual-memory ideas to time-series classification; NL follow-up outside power. |
| C1-20 | Liu et al. (2026) | Test-Time Training with KV Binding Is Secretly Linear Attention | arXiv preprint (venue per OpenAlex: International Conference on Machine Learning) | arXiv:2602.21204 | Argues TTT-with-KV-binding reduces to linear attention; relevant critique of TTT framing. |
| C1-21 | Irie et al. (2025) | Fast weight programming and linear transformers: from machine learning to neurobiology | arXiv preprint (venue per OpenAlex: Transactions on machine learning research) | arXiv:2508.08435 | Review of FWP from ML to neurobiology; lineage context. |
| C1-22 | Gu et al. (2023) | Mamba: Linear-Time Sequence Modeling with Selective State Spaces | arXiv preprint | arXiv:2312.00752 | Selective SSM baseline; standard long-sequence comparator. |
| N-01 | Marín-Ramírez et al. (2027) | Short-term load forecasting through advanced sequential AI models for grid operators | Energy Conversion and Management: X (Crossref issue date Jan 2027; OpenAlex lists 2026, online-first) | doi:10.1016/j.ecmx.2026.102490 | Uses Titans (neural long-term memory) for STLF; only Titans-in-power work found; forecasting only. |
| N-03 | Aguilar-Ortiz (2026) | Nested Learning for Continual Autonomous Smart City Optimization | Advances in Computational Intelligence and Robotics | doi:10.4018/979-8-3373-9200-4.ch008 | Book chapter using 'nested learning' framing for multi-level smart-city control incl. energy balancing; relation to Behrouz NL unclear. |
| N-04 | Yan (2026) | Dynamic Cable Rating Prediction and Lifetime Estimation | Research Repository (Delft University of Technology) | doi:10.4233/uuid:b7d1feb4-1091-45dc-b0a3-1ef1029785b3 | TU Delft dissertation citing NL (per OpenAlex); cable rating/RUL, not control. |

## 2. C2 — Continual, lifelong and online learning; catastrophic forgetting

**Synthesis.**
- *[F]* The core ideas are well established: regularisation (EWC, C2-01), experience replay (C2-05) and scenario taxonomies (C2-04). Surveys cover the field (C2-02, C2-03), and continual RL has its own review (C2-06). Dohare et al. (C2-07, Nature 2024) show that deep networks lose *plasticity* under long continual training. *[A]* That risk is separate from forgetting and directly relevant to always-on grid controllers.
- *[F]* In power and energy, the continual or online work our searches found falls into three groups:
  - **Forecasting under concept drift**, which is most of it: C2-08/09/10, T-14, T-01 (2026 TSG, continual LLM for EV load).
  - **Transient-stability assessment**: C2-12, C2-13.
  - **Energy scheduling**: C2-15 (2026 TSG), C2-16, C2-17.

  A 2025 *Applied Energy* review covers continual learning (CL) for energy-management systems (C2-11).
- *[A]* Main gap: continual learning for **fast closed-loop control** (frequency, voltage, grid-forming control) did not appear in any of our searches; the title search `continual reinforcement learning energy` returned only 2 hits, both scheduling problems. Evaluation protocols also differ between papers (task-incremental vs. drift-incremental), so the results are hard to compare.
- *[A]* Contradictory signals:
  - Drift-adaptive retraining (C2-08, C2-10) assumes that forgetting old regimes is acceptable.
  - CL for TSA (C2-12, C2-13) treats retaining past regimes as essential.

  Which one is right depends on whether old regimes come back (seasonality, recurring contingencies). Grids clearly have recurring regimes, which argues for memory-based approaches *[H]*.

| ID | Ref | Title | Venue | Identifier | Relevance (my analysis) |
|---|---|---|---|---|---|
| C2-01 | Kirkpatrick et al. (2017) | Overcoming catastrophic forgetting in neural networks | Proceedings of the National Academy of Sciences | doi:10.1073/pnas.1611835114 | EWC; canonical regularisation baseline for forgetting. |
| C2-02 | Parisi et al. (2019) | Continual lifelong learning with neural networks: A review | Neural Networks | doi:10.1016/j.neunet.2019.01.012 | Foundational CL review. |
| C2-03 | Wang et al. (2024) | A Comprehensive Survey of Continual Learning: Theory, Method and Application | IEEE Transactions on Pattern Analysis and Machine Intelligence | doi:10.1109/tpami.2024.3367329 | Recent comprehensive CL survey (theory/method/application). |
| C2-04 | Ven et al. (2022) | Three types of incremental learning | Nature Machine Intelligence | doi:10.1038/s42256-022-00568-3 | CL scenario taxonomy; needed to define evaluation protocol. |
| C2-05 | Rolnick et al. (2018) | Experience Replay for Continual Learning | arXiv preprint (venue per OpenAlex: neural information processing systems) | arXiv:1811.11682 | Replay baseline for continual (RL) learning. |
| C2-06 | Khetarpal et al. (2022) | Towards Continual Reinforcement Learning: A Review and Perspectives | Journal of Artificial Intelligence Research | doi:10.1613/jair.1.13673 | Continual RL review; defines non-stationary RL problem settings. |
| C2-07 | Dohare et al. (2024) | Loss of plasticity in deep continual learning | Nature | doi:10.1038/s41586-024-07711-7 | Shows plasticity loss in long-run deep CL; key risk for always-on grid controllers. |
| C2-08 | Fekri et al. (2021) | Deep learning for load forecasting with smart meter data: Online Adaptive Recurrent Neural Network | Applied Energy | doi:10.1016/j.apenergy.2020.116177 | Online adaptive RNN for smart-meter load forecasting under drift. |
| C2-09 | Jagait et al. (2021) | Load Forecasting Under Concept Drift: Online Ensemble Learning With Recurrent Neural Network and ARIMA | IEEE Access | doi:10.1109/access.2021.3095420 | Online ensemble (RNN+ARIMA) for drifting load. |
| C2-10 | Bayram et al. (2023) | DA-LSTM: A dynamic drift-adaptive learning framework for interval load forecasting with LSTM networks | Engineering Applications of Artificial Intelligence | doi:10.1016/j.engappai.2023.106480 | Drift-adaptive LSTM for interval load forecasting. |
| C2-11 | Sayed et al. (2025) | Continual learning for energy management systems: A review of methods and applications, and a case study | Applied Energy | doi:10.1016/j.apenergy.2025.125458 | Review of CL in energy management with case study; closest survey to project. |
| C2-12 | Li et al. (2021) | An Intelligent Transient Stability Assessment Framework With Continual Learning Ability | IEEE Transactions on Industrial Informatics | doi:10.1109/tii.2021.3064052 | CL for TSA under changing operating conditions. |
| C2-13 | Chen et al. (2025) | A continual learning scheme for data-driven transient stability assessment via clustered memory replay and hierarchical embedding constraint | Electric Power Systems Research | doi:10.1016/j.epsr.2025.111704 | Memory-replay CL for TSA (2025). |
| C2-14 | Chen et al. (2024) | Lifelong learning with deep conditional generative replay for dynamic and adaptive modeling towards net zero emissions target in building energy system | Applied Energy | doi:10.1016/j.apenergy.2023.122189 | Generative-replay lifelong learning for energy system modelling. |
| C2-15 | Pu et al. (2026) | Decision-Focused Continual Learning for Seaport Power--Logistics Scheduling: Generalization Across Varying Tasks | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2026.3705792 | 2026 TSG: continual learning across varying tasks for power-logistics scheduling. |
| C2-16 | Wang et al. (2026) | Adaptive energy scheduling strategy for port logistics systems: A dual-consolidation continual reinforcement learning approach | Applied Energy | doi:10.1016/j.apenergy.2025.127169 | Continual RL for energy scheduling (port logistics). |
| C2-17 | Naug et al. (2022) | Deep reinforcement learning control for non-stationary building energy management | Energy and Buildings | doi:10.1016/j.enbuild.2022.112584 | DRL under non-stationarity with relearning triggers (buildings). |
| C2-18 | Babu et al. (2026) | H-CLAS: A Hybrid Continual Learning Framework for Adaptive Fault Detection and Self-Healing in IoT-Enabled Smart Grids | IoT | doi:10.3390/iot7010012 | Hybrid CL for fault detection and self-healing in IoT smart grids (2026, lower-tier venue). |
| N-02 | Li et al. (2026) | Wind Power Prediction Based on CNN-BiLSTM-AM with Test-Time Training Mechanism | 2026 38th Chinese Control and Decision Conference (CCDC) | doi:10.1109/ccdc69976.2026.11559709 | TTT for wind power forecasting (CCDC 2026). |
| T-01 | Gu et al. (2026) | STDeepSeek: Continual Learning Enhanced Spatiotemporal Large Language Model for Load Forecasting of Electric Vehicle Charging Stations | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2026.3725028 | 2026 TSG: continual-learning-enhanced spatiotemporal LLM for EV load forecasting; CL is reaching TSG but in forecasting. |
| T-14 | Zhang et al. (2023) | Optimal Adaptive Prediction Intervals for Electricity Load Forecasting in Distribution Systems via Reinforcement Learning | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2022.3226423 | RL-adapted prediction intervals under drift. |

## 3. C3 — Deep RL and safe RL for power-system control

**Synthesis.**
- *[F]* DRL and multi-agent RL are well established for:
  - load-frequency control (C3-01, C3-02, C3-03);
  - distribution voltage and Volt/VAR control (C3-04 to C3-07, C3-16, T-02, T-03);
  - microgrid energy management (C3-13).

  Major reviews were published from 2019 to 2025 (C3-08, C3-09, C3-10, C3-11, C3-15).
- *[F]* Safety is handled in several ways: safe or constrained off-policy RL (C3-07), safety sets (C3-14), Lyapunov-structured policies (C3-02) and stability-constrained monotone policies (C3-12). A 2026 TSG paper uses a sequence-model controller (a decision transformer) with a two-stage safety stack (T-10).
- *[A]* Main open problems:
  - Almost all of these controllers are trained offline and then frozen. T-02 is a notable exception: it learns online.
  - Robustness to unseen operating regimes is usually tested only by randomising scenarios within the training distribution.
  - Safety guarantees are generally proved for a fixed policy. Their validity under continued online adaptation is not addressed in the works listed.
- *[A]* Contradictory findings: model-free MARL papers report large gains, while the structure-constrained papers (C3-02, C3-12) show that unconstrained policies can destabilise the system. The "two-timescale" papers (C3-04, T-03) differ on whether the fast loop should be learned at all.

| ID | Ref | Title | Venue | Identifier | Relevance (my analysis) |
|---|---|---|---|---|---|
| C3-01 | Yan et al. (2020) | A Multi-Agent Deep Reinforcement Learning Method for Cooperative Load Frequency Control of a Multi-Area Power System | IEEE Transactions on Power Systems | doi:10.1109/tpwrs.2020.2999890 | Highly cited MADRL LFC baseline. |
| C3-02 | Cui et al. (2023) | Reinforcement Learning for Optimal Primary Frequency Control: A Lyapunov Approach | IEEE Transactions on Power Systems | doi:10.1109/tpwrs.2022.3176525 | RL with Lyapunov-structured policy giving stability guarantees for primary frequency control. |
| C3-03 | Chen et al. (2021) | Model-Free Emergency Frequency Control Based on Reinforcement Learning | IEEE Transactions on Industrial Informatics | doi:10.1109/tii.2020.3001095 | RL emergency frequency control. |
| C3-04 | Yang et al. (2020) | Two-Timescale Voltage Control in Distribution Grids Using Deep Reinforcement Learning | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2019.2951769 | Two-timescale (slow capacitor / fast inverter) DRL voltage control; multi-time-scale precedent. |
| C3-05 | Wang et al. (2021) | Multi-Agent Reinforcement Learning for Active Voltage Control on Power Distribution Networks | arXiv preprint (venue per OpenAlex: neural information processing systems) | arXiv:2110.14300 | NeurIPS MARL benchmark for active voltage control (MAPDN). |
| C3-06 | Cao et al. (2021) | Data-Driven Multi-Agent Deep Reinforcement Learning for Distribution System Decentralized Voltage Control With High Penetration of PVs | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2021.3072251 | MADRL decentralized voltage control. |
| C3-07 | Wang et al. (2020) | Safe Off-Policy Deep Reinforcement Learning Algorithm for Volt-VAR Control in Power Distribution Systems | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2019.2962625 | Constrained/safe off-policy DRL for VVC. |
| C3-08 | Yu et al. (2025) | Safe reinforcement learning for power system control: A review | Renewable and Sustainable Energy Reviews | doi:10.1016/j.rser.2025.116022 | 2025 safe-RL review (RSER). |
| C3-09 | Su et al. (2025) | A Review of Safe Reinforcement Learning Methods for Modern Power Systems | Proceedings of the IEEE | doi:10.1109/jproc.2025.3584656 | 2025 Proc. IEEE safe-RL review. |
| C3-10 | Chen et al. (2022) | Reinforcement Learning for Selective Key Applications in Power Systems: Recent Advances and Future Challenges | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2022.3154718 | Authoritative RL-in-power review (frequency, voltage, EMS) incl. open challenges. |
| C3-11 | Glavic (2019) | (Deep) Reinforcement learning for electric power system control and related problems: A short review and perspectives | Annual Reviews in Control | doi:10.1016/j.arcontrol.2019.09.008 | Early review of DRL for power control. |
| C3-12 | Feng et al. (2024) | Stability Constrained Reinforcement Learning for Decentralized Real-Time Voltage Control | IEEE Transactions on Control of Network Systems | doi:10.1109/tcns.2023.3338240 | Stability-constrained RL with monotone policy structure. |
| C3-13 | Du et al. (2020) | Intelligent Multi-Microgrid Energy Management Based on Deep Neural Network and Model-Free Reinforcement Learning | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2019.2930299 | Model-free RL multi-microgrid EMS. |
| C3-14 | Tabas et al. (2022) | Computationally Efficient Safe Reinforcement Learning for Power Systems | 2022 American Control Conference (ACC) | doi:10.23919/acc53348.2022.9867652 | Safety via robust-invariant sets; efficient safe RL. |
| C3-15 | Cao et al. (2020) | Reinforcement Learning and Its Applications in Modern Power and Energy Systems: A Review | Journal of Modern Power Systems and Clean Energy | doi:10.35833/mpce.2020.000552 | Highly cited RL-in-power review (MPCE). |
| C3-16 | Hu et al. (2022) | Multi-Agent Deep Reinforcement Learning for Voltage Control With Coordinated Active and Reactive Power Optimization | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2022.3185975 | MADRL voltage control with P/Q coordination. |
| T-02 | Liu et al. (2021) | Online Multi-Agent Reinforcement Learning for Decentralized Inverter-Based Volt-VAR Control | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2021.3060027 | Online MARL for inverter VVC (keeps learning in operation). |
| T-03 | Sun et al. (2021) | Two-Stage Volt/Var Control in Active Distribution Networks With Multi-Agent Deep Reinforcement Learning Method | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2021.3052998 | Two-stage (two time-scale) MADRL VVC. |
| T-10 | Shamseldein (2026) | Generative Autonomous Grid Control: Integrating Decision Transformers With a Two-Stage Safety Stack | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2026.3714568 | 2026 TSG: decision transformers + two-stage safety stack for grid control (sequence-model controller). |

## 4. C4 — Grid-forming inverters, VSG, virtual/synthetic inertia (learning-based and adaptive)

**Synthesis.**
- *[F]* Grid-forming (GFM) control is established as essential for low-inertia grids:
  - foundational papers: C4-01, C4-02;
  - reviews: C4-03, C4-04, C4-05, C4-18.

  Inertia estimation is a mature subfield (C4-09, C4-10, T-05).
- *[F]* Adaptive inertia and damping in virtual synchronous generators (VSGs) are mostly **rule-based** (C4-07, C4-08). Learning-based variants include:
  - DRL tuning of VSG parameters (C4-11), with an *Energies* review of DL/RL in VSGs (C4-15);
  - DRL inertia synthesis (C4-12);
  - safe RL for GFM frequency regulation (C4-13);
  - brain-emotional-learning GFM control (C4-14);
  - adaptive dynamic programming (ADP) for VSG control (T-06);
  - two 2026 papers: robust DRL to close the sim-to-real gap for VSGs (C4-16), and adaptive optimal PI control for GFM inverters via *Lyapunov-constrained learning* with provable multi-time-scale stability (C4-17, per its title). C4-17 is the closest *learned, multi-time-scale* GFM work in this map.
- *[A]* Open problems:
  - Learned GFM controllers rarely include current limiting or fault-ride-through behaviour (C4-19 reviews current limiting for conventional GFM). That matters for resilience.
  - Adaptation is usually a single-timescale parameter schedule. Among the works listed, only C4-17 gives multi-time-scale stability proofs for a learned adaptive GFM controller. Its scope (PI gains, from the title) is narrower than memory-based adaptation of inertia, damping or droop, but it must be read in full and positioned against before any multi-time-scale GFM novelty claim.
- *[A]* Contradiction: C4-02 argues that the GFM/GFL role should depend on grid strength. Most learning-based GFM papers assume a fixed role and a fixed grid strength during training.

| ID | Ref | Title | Venue | Identifier | Relevance (my analysis) |
|---|---|---|---|---|---|
| C4-01 | Lasseter et al. (2020) | Grid-Forming Inverters: A Critical Asset for the Power Grid | IEEE Journal of Emerging and Selected Topics in Power Electronics | doi:10.1109/jestpe.2019.2959271 | Foundational GFM paper. |
| C4-02 | Li et al. (2022) | Revisiting Grid-Forming and Grid-Following Inverters: A Duality Theory | IEEE Transactions on Power Systems | doi:10.1109/tpwrs.2022.3151851 | GFM/GFL duality; stability under weak/strong grids. |
| C4-03 | Dörfler et al. (2023) | Control of Low-Inertia Power Systems | Annual Review of Control, Robotics, and Autonomous Systems | doi:10.1146/annurev-control-052622-032657 | Authoritative review of low-inertia control (Dörfler & Groß). |
| C4-04 | Milano et al. (2018) | Foundations and Challenges of Low-Inertia Systems (Invited Paper) | 2018 Power Systems Computation Conference (PSCC) | doi:10.23919/pscc.2018.8450880 | Low-inertia challenges overview (PSCC 2018). |
| C4-05 | Rathnayake et al. (2021) | Grid Forming Inverter Modeling, Control, and Applications | IEEE Access | doi:10.1109/access.2021.3104617 | Broad GFM review. |
| C4-06 | Poolla et al. (2019) | Placement and Implementation of Grid-Forming and Grid-Following Virtual Inertia and Fast Frequency Response | IEEE Transactions on Power Systems | doi:10.1109/tpwrs.2019.2892290 | Optimal virtual-inertia placement. |
| C4-07 | Hou et al. (2020) | Improvement of Frequency Regulation in VSG-Based AC Microgrid Via Adaptive Virtual Inertia | IEEE Transactions on Power Electronics | doi:10.1109/tpel.2019.2923734 | Adaptive virtual inertia (rule-based) for VSG. |
| C4-08 | Li et al. (2020) | A Dual-Adaptivity Inertia Control Strategy for Virtual Synchronous Generator | IEEE Transactions on Power Systems | doi:10.1109/tpwrs.2019.2935325 | Adaptive inertia VSG control. |
| C4-09 | Tan et al. (2022) | Power system inertia estimation: Review of methods and the impacts of converter-interfaced generations | International Journal of Electrical Power & Energy Systems | doi:10.1016/j.ijepes.2021.107362 | Inertia-estimation review incl. converter-interfaced generation. |
| C4-10 | Heylen et al. (2021) | Challenges and opportunities of inertia estimation and forecasting in low-inertia power systems | Renewable and Sustainable Energy Reviews | doi:10.1016/j.rser.2021.111176 | Inertia estimation & forecasting in low-inertia systems. |
| C4-11 | Li et al. (2021) | Data-driven Optimal Control Strategy for Virtual Synchronous Generator via Deep Reinforcement Learning Approach | Journal of Modern Power Systems and Clean Energy | doi:10.35833/mpce.2020.000267 | DRL tuning of VSG parameters. |
| C4-12 | Eskandari et al. (2023) | A Deep Reinforcement Learning-Based Intelligent Grid-Forming Inverter for Inertia Synthesis by Impedance Emulation | IEEE Transactions on Power Systems | doi:10.1109/tpwrs.2023.3242469 | DRL GFM inertia synthesis via impedance emulation. |
| C4-13 | Shuai et al. (2024) | Safe Reinforcement Learning for Grid-forming Inverter Based Frequency Regulation with Stability Guarantee | Journal of Modern Power Systems and Clean Energy | doi:10.35833/mpce.2023.000882 | Safe RL for GFM frequency regulation with stability guarantee. |
| C4-14 | Oshnoei et al. (2023) | An Intelligent Synchronous Power Control for Grid-Forming Inverters Based on Brain Emotional Learning | IEEE Transactions on Power Electronics | doi:10.1109/tpel.2023.3300699 | Learning-based (BEL) adaptive GFM control. |
| C4-15 | Ding et al. (2024) | Deep and Reinforcement Learning in Virtual Synchronous Generator: A Comprehensive Review | Energies | doi:10.3390/en17112620 | Energies review of DL/RL in VSG (same journal as target). |
| C4-16 | Zeng et al. (2026) | Bridge the Sim-to-Real Gap in Virtual Synchronous Generator-Based Frequency Control With Robust Deep Reinforcement Learning | IEEE Transactions on Power Systems | doi:10.1109/tpwrs.2026.3658809 | 2026 TPWRS robust DRL for VSG sim-to-real. |
| C4-17 | Alduaij et al. (2026) | Adaptive Optimal PI Control for Grid-Forming Inverters With Provable Multitime-Scale Stability via Lyapunov-Constrained Learning | IEEE Transactions on Control Systems Technology | doi:10.1109/tcst.2026.3692709 | 2026 Lyapunov-constrained *learning* of adaptive PI for GFM with provable multi-time-scale stability; closest learned multi-time-scale GFM prior work (title-level reading). |
| C4-18 | He et al. (2024) | Analysis and Control of Frequency Stability in Low-Inertia Power Systems: A Review | IEEE/CAA Journal of Automatica Sinica | doi:10.1109/jas.2024.125013 | 2024 low-inertia frequency stability review. |
| C4-19 | Fan et al. (2022) | A Review of Current-Limiting Control of Grid-Forming Inverters Under Symmetrical Disturbances | IEEE Open Journal of Power Electronics | doi:10.1109/ojpel.2022.3227507 | GFM current limiting under faults; resilience constraint for any learned GFM controller. |
| T-04 | Hu et al. (2022) | Grid-Forming Inverter Enabled Virtual Power Plants With Inertia Support Capability | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2022.3141414 | GFM-based VPP providing inertia support. |
| T-05 | Su et al. (2021) | An Adaptive PV Frequency Control Strategy Based on Real-Time Inertia Estimation | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2020.3045626 | Inertia-estimation-driven adaptive frequency control (estimation-in-the-loop). |
| T-06 | Zhang et al. (2023) | Optimal Frequency Control for Virtual Synchronous Generator Based AC Microgrids via Adaptive Dynamic Programming | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2022.3196412 | ADP (RL-type) optimal VSG frequency control. |
| T-12 | Chen et al. (2022) | Generalized Multivariable Grid-Forming Control Design for Power Converters | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2022.3161608 | Multivariable GFM control design. |

## 5. C5 — Physics-informed ML, digital twins, HIL validation

**Synthesis.**
- *[F]* Physics-informed neural networks (PINNs) for power dynamics are well reviewed (C5-01, C5-02). Examples include a PINN dynamic simulator (C5-03), Bayesian PINN identification for inverter-dominated systems (C5-04) and physics-aware graph learning (T-15).
- *[F]* Physics-informed DRL exists for voltage control (C5-05). Neural-Lyapunov methods give learned certificates and controllers (C5-08, C5-09).
- *[F]* Digital-twin work runs from online grid analysis (C5-06, CSEE JPES) to edge digital twins for power electronics (C5-13, T-11).
- *[F]* Dogoulis et al. (C5-07 / C5-14) is the **closest test-time-training work in power systems**. They refine AC power-flow surrogates at inference by penalising physics and operational-constraint residuals. They report residual reductions of one to two orders of magnitude on IEEE 14/118/300-bus and PEGASE-1354 (from the abstract). It is an analysis task, not control.
- *[A]* Gaps:
  - Hardware-in-the-loop (HIL) validation of *learned grid controllers* was thin in our searches. The HIL+RL title search returned mainly non-grid work, plus one PHIL interface-control paper (C5-10).
  - PINNs and physics losses are used at training time. Using physics residuals as a self-supervised *test-time* signal for controllers has precedent only in C5-07, and that paper is about surrogates.

| ID | Ref | Title | Venue | Identifier | Relevance (my analysis) |
|---|---|---|---|---|---|
| C5-01 | Huang et al. (2023) | Applications of Physics-Informed Neural Networks in Power Systems - A Review | IEEE Transactions on Power Systems | doi:10.1109/tpwrs.2022.3162473 | PINN-in-power review (TPWRS). |
| C5-02 | Misyris et al. (2020) | Physics-Informed Neural Networks for Power Systems | 2020 IEEE Power & Energy Society General Meeting (PESGM) | doi:10.1109/pesgm41954.2020.9282004 | Seminal PINN for power dynamics. |
| C5-03 | Stiasny et al. (2024) | PINNSim: A simulator for power system dynamics based on Physics-Informed Neural Networks | Electric Power Systems Research | doi:10.1016/j.epsr.2024.110796 | PINN-based dynamic simulator. |
| C5-04 | Stock et al. (2024) | Bayesian Physics-informed Neural Networks for system identification of inverter-dominated power systems | Electric Power Systems Research | doi:10.1016/j.epsr.2024.110860 | Bayesian PINN identification for inverter-dominated systems (inertia/damping). |
| C5-05 | Cao et al. (2024) | Physics-Informed Graphical Representation-Enabled Deep Reinforcement Learning for Robust Distribution System Voltage Control | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2023.3267069 | Physics-informed DRL for voltage control. |
| C5-06 | Zhou et al. (2019) | Digital twin and its application to power grid online analysis | CSEE Journal of Power and Energy Systems | doi:10.17775/cseejpes.2018.01460 | Digital twin for grid online analysis (CSEE JPES). |
| C5-07 | Dogoulis et al. (2026) | Test Time Training for AC Power Flow Surrogates via Physics and Operational Constraint Refinement | 2026 IEEE Power & Energy Society General Meeting (PESGM) | doi:10.1109/pesgm58988.2026.11693144 | PI-TTT: test-time training of power-flow surrogates; closest TTT-in-power prior work (analysis not control). |
| C5-08 | Zhao et al. (2022) | Neural Lyapunov Control for Power System Transient Stability: A Deep Learning-Based Approach | IEEE Transactions on Power Systems | doi:10.1109/tpwrs.2021.3102857 | Learned Lyapunov-certified controller. |
| C5-09 | Huang et al. (2022) | A Neural Lyapunov Approach to Transient Stability Assessment of Power Electronics-Interfaced Networked Microgrids | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2021.3117889 | Neural Lyapunov TSA for inverter-based microgrids. |
| C5-10 | Davari et al. (2025) | A Reinforcement-Learning, Optimal Approach to In Situ Power Hardware-in-the-Loop Interface Control for Testing Inverter-Based Resources: Theory and Application of the Adaptive Dynamic Programming Based on the Hybrid Iteration to Tackle Uncertain Dynamics | IEEE Transactions on Industrial Electronics | doi:10.1109/tie.2024.3426038 | RL in PHIL testing of power electronics. |
| C5-11 | Mabuwa et al. (2026) | Physics-Informed Neural Networks for Real-Time Control of Grid-Forming Inverters: Embedding Physical System Laws into Deep Learning Architectures | Energies | doi:10.3390/en19112690 | 2026 Energies PINN-based GFM control; same journal. |
| C5-12 | Ranawaka et al. (2024) | Leveraging the Synergy of Digital Twins and Artificial Intelligence for Sustainable Power Grids: A Scoping Review | Energies | doi:10.3390/en17215342 | Energies scoping review DT+AI for grids. |
| C5-13 | Zheng et al. (2026) | Physics-Embedded Neural ODEs for Sim-to-Real Edge Digital Twins of Hybrid Power Electronics Systems | IEEE Transactions on Industrial Electronics | doi:10.1109/tie.2025.3645414 | Physics-embedded neural ODE edge DT for power electronics. |
| C5-14 | Dogoulis et al. (2025) | Test Time Training for AC Power Flow Surrogates via Physics and Operational Constraint Refinement | arXiv preprint (venue per OpenAlex: IEEE Power Engineering Society General Meeting) | arXiv:2511.22343 | arXiv version of C5-07. Same work as C5-07 (not double-counted). |
| T-11 | Nalepa et al. (2025) | Mutual Information-Enhanced NARX-NN Digital Twins for Power Electronics in Smart Grid Applications | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2025.3601021 | NARX-NN digital twins of power electronics. |
| T-15 | Wu et al. (2023) | Spatio-Temporal Graph Convolutional Neural Networks for Physics-Aware Grid Learning Algorithms | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2023.3239740 | Physics-aware ST-GCN grid learning. |

## 6. C6 — Resilience and self-healing: AI-based restoration and reconfiguration

**Synthesis.**
- *[F]* Resilience framing and metrics are standard: the resilience trapezoid (C6-07) and operational and infrastructure metrics (C6-08).
- *[F]* DRL has been applied to:
  - hurricane and extreme-weather resilience (C6-01, C6-09);
  - restoration with demonstrations (C6-02), asynchronous information (C6-03), dynamic microgrid formation (C6-04) and graph MARL (C6-05);
  - distributionally robust RL restoration (C6-06, 2025/26 TSG);
  - distributed load restoration (T-09);
  - resilient secondary control under attacks (T-13);
  - self-healing reconfiguration (C6-10).
- *[A]* Open problems:
  - Restoration policies are trained on a fixed scenario generator. Only C6-06 explicitly targets shift between training and deployment, and it does so through distributional robustness, not adaptation.
  - Coupling restoration decisions with GFM black-start and inertia constraints is rare in the learning-based works listed.
- *[A]* Contradictory signals: robust (worst-case) training, as in C6-06, and adaptive (online) approaches make opposite trade-offs between conservatism and responsiveness. No paper found compares the two head-to-head.

| ID | Ref | Title | Venue | Identifier | Relevance (my analysis) |
|---|---|---|---|---|---|
| C6-01 | Dehghani et al. (2021) | Intelligent hurricane resilience enhancement of power distribution systems via deep reinforcement learning | Applied Energy | doi:10.1016/j.apenergy.2020.116355 | DRL resilience planning under hurricanes. |
| C6-02 | Du et al. (2022) | Deep Reinforcement Learning From Demonstrations to Assist Service Restoration in Islanded Microgrids | IEEE Transactions on Sustainable Energy | doi:10.1109/tste.2022.3148236 | DRL-from-demonstration restoration in islanded microgrids. |
| C6-03 | Bedoya et al. (2021) | Distribution System Resilience Under Asynchronous Information Using Deep Reinforcement Learning | IEEE Transactions on Power Systems | doi:10.1109/tpwrs.2021.3056543 | DRL restoration with asynchronous info. |
| C6-04 | Igder et al. (2023) | Service Restoration Using Deep Reinforcement Learning and Dynamic Microgrid Formation in Distribution Networks | IEEE Transactions on Industry Applications | doi:10.1109/tia.2023.3287944 | DRL restoration with dynamic microgrid formation. |
| C6-05 | Fan et al. (2024) | Attention-Based Multiagent Graph Reinforcement Learning for Service Restoration | IEEE Transactions on Artificial Intelligence | doi:10.1109/tai.2023.3314395 | Graph MARL restoration. |
| C6-06 | Fazlhashemi et al. (2026) | Distribution Service Restoration: A Distributionally Robust Reinforcement Learning Approach | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2025.3597888 | 2025 DR-RL restoration (robust to distribution shift). |
| C6-07 | Panteli et al. (2015) | The Grid: Stronger, Bigger, Smarter?: Presenting a Conceptual Framework of Power System Resilience | IEEE Power and Energy Magazine | doi:10.1109/mpe.2015.2397334 | Resilience trapezoid concept; canonical framing. |
| C6-08 | Panteli et al. (2017) | Metrics and Quantification of Operational and Infrastructure Resilience in Power Systems | IEEE Transactions on Power Systems | doi:10.1109/tpwrs.2017.2664141 | Resilience metrics (FLEP) for quantitative evaluation. |
| C6-09 | Zhou et al. (2021) | Deep reinforcement learning framework for resilience enhancement of distribution systems under extreme weather events | International Journal of Electrical Power & Energy Systems | doi:10.1016/j.ijepes.2020.106676 | DRL resilience under extreme weather. |
| C6-10 | Jo et al. (2024) | Self-healing radial distribution network reconfiguration based on deep reinforcement learning | Results in Engineering | doi:10.1016/j.rineng.2024.102026 | DRL self-healing reconfiguration. |
| T-09 | Vu et al. (2024) | Multi-Agent Deep Reinforcement Learning for Distributed Load Restoration | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2023.3310893 | MADRL distributed load restoration. |
| T-13 | Chen et al. (2022) | Multi-Agent Reinforcement Learning for Decentralized Resilient Secondary Control of Energy Storage Systems Against DoS Attacks | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2022.3142087 | MARL resilient secondary control under attacks. |

## 7. C7 — Meta-learning, fast and test-time adaptation, multi-time-scale control and learning

**Synthesis.**
- *[F]* Meta-learning (MAML, C7-01) has been transferred to load forecasting (C7-02, C7-03, T-08), meta-RL for fault-tolerant load-frequency control (C7-04) and few-shot dispatch (C7-05).
- *[F]* Test-time adaptation has its own survey (C7-11) and canonical baseline (Tent, C7-12). In power systems, our searches found only PI-TTT (C5-07) and TTT for wind forecasting (N-02).
- *[F]* Hierarchical primary/secondary/tertiary control is canonical (C7-06, C7-07). Learning-based multi-time-scale control exists as two-timescale DRL (C3-04, C7-09, T-03), multi-timescale MADRL (C7-08) and multi-timescale microgrid operation (C7-14). Online data-driven secondary control has been done with Koopman models (T-07) and online learning under uncertain topology (C7-13).
- *[F]* Neuroscience evidence for multi-timescale value learning (C7-10, Nature 2025) is a conceptual parallel to NL's multi-frequency updates.
- *[A]/[H]* Gaps:
  - Meta-learning needs a task distribution at training time. It does not handle *open-ended* drift.
  - Existing multi-time-scale RL assigns timescales to *control actions* (slow devices vs. fast inverters), not to *learning or memory update rates*.
  - Mapping update-frequency levels onto the primary/secondary/tertiary hierarchy did not appear in any work we found. That is a hypothesis-level opportunity for Deliverable 6, not a claim.

| ID | Ref | Title | Venue | Identifier | Relevance (my analysis) |
|---|---|---|---|---|---|
| C7-01 | Finn et al. (2017) | Model-Agnostic Meta-Learning for Fast Adaptation of Deep Networks | arXiv preprint (venue per OpenAlex: International Conference on Machine Learning) | arXiv:1703.03400 | MAML; base of power-system meta-learning works. |
| C7-02 | He et al. (2022) | Transferrable Model-Agnostic Meta-learning for Short-Term Household Load Forecasting With Limited Training Data | IEEE Transactions on Power Systems | doi:10.1109/tpwrs.2022.3169389 | MAML for STLF with limited data. |
| C7-03 | Feng et al. (2025) | Short-term Load Forecasting of Distribution Transformer Supply Zones Based on Federated Model-Agnostic Meta Learning | IEEE Transactions on Power Systems | doi:10.1109/tpwrs.2024.3393017 | Federated MAML STLF. |
| C7-04 | Li et al. (2024) | Brain-Inspired Deep Meta-Reinforcement Learning for Active Coordinated Fault-Tolerant Load Frequency Control of Multi-Area Grids | IEEE Transactions on Automation Science and Engineering | doi:10.1109/tase.2023.3263005 | Meta-RL for fault-tolerant LFC; fast adaptation in control. |
| C7-05 | Huang et al. (2024) | Stochastic dynamic power dispatch with high generalization and few-shot adaption via contextual meta graph reinforcement learning | International Journal of Electrical Power & Energy Systems | doi:10.1016/j.ijepes.2024.110272 | Meta graph RL with few-shot adaptation for dispatch. |
| C7-06 | Bidram et al. (2012) | Hierarchical Structure of Microgrids Control System | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2012.2197425 | Primary/secondary/tertiary hierarchy definition. |
| C7-07 | Guerrero et al. (2011) | Hierarchical Control of Droop-Controlled AC and DC Microgrids—A General Approach Toward Standardization | IEEE Transactions on Industrial Electronics | doi:10.1109/tie.2010.2066534 | Canonical hierarchical microgrid control. |
| C7-08 | Wu et al. (2023) | Multi-timescale voltage control for distribution system based on multi-agent deep reinforcement learning | International Journal of Electrical Power & Energy Systems | doi:10.1016/j.ijepes.2022.108830 | Multi-time-scale MADRL voltage control. |
| C7-09 | Cao et al. (2022) | Deep Reinforcement Learning Enabled Physical-Model-Free Two-Timescale Voltage Control Method for Active Distribution Systems | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2021.3113085 | Two-timescale DRL voltage control. |
| C7-10 | Masset et al. (2025) | Multi-timescale reinforcement learning in the brain | Nature | doi:10.1038/s41586-025-08929-9 | Neuroscience evidence for multi-timescale value learning; conceptual link to NL multi-frequency updates. |
| C7-11 | Liang et al. (2025) | A Comprehensive Survey on Test-Time Adaptation Under Distribution Shifts | International Journal of Computer Vision | doi:10.1007/s11263-024-02181-w | TTA survey; taxonomy for test-time adaptation. |
| C7-12 | Wang et al. (2020) | Tent: Fully Test-time Adaptation by Entropy Minimization | arXiv preprint (venue per OpenAlex: International Conference on Learning Representations) | arXiv:2006.10726 | Entropy-minimisation TTA baseline. |
| C7-13 | Yeh et al. (2024) | Online Learning for Robust Voltage Control Under Uncertain Grid Topology | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2024.3383804 | Online learning of topology for voltage control with guarantees. |
| C7-14 | Hu et al. (2022) | A soft actor-critic deep reinforcement learning method for multi-timescale coordinated operation of microgrids | Protection and Control of Modern Power Systems | doi:10.1186/s41601-022-00252-z | SAC for multi-timescale microgrid operation. |
| T-07 | Gong et al. (2023) | An Online Data-Driven Method for Microgrid Secondary Voltage and Frequency Control With Ensemble Koopman Modeling | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2022.3190237 | Online data-driven secondary control (Koopman); online-adaptation precedent at secondary level. |
| T-08 | Yang et al. (2023) | Temporal Data Pooling With Meta-Initialization for Individual Short-Term Load Forecasting | IEEE Transactions on Smart Grid | doi:10.1109/tsg.2022.3225805 | Meta-initialisation for individual STLF. |

## 8. C8 — Benchmarks, simulators and open datasets

**Synthesis.**
- *[F]* Open tools:
  - steady-state analysis and optimisation: pandapower (C8-01), PyPSA (C8-02), MATPOWER (C8-12);
  - dynamics: ANDES (C8-03).
- *[F]* RL environments: Gym-ANM (C8-04, *Energy and AI*), PowerGridworld (C8-05), L2RPN/Grid2Op (C8-06/07/08), CityLearn v1/v2 (C8-09/10) and the NeurIPS MAPDN voltage benchmark (C3-05).
- *[F]* Data: Open Power System Data (C8-11) and the IEEE distribution test feeders (C8-13).
- *[F]* Foundation-model work for power systems is emerging (C8-14 PowerPM, NeurIPS 2024; C8-15; C8-16, a 2026 empirical TSFM study).
- *[A]* Gap: apart from the L2RPN adaptability and trust tracks (C8-07, C8-08), none of the listed environments ships a **non-stationary or continual evaluation protocol**, such as regime sequences with revisits or forgetting metrics. A credible continual-control paper would have to build one, for example on ANDES or pandapower with OPSD time series.
- Note: Grid2Op itself is a software package. I did not find a peer-reviewed record for it in OpenAlex's title search (`T:Grid2Op` returned only Zenodo items and a thesis), so it is cited here through the L2RPN papers.

| ID | Ref | Title | Venue | Identifier | Relevance (my analysis) |
|---|---|---|---|---|---|
| C8-01 | Thurner et al. (2018) | Pandapower—An Open-Source Python Tool for Convenient Modeling, Analysis, and Optimization of Electric Power Systems | IEEE Transactions on Power Systems | doi:10.1109/tpwrs.2018.2829021 | Open-source power-system analysis tool. |
| C8-02 | Brown et al. (2018) | PyPSA: Python for Power System Analysis | Journal of Open Research Software | doi:10.5334/jors.188 | Open power-system analysis/optimisation. |
| C8-03 | Cui et al. (2021) | Hybrid Symbolic-Numeric Framework for Power System Modeling and Analysis | IEEE Transactions on Power Systems | doi:10.1109/tpwrs.2020.3017019 | ANDES dynamic simulator (CPU-feasible, Python). |
| C8-04 | Henry et al. (2021) | Gym-ANM: Reinforcement learning environments for active network management tasks in electricity distribution systems | Energy and AI | doi:10.1016/j.egyai.2021.100092 | RL environments for distribution ANM (Energy and AI). |
| C8-05 | Biagioni et al. (2022) | PowerGridworld | Proceedings of the Thirteenth ACM International Conference on Future Energy Systems | doi:10.1145/3538637.3539616 | Multi-agent RL framework for power systems. |
| C8-06 | Marot et al. (2020) | Learning to run a power network challenge for training topology controllers | Electric Power Systems Research | doi:10.1016/j.epsr.2020.106635 | L2RPN/Grid2Op challenge. |
| C8-07 | Marot et al. (2021) | Learning to run a Power Network Challenge: a Retrospective Analysis | arXiv preprint | arXiv:2103.03104 | L2RPN retrospective incl. robustness/adaptability tracks. |
| C8-08 | Marot et al. (2022) | Learning to run a power network with trust | Electric Power Systems Research | doi:10.1016/j.epsr.2022.108487 | L2RPN trust track. |
| C8-09 | Vázquez-Canteli et al. (2019) | CityLearn v1.0 | Proceedings of the 6th ACM International Conference on Systems for Energy-Efficient Buildings, Cities, and Transportation | doi:10.1145/3360322.3360998 | Gym environment for demand response. |
| C8-10 | Nweye et al. (2025) | CityLearn v2: energy-flexible, resilient, occupant-centric, and carbon-aware management of grid-interactive communities | Journal of Building Performance Simulation | doi:10.1080/19401493.2024.2418813 | Resilience-aware CityLearn v2. |
| C8-11 | Wiese et al. (2019) | Open Power System Data – Frictionless data for electricity system modelling | Applied Energy | doi:10.1016/j.apenergy.2018.11.097 | OPSD frictionless data (load, RES time series). |
| C8-12 | Zimmerman et al. (2011) | MATPOWER: Steady-State Operations, Planning, and Analysis Tools for Power Systems Research and Education | IEEE Transactions on Power Systems | doi:10.1109/tpwrs.2010.2051168 | MATPOWER test cases & tools. |
| C8-13 | Schneider et al. (2018) | Analytic Considerations and Design Basis for the IEEE Distribution Test Feeders | IEEE Transactions on Power Systems | doi:10.1109/tpwrs.2017.2760011 | IEEE test feeders design basis. |
| C8-14 | Tu et al. (2024) | PowerPM: Foundation Model for Power Systems | Advances in Neural Information Processing Systems 37 | doi:10.52202/079017-3659 | NeurIPS 2024 power-systems foundation model (time series). |
| C8-15 | Huang et al. (2024) | Large Foundation Models for Power Systems | 2024 IEEE Power & Energy Society General Meeting (PESGM) | doi:10.1109/pesgm51994.2024.10688670 | Foundation models for power systems (PESGM 2024). |
| C8-16 | Za'ter et al. (2026) | Empirical Assessment of Time-Series Foundation Models For Power System Forecasting Applications | arXiv preprint | arXiv:2604.22077 | 2026 empirical TSFM evaluation in power forecasting. |

---

## 9. Gap signals

All gap statements are *[A]*, based on the verified works cited and on the absence of hits in the searches listed in §0 and §10. Absence of hits is not proof of absence.

| # | Observed gap | Evidence (works) | Strength |
|---|---|---|---|
| G1 | Test-time memorisation modules from the NL lineage (Titans, Atlas, HOPE/CMS) have not been used inside **closed-loop** power-system control; the only power uses are in forecasting. | C1-01–C1-04; N-01 (Titans for short-term load forecasting); C1-16, C1-17 (generic time series); §10 searches | Strong (systematic citation scans) |
| G2 | Continual learning in power systems is concentrated in forecasting, transient-stability assessment and scheduling; CL for fast frequency, voltage or GFM control is missing from our results. | C2-08–C2-16, T-01, T-14; C2-11 review | Medium–strong |
| G3 | DRL/MARL grid controllers are trained offline and then frozen; robustness is tested inside the training distribution. | C3-01–C3-07, C3-16; reviews C3-08–C3-10; exceptions T-02, C7-13 | Medium |
| G4 | Safety and stability guarantees cover fixed policies; their validity while weights are still being updated online is not addressed. | C3-02, C3-12, C3-14, C4-13, C5-08 | Medium |
| G5 | Plasticity loss (as opposed to forgetting) has not been studied for long-running grid controllers. | C2-07 vs. absence in C2/C3 power works | Medium (absence-based) |
| G6 | Learned GFM/VSG controllers rarely include current limiting or fault behaviour, and their adaptation runs on a single timescale. | C4-11–C4-16, T-06; C4-19; C4-17 (learned, multi-time-scale, Lyapunov-constrained: a partial counter-example to the single-timescale point) | Medium (weakened by C4-17) |
| G7 | Multi-time-scale *learning* (separate memory or parameter update rates) has not been mapped onto the primary/secondary/tertiary hierarchy. | C7-06, C7-07 (hierarchy); C3-04, C7-08, C7-09, C7-14 (multi-timescale *actions*); C1-01 (multi-frequency updates); C7-10 | Medium (hypothesis-level) |
| G8 | Test-time adaptation in power systems is limited to surrogates and forecasting; there is no TTA for controllers. | C5-07/C5-14, N-02; C7-11, C7-12 | Strong for TTT; medium for general TTA |
| G9 | Restoration and resilience RL handles shift by robustness, not adaptation, and no head-to-head comparison exists. | C6-06 vs. C6-01–C6-05, C6-09, T-09 | Medium |
| G10 | No benchmark protocol exists for non-stationary or continual grid control (regime revisits, forgetting metrics). | C8-04–C8-10, C3-05; partial: C8-07, C8-08 | Medium–strong |
| G11 | The ML side contests whether test-time training adds power beyond linear attention, so power-systems work must include strong linear-recurrent baselines. | C1-20 vs. C1-02, C1-05; C1-08 | Medium (title-level claim; full paper not read) |
| G12 | HIL or real-time-simulator validation of learned grid controllers is thin in our results. | C5-10 (PHIL interface only); C4-16 (sim-to-real) | Weak–medium (search coverage limited) |

---

## 10. Has anyone applied Nested Learning / HOPE / CMS / Titans-style test-time memorisation to power systems?

**Answer *[F]* (as of 2026-12-16, within the coverage below): no work was found that applies Nested Learning, HOPE, the Continuum Memory System, Atlas, Miras or Titans-style test-time memorisation to power-system *control* (frequency, voltage, grid-forming/VSG, restoration or energy management). The nearest works are listed below; they are forecasting or analysis tasks, or use the phrase "nested learning" in a different sense.**

### Exact searches run and results

| # | Source | Exact query / filter | Years | Result count | Power-relevant hits |
|---|---|---|---|---|---|
| 1 | OpenAlex | `title_and_abstract.search:nested learning continuum memory` | 2025–26 | 18 | none in power; HOPE/CMS applied to YOLO, aviation video, KV cache, 6G |
| 2 | OpenAlex | `title_and_abstract.search:nested learning power grid` | 2024–26 | 38 | none use Behrouz NL; only "nested" RL/consensus works (e.g. V2G nested consensus, TTE 2025) |
| 3 | OpenAlex | `title_and_abstract.search:nested learning power system` | 2024–26 | 188 | none use Behrouz NL |
| 4 | OpenAlex | `title_and_abstract.search:nested learning energy` | 2024–26 | 424 | **N-03**: "Nested Learning for Continual Autonomous Smart City Optimization" (book chapter, 2026). It includes energy balancing, but whether it builds on Behrouz NL is unconfirmed: it does not appear among NL's OpenAlex citers, and I read only the abstract. |
| 5 | OpenAlex | `title_and_abstract.search:continuum memory system power` | 2024–26 | 95 | none (all are edge–cloud "continuum" papers) |
| 6 | OpenAlex | `title_and_abstract.search:titans memory load forecasting` | 2024–26 | 1 | **N-01**: Titans vs. Transformer vs. Mamba for short-term load forecasting (Energy Convers. Manag. X, 2026/27) |
| 7 | OpenAlex | `title_and_abstract.search:titans test-time memorization power` | 2024–26 | 1 | none (Miras paper itself) |
| 8 | OpenAlex | `title_and_abstract.search:test-time training power system` | 2024–26 | 3,626 (noisy full-text search) | **C5-07** PI-TTT for AC power flow (PESGM 2026); **N-02** TTT for wind power forecasting (CCDC 2026) |
| 9 | OpenAlex | `title_and_abstract.search:test-time training load forecasting` | 2024–26 | 396 | none use TTT in the top 12 |
| 10 | OpenAlex | `title_and_abstract.search:test-time adaptation power system` | 2024–26 | 931 | C5-07 only |
| 11 | OpenAlex | `title_and_abstract.search:test-time memorization` | 2024–26 | 1,002 | none in power (top 12) |
| 12 | OpenAlex citation graph | `cites:W7196999530` (NL; 152 citing works retrieved) + power keyword regex on title and abstract | all | 152 | **N-04** (TU Delft dissertation on dynamic cable rating; cites NL; not control). Others matched only generic words: C1-16 Hydra ("energy management" as an example application); traffic-grid forecasting (2603.12353); and works where "energy" or "grid" are generic. |
| 13 | OpenAlex citation graph | `cites:W4406032263` (Titans; 554 citing works) + regex | all | 554 | **N-01** (Titans for short-term load forecasting), C1-16 Hydra |
| 14 | OpenAlex citation graph | `cites:` Atlas (93), Miras (88), TTT-layers (545), Gated DeltaNet (931) + regex | all | 1,657 | C1-16 Hydra; C1-17 TTT-for-time-series (Electricity dataset); one unrelated "electricity" hit; no control work |
| 15 | arXiv API | `abs:"nested learning" AND (abs:power OR abs:grid OR abs:energy)` | all | 3 | NL itself; mobile-traffic grid forecasting (2603.12353); prompt-injection paper. None in power. |
| 16 | arXiv API | `abs:"continuum memory" AND (abs:power OR abs:grid OR abs:energy OR abs:forecasting)` | all | 4 | NL; KairosHope (C1-19); ChronoVAE-HOPE (time-series classification); prompt-injection paper. None in power. |
| 17 | arXiv API | `abs:titans AND (abs:"power system" OR abs:grid OR abs:load OR abs:electricity)` | all | 198 | all astronomy, materials or other non-ML work (Saturn's moon Titan, titanates); none relevant |
| 18 | arXiv API | `abs:"test-time training" AND (abs:"power system" OR abs:"power grid" OR abs:electricity OR abs:"power flow" OR abs:load)` | all | 4 | C5-14 (PI-TTT, power flow); C1-17 (TTT for time-series forecasting) |
| 19 | arXiv API | `abs:"test-time memorization"` | all | 3 | none in power |
| 20 | arXiv API | `abs:"nested learning" AND abs:HOPE` | all | 4 | none in power |
| 21 | Semantic Scholar | `nested learning power system control` | all | 27,909 (keyword OR-match) | none relevant in top 15 |
| 22 | Semantic Scholar | `test-time memorization grid control` | all | 11,817 | none relevant in top 15 |
| 23 | Semantic Scholar | `Titans neural memory power system` | all | 8,946 | none use Titans (only LSTM/GRU works) |
| 24 | Semantic Scholar | `nested learning power grid`; `continuum memory system energy`; `test-time training power system` | — | — | **failed: HTTP 429** after 6 retries with exponential backoff, and again on a later retry (one timed out) |
| 25 | OpenAlex (IEEE TSG only) | `title_and_abstract.search:test-time`, ISSN 1949-3053 | 2020–26 | 285 | none about test-time training in the top 6 by citations |

### Closest prior works (for positioning the novelty claim)

| ID | What it does | Why it is not NL-for-control |
|---|---|---|
| N-01 | Compares Transformer, Mamba and **Titans** in a PatchTST framework on 10 years of hourly load data. Titans (MAL variant) has the lowest error, but the margins are small (abstract). | Univariate forecasting; no control; no continual-learning protocol |
| C5-07 / C5-14 | Physics-informed **test-time training** of AC power-flow surrogates | Surrogate analysis, not control; plain gradient refinement, not a memory hierarchy |
| N-02 | CNN-BiLSTM-attention forecaster with a **TTT** mechanism for wind power | Forecasting |
| N-03 | Uses the phrase "nested learning" for a three-level smart-city decision framework that includes energy balancing | Relation to Behrouz et al. not confirmed; book chapter; not power-system dynamics |
| N-04 | Dissertation on dynamic cable rating and lifetime estimation; OpenAlex lists it as citing NL | Prognostics and forecasting, not control |
| C1-16, C1-17 | Test-time memory or TTT models for generic multivariate time series, evaluated on electricity datasets among others | Generic ML benchmarks |

**Caveat *[A]*:**
- Coverage is limited to OpenAlex, arXiv and partly Semantic Scholar. OpenAlex lags for 2026 conference papers.
- IEEE Xplore full-text search and Google Scholar were not queried.
- Before any novelty claim is written into a manuscript, these searches should be rerun, and IEEE Xplore searched for "Titans", "nested learning", "test-time training" and "continuum memory" within the PES and IAS journals.

---

## 11. Verification statistics

| Metric | Value |
|---|---|
| Entries in map (CSV rows) | **148** |
| Unique works | **147** (C5-07 and C5-14 are the PESGM and arXiv versions of one paper) |
| VERIFIED = YES | **148 / 148** |
| — via Crossref `/works/<DOI>` | 119 (C5-06: Crossref record has no author list, so authors were taken from OpenAlex) |
| — via arXiv API `id_list` (+ OpenAlex for venue) | 28 |
| — via OpenAlex only (DataCite DOI not in Crossref) | 1 (N-04) |
| UNVERIFIED entries in the map | **0**. Candidates I could not verify were left out rather than listed. |
| Considered but not included | Grid2Op as a standalone software paper (no peer-reviewed record found); Kersting 1991 IEEE radial test feeders (not checked, and C8-13 covers it) |
| Published 2022–2027 | 96 of 148 |
| IEEE TSG / IEEE TPWRS entries | 28 / 17 |
| Per cluster | C1 25 · C2 21 · C3 19 · C4 23 · C5 16 · C6 12 · C7 16 · C8 16 |

**Verification limits:**
- "Venue" for arXiv-sourced ML papers (NeurIPS/ICML/ICLR) is OpenAlex's attribution and is labelled "per OpenAlex" in the CSV. I did not open the proceedings pages.
- N-01 has a Crossref issue date of January 2027, while OpenAlex gives 2026 (online-first). The CSV records 2027 with a note.
- Crossref "year" is the print year, which can differ by one from the online year, for example C3-02 (online 2022, print 2023).

---

## Issues identified
0. **Correction made during compilation.** I first described C4-17 as "non-learned adaptive PI". Its verified full title ends "...via Lyapunov-Constrained Learning", so it is learning-based. The synthesis, gap G6 and the CSV note were corrected. C4-17 is a must-read close neighbour for any multi-time-scale adaptive GFM contribution.
1. **Name collision.** "Nested learning" is also used for unrelated nested optimisation and RL (e.g. a nested-RL microgrid planning paper in IJEPES 2026, and V2G nested consensus learning in TTE 2025). The paper must define the term precisely to avoid confusing reviewers.
2. **Baseline risk.** C1-20 (ICML per OpenAlex) argues that TTT with KV binding equals linear attention. Any "test-time memory" grid controller must beat Gated DeltaNet / linear-attention and Mamba baselines (C1-08, C1-22), not only LSTM or MLP policies.
3. **Close neighbours exist.** N-01 (Titans for load forecasting) and C5-07 (PI-TTT for power flow) narrow the novelty space. A claim such as "first use of test-time memorisation in power systems" would be **false**. Only a control-specific claim is supported by these searches.
4. **Quality of some 2026 items.** C2-18, N-03 and C5-11 come from lower-tier or less selective venues. They are included only as coverage evidence and should not be leaned on in a TSG paper.

## Open questions
1. Is N-03 ("Nested Learning for Continual Autonomous Smart City Optimization") built on Behrouz et al.'s NL? Its full text needs checking; it is behind a publisher paywall (IGI Global).
2. Should the C1 venue attributions taken from OpenAlex (e.g. Atlas → ICML, Miras → ICLR) be checked against the proceedings pages (proceedings.mlr.press, openreview.net) before citation? openreview.net is reachable; api2.openreview.net is blocked by the proxy.
3. Is C1-20's critique, read in full, an argument against using TTT-style memories, or only about one parameterisation?

## What I could not do
- **Semantic Scholar:** 3 of 6 queries failed with HTTP 429, or timed out, even after exponential backoff and a later retry. The citation-graph scans were therefore done on OpenAlex only.
- **IEEE Xplore and Google Scholar:** not searched directly. IEEE Xplore's search API was not used, and Google Scholar is not an allowed host.
- **api2.openreview.net:** blocked by the proxy (HTTP 403), seen during an arXiv batch.
- **Full texts:** not read for any paper. Relevance notes rest on titles, venue records and, where stated, abstracts from OpenAlex.
- **WebSearch:** not used. Discovery relied only on the scholarly APIs above.

## Sources consulted (verification status)
- **All 148 entries are VERIFIED.** See the CSV column `verification_source` for the exact record used.
- **APIs:** Crossref REST, arXiv export API, OpenAlex works API, and the Semantic Scholar Graph API (partial).
- **Inputs:** `_inputs/special_issue_page.txt`; the references section of `_inputs/nested_learning_neurips2025.txt`, used to seed the C1 lineage IDs; `docs/PHASE0_BRIEF.md`.
- **Raw responses:** `/tmp/claude-0/s/127954732872/scratchpad/a3/`. Verification summary: `/tmp/claude-0/s/127954732872/scratchpad/a3/verification_results.json`.
