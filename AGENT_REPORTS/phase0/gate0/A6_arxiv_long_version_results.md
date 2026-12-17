# A6 — arXiv long version of Nested Learning: experimental evidence (Gate 0 corrective task I-015)

| Field | Value |
|---|---|
| Agent | A6, AI/ML Architecture and Methodology Scientist |
| Date | 2026-12-17 |
| Task | I-015, raised by A10 |
| Source read | arXiv:2512.24695 **v1**, submitted 2025-12-31. This is the only version: the arXiv API and the abs page were checked on 2026-12-17. The PDF has 52 pages and the comment "A version of this work is published at NeurIPS 2025". |
| Sections read | §7.3, §8.3, §9.1–9.7 and §10 (Conclusion) in full text; Figs. 6–12 as rendered page images (pp. 33–35, 39); Tables 1–6. Appendices were searched by keyword only. |
| Status | COMPLETE. All figure values below are **visual estimates read from bar and scatter plots (about ±1–2 points)**, because the paper does not print the numbers. |

**Global facts that apply to every item below:**
- No experiment reports seeds, standard deviations, confidence intervals or error bars. A full-text grep for seed, std, error bar and confidence found nothing relevant.
- There is no Limitations section. The only self-critical passage is in §10, "Is Catastrophic Forgetting Solved?", where the authors write that results are "promising … in the tasks we empirically studied" but forgetting is "not 'solved' in general" and is a "natural consequence of compression".
- No code link was found.
- Model sizes, token counts and data mixes are stated for some experiments and missing for others.

---

## 1. Continual-learning experiments (§9.1)

### Facts read

**(a) Class-incremental text classification (Fig. 6)**
- Datasets:
  - CLINC: 150 intents, 23.7K queries.
  - Banking77: 3,083 examples.
  - DBpedia: 70 classes; 10K training and 1K test examples were sampled.
- Backbones: Llama-3B and Llama3-8B, converted to HOPE by "ad-hoc level stacking" (§7.3, where the CMS levels are initialised from pre-trained MLPs), followed by **15B tokens of continual pre-training**.
- Baselines:
  - ICL, with the same 15B-token continual pre-training;
  - EWC;
  - InCA (an external learner).
- §9.1 states: "we use the best reported results on the benchmark as the baselines".
- Not stated: the task split (number of tasks, classes per task), the class order, the exact metric (final or average accuracy) and any forgetting or backward-transfer metric.

Approximate accuracies read from Fig. 6:

| Dataset / model | ICL | EWC | InCA | HOPE |
|---|---|---|---|---|
| CLINC, 3B | ≈58 | ≈61 | ≈64 | ≈69 |
| CLINC, 8B | ≈78 | ≈80 | ≈88 | ≈93 |
| Banking, 3B | ≈51 | ≈54 | ≈59 | ≈63 |
| Banking, 8B | ≈72 | ≈75 | ≈80 | ≈84 |
| DBpedia, 3B | ≈35 | ≈39 | ≈40 | ≈42 |
| DBpedia, 8B | ≈69 | ≈71 | ≈77 | ≈82 |

**(b) Continual Translation of a Novel Language, CTNL (Fig. 8)**
- Languages: MTOB Kalamang and Manchu. The metric is ChRF.
- The task was constructed by the authors.
- The text says the results are "reported in Table 8", but no such table exists; the results are in Fig. 8.

Approximate ChRF values (Manchu, MTOB) read from Fig. 8:

| Model | Single-language | Sequential (continual) |
|---|---|---|
| ICL | ≈(21, 35.5) | ≈(10, 15.5) |
| HOPE-1 | ≈(21–22, 35–36) | ≈(12, 26) |
| HOPE-2 | ≈(21–22, 35–36) | ≈(14, 29) |
| HOPE-3 | ≈(22.5, 36) | ≈(19, 32) |

So **HOPE-3 still loses ≈3–4 ChRF points** in the sequential setting. "Almost recovers" is the authors' wording.

**(c) Effect of levels (Fig. 7)**
- Benchmarks: MK-NIAH, LongHealth (200 questions) and QASPER (perplexity).
- These benchmarks measure in-context ability, **not forgetting**.
- With "lowest frequency = 512", going from 1 to 4 levels gives approximately:
  - MK-NIAH: 90 → 100;
  - LongHealth: 51 → 57;
  - QASPER perplexity: 3.43 → 3.17.
- Internal inconsistency: the text says ICL "is the same as Hope with 1-level of memory", yet the 1-level points differ from the ICL baseline line (for example, LongHealth ≈51 against ≈49).
- The "frequency" labels (512, 2K, 8K) are ambiguous: chunk size or frequency? The claim "the higher the lowest-frequency the lower the performance" therefore cannot be mapped unambiguously to Eq. 31.
- Cartridges was excluded as a baseline because "Hope has higher memory usage".

### Evidence strength that CMS reduces forgetting: **WEAK to MODERATE, indirect**
- The ordering HOPE > InCA > EWC > ICL is consistent across the 6 settings.
- Against that:
  - The results are shown in figures only, from single runs.
  - There is no forgetting metric.
  - The protocol is unspecified.
  - The baselines were not re-run under the same pipeline.
  - The intervention is confounded: HOPE differs from ICL in both CMS and the 15B-token adaptation path.
  - No replay baseline was included.
