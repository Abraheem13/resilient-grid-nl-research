# A6 — Reference Paper Technical Analysis (Phase 0, Deliverable 2)

| Field | Value |
|---|---|
| Agent | AGENT 6 |
| Role | AI/ML Architecture and Methodology Scientist |
| Date | 2026-12-16 |
| Deliverable covered | 2 — Reference Paper Technical Analysis: Behrouz, Razaviyayn, Zhong, Mirrokni, "Nested Learning: The Illusion of Deep Learning Architectures", NeurIPS 2025 |
| Status | **COMPLETE**, with the stated limits: I read the arXiv long version (arXiv:2512.24695v1, 52 pp.) only in part, as text extracted from its PDF. I did not look at its figures. The sections I read are listed in §1.3 and in "What I could not do". |

**Conventions.** Every substantive statement is tagged **[F]** (fact taken from a cited source, with page or equation), **[A]** (my analysis) or **[H]** (hypothesis). "p. N" and "Eq. N" mean the NeurIPS camera-ready PDF (`_inputs/nested_learning_neurips2025.pdf`, 35 pp.) and its equation numbers. "arXiv p. N / arXiv Eq. N" mean arXiv:2512.24695v1. I read all 1,920 lines of `_inputs/nested_learning_neurips2025.txt`: main text, references [1]–[120], the NeurIPS checklist, and Appendices A–F. I also viewed PDF pp. 2, 4, 5, 8, 9, 10, 27, 28, 33, 34 and 35 as images, to check figures and equations that the text extraction garbles.

---

## 0. Key findings (read this first)

1. **[F] The only experiment in the NeurIPS version is Table 1 (p. 10).** It covers language modelling and common-sense reasoning at 760M/30B and 1.3B/100B. Section 4 (p. 10) says that results on optimisers, emergence of in-context learning, continual learning, ablations and long context are "in the appendix". They are not there. Appendices A–F contain no experimental results.
2. **[F] Every baseline row in NeurIPS Table 1 is copied number-for-number from earlier papers by overlapping authors.** I checked this against the source PDFs. The 760M rows (Transformer++, RetNet, DeltaNet, TTT, Samba, Titans-LMM) match Titans (arXiv:2501.00663v1) Table 1. The 1.3B Transformer++/RetNet/DeltaNet/Samba rows match Miras (arXiv:2504.13173v1). The 1.3B Titans-LMM row agrees, to the one decimal place Atlas prints, with Atlas (arXiv:2505.23735v1). The baselines were therefore not retrained under HOPE's stated data mixture ("FineWeb-Edu + long-context documents", App. F). Titans reports its 760M baselines as trained on FineWeb-Edu only.
3. **[F] Table 1 has an arithmetic error.** The Avg column is the mean of the 8 accuracy columns; this holds to ±0.01 for the other 12 rows. For TTT (760M) the reported Avg is 47.32, but the mean is 49.37. The error is inherited from Titans Table 1, where the same value appears.
4. **[F] The numbers changed between versions without explanation.** The arXiv long version (Table 2, arXiv p. 37) reports the *same nominal settings* with different values for HOPE and most baselines. HOPE 760M Wiki ppl is 20.53 in NeurIPS and 18.68 in arXiv; HOPE 1.3B Avg is 57.23 and 58.04; Transformer++ 760M Avg is 48.69 and 50.11. Two rows are identical across versions: Titans 1.3B and TTT 760M.
5. **[A] HOPE's margins in Table 1 are small.** It wins 7 of 10 individual metrics at each scale. Its margin over the best baseline is −0.70 to +0.87 accuracy points. No error bars or seeds are reported. My rough test-set sampling noise (§6.10) puts every accuracy margin within about 1.1 unpaired standard errors of the difference. HOPE's Avg is also below results that overlapping authors reported earlier under the same nominal "760M/30B" and "1.3B/100B" labels (Atlas, Atlas++, OmegaNet at 760M; Atlas, Atlas++ at 1.3B). Those results are not in Table 1.
6. **[F/A] Most conceptual claims rest on illustrative re-derivations, not theorems.** The NeurIPS version contains no theorem or lemma. The claim that "Adam is the optimal associative memory" (p. 8; App. D.2, p. 30) is stated without derivation here; the arXiv App. B supplies one. I found more than 25 notational, sign or indexing errors (§7.10). A few would affect a re-implementation: the chunk index in Eq. 74, the sign errors in Eqs. 7–8 and 76, the circular definition of C^(ℓ) on p. 9, and the momentum term that App. A describes but Eqs. 71/81 omit.
7. **[F] The NeurIPS checklist contradicts the paper several times** (§7.4): limitations, theorems and proofs, error bars and multiple runs, code in the supplement, and broader impacts.
8. **[A] What could transfer to grids:** the *multi-rate memory* idea (CMS) and the *delta-rule / normalised online regression* view of adaptation (Eqs. 27–29, 36). Both match the multi-time-scale, streaming and non-stationary nature of grid data. Two things do not transfer: the full HOPE/self-modifying-Titans stack, which is LM-scale, unverified, and adapts its parameters at test time with no safety envelope; and the paper's empirical claims (§8).

---

## 1. Bibliographic record and versions

### 1.1 Records

| Item | NeurIPS 2025 camera-ready (the supplied PDF) | arXiv long version |
|---|---|---|
| Title | Nested Learning: The Illusion of Deep Learning Architectures | Same in arXiv metadata. The arXiv PDF's own title line reads "…Deep Learning Architecture" (singular). [F] |
| Authors | Ali Behrouz, Meisam Razaviyayn, Peilin Zhong, Vahab Mirrokni (all Google Research, USA, per p. 1). The PDF header misspells the third author as "Peiling Zhong"; ref. [1], Crossref and arXiv all give "Peilin". [F] | Same four authors. [F] |
| Venue | Advances in Neural Information Processing Systems 38 (NeurIPS 2025; San Diego, USA and Mexico City, Mexico; 30 Nov–7 Dec 2025) [F, Crossref] | arXiv:2512.24695v1 [cs.LG; also cs.AI]. Submitted 2025-12-31T07:59:43Z. Comment: "A version of this work is published at Neural Information Processing Systems (NeurIPS) 2025". [F, arXiv API] |
| Pages / DOI | pp. 52459–52493 (35 pp.). DOI **10.52202/085713-1565**, which resolves through doi.org (HTTP 302) to proceedings.com. [F, Crossref + doi.org] OpenAlex ID W7196999530. | 52 pages (pdfinfo). DOI 10.48550/arXiv.2512.24695 (standard arXiv DOI form; not resolved by me). |
| Local file | PDF created 2026-01-15 (pdfTeX), 35 pages, letter size [F, pdfinfo] | Downloaded to scratch for reading; not committed. |
| Self-statement | p. 2: "This version of the paper has been extensively summarized … some materials, experiments, better baselines, discussions, and methods are in the full version, which might make some parts of this version hard to follow or cause inconsistencies. To avoid such cases, please read our arXiv version [1]." [F] | — |

### 1.2 Structure of the NeurIPS version [F]
- §1 Introduction (pp. 1–3). Includes §1.1 "Human Brain Perspective and Neurophysiological Motivation", Figure 1 (p. 2) and the Notation paragraph (p. 3).
- §2 Nested Learning (pp. 3–9): §2.1 Associative Memory (Def. 1, Eqs. 1–16, Figure 2 on p. 4); §2.2 Nested Optimization Problems (Def. 2, the ≻ operator, Neural Learning Module); §2.3 Optimizers as Learning Modules (Eqs. 17–29).
- §3 HOPE (pp. 9–10): CMS (Eqs. 30–31) and Figure 3 (p. 10).
- §4 Experiments (p. 10): Table 1 only.
- References [1]–[120] (pp. 11–18); NeurIPS checklist (pp. 19–25).
- Appendices: A related work (p. 26); B architectures as learning modules (Eqs. 32–39, gating note); C CMS variants (Eqs. 40–42, continual-learning and efficiency arguments); D optimizers as NL instances (Eqs. 43–58); E HOPE details (Eqs. 59–82, Hope-Attention); F experimental setup, with Table 2 on p. 35.
- The paper has no Limitations section, no Broader-Impact section, no Conclusion and no code link.

### 1.3 What the arXiv version adds, as far as I read it [F, from the arXiv PDF text; sections I read: pp. 1–5, §3.2–3.3, §4.4–4.5, §7, §8, §9, start of §10, Apps. A–C]

| Topic | NeurIPS version | arXiv v1 (what I actually read) |
|---|---|---|
| Formalism | Def. 1 (associative memory) and Def. 2 (update frequency, ≻). "Neural learning module" is defined only in prose. | Adds Def. 3 (Nested System), Def. 4 (Nested System of Associative Memories, NSAM), Def. 5 (Generalized Gradient Descent, GGD), and Defs. 6–7 (generalised versions, App. A). §3.3 adds a taxonomy of **knowledge transfer between levels**: direct parametric, direct non-parametric, via backpropagation, via initialisation (MAML-like), via generation (hypernetworks, optimisers). |
| New GD variant | Eqs. 27–29, unnamed. App. E calls it "DGD" without defining the term. | Named **Delta Gradient Descent (DGD)** (§4.5, arXiv Eqs. 54–57). App. C derives it for normalised inputs (‖x‖² = λ) using the Sherman–Morrison formula, with a rescaled step size. |
| Adam-as-memory claim | Asserted only (p. 8; App. D.2, p. 30). | Derivation in App. B (arXiv Eqs. 100–105). The objective is Σ‖m⊙g − P‖² + λ‖m‖² with P chosen as the root of accumulated squared gradients; the final step uses "≈". App. B also gives an AdaGrad-with-momentum variant (arXiv Eqs. 106–111). |
| Optimiser experiments | None. | A toy 2-D time-varying-curvature problem compares delta momentum with standard momentum (arXiv Eq. 53, Fig. 4). The **M3** optimiser (Multi-scale Momentum Muon; Alg. 1, §7.2) is tested by training ViT on ImageNet-21K (24M/86M; Fig. 11) and by training-time comparisons at 140M and 1.3B (Fig. 12). I found no experiment for DMGD or preconditioned momentum. |
| CMS | Eqs. 30–31 and App. C. | Same content (§7.1). The C^(ℓ) definition is fixed to max_i C^(i)/f_ℓ. Adds "ad-hoc level stacking": initialising CMS blocks from pre-trained MLPs (§7.3). |
| HOPE | App. E. | Same equations (arXiv Eqs. 76–97). The chunk-index issue and the missing momentum term (§7.10) are still present. |
| Continual learning | Claimed in the abstract; no results. | Class-incremental learning on CLINC, Banking and DBpedia. The backbone is Llama-3 (8B and "3B") converted to HOPE through §7.3 plus 15B tokens of continued pre-training; baselines are ICL, EWC and InCA (Fig. 6). Also LongHealth, QASPER and MK-NIAH versus number of levels (Fig. 7), and a new task "CTNL" built from MTOB and Manchu (Fig. 8). |
| Long context | Claimed in the abstract; no results. | RULER NIAH table (arXiv Table 1, 4K–16K, 7 models); BABILong up to 10M tokens (Fig. 9); context-usage perplexity (Fig. 10). §9.2 trains on about 50B tokens. |
| LM / common sense | Table 1: 7 models at 760M, 6 at 1.3B. | arXiv Table 2: 11 models per scale (adds RWKV-7, Comba, Miras-Memora, DLA, and TTT at 1.3B). **Values differ from NeurIPS** (§6.9). |
| Other | — | In-context recall on SWDE, NQ, DROP, FDA, SQuAD, TQA (Table 3); MAD (Table 4); formal-language recognition (Table 5); ablation (Table 6: without DGD, momentum, weight decay, CMS, or the inner k/v/q projections). The text acknowledges "Hope has higher memory usage" (§9.1). |
| Statistics / code | None. | My text searches for seeds, error bars, standard deviations or a code link in the arXiv text found none. |