- In CTNL, more levels mean less forgetting. This is the most direct evidence in the paper, but it rests on one author-built task with no variance reported.

### Grid implication
- Nothing transfers quantitatively.
- The phenomenon to test is that multi-rate parametric memory retains old regimes. On grid data it must be tested with an explicit sequential-regime protocol: a backward-transfer metric, at least 5 seeds, and replay, EWC and multi-forgetting-factor RLS baselines, all re-run in-house.

## 2. Long-context results (§9.2)

### Facts read
- Training: ≈50B tokens of FineWeb-Edu plus long documents.

**RULER NIAH (arXiv Table 1), 4K/8K/16K**
- **HOPE vs Titans:**

  | Task | HOPE | Titans |
  |---|---|---|
  | S-NIAH-1 | 100/100/100 | 100/100/100 |
  | S-NIAH-2 | 99.2/88.4/78.2 | 99.6/84.6/75.4 |
  | S-NIAH-3 | 73.2/46.2/24.8 | 74.2/42.8/21.2 |

- **Multi-key, multi-query and multi-value tasks:**
  - HOPE scores 29.4/24.8/14.8, 31.7/24.8/14.2 and 31.4/17.2/11.4.
  - The Transformer scores 79.4/83.0/61.4 on MK-NIAH-1, 58.9/48.0/29.8 on MQ and 37.5/34.1/21.5 on MV.
  - **HOPE is far below the Transformer** on these tasks.
- **Hope-Attention** (softmax attention plus CMS) is within ±2 of the Transformer on every task. Examples:
  - MK: 80.2/84.8/60.8;
  - S-NIAH-1: 100 against the Transformer's 88.6/76.4/79.8.

**BABILong (Fig. 9)**
- The models were fine-tuned. HOPE is ≈100 up to 1M tokens and ≈93 at 10M.
- Titans and ARMT fall to ≈70–77 at 10M.
- Not stated: the model size and the fine-tuning budget.

**Context usage (Fig. 10)**
- The curves for HOPE, HOPE w/o CMS and HOPE w/o DGD nearly overlap, within ≈0.1 perplexity from 2K to 32K.

### Evidence strength for the forgetting claim: **NOT APPLICABLE / WEAK**
- These are within-context retrieval tests, not cross-task retention tests.
- The modest gains over Titans are unreplicated single numbers.
- Fig. 10 suggests CMS contributes little to long-context perplexity.

### Grid implication
- The recurrent HOPE core is weak at **multi-key retrieval**. This matters if a controller must recall several stored contingency patterns at once.
- The attention-based variant does not have this weakness, but it costs quadratic compute.
- Retrieval capacity must therefore be benchmarked, not assumed.

## 3. Ablations (§9.6, Table 6)

### Facts read
- Metrics: average language-modelling perplexity and average common-sense reasoning accuracy.
- Not stated: model size, token count, benchmark list and number of runs.

Results (perplexity / accuracy):

| Variant | Perplexity | Accuracy |
|---|---|---|
| Full HOPE | 12.24 | 58.1 |
| w/o DGD | 13.41 | 56.5 |
| w/o momentum | 13.58 | 56.9 |
| w/o weight decay | 13.71 | 57.2 |
| **w/o CMS** | **13.04** | **57.3** |
| w/o inner projection k | 13.77 | 56.9 |
| w/o inner projection v | 13.90 | 55.1 |
| w/o inner projection q | 12.19 | 57.4 |

- Removing the q projection gives a better perplexity than full HOPE. This contradicts the caption's claim that "all components … positively contribut[e]".
- Of the ablated components, **CMS has the smallest perplexity effect** (+0.80) and among the smallest accuracy effects (−0.8).
- There is **no ablation on any continual-learning task**.
- "Effect of levels" (Fig. 7) is the only CMS-specific sweep, and it measures in-context ability, not forgetting.

### Evidence strength: **WEAK**
- Single runs with no variance reported, so effects of ≤1 point cannot be separated from noise.
- No forgetting endpoint.

### Grid implication
- The forgetting benefit of CMS has not been isolated by any ablation.
- Our study must ablate CMS directly (on/off, number of levels, chunk sizes) on a retention metric, using seeds.

## 4. Optimiser experiments (§9.7, §4)

### Facts read
- **M3 (multi-momentum, Muon-style)** was tested on ViT-24M and ViT-86M trained on ImageNet-21K.
  - The setup controls the training steps and tunes hyperparameters per optimiser.
  - Fig. 11 shows several train/test loss points per optimiser; the paper does not say what the multiple points represent.
  - The M3 points sit at the lowest losses, against AdamW and Muon.
- **Training time (Fig. 12)**, approximate hours:

  | Model | Muon | AdaMuon | M3 |
  |---|---|---|---|
  | 140M | ≈38 | ≈41 | ≈43 |
  | 1.3B | ≈70 | ≈76 | ≈80 |

  M3 is the slowest at both sizes; the paper calls it "on par" with AdaMuon.
- **DMGD:** no experiment was found.
- **Delta momentum:** the only evidence is a 2-D toy (arXiv Eq. 53 / Fig. 4), a single trajectory from (−3.5, 2) on ψ(r,θ).
- No optimiser experiment measures forgetting.

### Evidence strength for the forgetting claim: **NONE**
These experiments are about optimisation quality and speed only.

### Grid implication
- DMGD and delta momentum are untested proposals.
- If adopted, they must be benchmarked against Adam, NLMS and RLS on grid data, including a stability analysis. Gate 0 already flagged the double kkᵀ shrinkage (E28) as a stability concern.

## 5. Limitations

### Facts read
- There is **no dedicated Limitations section**.
- The §10 paragraph quoted in the header is the only self-assessment.
- §9.1 concedes two things:
  - HOPE "has higher memory usage";
  - Cartridges was excluded because of computational-cost differences.
- §9.7 concedes that M3 is slower than Muon.
- §9.2 concedes that all small models drop significantly on BABILong without fine-tuning.

### Evidence strength
Not applicable. The authors themselves describe the forgetting result as task-specific.

### Grid implication
- We must supply the limitations analysis the paper lacks:
  - compute and memory overhead;
  - no variance reported;
  - no safety or stability guarantees.
- Any grid claim must be framed as a hypothesis under test, not as an inherited result.

## 6. Non-language, time-series or control data

### Facts read
- **ImageNet-21K ViT (§9.7)** is the only non-language dataset, and it is used only to evaluate the M3 optimiser, not HOPE or CMS.
- **Formal-language recognition (§9.5, Table 5)** is synthetic sequence data. HOPE scores 100 on all tasks, as do the LSTM and SRWM. This is a test of state tracking, not of forgetting.
- **No time-series, physical-system, reinforcement-learning or control experiments exist.**

### Evidence strength for "CMS reduces forgetting" outside language: **NONE**

### Grid implication
- Transfer to grid control has no empirical support from the reference paper.
- The domain shift is large in several respects:
  - continuous multivariate signals;
  - non-stationarity driven by physics and weather;
  - closed-loop feedback;
  - safety constraints.
- All CMS benefits must be re-established from scratch under the A4 / RD evaluation design.

---

## Overall assessment (analysis)

| Claim | Best evidence | Strength |
|---|---|---|
| CMS / multiple levels reduce catastrophic forgetting | Fig. 6 (class-incremental), Fig. 8 (CTNL) | Weak to moderate. Consistent direction, but single runs, an unspecified protocol, baselines not re-run, no forgetting metric, a confounded intervention. |
| CMS improves long-context or LM performance | Table 6, Fig. 7, Fig. 10 | Weak. Effects are small (≤0.8 perplexity), have no variance reported, and CMS is near-neutral in Fig. 10. |
| The NL optimisers help | Figs. 11–12 (M3 only) | Weak. Vision only, M3 is slower, and DMGD was not tested. |
| Any benefit on time-series or control data | none | None |

**Recommendation for the project (hypothesis, not fact).** Treat "multi-frequency memory reduces forgetting" as an **untested hypothesis for grids**. The Phase 1 protocol should include:
1. **Sequential regime tasks**, such as seasonal, topology and DER-penetration shifts.
2. **Retention metrics**: backward transfer, final average error and worst-regime error.
3. **At least 5 seeds**, reporting confidence intervals.
4. **Direct CMS ablations**: number of levels and chunk sizes.
5. **Baselines**: replay, EWC, and multi-forgetting-factor RLS / NLMS.
6. **Compute and memory accounting.**

## Issues identified
- **I-015a.** The text cites Table 8 for the CTNL results, but they are in Fig. 8.
- **I-015b.** The 1-level HOPE points in Fig. 7 are inconsistent with the ICL baseline line, although the text says the two are the same model.
- **I-015c.** The Table 6 caption claims every component contributes, but removing the q projection improves perplexity.
- **I-015d.** The "lowest frequency" labels in Fig. 7 have ambiguous units.
- **I-015e.** The continual-learning baselines are "best reported results" and were not re-run.

## Open questions
- What is the class-incremental split and which metric is used?
- What model size was used for Table 6?
- What do the multiple points per optimiser in Fig. 11 represent: seeds, checkpoints or hyperparameter settings?

## What I could not do
- I could not read exact numbers from Figs. 6–12, because none are printed; all figure values above are visual estimates.
- I did not read the appendices line by line; I keyword-searched them only.
- I found no code and no supplementary data, so nothing could be reproduced.

## Sources consulted
- Behrouz, Razaviyayn, Zhong and Mirrokni, "Nested Learning: The Illusion of Deep Learning Architectures", arXiv:2512.24695v1 (2025-12-31). **VERIFIED** through the arXiv API and abs page; the PDF was fetched from arxiv.org.
- The NeurIPS 2025 version: comparison carried over from A6 Deliverable 2 (`AGENT_REPORTS/phase0/A6_reference_paper_technical.md`).