---

## 2. Problem addressed and motivation

**2.1 Problem statement [F, pp. 2–3].** After deployment, LLMs are "largely static": they "are unable to continually acquire new capabilities beyond their immediate context". The authors call in-context learning (ICL) "the only adaptable component". They describe existing alternatives (refs. [42–44]: Cartridges, test-time training, SFT-to-TTT) as costly, dependent on external components, weak at generalising, or prone to catastrophic forgetting. They list four limits of "stacking layers" (p. 2):
- (i) computational depth may not grow with more layers [21, 22];
- (ii) capacity of some parameter classes saturates [24];
- (iii) training may converge to poor solutions because of the optimiser or its hyper-parameters;
- (iv) depth does not by itself give fast adaptation, continual learning or OOD generalisation.

**2.2 Anterograde amnesia analogy [F, p. 3].** A patient with anterograde amnesia keeps old memories but cannot form new long-term ones, so they experience "the immediate present as if it were always new". The authors map this onto LLMs. Knowledge is either in the context window (short-term, via attention) or in the MLP weights fixed at the "end of pre-training" (long-past). Information in the context "never impacts the long-term memory parameters (e.g., feedforward layers)".

**2.3 Online and offline consolidation [F, p. 3].** The paper cites two complementary consolidation processes [48–50]:
1. **Online (synaptic) consolidation**: rapid, during wakefulness, stabilising fragile traces.
2. **Offline (systems) consolidation**: replay during hippocampal sharp-wave ripples, coordinated with cortical spindles and slow oscillations [51–53].

The authors note that anterograde amnesia mainly impairs the online stage, because the hippocampus gates new declarative memories. They **explicitly limit the paper to the online stage** ("in this work, we focus on the first stage: memory consolidation as an online process").

**2.4 Brain framing [F, Figure 1, p. 2].** Figure 1 shows EEG bands (delta 0.5–4 Hz, theta 4–8, alpha 8–12, beta 12–30, gamma 30–100 Hz) under two headings, "Uniform and Reusable Structure" and "Multi Time Scale Update". It shows a schematic stack: Linear q/k/v, then Highest-, High-, Mid- and Low-Frequency Neurons. The caption claims that "Transformers are in fact linear layers with different frequency updates".

**2.5 Assessment [A].** The engineering problem is real and well-posed: parameters frozen after training, and no mechanism that consolidates context into persistent weights. The claim that ICL is "the only adaptable component" is rhetorical; fine-tuning, retrieval augmentation and test-time training exist, and the paper itself cites some of them. The neuroscience in §1.1 is descriptive. Nothing quantitative links brain-wave bands to any hyper-parameter (see §7.8).

---

## 3. Core contributions as claimed, and the evidence behind each

Evidence types: **T** = theorem with proof; **D** = derivation or re-formulation (algebra showing an update rule equals one gradient step on some objective); **S** = specification only (equations, no validation); **E** = experiment in this version; **N** = none (assertion).

| # | Claim (location) | Evidence in the NeurIPS version | Type | Assessment [A] |
|---|---|---|---|---|
| C0 | NL "coherently represents a model with a set of nested, multi-level, and/or parallel optimization problems, each … with its own context flow" (Abstract; §2) | Worked examples: 1-layer MLP with GD (Eqs. 2–6), with momentum (Eqs. 7–11), linear attention (Eqs. 12–16), linear attention plus momentum (p. 6). Def. 2 (p. 7). App. B (Eqs. 32–39) and App. D (Eqs. 43–58). | D | A re-description framework, not a falsifiable theory. Def. 1 is generic ERM, so almost any computation can be cast as an argmin (§7.7). The paper raises but does not settle (p. 7) whether the decomposition is unique. |
| C1 | "Existing deep learning methods learn from data through compressing their own context flow" (Abstract) | The associative-memory reading of backprop (Eqs. 5–6, 43–45) and of momentum (Eqs. 10–11, 48). | D | True by construction under Def. 1. "Compression" is never quantified: no rate, capacity or information measure. |
| C2 | NL "explain[s] how in-context learning emerges in large models" (Abstract) | Nothing in this version. (Section 4 promises "emergence of in-context learning" results "in the appendix"; they are absent.) | N | Unsupported here. |
| C3 | NL gives "higher-order in-context learning" through more levels (Abstract; App. C nested CMS, p. 28) | Eq. 40 (nested CMS) and prose. | S | Not tested in this version. The arXiv Fig. 7 tests number of levels on LongHealth, QASPER and MK-NIAH; I did not inspect those figure values. |
| C4 | "Well-known gradient-based optimizers (e.g., Adam, SGD with Momentum …) are in fact associative memory modules that aim to compress the gradients with gradient descent" (Abstract; §2.3; App. D) | GD (Eqs. 3–6, 25–26, 44–45); momentum (Eqs. 17–18, 47–48); preconditioning (Eqs. 52–55); Muon via Newton–Schulz (Eqs. 24, 56–58). **Adam: asserted only** (p. 8, p. 30). | D (Adam: N) | Correct as re-interpretation for GD, momentum and the cubic Newton–Schulz step (I checked the algebra; §4e). The Adam "optimality" claim has no derivation in this version; the arXiv App. B derivation chooses its target objective so that the result is Adam-like (§4e). |
| C5 | "More expressive optimizers with deep memory and/or more powerful learning rules" (Abstract; §2.3) | Preconditioned momentum (Eq. 20), delta-rule momentum (Eq. 22), DMGD (Eq. 23), non-linear outputs (Eq. 24), delta-rule GD (Eqs. 27–29). | S | No experiment for any of these in the NeurIPS version. In the arXiv text I read, only a 2-D toy (delta momentum) and M3 are evaluated. |
| C6 | Self-modifying Titans: "a novel sequence model that learns how to modify itself by learning its own update algorithm" (Abstract; App. E) | Equations 62–77 and the chunk-wise algorithm (E.1). | S (+E only as part of HOPE) | No standalone or ablation result in this version. The "learns its own update algorithm" wording rests on M_η and M_α generating learning rates and retention, and on self-generated targets v̂ (Eq. 67). Whether that amounts to "learning the update algorithm" depends on interpretation. |
| C7 | Continuum Memory System "generalizes the traditional viewpoint of long-term/short-term memory" (Abstract; §3; App. C) | Eqs. 30–31 and variants in Eqs. 40–42. Verbal continual-learning argument (p. 29). Verbal O(·) efficiency argument (p. 29). | S | No ablation of CMS, no forgetting measurement and no throughput measurement in this version. |
| C8 | HOPE shows "promising results in language modeling, continual learning, and long-context reasoning tasks" (Abstract) | Table 1, language modelling and common sense only. | E (partial) | Only the first of the three task families is evidenced. The Table 1 evidence is weakened by copied baselines, no variance estimates and small margins (§6). |
| C9 | "Neuroscientifically plausible and mathematically white-box nature" (Abstract) | §1.1 narrative, Figure 1, Figure 2 caption ("transparent and mathematically white-box"). | N | Plausibility is asserted, not assessed against neural data. "White-box" means only that each component has an explicit inner objective; nothing on interpretability is tested. |

---

## 4. Concept walkthrough

### (a) Nested Learning: interconnected optimisation problems, each with its own context flow
- **[F]** A model and its training procedure are re-expressed as a set of optimisation problems ("boxes" of gradient flow; Figure 2). Each box has its own objective, its own context (the data stream it optimises on: tokens, gradients, chunks) and its own update rule (pp. 3–7).
- **[F] Figure 2 (p. 4).** Left: a hybrid RNN+Attention model drawn the deep-learning way (a flat stack trained by one outer gradient flow) next to the NL view, where each block has an internal gradient flow at a different "level". Right: a "Neural Learning Module" with Level 1 (one box, identified with pre-training), Level 2 (two boxes) and Level 3 (one box). Each box is annotated `arg min_M L(M; K^(ℓ), V^(ℓ))` with update `M_{t+1} = M_t − ∇L(M_t; K_t^(ℓ), V_t^(ℓ))`.
- **[F] Canonical examples.**
  1. *1-layer MLP trained with GD* (Eqs. 2–6). With u_{t+1} = ∇_{y}L(W_t; x_{t+1}), the "local surprise signal" (LSS), one GD step is the proximal solution `argmin_W ⟨W x_{t+1}, u_{t+1}⟩ + (1/2η)‖W − W_t‖²` (Eq. 5). This makes training a **1-level associative memory** that maps inputs to their LSS. The parameters are frozen after training.
  2. *GD with momentum* (Eqs. 7–11): **2 levels**. The momentum m is an inner memory that compresses gradients by GD (Eq. 10). The slow weights W read it. The authors relate this to fast-weight programmers [62].
  3. *Linear attention trained with GD* (Eqs. 12–16): the recurrence M_t = M_{t−1} + v_t k_tᵀ is one GD step on L̃ = −⟨M k, v⟩ with η = 1. This gives **2 levels**: projections W_k, W_v, W_q in the outer level, memory M in the inner level.
  4. *Linear attention trained with momentum* (p. 6): the outer level itself splits into two, giving three nested problems.
- **[F] Key modelling stance (p. 6):** "in the optimization of outer-level parameters of W_k, W_v, and W_q there is no gradient with respect to parameter M(·) and so there is no backpropagation through it."
- **[A] Comment.** That stance is a modelling *choice*, not a description of how such models are trained. In standard training of linear attention, Titans or HOPE, the outer-loss gradient with respect to W_k, W_v, W_q *does* flow back through the inner memory states M_t. The paper's own Figure 3 lists "BPTT Length: L" for HOPE's inner levels. "Separate gradient flows" should therefore be read as "M is not an outer-level *parameter*", not as "no gradient passes through M".

### (b) Associative memory (Definition 1) and compression of the context flow
- **[F] Definition 1 (p. 4):** given keys K ⊆ ℝ^{d_k} and values V ⊆ ℝ^{d_v}, an associative memory is an operator M: K → V learned as `M* = argmin_M L̃(M(K); V)` (Eq. 1). The definition follows Behrouz et al. [58] (Miras).
- **[F] Memorisation versus learning (p. 4, after Okano et al. [57]):** "Memory is a neural update caused by an input, and learning is the process for acquiring effective and useful memory."
- **[F]** Keys and values "can be any arbitrary events": tokens, gradients, sub-sequences. Eq. 1 is read as compression of the mappings into M's parameters, a lower-dimensional representation (p. 4). Different inner objectives and optimisers give different sequence models (pp. 4–5; App. B).
- **[A] Comment.** Def. 1 is ordinary empirical-risk minimisation for a key→value regression. Its value is as a *design language*: choose the objective L̃, the memory class M, the optimiser and the retention term, as in Miras [58]. It is not an empirical claim. "Compression" is metaphorical: no rate–distortion or capacity analysis is given. The LSS (Eq. 5) is simply the output-space gradient.

### (c) Ordering by update frequency into levels (Definition 2 and ≻)
- **[F] Definition 2 (p. 7):** for any component A, parametric (weights, a momentum buffer) or non-parametric (an attention block), its frequency f_A is "its number of updates per unit of time". The unit of time is "one update step over one data point".
- **[F] Operator ≻ (p. 7):** A ≻ B ("A is faster than B") if (1) f_A > f_B, or (2) f_A = f_B and computing B's state at time t requires A's state at time t. If neither A ≻ B nor B ≻ A, then A =_f B: same frequency, independent computation. The promised AdamW example is never given in this version; arXiv App. B gives the Adam first and second moments as the example.
- **[F]** Components are sorted into levels such that (1) components in the same level share a frequency and (2) "the higher the level is, the lower its frequency". Each component has its own optimisation problem and context, which is "equivalent to having exclusive gradient flow for each component" (p. 7).
- **[A]** Whether this ordering is well-defined is analysed in §7.7. In short: no in general. The relation =_f is not transitive, frequency depends on the training phase, the unit of time is ambiguous, and the paper uses three different frequency conventions.

### (d) Neural Learning Module
- **[F] (p. 7):** "a new way of representation of machine learning models that shows the model as an interconnected system of components, each of which with its own gradient flow." The boxed takeaway: "Nested learning allows computational models that are composed of multiple (multi-layer) levels to learn from and process data with different levels of abstraction and time-scales." NL is described as "orthogonal to deep learning": more levels are claimed to give "more expressive architecture".
- **[A]** In this version the module has no formal definition. It has no signature, no composition rules and no semantics for how levels exchange information. The arXiv version supplies Defs. 3–4 and §3.3 (knowledge-transfer types). The expressivity claim ("more levels ⇒ more expressive") is not proved anywhere I read.

### (e) Optimisers as learning modules
| Optimiser | Equations | NL reading [F] | Verification [A] |
|---|---|---|---|
| Plain GD / backprop | Eqs. 3–6, 25–26; App. D.1 Eqs. 43–45 | 1-level memory. Each layer ℓ maps its input x̂_{ℓ−1} to its local error δ_ℓ = J_{φ_ℓ}(z_ℓ)ᵀ W_{ℓ+1}ᵀ δ_{ℓ+1} (Eq. 43) through the proximal objective ⟨W x̂_{ℓ−1}, δ_ℓ⟩ + (1/2η)‖W − W_ℓt‖² (Eq. 45). | Algebra correct (proximal form of a linearised step). |
| Momentum | Eqs. 7–11, 17–18; App. D.2 Eqs. 47–48 | 2-level. With α = 1, m is GD on min_m ⟨m ∇Lᵀ, I⟩ (Eq. 18), a "key-less" or "value-less" memory of gradients. α ≠ 1 is equivalent to adding ℓ2 regularisation on m (p. 30). | Eq. 17 is the standard heavy-ball form. **Eqs. 7–8 have a sign error**: W_{t+1} = W_t − m_{t+1} with m_{t+1} = m_t − η∇ gives gradient *ascent*. Eq. 10 is inconsistent in sign and scale with Eq. 8 (§7.10). |
| Preconditioned momentum | Eqs. 19–20; App. D Eqs. 52–55 | Value P_i makes the memory map gradients to P_i: m_{i+1} = α m_i − η P_i ∇L (Eq. 20). Generally, P is a memory mapping gradients g to a coordinate system ĝ (Eq. 54), optionally learned by GD (Eq. 55). Adam and AdaGrad correspond to the "identity mapping" choice (p. 31). | Eq. 20 follows from Eq. 19 with α = 1. Eq. 55 has an index typo (P_{t+1} on both sides). |
| Delta-rule momentum | Eqs. 21–22 | Inner objective ‖m ∇Lᵀ − P‖² gives m_{i+1} = (α I − ∇Lᵀ∇L) m_i − η P ∇L: a state-dependent decay that lets the momentum "manage its limited capacity" [64]. | The derivation is not shown. The Gram term carries no step size, and its multiplication order and the sign of the P term do not follow directly from Eq. 21 without unstated conventions (§7.10). No experiment in this version; arXiv has only a 2-D toy (arXiv Fig. 4). |
| DMGD (Deep Momentum GD) | Eq. 23 | Replace the matrix-valued momentum with an MLP m(·) that has its own inner objective L^(2) (for example ⟨m(u_iᵀ), 1⟩); the update is W_{i+1} = W_i + m_{i+1}(u_i). | Specification only. |
| Non-linear outputs; Muon | Eq. 24; App. D Eqs. 56–58 | W_{i+1} = W_i + σ(m_{i+1}(u_i)). With σ = Newton–Schulz and m linear, this "is equivalent to Muon [34]". App. D: Newton–Schulz is the result of one GD step on ‖P(g)ᵀP(g) − I‖²_F (Eq. 57) with O_0 = g, "which recovers the 3-degree polynomial" (Eq. 58). | Checked. One GD step from O_0 = g on ‖OᵀO − I‖² gives O_1 = (1+2ζ)g − 2ζ g gᵀ g. With ζ = 1/4 this is the classical cubic Newton–Schulz step 1.5g − 0.5 g gᵀ g. The (O_i − g_t) term in Eq. 58 implies a proximity term that Eq. 57 does not contain; at O_0 = g it vanishes. **[A, background, UNVERIFIED here]** Public Muon implementations use a tuned quintic iteration, so "equivalent to Muon" holds only for the cubic variant. |
| Adam (and RMSProp, SignSGD, NAdam, AMSGrad, RAdam, Lion, AdaGrad, Shampoo, SOAP) | p. 8; App. D.2, p. 30 | "Adam is the optimal associative memory for the L2 regression objective on models' gradients"; the others are "also instances of an associative memory that aims to compress the gradients" (p. 30). | **No derivation in the NeurIPS version.** The arXiv App. B (arXiv Eqs. 100–105) defines L̃_t = Σ_i ‖m ⊙ g_i − P_t‖² + λ‖m‖² with P_t = sqrt(Σ g²). The closed-form minimiser, in the λ → 0 limit and with an explicit "≈", gives an update proportional to M̃ / sqrt(H). The accumulators there are un-decayed sums, closer to AdaGrad with momentum, and the step from that to Adam's EMAs and bias correction is not shown. **[A]** The result is "Adam minimises a target built to yield Adam". It is a valid interpretation, not an independent optimality result. I read this derivation in garbled extracted text, so details may be imperfect. |

### (f) The new delta-rule-style GD (Eqs. 27–29)
- **[F]** Starting from the dot-product reading of backprop (Eq. 26), the authors argue that it "cause[s] ignoring the dependencies of data samples", which matters "when we use optimizer in the token space as they are not independent". They replace it with an L2 regression objective, `min_W ‖W x_t − ∇_{y_t}L(W_t; x_t)‖²` (Eq. 27), taken with one GD step. The result (Eqs. 28–29) is:
  W_{t+1} = W_t (I − x_t x_tᵀ) − η_{t+1} ∇_{W_t} L(W_t; x_t) = W_t (I − x_t x_tᵀ) − η_{t+1} ∇_{y_t}L ⊗ x_t.
  "Later, we use this optimizer as the internal optimizer of our HOPE architecture." In App. E it appears as "DGD with weight decay": M_t = M_{t−1}(α_t I − η_t k_t k_tᵀ) − η_t ∇L (Eq. 71).
- **[A] Derivation check.** One GD step of size η on ½‖W x − u‖² gives W(I − η x xᵀ) + η u xᵀ. Eq. 28 therefore holds only if (i) the target is u = −∇_y L (the arXiv version defines u_t = −∇_y L, arXiv §4.5), **not** +∇_y L as Eq. 27 is printed, and (ii) the step size on the decay term is 1, or ‖x‖ = 1 with the projection taken in full. The arXiv App. C derives a proximal (implicit) version for ‖x‖² = λ using Sherman–Morrison, with a rescaled step size η′.
- **[A] Interpretation.** The factor (I − η x xᵀ) is the delta-rule or *normalised-LMS*-type projection. Before writing the new association, it removes the part of W that responds to the current input direction. HOPE L2-normalises q and k (p. 34), so with ‖k‖ = 1 and 0 < η ≤ 1 the factor is a contraction along k and the identity elsewhere, which is stable. With unnormalised inputs, η‖x‖² > 2 makes the factor expansive. The paper does not discuss this condition.
- **[A] Status.** The rule is not analysed as an *optimiser* for weights trained on a loss: no convergence statement, and no discussion of the implicit input-dependent weight decay it introduces. The NeurIPS version has no standalone evaluation. arXiv Table 6 reports "w/o DGD" as an ablation of HOPE.

### (g) Continuum Memory System (CMS; Eqs. 30–31; App. C)
- **[F] Definition (p. 9).** A chain of MLP blocks MLP^(f_1), …, MLP^(f_k) with frequencies f_ℓ and chunk sizes C^(ℓ). The output is y_t = MLP^(f_k)(… MLP^(f_1)(x_t)) (Eq. 30), with normalisations omitted. Block ℓ's parameters are updated every C^(ℓ) steps by the accumulated "error component" f(θ; x_t) of an arbitrary optimiser (for example ∇L) over the last chunk, and are otherwise frozen (Eq. 31). A Transformer MLP is the special case k = 1 with frequency 0 after pre-training. Interpretation: each θ^(f_ℓ) "compress[es] their own context into their parameters" and is "a representative of abstract knowledge of their context".
- **[F] Variants (App. C, pp. 28–29).**
  - *Nested CMS* (Eq. 40). The initial state of level s+1 is meta-learned in level s, `θ_0^(f_{s+1}) = argmin_Φ E_{T∼C^(s)}[ℓ(Θ, T; Φ)]`, and is re-initialised after ⌈C^(s)/C^(s+1)⌉ steps. Claimed to give "higher-order in-context learning".
  - *Sequential CMS* (Eq. 41). Blocks are in series, and all initial states are meta-learned by backpropagation at the lowest-frequency level C^(1). "The most persistent knowledge of all components is the compression of the same context flow."
  - *Independent (head-wise) CMS* (Eq. 42). Parallel blocks with different context lengths, combined as y_t = Agg(MLP^(f_k)(x_t), …, MLP^(f_1)(x_t)), for example by a learnable weighted sum.
- **[F] Continual-learning argument (p. 29).** Knowledge overwritten in MLP^(f_s) survives in other blocks MLP^(f_{s′}), s′ < s. Backpropagation into initial states can "circle back the knowledge", "resulting in a loop through time dimension, and so hardly forgetting important knowledge". The argument is **verbal only**.
- **[F] Efficiency argument (p. 29).**
  1. Only blocks approaching their scheduled update are updated. For a Transformer with CMS (4 levels, highest frequency f̂, L_layer layers, width d_in) the average update cost is O((1/f̂) · (L_layer/5) · d_in²) parameters.
  2. Inside a chunk there is no sequential dependency, which "unlocks sequence parallelization", following the training procedures of [28, 65].
- **[A] Gaps.**
  1. The **C^(ℓ) definition on p. 9 is circular as printed** (C^(ℓ) := max C^(ℓ)/f_ℓ); the arXiv version corrects it to max_i C^(i)/f_ℓ.
  2. The **objective behind f(θ; x_t) at test time is unspecified**. If it is the language-modelling loss, test-time CMS updates need backward passes through the network at inference.
  3. The paper does not say **whether CMS blocks actually update at evaluation time** or only during pre-training. If only during pre-training, CMS reduces to a *multi-rate gradient-accumulation schedule* across layers.
  4. The paper does not say **which App. C variant HOPE uses**.
  5. The factor 5 in the O(·) bound is unexplained. The bound counts parameters touched, not FLOPs, activation memory, or per-stream weight copies in batched inference.
  6. The level-indexing convention conflicts with Figure 3 (§7.10, item E21).

### (h) Self-modifying Titans (App. E, Eqs. 59–77)
- **[F] Base parametric memory (Eqs. 59–61).** Static projections k_t = x_t W_k, v_t = x_t W_v, q_t = x_t W_q, η_t = x_t W_η, α_t = x_t W_α; inner problem min_M L(M; k_t, v_t); read-out y_t = M_t q_t.
- **[F] Adaptive projections (Eqs. 62–65).** Each projection becomes a memory M_□ (□ ∈ {k, v, q, η, α}) updated in context with *shared* values v_t. The memory reads out y_t = M_mem,t(q_t). All initial states M_□,0 are meta-learned across sequences, which the authors call "essential for both fast-adaption, training stability, robustness to noise" (p. 32).
- **[F] Self-modification (Eqs. 66–68).** Each memory generates its *own* target value, v̂_□,t = M_□,t−1(v_t) (Eq. 67), and is trained on min L(M_□; k_t, v̂_□,t) (Eq. 68). The design is motivated by self-referential weight matrices [94, 115, 116]. q_t = x_t W_q "is the only non-adaptive projection".
- **[F] Objective and optimiser (Eqs. 69–72).** L(M; k, v) = ‖M(k) − v‖²₂, optimised with "DGD with weight decay": M_□,t = M_□,t−1(α_t I − η_t k_t k_tᵀ) − η_t ∇L(M_□,t−1; k_t, v̂_□,t) (Eq. 71). Every memory is a 2-layer residual MLP, M_□(·) = (·) + W_□,1 σ(W_□,2(·)) (Eq. 72).
- **[F] Chunk-wise parallel training (E.1, Eqs. 73–75).** Update frequency f_□ = L/C_□, with two chunk sizes: one for M_memory and one for all other memories. Their values are not reported. Keys, values, learning rates and decays for a chunk are generated from the states at the chunk boundary, and gradients are taken "with respect to the last state of the previous chunk". This permits the "fast parallelizable dual form" of [28, 65].
- **[F] Linear special cases.** Dot-product objective (Eq. 76) and L2 objective (Eq. 77).
- **[F] Relation to prior work (App. A, p. 26).** HOPE "can be seen as the generalization of SRWM [94]". It uses neural-network memories, a data-dependent gate, and "gradient descent with momentum", and it is parallelisable where SRWM is not.
- **[A] Issues.**
  1. **No momentum term appears in Eqs. 71, 74 or 81**, although App. A claims momentum. The arXiv ablation "w/o Momentum" (arXiv Table 6) suggests that the implementation has one.
  2. **M_q is in the update set (□ includes q) but has no forward role**, because q_t = x_t W_q.
  3. For MLP memories, "M_□,t−1(α_t I − η_t k_t k_tᵀ)" is defined only for a matrix. The paper does not say which weight matrix the decay multiplies.
  4. **The chunk index C×⌈t/C⌉ in Eqs. 73–74 and 77 refers to the end of the *current* chunk**, a future state. The text says "last state of the previous chunk", which corresponds to C×⌊(t−1)/C⌋. A literal implementation would leak future information.
  5. Eq. 76 has a sign error (§7.10).
  6. The parameterisation of η_t and α_t (range, positivity, scalar or vector) is not specified.

### (i) HOPE (Eqs. 78–82, Figure 3) and Hope-Attention
- **[F] Forward pass (p. 34).** o_t = M_mem,t−1(q_t), with k_t, v_t, η_t, α_t from their memories (Eqs. 78–79); v̂_□,t = M_□,t−1(v_t) (Eq. 80); DGD-with-decay updates (Eq. 81); then a CMS chain y_t = MLP^(f_k)(… MLP^(f_1)(o_t)) (Eq. 82). In the experiments, q and k are L2-normalised and local convolutions with window 4 are used; their placement is not stated.
- **[F] Figure 3 (p. 10)**, four panels.
  - *Hope in NL.* A stack of levels. The bottom two have "Chunk Length: 16, BPTT Length: L, Frequency: 1M". Then "Chunk 1M, BPTT b_1, Frequency 16", a "⋮", and the top "Chunk 16M, BPTT 1, Frequency 1".
  - *Hope in DL.* Linear q, k, v → Self-Modifying Titans → High-, Mid- and Low-Frequency FFN.
  - *Transformers in NL.* Projections and MLP: "Chunk ∞, BPTT 1, Frequency 0 (1 in pre-training)". Attention: "Chunk 1, BPTT 1, Frequency ∞".
  - *Transformers in DL.* The standard block.
  - Caption: "while self-modifying Titans is a replacement for the attention block, CMS is a replacement for the static MLP block."
- **[A] Reading Figure 3.** In the HOPE panel, chunk × frequency = 16M in every row, so "frequency" there means updates per 16M tokens. In the Transformer panel attention has "chunk 1, frequency ∞". Under the HOPE-panel convention it would be 16M; under Def. 2 it would be 1 per token. "BPTT Length" is not defined anywhere in the text. Whether 1M/16M are the values actually used for Table 1 is not stated.
- **[F] Hope-Attention (p. 34):** "we simply replace the self-modifying Titans with softmax global attention". **No Hope-Attention result is reported in the NeurIPS version.** It appears in the arXiv NIAH table.

### (j) Appendix B reformulations (pp. 26–28)
| Model family | Equation | Inner objective / optimiser [F] | Notes [A] |
|---|---|---|---|
| Softmax attention | Eq. 33 | Non-parametric solution of the similarity-weighted L2 regression Σ s(k_i, q)‖v_i − M‖², which is the Nadaraya–Watson estimator [96, 97]. | Correct and standard. Eq. 34 writes s(k_i, q_i) in the objective but s(k_i, q) in the solution. |
| Sliding-window attention | Eq. 34 | The same objective restricted to the last c tokens. | — |
| Hebbian RNNs (linear attention, RetNet, RWKV, lightning attention) | Eq. 35 | L̃ = −2⟨M k, v⟩, GD with weight decay α_t: M_t = α_t M_{t−1} + η_t v_t φ(k_t)ᵀ. Variants differ in α_t and kernel φ [60, 61, 81, 99–101]. | Correct up to absorbed constants. |
| Delta-rule RNNs (DeltaNet, Longhorn, RWKV-7) | Eq. 36 | L̃ = ‖M k − v‖², retention ‖M − M_{t−1}‖², SGD: M_t = (I − η k kᵀ) M_{t−1} + η v kᵀ. Other retention gates, ℓ_q decay or multi-step GD give further variants [58, 59, 65, 67, 82, 85, 91, 92]. | With the M k convention the rule is M_{t−1}(I − η k kᵀ) + η v kᵀ. The printed left multiplication assumes a transposed convention. |
| Oja's rule (OjaNet [102]) | Eqs. 37–38 | L̃ = −2⟨M k, v⟩ + ‖Mᵀ v‖²; one GD step. | As printed, v(φ(k)ᵀ − Mᵀ v) subtracts a column from a row. The intended form is v(φ(k) − Mᵀ v)ᵀ. |
| Non-Euclidean (Lp) | prose | L_p regression objective (Miras [58]). | — |
| Omega rule (Atlas [68]) | Eq. 39 | Window of c cached inputs with weights γ_{t,i}. | As printed, Eq. 39 subtracts loss *values*, not gradients, and evaluates them at M_t: a missing ∇. |
| Note on gating (p. 28) | prose | When the memory's initial state is not meta-learned, output gating by a linear layer "acts as a persistent memory and the initialization of the memory module". | Conjecture; no evidence offered. |

---

## 5. HOPE architecture specification (per block, as far as the NeurIPS version specifies it)

"Meta-learned" means trained in the outer loop by AdamW on next-token prediction (App. F) and frozen at inference. "In-context" means updated during the forward pass over a sequence by the inner rule. "NS" means not specified in the NeurIPS version.

| # | Component | Input → Output | Level / update frequency | Parameters | Meta-learned vs in-context | Source |
|---|---|---|---|---|---|---|
| 1 | Token embedding and LM head | token id ↔ ℝ^d | Outer (pre-training); one update per optimiser step; frequency 0 after training | Vocab 32K × d (tied or untied: NS) | Meta-learned | App. F |
| 2 | Local convolution | sequence → sequence (window 4) | Outer | NS (placement NS) | Meta-learned | p. 34 |
| 3 | Query projection W_q | x_t → q_t (then L2-normalised) | Outer | d × d (head split NS) | Meta-learned; "only non-adaptive projection" | Eqs. 66, 78; p. 34 |
| 4 | M_k (2-layer residual MLP) | x_t → k_t (L2-normalised) | Inner; updated every C_other tokens (chunk-wise) | W_k,1, W_k,2 (hidden width NS) | Initial state M_k,0 meta-learned; state updated in context by Eq. 81 | Eqs. 72, 78, 81 |
| 5 | M_v | x_t → v_t | Inner, C_other | W_v,1, W_v,2 | as row 4 | Eqs. 78, 81 |
| 6 | M_η | x_t → η_t (inner learning rate) | Inner, C_other | W_η,1, W_η,2 (output shape and range NS) | as row 4 | Eqs. 79, 81 |
| 7 | M_α | x_t → α_t (retention / weight decay) | Inner, C_other | W_α,1, W_α,2 (range NS) | as row 4 | Eqs. 79, 81 |
| 8 | M_q | (no forward use) | Inner, C_other | W_q,1, W_q,2 | Listed as updated (□ includes q) but unused: an ambiguity | Eqs. 68, 81 |
| 9 | M_memory | q_t → o_t | Inner; updated every C_mem tokens | W_mem,1, W_mem,2 | Initial state meta-learned; updated in context | Eqs. 78, 81 |
| 10 | Self-generated targets | v_t → v̂_□,t = M_□,t−1(v_t) for each □ | Same as each memory | none (reuses M_□) | — | Eq. 80 |
| 11 | Inner objective and optimiser | (k_t, v̂_□,t) → update | Per chunk | Scalars from rows 6–7 | ‖M(k) − v̂‖², DGD with decay: M ← M(αI − η k kᵀ) − η∇L. Momentum is claimed in App. A but absent from the equation. | Eqs. 69–71, 81; App. A |
| 12 | CMS block MLP^(f_1) | o_t → h¹_t | Highest CMS frequency; chunk C^(1) (Figure 3 suggests 16 tokens) | MLP weights θ^(f_1) (width NS) | Initial state meta-learned (variant NS); updated every C^(1) steps by Eq. 31 (objective at test time NS) | Eqs. 30–31, 82; Fig. 3 |
| 13 | CMS blocks MLP^(f_2) … MLP^(f_k) | h^{ℓ−1}_t → h^ℓ_t | Successively lower frequencies (Figure 3: 1M- and 16M-token chunks) | θ^(f_ℓ); **k is NS** | as row 12 | Eqs. 30–31, 82; Fig. 3 |
| 14 | Normalisation and residuals around the block | — | Outer | NS ("removed for clarity") | Meta-learned | p. 34 |
| 15 | Block stacking | depth "Block" | — | Table 2: 24 blocks at 760M, 18 at 1.3B (if Table 2 refers to HOPE; not stated) | — | Table 2 |

**[A] Bottom line.** Many dimensions are unspecified: the hidden widths of the six inner MLPs, the CMS depth k and widths, the chunk sizes C_mem and C_other used in Table 1, the parameterisation of η and α, the normalisation and residual layout, and how parameter counts were matched to the "760M"/"1.3B" labels. The architecture is therefore **not reproducible from the NeurIPS text alone**.

---

## 6. Experimental methodology

### 6.1 Setup (App. F, p. 35; Table 2; checklist)
| Item | Reported [F] | Not reported |
|---|---|---|
| Evaluation sets | WikiText [69], LAMBADA [70], PIQA [71], HellaSwag [72], WinoGrande [73], ARC-e and ARC-c [74], SIQA [75], BoolQ [117] | Splits, harness, shot count (presumably zero-shot), prompt formats |
| Training data | "a mixture of FineWeb-Edu [120] and long-context documents" | Mixture ratio, the long-context source, deduplication, context length |
| Tokeniser / vocab | Vocabulary 32K | Tokeniser identity |
| Model sizes | about 760M / 30B tokens and about 1.3B / 100B tokens (Table 1). Table 2 configurations: 170M (12 blocks, d 768, 16 heads, LR 3e-3, 15B tokens), 340M (24, 1024, 16, 1.5e-3, 15B), 760M (24, 1536, 16, 1.25e-3, 30B), 1.3B (18, 2048, 8, 7e-4, 100B) | Whether Table 2 is HOPE's configuration or a shared one; actual parameter counts per model |
| Optimiser | AdamW, "tuned learning rate for each model", "default optimizer configuration as in Behrouz et al. [28]" | Batch size, schedule, warm-up, weight decay, β values, gradient clipping (all deferred to [28]) |
| Objective | Standard next-token prediction | — |
| Hardware | "TPUv5" (checklist Q8, p. 22) | TPU variant, chip count, wall-clock, memory, total compute |
| Metrics | ppl ↓ (Wiki, LMB); acc ↑ (LMB, PIQA, Wino, ARC-e, SIQA, BoolQ); acc_n ↑ (Hella, ARC-c); Avg ↑ | How Avg is computed (inferred in §6.4 as the mean of the 8 accuracy columns) |
| Seeds / variance | Checklist Q7 claims "results computed over multiple runs" | No seeds, no error bars, no number of runs |

**[F, background from the verified Titans source]** Titans (arXiv:2501.00663v1, the source of the 760M baselines) states that its models were trained on FineWeb-Edu (30B tokens at 760M), with a 32K vocabulary, 4K training length, AdamW at learning rate 4e-4 with cosine schedule, 0.5M-token batches and weight decay 0.1. This differs from NL's stated mixture and from NL Table 2's peak learning rates. **[A]** So the HOPE row and the copied baseline rows are not established to share data, context length or learning rate.

### 6.2 Table 1 reproduced exactly (p. 10)
Table 1: Performance of HOPE and baselines on language modeling and common-sense reasoning tasks. Hybrid models are marked with ∗.

| Model | Wiki. ppl ↓ | LMB. ppl ↓ | LMB. acc ↑ | PIQA acc ↑ | Hella. acc_n ↑ | Wino. acc ↑ | ARC-e acc ↑ | ARC-c acc_n ↑ | SIQA acc ↑ | BoolQ acc ↑ | Avg. ↑ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| *760M params / 30B tokens* | | | | | | | | | | | |
| Transformer++ | 25.21 | 27.64 | 35.78 | 66.92 | 42.19 | 51.95 | 60.38 | 32.46 | 39.51 | 60.37 | 48.69 |
| RetNet | 26.08 | 24.45 | 34.51 | 67.19 | 41.63 | 52.09 | 63.17 | 32.78 | 38.36 | 57.92 | 48.46 |
| DeltaNet | 24.37 | 24.60 | 37.06 | 66.93 | 41.98 | 50.65 | 64.87 | 31.39 | 39.88 | 59.02 | 48.97 |
| TTT | 24.17 | 23.51 | 34.74 | 67.25 | 43.92 | 50.99 | 64.53 | 33.81 | 40.16 | 59.58 | 47.32 |
| Samba∗ | 20.63 | 22.71 | 39.72 | 69.19 | 47.35 | 52.01 | 66.92 | 33.20 | 38.98 | 61.24 | 51.08 |
| Titans (LMM) | 20.04 | 21.96 | 37.40 | 69.28 | 48.46 | 52.27 | 66.31 | 35.84 | 40.13 | 62.76 | 51.56 |
| HOPE (ours) | 20.53 | 20.47 | 39.02 | 70.13 | 49.21 | 52.70 | 66.89 | 36.05 | 40.71 | 63.29 | 52.26 |
| *1.3B params / 100B tokens* | | | | | | | | | | | |
| Transformer++ | 18.53 | 18.32 | 42.60 | 70.02 | 50.23 | 53.51 | 68.83 | 35.10 | 40.66 | 57.09 | 52.25 |
| RetNet | 19.08 | 17.27 | 40.52 | 70.07 | 49.16 | 54.14 | 67.34 | 33.78 | 40.78 | 60.39 | 52.02 |
| DeltaNet | 17.71 | 16.88 | 42.46 | 70.72 | 50.93 | 53.35 | 68.47 | 35.66 | 40.22 | 55.29 | 52.14 |
| Samba∗ | 16.13 | 13.29 | 44.94 | 70.94 | 53.42 | 55.56 | 68.81 | 36.17 | 39.96 | 62.11 | 54.00 |
| Titans (LMM) | 15.60 | 11.41 | 49.14 | 73.09 | 56.31 | 59.81 | 72.43 | 40.82 | 42.05 | 60.97 | 56.82 |
| HOPE (ours) | 15.11 | 11.63 | 50.01 | 73.29 | 56.84 | 60.19 | 72.30 | 41.24 | 42.52 | 61.46 | 57.23 |

### 6.3 Per-metric winners and HOPE's margin over the best baseline (my computation)
For perplexity the margin is reported as HOPE − best (negative is better). For accuracy, positive is better.

| Metric | 760M winner | Best baseline (value) | HOPE | HOPE − best baseline | 1.3B winner | Best baseline (value) | HOPE | HOPE − best baseline |
|---|---|---|---|---|---|---|---|---|
| Wiki ppl ↓ | **Titans** | Titans (20.04) | 20.53 | +0.49 (+2.45 %, worse) | **HOPE** | Titans (15.60) | 15.11 | −0.49 (−3.14 %, better) |
| LMB ppl ↓ | **HOPE** | Titans (21.96) | 20.47 | −1.49 (−6.79 %) | **Titans** | Titans (11.41) | 11.63 | +0.22 (+1.93 %, worse) |
| LMB acc | **Samba∗** | Samba (39.72) | 39.02 | −0.70 | **HOPE** | Titans (49.14) | 50.01 | +0.87 |
| PIQA | **HOPE** | Titans (69.28) | 70.13 | +0.85 | **HOPE** | Titans (73.09) | 73.29 | +0.20 |
| Hella acc_n | **HOPE** | Titans (48.46) | 49.21 | +0.75 | **HOPE** | Titans (56.31) | 56.84 | +0.53 |
| Wino | **HOPE** | Titans (52.27) | 52.70 | +0.43 | **HOPE** | Titans (59.81) | 60.19 | +0.38 |
| ARC-e | **Samba∗** | Samba (66.92) | 66.89 | −0.03 | **Titans** | Titans (72.43) | 72.30 | −0.13 |
| ARC-c acc_n | **HOPE** | Titans (35.84) | 36.05 | +0.21 | **HOPE** | Titans (40.82) | 41.24 | +0.42 |
| SIQA | **HOPE** | TTT (40.16) | 40.71 | +0.55 | **HOPE** | Titans (42.05) | 42.52 | +0.47 |
| BoolQ | **HOPE** | Titans (62.76) | 63.29 | +0.53 | **Samba∗** | Samba (62.11) | 61.46 | −0.65 |
| **Avg** | **HOPE** | Titans (51.56) | 52.26 | **+0.70 (+1.36 %)** | **HOPE** | Titans (56.82) | 57.23 | **+0.41 (+0.72 %)** |

- **[A]** HOPE wins 7 of 10 individual metrics at each scale and the Avg at both. The paper's sentence "HOPE demonstrate a very good performance across all the scales and benchmark tasks, outperforming both Transformers and recent modern recurrent neural networks" (p. 10) **overstates the table**: HOPE loses Wiki ppl, LMB acc and ARC-e at 760M, and LMB ppl, ARC-e and BoolQ at 1.3B.
- **[A]** HOPE's Avg margin over Titans *shrinks* with scale (+0.70 at 760M, +0.41 at 1.3B) in the NeurIPS numbers. The arXiv §9.3 claims the opposite ("with scaling the parameters, Hope show higher performance gain"); in arXiv Table 2 the margins are +0.60 and +1.22 (§6.9). The scaling claim therefore depends on which version's numbers are used.
- **[A]** The p. 10 attribution of HOPE's gains to "dynamically changing the key, value, and query projections" is untested here, and it partly contradicts App. E, where q is non-adaptive. The NeurIPS version has no ablation.

### 6.4 Arithmetic check of the Avg column
Avg equals the mean of the 8 accuracy columns, to ±0.011, for 12 of the 13 rows. **The exception is TTT (760M): reported 47.32, recomputed 49.37 (difference −2.05).** With the corrected value, TTT ranks above Transformer++, RetNet and DeltaNet at 760M. The same 47.32 appears in Titans Table 1 (verified) and is repeated in arXiv Table 2. In arXiv Table 2 the Comba 1.3B Avg is also inconsistent: reported 55.39, recomputed 55.51.

### 6.5 Provenance of the baseline numbers (verified against source PDFs from arxiv.org)
| NeurIPS Table 1 rows | Source and match | How verified |
|---|---|---|
| 760M: Transformer++, RetNet, DeltaNet, TTT, Samba∗, Titans (LMM) | **Identical to two decimals**, all 11 columns, to Titans (arXiv:2501.00663v1) Table 1, "760M params / 30B tokens" block | Downloaded PDF, pdftotext, line-by-line comparison |
| 1.3B: Transformer++, RetNet, DeltaNet, Samba∗ | **Identical to two decimals** to Miras (arXiv:2504.13173v1), 1.3B/100B block | Same |
| 1.3B: Titans (LMM) | Agrees with Atlas (arXiv:2505.23735v1), 1.3B block, which prints one decimal (15.60, 11.41, 49.1, 73.1, 56.3, 59.8, 72.4, 40.8, 42.1, 61.0, 56.82) | Same; I did not find a two-decimal source |

**[A] Implication.** Table 1 is a cross-paper comparison, not a controlled experiment. HOPE's stated training data (a FineWeb-Edu plus long-context mixture) differs from what Titans reports for its 760M baselines (FineWeb-Edu). Learning rates also differ: NL Table 2 gives 1.25e-3 at 760M against 4e-4 in Titans. The paper does not disclose that the baselines are reused.

### 6.6 Baselines listed in App. F but absent from Table 1; stronger prior results omitted
- **[F]** App. F lists RWKV-7 [118], Comba [67], Miras [58] and DLA [68] as baselines. **None appears in Table 1.** TTT is absent at 1.3B. All appear in arXiv Table 2.
- **[F, verified from source PDFs]** Overlapping authors reported other results under the same nominal labels that NeurIPS Table 1 does not include:

| Source | Scale | Model | Wiki ppl | LMB ppl | Avg | Compared with HOPE's NeurIPS Avg |
|---|---|---|---|---|---|---|
| Titans Table 1 | 760M | Titans (MAC) | 19.93 | 20.12 | 52.51 | above 52.26 |
| Titans Table 1 | 760M | Titans (MAG) | 18.61 | 19.86 | 52.50 | above 52.26 |
| Titans Table 1 | 760M | Gated DeltaNet-H2∗ | 19.88 | 20.83 | 51.49 | below |
| Atlas Table | 760M | OmegaNet | 19.16 | 20.14 | 52.56 | above |
| Atlas Table | 760M | Atlas | 18.92 | 21.01 | 52.77 | above |
| Atlas Table | 760M | Atlas++ | 19.04 | 20.03 | 53.09 | above |
| Atlas Table | 1.3B | Atlas | 14.97 | 10.98 | 57.62 | above 57.23 |
| Atlas Table | 1.3B | Atlas++ | 14.40 | 10.72 | 58.03 | above |
| Atlas Table | 1.3B | Dot (Transformer-like) | 15.28 | 11.96 | 57.35 | above |
| Atlas Table | 1.3B | OmegaNet | 14.91 | 11.26 | 57.23 | equal |
| Atlas Table | 1.3B | Gated DeltaNet-H2∗ | 15.91 | 12.55 | 56.18 | below |

**[A]** These are also cross-paper numbers: Atlas describes its training data as "FineWeb" with 4K context. They do not prove HOPE is worse. They do show that the choice of baselines in Table 1 is favourable to HOPE. Titans MAC/MAG are marked as hybrids at smaller scales in the Titans paper, and HOPE is not a hybrid; but Samba∗, a hybrid, *is* included in Table 1.

### 6.7 Table 2 configurations without results
**[F]** The 170M and 340M configurations (15B tokens) have no results anywhere in the NeurIPS version. **[A]** The 1.3B configuration has fewer blocks (18) and heads (8) than 760M (24 blocks, 16 heads). That is plausible for a width-scaled design but unexplained. Back-of-envelope: about 12·d² parameters per standard block plus the embedding gives roughly 0.11–0.14B (170M), 0.34B, 0.73B and 1.0–1.1B. HOPE's extra inner memories and CMS levels must change these counts, and the paper does not say how parameters were matched.

### 6.8 Experiments promised but absent in the NeurIPS version
| Promise | Location | Present? |
|---|---|---|
| Continual learning and long-context reasoning results | Abstract | No |
| "Experiments on optimizers, emergence of in-context learning, continual learning abilities of HOPE, ablation studies, long-context tasks, etc. in the appendix" | §4, p. 10 | No (Appendices A–F contain none) |
| AdamW example of the =_f relation | §2.2, p. 7 | No |
| Hope-Attention results | App. E, p. 34 | No |
| Discussion of data dependency "in Appendix D" | §2.3, p. 9 | No (App. D does not discuss it) |
| "Our variant of gradient descent in Appendix B" | §3, p. 9 | Mis-reference (it is §2.3, Eqs. 27–29) |
| Code "provided in the supplementary materials" | Checklist Q6 | Not available. Checklist Q5 answers "No" to open code. |

### 6.9 Cross-version discrepancy: NeurIPS Table 1 against arXiv Table 2 (same nominal settings)
| Model | Scale | NeurIPS Wiki / LMB-ppl / Avg | arXiv Wiki / LMB-ppl / Avg | Change |
|---|---|---|---|---|
| Transformer++ | 760M | 25.21 / 27.64 / 48.69 | 24.18 / 24.27 / 50.11 | changed |
| RetNet | 760M | 26.08 / 24.45 / 48.46 | 25.77 / 24.19 / 48.19 | changed |
| DeltaNet | 760M | 24.37 / 24.60 / 48.97 | 24.52 / 24.38 / 49.63 | changed |
| TTT | 760M | 24.17 / 23.51 / 47.32 | 24.17 / 23.51 / 47.32 | identical (incl. Avg error) |
| Samba∗ | 760M | 20.63 / 22.71 / 51.08 | 21.07 / 22.85 / 51.46 | changed |
| Titans | 760M | 20.04 / 21.96 / 51.56 | 20.08 / 21.52 / 51.68 | changed |
| **HOPE** | 760M | 20.53 / 20.47 / 52.26 | **18.68** / 20.07 / 52.28 | changed (Wiki −1.85) |
| Transformer++ | 1.3B | 18.53 / 18.32 / 52.25 | 17.92 / 17.73 / 53.38 | changed |
| RetNet | 1.3B | 19.08 / 17.27 / 52.02 | 18.91 / 17.04 / 52.60 | changed |
| DeltaNet | 1.3B | 17.71 / 16.88 / 52.14 | 18.62 / 17.10 / 51.39 | changed |
| Samba∗ | 1.3B | 16.13 / 13.29 / 54.00 | 16.15 / 13.21 / 54.46 | changed |
| Titans | 1.3B | 15.60 / 11.41 / 56.82 | 15.60 / 11.41 / 56.82 | identical |
| **HOPE** | 1.3B | 15.11 / 11.63 / 57.23 | **14.39 / 10.08 / 58.04** | changed |

**[A]** Neither version explains why the numbers changed. In the NeurIPS version, Titans beats HOPE on Wiki ppl at 760M; in the arXiv version, HOPE beats Titans by 1.40 ppl. Any later citation of "HOPE results" must state which version's numbers it uses.

### 6.10 Approximate noise floor (no variance is reported)
**[A, with UNVERIFIED background on evaluation-set sizes]** I assume the commonly used evaluation-split sizes: LAMBADA 5,153; PIQA val 1,838; HellaSwag val 10,042; WinoGrande dev 1,267; ARC-e test 2,376; ARC-c test 1,172; SIQA val 1,954; BoolQ val 3,270. Binomial test-set standard errors at HOPE's accuracies are then about 0.5–1.4 points. The unpaired SE of a difference is about 0.7–2.0 points. Every HOPE − best-baseline accuracy margin in §6.3 lies between −0.73 and +1.06 of these unpaired SEs; the largest is HellaSwag at 760M (+0.75 points against SE_diff ≈ 0.71). An unpaired SE overstates the uncertainty of a paired comparison on the same items, but no per-item outputs are available to compute a paired test. Seed-to-seed training variance is *in addition* to this. **Conclusion [A]: Table 1 does not establish a statistically reliable per-task advantage. At most it shows a consistent small shift in Avg, which cannot be tested without variance estimates.**

---

## 7. Critical assessment

### 7.1 Assumptions (explicit [F] and implicit [A])
1. **[F]** Every component can be written as an associative memory optimised by (one step of) gradient descent on an inner objective (Def. 1; pp. 4–9). **[A]** This holds by construction for linear recurrences and proximal steps. Non-parametric components (attention) are admitted as "non-parametric solutions", which weakens the "everything is GD" unification.
2. **[F]** Levels are ordered by update frequency (Def. 2). **[A]** This assumes fixed, countable update events and a well-defined time unit (§7.7).
3. **[F]** Tokens are "highly correlated", so a state-dependent (delta-rule) inner optimiser is preferred (pp. 9, 33). **[A]** This is plausible, but it is used as a design rationale without measurement.
4. **[F]** Meta-learned initial states are "essential for both fast-adaption, training stability, robustness to noise in the data" (p. 32). **[A]** Asserted.
5. **[A]** Chunk-wise training (gradients taken at chunk-boundary states) is assumed to approximate the sequential rule well enough. The effect of chunk size is not reported.
6. **[A]** L2-normalised keys are implicitly needed for the DGD factor (I − η k kᵀ) to be stable (§4f).
7. **[F]** The paper focuses on online consolidation only; offline replay-like consolidation is out of scope (p. 3).

### 7.2 What is not demonstrated in the NeurIPS version
Each item below is evidenced in this version either not at all or only by prose:
- any continual-learning benefit, or any forgetting measurement;
- any long-context benefit;
- emergence or "higher-order" in-context learning;
- any benefit of the proposed optimisers (preconditioned, delta, DMGD, non-linear output);
- the optimality of Adam;
- any contribution of CMS or of self-modification in isolation (no ablations);
- any efficiency claim (no throughput, latency, memory or FLOPs);
- the expressivity claim "more levels ⇒ more expressive";
- neuroscientific plausibility;
- uniqueness of the NL decomposition.

### 7.3 Statistical reporting
**[F]** No error bars, confidence intervals, standard deviations, seeds or run counts appear anywhere in the NeurIPS version, yet checklist Q7 answers "Yes" with "we report the results computed over multiple runs". **[A]** That cannot be true for the copied baseline rows, which are single values reused from earlier papers. For HOPE no evidence of multiple runs is shown. §6.10 shows the margins sit within plausible sampling noise.

### 7.4 Inconsistencies between the checklist and the content
| Q | Answer / justification [F] | What the paper contains [F/A] |
|---|---|---|
| 1 Claims | Yes: claims match "theoretical contributions … and experimental results" | Abstract claims continual-learning and long-context results that are absent (§6.8). |
| 2 Limitations | Yes: "We discuss the limitations … in the main text" | No limitations discussion found. |
| 3 Theory | Yes: "All assumptions are stated in the body of the theorems … detailed proofs of lemmas and theorems" | The paper has **no theorems or lemmas**. |
| 4 Reproducibility | Yes: "fully discloses all the information" | Many architecture and training details are unspecified (§5, §6.1). |
| 5 Open code | No: "we provide all the details need to produce the results" | No code; details incomplete. |
| 6 Settings | Yes: "associated code are provided in the supplementary materials" | Contradicts Q5; no supplement available to me. |
| 7 Significance | Yes: "results computed over multiple runs" | No variance reported (§7.3). |
| 8 Compute | Yes: "We have used TPUv5" | No counts, memory or time. |
| 10 Broader impacts | Yes: "We provided a discussion in the Appendix" | No such appendix. |
| 12 Licenses | Yes: licenses "explicitly mention[ed]" | No dataset licences mentioned. |
| 13 New assets | "No", justified as "does not introduce new assets" | Should be NA by the checklist's own rules (minor). |

### 7.5 Reproducibility gaps
- No official code. **[F]** A GitHub search on 2026-12-16 returned three unofficial third-party repositories mentioning HOPE or Nested Learning (for example `smallhours19/nested-learning-hope`). **I did not inspect them** and they are not authoritative.
- Unspecified items: inner-MLP widths, CMS depth k, chunk sizes, the inner learning-rate and decay parameterisations, normalisation and residual layout, local-convolution placement, data mixture ratio, context length, batch size, schedule, parameter matching, evaluation harness.
- Equation errata that change behaviour if implemented literally: E2, E7, E17, E18 and E20 in §7.10.
- Numbers differ between versions (§6.9).

### 7.6 Computational cost
- **[A]** Self-modifying Titans keeps **six** in-context MLP memories (k, v, q, η, α, memory). Each is updated per chunk with an inner-loss gradient and a DGD step, and each also produces a self-generated target (one extra forward pass per memory per token). Titans, by comparison, has one deep memory. Per-token FLOPs and state memory are therefore a multiple of Titans'. No figures are given.
- **[A]** CMS at test time, if it is updated with a task-loss gradient, needs backward passes at inference and per-sequence (per-stream) copies of every adapting block's weights. In batched serving or multi-site deployment this multiplies memory by the number of concurrent streams. The O(·) argument on p. 29 counts only the parameters touched per step.
- **[A]** Training uses BPTT through inner updates ("BPTT Length: L" in Figure 3), which costs activation memory. The chunk-wise dual form trades exactness for parallelism.
- **[F]** The arXiv §9.1 acknowledges "Hope has higher memory usage". The arXiv Fig. 12 reports training time only for the optimisers (M3 slower than Muon).

### 7.7 Is the "levels" ordering well-defined in all cases?
**[A]** No. Specifically:
1. **The unit of time is ambiguous.** Def. 2 uses "one update step over one data point". In mini-batch training the outer parameters update once per batch (0.5M tokens in Titans' setting). Is a "data point" a token, a sequence or a batch? Gradient accumulation changes f.
2. **Frequency depends on the phase.** Figure 3 assigns the Transformer MLP "Frequency: 0 (1 in pre-training)". The ordering therefore changes between training and deployment, while Def. 2 treats f as a constant.
3. **Three incompatible conventions are in use.** Def. 2 counts updates per data point; E.1 sets f_□ = L/C_□, updates per *sequence*; Figure 3 counts updates per 16M tokens and gives attention "∞". Under Def. 2, per-token attention (KV-cache append) and per-token linear attention would both have f = 1 and be tied.
4. **The =_f relation is not transitive, so "levels" are not equivalence classes.** Take A, B, C with equal frequency, where C's state at t needs A's at t and B is independent of both. Then A =_f B and B =_f C, but A ≻ C. "Components in the same level have the same frequency" and "the higher the level, the lower its frequency" cannot both hold once the dependency tie-break is used.
5. **Counting updates ignores their size.** With learned η_t → 0 or α_t → 1 a component is nominally updated but informationally frozen. Data-dependent gates make the effective frequency input-dependent.
6. **Cycles.** Same-time mutual dependencies would violate asymmetry. HOPE avoids them by indexing at t−1, but the chunk-wise approximation changes the dependency graph: all memories read chunk-boundary states.
7. **The decomposition is not unique.** The paper itself gives two readings of momentum (key-less memory of gradients, or a memory mapping data to LSS; p. 5). Since any map can be written as an argmin (for example the identity as argmin ‖M − x‖²), the set of "components" is a modelling choice. Def. 2 orders components but never defines what counts as one. The paper raises uniqueness on p. 7 and leaves it open.

**Conclusion [A]:** the ordering is well-defined for simple systems with fixed schedules (GD + momentum, CMS with fixed C^(ℓ)). It is ill-defined or non-unique in general, and for learned gating.

### 7.8 Is the brain analogy load-bearing or decorative?
**[A] Mostly decorative and heuristic.** It motivates two design principles, multi-time-scale updates and a uniform, reusable structure. But:
- (i) no brain-wave band is mapped to any hyper-parameter;
- (ii) no neural data or neuroscience-derived prediction is tested;
- (iii) the online-consolidation framing is equally well served by the ML literature on fast weights and multi-timescale RNNs. That literature is cited only partly: fast-weight programmers [62, 63] are cited; for example the Clockwork RNN (arXiv:1402.3511, verified) and complementary-learning-systems theory (McClelland, McNaughton and O'Reilly 1995, Psychological Review 102:419–457, DOI 10.1037/0033-295X.102.3.419, verified) are not;
- (iv) the offline (replay) consolidation the authors themselves call "equally, or even more, crucial" is out of scope.

The analogy carries rhetorical weight (title, Figure 1, abstract) but not technical weight. Removing it changes no equation.

### 7.9 Positioning [A]
The technical core is a *synthesis*:
- fast-weight programmers [62, 63, 94];
- test-time regression / associative-memory views of sequence models [58, 59, 65, 92];
- learned or meta-learned initial states (MAML-like) [28, 65];
- delta-rule memories [63, 83, 84];
- multi-rate updates.

Most of the novelty is in the *combination*: self-generated targets for every projection memory, DGD as the inner rule, and the frequency-indexed MLP chain (CMS). It is not in the framework itself. A downstream paper should credit NL for the CMS / multi-frequency framing, and credit these earlier lines for the mechanisms.

### 7.10 Equation-level errata (NeurIPS version). Severity: C = cosmetic, S = substantive for re-implementation, R = affects reported results
| ID | Location | Issue [A] | Sev. |
|---|---|---|---|
| E1 | Eqs. 5–6 | x_{t+1} in Eq. 5 becomes x_t in Eq. 6 while ∇ stays at x_{t+1}. | C |
| E2 | Eqs. 7–9 | W_{t+1} = W_t − m_{t+1} with m_{t+1} = m_t − η∇ gives gradient ascent. Eq. 17 has the correct sign convention. | S |
| E3 | Eq. 10 | argmin −⟨m, ∇⟩ + η‖m − m_t‖² gives m = m_t + ∇/(2η): sign and scale inconsistent with Eq. 8 and with the text's "one step of GD with learning rate η". | S |
| E4 | Eqs. 15–16 | The objective is printed as +⟨M k, v⟩ although L̃ := −⟨M k, v⟩, and the text states ∇L̃ = v kᵀ (for that L̃ it is −v kᵀ). The final result (Eq. 16) is correct. | C |
| E5 | p. 7 under Eq. 17; App. D Eq. 47 | "α and η are adaptive learning and momentum rates, respectively": the roles are swapped. η_t is indexed by t in an i-recursion. | C |
| E6 | Eq. 22 | Derivation omitted. The Gram term has no step size, and its multiplication order and the sign of the P term do not follow directly from Eq. 21's objective. | S |
| E7 | Eqs. 27–28 | Target +∇_yL gives +η∇_yL xᵀ, but Eq. 28 has −η. The decay term lacks η. Consistent only with u = −∇_yL and a unit step (arXiv §4.5 uses −∇_yL and η′). | S |
| E8 | p. 9, definition of C^(ℓ) | Circular as printed (C^(ℓ) := max C^(ℓ)/f_ℓ); the arXiv version reads max_i C^(i)/f_ℓ. | S |
| E9 | Eq. 31 | The sum from t = i − C^(ℓ) to i has C^(ℓ)+1 terms (overlapping boundary). | C |
| E10 | Eq. 34 | s(k_i, q_i) in the objective, s(k_i, q) in the solution. | C |
| E11 | Eq. 36 | Left multiplication (I − η k kᵀ) M is inconsistent with the M k convention. | C |
| E12 | Eqs. 37–38 | Dimension mismatches in the Oja-rule forms. | C |
| E13 | Eq. 39 | Omega rule subtracts loss values (∇ missing) and evaluates at M_t (implicit). | S |
| E14 | Eq. 55 | P_{t+1} appears on both sides (should be P_t on the right). | C |
| E15 | Eqs. 57–58 | Eq. 58's (O_i − g_t) term needs a proximity term absent from Eq. 57. The gradient factor 4 is absorbed into ζ. | C |
| E16 | Eqs. 71, 74, 81 | Right-multiplying an MLP memory by (αI − η k kᵀ) is defined only for a matrix; which layer it applies to is not specified. | S |
| E17 | Eqs. 73–74, 77 | The index C×⌈t/C⌉ points to the current chunk's *end* (a future state). The text intends the previous chunk's last state, C×⌊(t−1)/C⌋. | S |
| E18 | Eq. 76 | With L = −⟨M k, v⟩, GD gives +η v̂ kᵀ; the printed −η v̂ kᵀ performs gradient ascent on the similarity objective. | S |
| E19 | Eqs. 66–68, 78–81 | q ∈ □ (M_q is updated), but q_t = x_t W_q is "the only non-adaptive projection". | S |
| E20 | App. A against Eqs. 71/81 | Momentum is claimed for HOPE's memory update but absent from its equations. | S |
| E21 | App. C, Eq. 41 against Fig. 3 and Eq. 30 | Eq. 41 makes level 1 the lowest frequency, but MLP^(f_1) is applied first in Eq. 30, and Figure 3 applies the *high*-frequency FFN first. §2.2's "higher level ⇒ lower frequency" adds a third convention. | S |
| E22 | Def. 2 against E.1 against Fig. 3 | Three different frequency units (§7.7 item 3). | S |
| E23 | p. 6 | "No backpropagation through" inner memory, contradicted by standard training and by Figure 3's "BPTT Length: L" (§4a). | S |
| E24 | p. 29 | Unexplained factor 5 in O((1/f̂)(L_layer/5)d_in²). | C |
| E25 | §3 p. 9; §2.3 p. 9; App. E p. 33 | Cross-reference errors ("variant of gradient descent in Appendix B"; "As we discussed in Appendix D"); "DGD" used without definition. | C |
| E26 | Table 1 | TTT 760M Avg 47.32 against a mean of 49.37 (inherited from Titans). | R |
| E27 | p. 1 header | "Peiling Zhong" against "Peilin Zhong" elsewhere. | C |

---

## 8. Transferability analysis: NL ideas and power-system control / energy management (analysis only)

**Target setting.** The characteristics of the target setting are:
- non-stationary data: seasonal load, DER adoption, topology switching, extreme events;
- inherently multi-time-scale dynamics: sub-second converter and protection, seconds for primary response, minutes for secondary control and dispatch, hours to days for scheduling, months for planning;
- safety-critical operation;
- streaming telemetry;
- limited edge compute.

These characteristics are domain background, not source-verified in this report. Everything in this section is **[A]** analysis or **[H]** hypothesis. It is not a research proposal and not a title.

### 8.1 Ideas that could plausibly transfer
| NL idea | Grid counterpart | Plausibility | Reasoning | What would have to be shown, and the main risk |
|---|---|---|---|---|
| Multi-frequency memory (CMS, Eqs. 30–31; nested/sequential/head-wise variants, Eqs. 40–42) | A forecaster or estimator whose fast blocks track intra-day drift while slow blocks keep seasonal or structural knowledge | **High (concept)** | The grid's time scales are explicit and physically meaningful, so chunk sizes C^(ℓ) can be *set* from known time scales instead of being guessed. Updating rarely updated blocks every C^(ℓ) samples is also cheap. | Measured forgetting and stability under real drift, compared with replay, EWC, and *multi-rate Kalman / RLS* baselines. Risk: the NL paper offers no evidence that CMS reduces forgetting; that must be shown from scratch. |
| Delta-rule / normalised online regression as the adaptation rule (Eqs. 27–29, 36, 71) | Online system-identification-style adaptation of the last layer or of small adapters: equivalent-impedance, inertia or load-model drift; forecast-residual correction | **High (mechanism), low novelty** | With normalised keys the (I − η k kᵀ) update is in the family of normalised-LMS / projection updates. Its stability conditions are understood (0 < η‖k‖² < 2), which suits safety analysis. | Must be benchmarked against RLS and Kalman filtering, which are standard for online estimation in grids. Novelty would come from the *combination* with learned features and multi-rate structure, not from the rule. |
| Meta-learned initial states ("knowledge transfer via initialisation", App. E; arXiv §3.3) | Fast adaptation to a new feeder, microgrid or topology from a meta-learned starting point | **Medium–High** | Many related operating conditions plus few samples per new condition is the regime where meta-learning helps. | Grid-specific meta-learning already exists (not surveyed here); the NL framing adds vocabulary rather than a new method. |
| Chunk-wise updates (E.1) | Telemetry with different native rates (fast phasor streams, slower SCADA scans, metering intervals) | **Medium** | Aligning update chunks with telemetry cadences is natural and keeps edge computation bounded and predictable. | The parallel-training benefit matters for offline training on long histories, not for single-stream edge inference. |
| Optimiser-as-memory view (momentum, delta momentum, M3) | Online or feedback optimisation that tracks a time-varying optimum (for example voltage/VAR set-points) | **Medium–Low** | A state-dependent decay of momentum could help tracking under fast changes; the arXiv 2-D toy is suggestive only. | Needs convergence and tracking-error analysis. Safety demands bounded steps and feasibility projection, which NL does not address. |
| Explicit inner objectives ("white-box" levels) | Explainability and auditing (an SI topic) | **Medium** | Each adaptive component has a stated objective and update rule. That eases logging, bounding and auditing of *what* adapts and *how fast*. | "White-box" in the paper is not a demonstrated interpretability property. Any XAI claim needs separate evidence. |
| Arbitrary inner objective L̃ (Def. 1) | Physics-consistency residuals (power balance, network equations) as the *inner* objective of a fast adaptive level | **[H] Medium** | NL allows any L̃, so test-time adaptation could be driven by physical consistency instead of by labels that are unavailable online. | Purely hypothetical: needs a formulation, identifiability analysis and stability evidence. |

### 8.2 Ideas that likely would not transfer, or not as they stand
| NL element | Why not (or not directly) |
|---|---|
| The full HOPE / self-modifying-Titans stack | Designed and tested only for 760M–1.3B language models trained on 30–100B tokens on TPUs. Grid datasets are orders of magnitude smaller. Six inner MLP memories per block add compute and memory unsuited to edge devices (§7.6). Per-stream adapted weights are needed for multi-site deployment. Under-specification (§5) and errata (§7.10) make a faithful re-implementation uncertain. |
| Unconstrained test-time self-modification inside control loops | Safety-critical control needs bounded, verifiable behaviour. A model that changes its own update rule (η_t, α_t, self-generated targets) offers no stability or constraint-satisfaction guarantees, and it widens the attack surface: adversarial or false-data injection could steer adaptation. If used at all, it belongs in supervisory or forecasting layers with a separate safety layer, not inside the fastest protection or converter loops. |
| The empirical claims (LM perplexity, common-sense accuracy) | Domain-irrelevant. They also provide no evidence for the properties a grid application needs: continual learning, long horizons, efficiency. |
| ICL-emergence and "higher-order ICL" narrative | Unsupported in the NeurIPS version, and specific to large token models. |
| Brain-wave analogy | Decorative (§7.8). In an Energies paper it would add no technical value and would invite reviewer scepticism. |
| Adam-as-optimal-memory result | A theoretical re-reading with no practical consequence for grid models. |

### 8.3 Preconditions for any credible transfer [A]
1. Use the *mechanisms* (multi-rate memory, normalised delta-rule adaptation, meta-learned initial states), each defined precisely and with the errata in §7.10 resolved. Do not copy the architecture or the narrative; the brief forbids that.
2. Compare against classical adaptive-estimation baselines (RLS, Kalman, multi-rate filtering) and standard continual-learning baselines. Report multiple seeds with variance; Table 1 shows what goes wrong without this.
3. Measure the properties NL claims but does not show: forgetting, adaptation lag, compute per update, and memory per stream.
4. Bound adaptation explicitly: step-size bounds, normalised inputs, frozen slow levels, and a safety or feasibility layer. Separate the "frequency of update" from the control-loop rate.

---

## 9. Issues identified
1. The NeurIPS version's only evidence is Table 1. Abstract-level claims about continual learning and long context are unsupported in this version (§3, §6.8).
2. Table 1 baselines are copied from earlier papers by overlapping authors without disclosure. Data and learning-rate settings differ from HOPE's stated setup (§6.5, verified).
3. Table 1 TTT Avg is wrong (47.32 against 49.37), an error inherited from Titans; arXiv Table 2 Comba 1.3B Avg is also inconsistent (§6.4).
4. NeurIPS and arXiv report different numbers for the same nominal experiments, without explanation (§6.9).
5. Stronger earlier results from overlapping authors (Atlas, Atlas++, OmegaNet; Titans MAC/MAG) are omitted. App. F lists baselines (RWKV-7, Comba, Miras, DLA) that are absent from Table 1 (§6.6).
6. No variance reporting despite checklist Q7; margins are within plausible noise (§6.10, §7.3).
7. Multiple checklist answers contradict the paper (§7.4).
8. Equation errata: 27 items, including several that would change behaviour if implemented literally (§7.10).
9. HOPE is under-specified (§5); there is no official code.
10. The level ordering (Def. 2) is not well-defined in general (§7.7).
11. The text's "outperforming … across all … benchmark tasks" (p. 10) is contradicted by Table 1 itself.

## 10. Open questions
1. Do HOPE's CMS blocks update during *evaluation* (test-time training), or only during pre-training? If at test time, with which loss and at what cost?
2. Which CMS variant (nested, sequential or head-wise) and which k, C^(ℓ) and widths were used for Table 1?
3. What are C_mem and C_other, and the η_t/α_t parameterisations? Does the implementation include momentum (App. A; arXiv ablation) although Eqs. 71/81 omit it?
4. Were HOPE and the baselines trained on the same data and context length? Why did the numbers change between versions?
5. How were parameter counts matched given six inner memories plus k CMS blocks per layer?
6. Does the delta-rule GD (Eqs. 27–29) converge as a weight optimiser, and under which step-size and normalisation conditions?
7. For the project, which grid sub-problem (forecasting, state estimation, supervisory control, resilience assessment) offers the clearest multi-time-scale structure with enough public data? This is for Deliverables 4–7, not answered here.

## 11. What I could not do
- **I did not read the arXiv long version cover-to-cover.** I read pp. 1–5, §3.2–3.3, §4.4–4.5, §7, §8, §9, the start of §10 and Apps. A–C from PDF-extracted text, which garbles some equations. I did **not** read §2, §3.1, §4.1–4.3, §5, §6, the arXiv references, or arXiv figures. Values shown only in arXiv figures (Figs. 6–12) were not inspected.
- The arXiv HTML version (`arxiv.org/html/2512.24695v1`, HTTP 200, about 1.2 MB) was downloaded but not used; I used the PDF text instead.
- Semantic Scholar API returned HTTP 429 (rate limit) twice. `api2.openreview.net` is **blocked by the proxy (HTTP 403)**. `openreview.net/api/...` returned 404. I therefore did not retrieve the OpenReview reviews or meta-review, which could be informative about how reviewers treated these issues.
- I did not obtain the NeurIPS supplementary material; checklist Q6 implies code exists there.
- I did not verify the paper's own references [2]–[120] individually. I verified only [1], [28], [58] and [68] (via arXiv) as part of the baseline-provenance check.
- Evaluation-split sizes (§6.10) and the Muon quintic detail (§4e) come from my background knowledge and are **UNVERIFIED**.
- I did not inspect the unofficial GitHub implementations.

## 12. Sources consulted (with verification status)
| # | Source | How used | Verification |
|---|---|---|---|
| S1 | Behrouz, Razaviyayn, Zhong, Mirrokni. "Nested Learning: The Illusion of Deep Learning Architectures." *Advances in Neural Information Processing Systems 38* (NeurIPS 2025), pp. 52459–52493. DOI 10.52202/085713-1565. Local copies `_inputs/nested_learning_neurips2025.{txt,pdf}` | Primary object of analysis; read in full | **VERIFIED**: Crossref `api.crossref.org/works/10.52202/085713-1565` (title, authors, container, pages, event); doi.org resolves (HTTP 302 to proceedings.com); OpenAlex W7196999530 |
| S2 | Same authors. arXiv:2512.24695v1, submitted 2025-12-31, cs.LG/cs.AI, 52 pp. | Version comparison (§1.3, §6.9) | **VERIFIED**: `export.arxiv.org/api/query?id_list=2512.24695`; PDF from arxiv.org (HTTP 200); partly read |
| S3 | Behrouz, Zhong, Mirrokni. "Titans: Learning to Memorize at Test Time." arXiv:2501.00663v1 (2024-12-31) | Provenance of 760M baselines; training setup | **VERIFIED**: arXiv API; PDF from arxiv.org; Table 1 and setup text compared |
| S4 | Behrouz, Razaviyayn, Zhong, Mirrokni. "It's All Connected: A Journey Through Test-Time Memorization, Attentional Bias, Retention, and Online Optimization" (Miras). arXiv:2504.13173v1 (2025-04-17) | Provenance of 1.3B baselines | **VERIFIED**: arXiv API; PDF from arxiv.org; table compared |
| S5 | Behrouz et al. "ATLAS: Learning to Optimally Memorize the Context at Test Time." arXiv:2505.23735v1 (2025-05-29) | Titans-1.3B row; omitted stronger baselines | **VERIFIED**: arXiv API; PDF from arxiv.org; table compared |
| S6 | Koutník et al. "A Clockwork RNN." arXiv:1402.3511 (2014-02-14) | Related multi-timescale work not cited by NL (§7.8) | **VERIFIED** (title and date only): arXiv API |
| S7 | McClelland, McNaughton, O'Reilly (1995). "Why there are complementary learning systems in the hippocampus and neocortex…" *Psychological Review* 102:419–457. DOI 10.1037/0033-295X.102.3.419 | Related consolidation theory not cited by NL (§7.8) | **VERIFIED**: Crossref |
| S8 | `_inputs/special_issue_page.txt` (Energies SI page) | Topic list used to frame §8 | Local file supplied by the orchestrator (not re-fetched) |
| S9 | GitHub search results (third-party "nested learning / HOPE" repositories) | Existence of unofficial code only | **UNVERIFIED** as to correctness; not inspected |
| S10 | Background knowledge: standard evaluation-split sizes; Muon's quintic Newton–Schulz; NLMS/RLS/Kalman as standard online estimators; grid time-scale hierarchy | §4e, §6.10, §8 | **UNVERIFIED** (not checked against an authoritative record in this task) |
