# A5 — Mathematical and Architectural Breakdown of "Nested Learning" (NeurIPS 2025)

| Field | Value |
|---|---|
| Agent | AGENT 5 |
| Role | Mathematical and Theoretical Researcher |
| Date | 2026-12-16 |
| Deliverable covered | Phase 0 Deliverable 3: "Mathematical and Architectural Breakdown", with an independent equation audit |
| Status | **COMPLETE**. All required sections are present. The limits are listed in §9. The camera-ready (CR) version was audited in full. The arXiv full version was only spot-checked (5 equations). The constant "/5" in the Appendix C cost claim could not be reconstructed. That failure is itself reported as a finding. |
| Primary input | `_inputs/nested_learning_neurips2025.txt` (read in full) and `_inputs/nested_learning_neurips2025.pdf`. PDF pages 4–9 and 26–34 were read as images. The formulas for $C^{(\ell)}$, Definition 2 and the Appendix C cost were re-rendered at 300 dpi. |
| Scratch checks | `/tmp/claude-0/s/127954732872/scratchpad/a5/checks.py` (output in `/tmp/claude-0/s/127954732872/scratchpad/a5/checks_out.txt`) and `/tmp/claude-0/s/127954732872/scratchpad/a5/checks2.py` (output in `/tmp/claude-0/s/127954732872/scratchpad/a5/checks2_out.txt`). They run on numpy 2.5.5 and sympy 1.14.0 in a scratch venv. Nothing was written into the repository except this report. |

**Labels used in this report.** **[FACT]** marks something stated in the paper or in a verified source. **[DERIVED]** marks my own derivation, checked symbolically or numerically. **[ANALYSIS]** marks my reasoning. **[HYPOTHESIS]** marks a conjecture I have not verified.

Equation numbers are those of the NeurIPS camera-ready (CR) PDF. "arXiv" means arXiv:2512.24695, the 52-page full version, which uses a different numbering.

---

## 0. Executive summary

* **[DERIVED] 12 equations or derivations are wrong as printed in the sense of sign, factor or causality.** The worst are:
  * **(7)–(8):** the momentum sign makes the update gradient *ascent*. Numerically the loss goes from 0 to $4\times10^{12}$ in 50 steps.
  * **(10):** the proximal coefficient and sign are wrong. The minimiser is $m_t+\nabla/(2\eta)$, not $m_t-\eta\nabla$.
  * **(22):** the "delta momentum" update does not follow from its stated ℓ2 objective. The sign of the value term is wrong, and the multiplication order is wrong (shape-invalid when $d_{out}\neq d_{in}$).
  * **(28)–(29):** the DGD rule cannot be obtained from one GD step on (27) with any step size.
  * **(36)–(38):** the delta-rule and Oja forms have wrong multiplication order or are shape-inconsistent.
  * **(58):** this is not a GD step on objective (57). It reproduces the cubic Newton–Schulz polynomial only for the first step (with $\zeta=1/4$), and the iterates then diverge from Newton–Schulz.
  * **(73)/(74)/(77):** the chunk index $C\lceil t/C\rceil$ points to the end of the *current* chunk, i.e. a **future** state. This contradicts the text ("last state of the previous chunk").
  * **(76):** the sign of the dot-product gradient is wrong.
  * **(31):** the CMS sum has $C+1$ terms, so chunk-boundary tokens are counted twice.
* **[FACT, spot check] The arXiv full version fixes some of these and not others.** Fixed: (7)/(8)/(10) (arXiv (10)–(13)), the multiplication order of (22) (arXiv (49)), and DGD (arXiv (57), now an implicit/proximal step). Still present: the sign of (22), the Newton–Schulz claim (arXiv (44)), and the chunk-index causality error (arXiv (93)).
* **[ANALYSIS] Definition 2 / the ordering $\succ$ is a strict partial order only under two extra conditions.** (i) "requires" must be read as the transitive closure of same-time dependence. (ii) The same-time dependency graph must be acyclic within each frequency class. Relation $\overset{f}{=}$ is not transitive. The "levels" the paper actually uses are just frequency classes, so the dependency clause of $\succ$ plays no role in them. Levels are unique only after fixing the decomposition, the time unit and the training phase.
* **[ANALYSIS] What the paper does not establish.** It has no stability, convergence, boundedness or forgetting results. For safety-critical grid control, the following look provable: linear/matrix memories with normalised keys and bounded (squashed) gates, the implicit (proximal) DGD form, and slow-level adaptation analysed with singular-perturbation or two-time-scale tools. The following look intractable in general: deep, self-modifying memories with self-generated values adapting on the plant's own time-scale.

---

## 1. Notation table

The paper gives a short notation paragraph in §1 (CR p. 3). Most symbols are introduced inline. When the paper gives no shape, the shape below is **inferred** and marked "(inf.)". Column-vector convention is assumed unless noted. Location means the CR page or equation where the symbol first appears.

| Symbol | Meaning in paper | Shape / type | First used | Notes and clashes |
|---|---|---|---|---|
| $x$ | input sequence | $\mathbb{R}^{N\times d_{in}}$ | §1 Notations | $N$ = number of tokens |
| $x_t$, $\boldsymbol x_t$ | t-th input / data sample | $\mathbb{R}^{d_{in}}$ (inf.). Row vector in (12), (32), (59) | (3), (12) | Row vs column conflict, see E5 |
| $N$, $d_{in}$ | number of tokens, input dimension | $\mathbb{N}$ | §1 | |
| $\mathcal M$, $\mathcal M_t$ | memory/model and its state at time $t$ | operator $\mathbb{R}^{d_k}\to\mathbb{R}^{d_v}$; matrix $\mathbb{R}^{d_v\times d_k}$ when linear | §1, Def. 1, (13) | In (33)–(34) $\mathcal M$ is a vector in $\mathbb{R}^{d_v}$ |
| $K,V,Q$ | key, value and query matrices | $\mathbb{R}^{N\times d_k}$, $\mathbb{R}^{N\times d_v}$, $\mathbb{R}^{N\times d_k}$ (inf.) | §1 | |
| $\boldsymbol k_t,\boldsymbol v_t,\boldsymbol q_t$ | key, value, query of token $t$ | $\mathbb{R}^{d_k},\mathbb{R}^{d_v},\mathbb{R}^{d_k}$ (inf.) | §1, (12) | B: "$k,v\in\mathbb{R}^d$" while $\mathcal M\in\mathbb{R}^{d\times n}$ (E11) |
| $p(f)$ | distribution of entity $f$ | – | §1 | Never used again |
| $L_{\mathcal M}$ | number of layers of the memory MLP | $\mathbb{N}_{\ge1}$ | §1 | |
| $\theta_{\mathcal M}\supseteq\{W_1..W_{L_\mathcal M}\}$ | memory parameters | set of matrices | §1 | |
| $W^{(\ell)}$ | parameter at NL level $\ell$ | – | §1 | Superscript $\ell$ is also the CMS block index and the App. D layer index (as subscript) |
| $\mathcal K,\mathcal V$ | key set, value set | $\subseteq\mathbb{R}^{d_k}$, $\subseteq\mathbb{R}^{d_v}$ | Def. 1 | |
| $\tilde{\mathcal L}(\cdot;\cdot)$ | inner ("attentional bias") objective | scalar | (1) | Argument lists vary: $(\mathcal M(\mathcal K);\mathcal V)$, $(\mathcal M;k,v)$, $(P(g);g)$, $(P_t;g,\hat g)$ |
| $\mathcal M^*$ | optimal memory | operator | (1) | Hypothesis class unspecified |
| $\mathcal T$ | task | – | §2.1 | Also in (40) as $\mathcal T\sim\mathcal C^{(s)}$ (ill-typed, E15) |
| $\mathcal D_{train}$ | training set / sequence | finite set | (2) | |
| $\mathcal L(\cdot;\cdot)$ | outer (task) loss | scalar | (2) | $L$ is also sequence length (§B) and number of MLP layers (§D.1) |
| $W$, $W_t$, $W^*$ | 1-layer weights, iterate, optimum | $\mathbb{R}^{d_{out}\times d_{in}}$ (inf.) | (2)–(3) | |
| $\eta_t$, $\eta_{t+1}$ | learning rate | scalar $>0$ (inf.) | (3) | Index shifts between (3) and (46). In (59) $\eta_t=x_tW_\eta$ is data-dependent with no sign constraint |
| $y_t$ | output of the linear layer, $W x_t$ | $\mathbb{R}^{d_{out}}$ | (4) | Later also the block output (14), (30), (82) |
| $\boldsymbol u_{t+1}$ | "local surprise signal" $\nabla_{y}\mathcal L$ (5); $\nabla_W\mathcal L$ (before (10)); $\nabla\mathcal L(W_i;x_i)$ (23) | $\mathbb{R}^{d_{out}}$ or $\mathbb{R}^{d_{out}\times d_{in}}$ | (5) | **Same symbol for a vector and a matrix** |
| $\otimes$ | outer product, $a\otimes b=ab^\top$ | – | (4) | Not defined in paper; inferred |
| $\langle\cdot,\cdot\rangle$ | Frobenius / Euclidean inner product | scalar | (5) | |
| $\lVert\cdot\rVert_2^2$ | written for matrices in (5), (6), (10), (15) | – | (5) | Must mean Frobenius for the stated solutions to hold. (45) uses $\lVert\cdot\rVert_F$ |
| $\mathbf m_t$, $\mathbf m_i$ | momentum (inner memory) | same shape as $W$ | (7) | In (23)–(24) $\mathbf m$ is a function (MLP) |
| $W_k,W_v,W_q$ | projection matrices | $\mathbb{R}^{d_{in}\times d_k}$ etc. under the row convention of (12) | (12) | |
| $f_A$ | update frequency of component $A$ (updates per unit time) | $\mathbb{R}_{\ge0}$ | Def. 2 | $f(\cdot)$ is also the "error component" in (31) |
| $\succ$, $\overset{f}{=}$ | "faster than" order; same-frequency-and-independent | relations on components | §2.2 | See §4 |
| $i$ | iteration/state index | $\mathbb{N}$ | (17) | Mixed with $t$ in $\eta_t$ in (17), (20), (22) |
| $\alpha_i$ | momentum (retention) coefficient | scalar | (17) | Text calls $\alpha$ the "learning rate" and $\eta$ the "momentum rate". That is reversed (E6). In §B/§E, $\alpha_t$ is the retention gate |
| $\nabla\mathcal L(W_i;x_i)$ ($=\boldsymbol g$) | gradient | $\mathbb{R}^{d_{out}\times d_{in}}$ | (17) | |
| $\mathbf I$ | identity | $\mathbb{R}^{d_{out}\times d_{out}}$ in (18); $\mathbb{R}^{d_{in}\times d_{in}}$ in (28) | (18) | |
| $\mathbf P_i$ | "value" / preconditioner | $\mathbb{R}^{d_{out}\times d_{out}}$ (inf. from $\langle m g^\top,P\rangle$) | (19) | $\mathbf P_{t+1}$ in (52) is a different object (Hessian approx.) |
| $\mathcal L^{(2)}(\mathbf m;\boldsymbol u,\mathbf I)$ | internal objective of deep momentum | scalar | (23) | Three arguments; the example $\langle m(u^\top),\mathbf 1\rangle$ has two |
| $\sigma(\cdot)$ | output nonlinearity (e.g. Newton–Schulz) | map | (24) | Also the MLP activation in (72) |
| Newton-Schulz$(\cdot)$, NewtonSchulz$_k$ | NS orthogonalisation (k steps) | $\mathbb{R}^{p\times q}\to\mathbb{R}^{p\times q}$ | (24), (56) | $k$ is also the key and the number of CMS levels |
| MLP$^{(f_\ell)}$ | CMS block at frequency $f_\ell$ | $\mathbb{R}^{d}\to\mathbb{R}^{d}$ (inf.) | (30) | Ordering of $f_1..f_k$ not stated. App. C implies $f_1$ is the lowest |
| $k$ (CMS) | number of CMS levels | $\mathbb{N}$ | (30) | Clash with key $\boldsymbol k$ |
| $C^{(\ell)}$ | chunk size of level $\ell$, defined as $\max_t C^{(t)}/f_\ell$ | $\mathbb{N}$ | §3 | **Circular**, and the index $t$ clashes with time (E9) |
| $\theta^{(f_\ell)}_i$ | CMS block parameters at step $i$ | vector | (31) | |
| $\eta^{(\ell)}_t$ | CMS learning rate | scalar | (31) | |
| $f(\theta;x_t)$ | "error component" of the optimiser | same shape as $\theta$ | (31) | |
| $s(\boldsymbol k,\boldsymbol q)$ | similarity kernel (softmax: $\exp(q^\top k/\sqrt d)$) | scalar $>0$ (inf.) | (33) | |
| $L$ (App. B, E) | sequence length / context length | $\mathbb{N}$ | (33), §E.1 | Clash with loss |
| $c$ | sliding-window size (SWA, Omega) | $\mathbb{N}$ | (34) | |
| $\phi(\cdot)$ | feature map / kernel | $\mathbb{R}^{n}\to\mathbb{R}^{n}$ (inf.) | (35) | Written $\phi(k^\top)$ in (35) |
| $\mathrm{Ret}_t$ | retention (proximal) term | scalar | §B | |
| $\gamma_{t,i}$ | Omega-rule weights | scalar | (39) | |
| $\theta^{(f_{s})}_0$, $\Phi$, $\Theta$, $\ell(\cdot)$ | meta-learned initial state, its variable, all parameters, loss | – | (40) | $\Theta$, $\ell$ and $\Phi$ are undefined (E15) |
| $\mathcal C^{(s)}$ | "context length of block $s$" used as a distribution | – | (40) | Ill-typed |
| Agg | aggregation | map | (42) | |
| $L_{layer}$, $\hat f$ | number of layers, highest CMS frequency | $\mathbb{N}$, $\mathbb{R}_{>0}$ | App. C | See E25 |
| $W_\ell,\boldsymbol b_\ell,\boldsymbol z_\ell,\hat{\boldsymbol x}_\ell,\phi_\ell,\boldsymbol J_{\phi_\ell},\boldsymbol\delta_\ell$ | layer weights, bias, pre-activation, activation, nonlinearity, Jacobian, backprop error $\partial\mathcal L/\partial z_\ell$ | standard | (43) | $\ell$ is now the **layer** index |
| $\boldsymbol P_{t+1}$, $\boldsymbol g$, $\hat{\boldsymbol g}$ | preconditioner, gradient (or function of it), target coordinates | $\mathbb{R}^{d\times d}$ or operator | (52)–(54) | |
| $\zeta_{t}$ | inner learning rate of the preconditioner / NS memory | scalar | (55), (58) | |
| $\boldsymbol O$ | orthogonalised gradient (learned) | $\mathbb{R}^{p\times q}$ | (58) | |
| $W_\eta, W_\alpha$ | projections producing $\eta_t,\alpha_t$ | $\mathbb{R}^{d\times1}$ (inf. if scalar) | (59) | |
| $\mathcal M_\square$, $\square\in\{k,v,q,\eta,\alpha,\text{memory}\}$ | adaptive memory for each projection | residual MLP (72) | (62) | |
| $\hat{\boldsymbol v}_{\square,t}$ | self-generated value | $\mathbb{R}^{d}$ | (67) | |
| $W_{\square,1},W_{\square,2}$ | MLP weights of $\mathcal M_\square$ | $\mathbb{R}^{d\times h},\mathbb{R}^{h\times d}$ (inf.) | (72) | |
| $C$, $f_\square=L/C_\square$ | chunk size, update frequency of the self-referential Titans | $\mathbb{N}$ | §E.1 | Here frequency is "updates per sequence", not per token as in Def. 2 |
| $\boldsymbol o_t$ | output of the self-modifying Titans part | $\mathbb{R}^d$ | (78) | |

**[ANALYSIS] Symbol overloading** that matters for any re-implementation:
* $L/\mathcal L$: loss, sequence length, number of layers.
* $k$: key, number of CMS levels, number of NS steps.
* $\ell$: NL level, CMS block, network layer, inner loss in (40).
* $f$: frequency vs. error component.
* $\alpha,\eta$: global constants vs. data-dependent outputs.
* $\boldsymbol u$: vector vs. matrix.
* $\mathbf m$: matrix vs. network.

---

## 2. Equation-by-equation audit, (1)–(82)

Verdict legend: **OK** · **T** (typo) · **A** (ambiguity / under-specification) · **E** (mathematical error: the stated step does not follow, or a sign, factor, shape or causality is wrong) · **U** (claim stated without proof).

### 2.1 Audit table

| Eq. | What it states | Follows from previous? | Shapes | Signs / indices | Hidden assumptions | Verdict |
|---|---|---|---|---|---|---|
| (1) | Associative memory $=\arg\min_{\mathcal M}\tilde{\mathcal L}(\mathcal M(\mathcal K);\mathcal V)$ | definition | ok | – | hypothesis class, existence/uniqueness of argmin | OK/A |
| (2) | ERM for $W$ | definition | ok | – | minimiser exists | OK |
| (3) | per-sample (stochastic) GD step | yes | ok | $\eta_{t+1}$, $x_{t+1}$ | it is SGD, not GD; one sample per step | OK |
| (4) | chain rule for linear layer: $\nabla_W\mathcal L=\nabla_y\mathcal L\,x^\top$ | yes (layer linear, no activation/bias) | ok | ok | "1-layer MLP" must be linear | OK |
| (5) | GD step = argmin of linearised loss + $\frac1{2\eta}\lVert W-W_t\rVert^2$ | **yes** (verified, §2.2.1) | ok | ok | Frobenius norm; $u$ frozen at $W_t$ | OK (norm notation A) |
| (6) | same as (5), written with $x_t$ | – | ok | **$x_t$ should be $x_{t+1}$** | – | T (E3) |
| (7) | $W_{t+1}=W_t-\mathbf m_{t+1}$ | – | ok | **with (8) this is ascent** | – | **E** (E1) |
| (8) | $\mathbf m_{t+1}=\mathbf m_t-\eta\nabla\mathcal L$ | – | ok | see (7) | $\alpha=1$ | **E** (E1) |
| (9) | = (7) | – | ok | inherits | – | E (inherits) |
| (10) | $\mathbf m_{t+1}=\arg\min -\langle m,\nabla\rangle+\eta\lVert m-m_t\rVert^2$ | **no**: minimiser $m_t+\nabla/(2\eta)$ | ok | sign and $\eta$ vs $1/(2\eta)$ | "equivalent to one GD step with lr $\eta$" is false | **E** (E2) |
| (11) | $\langle m x,\nabla_y\rangle=\langle m,\nabla_y x^\top\rangle$ rewrite | identity correct | ok | inherits (10) | linear layer | E (inherits) |
| (12) | $k_t=x_tW_k$, … | – | row-vector convention | conflicts with outer product $v_tk_t^\top$ in (13) | – | T/A (E5) |
| (13) | $\mathcal M_t=\mathcal M_{t-1}+v_tk_t^\top$ | standard (unnormalised linear attention) | $\mathbb{R}^{d_v\times d_k}$ with column vectors | ok | – | OK |
| (14) | $y_t=\mathcal M_tq_t$ | – | ok | uses post-update state | – | OK |
| text before (15) | "$\nabla\tilde{\mathcal L}=v_tk_t^\top$" for $\tilde{\mathcal L}=-\langle\mathcal Mk,v\rangle$ | **no**: gradient is $-vk^\top$ | ok | sign | – | **E** (E4) |
| (15) | $\arg\min\langle\mathcal Mk,v\rangle+\lVert\mathcal M-\mathcal M_t\rVert^2$ "with GD" | **no**: the sign is opposite to the stated $\tilde{\mathcal L}$; exact argmin is $\mathcal M_t-\tfrac12vk^\top$ (anti-Hebbian) | ok | sign; factor ½ | "with GD" means one step on $\tilde{\mathcal L}$, not the argmin | **E/A** (E4) |
| (16) | $\mathcal M_{t+1}=\mathcal M_t-\nabla\tilde{\mathcal L}=\mathcal M_t+vk^\top$ | correct result with the correct gradient $-vk^\top$, but inconsistent with the stated note | ok | – | $\eta=1$ | OK (result) |
| (17) | heavy-ball momentum | standard | ok | $\eta_t$ with index $i$; prose swaps roles of $\alpha,\eta$ | – | T (E6) |
| (18) | $\min_m\langle m\nabla\mathcal L^\top,I\rangle$ | yes as **one GD step** (grad $=\nabla\mathcal L$, verified) | $mg^\top\in\mathbb{R}^{d_{out}\times d_{out}}$ | ok | linear objective is unbounded below: "min" is meaningless, only a single step from $m_i$ is meant | OK/A |
| (19) | $\min_m\langle mg^\top,P\rangle$ | grad $=Pg$ (verified) | $P\in\mathbb{R}^{d_{out}\times d_{out}}$ | ok | unbounded | OK/A |
| (20) | $m_{i+1}=\alpha m_i-\eta P g$ | yes (one step; $\alpha$ = decay added) | ok | ok | – | OK |
| (21) | $W_{i+1}=W_i+m_{i+1}$ | – | ok | ok | – | OK |
| (22) | delta momentum $(\alpha I-g^\top g)m-\eta Pg$ | **no** (§2.2.5) | **left product invalid if $d_{out}\ne d_{in}$** | **sign of $Pg$**; $\eta$ missing on $g^\top g$ | – | **E** (E7) |
| (23) | Deep Momentum GD (MLP momentum) | definitional | output of $m(\cdot)$ must have the shape of $W$; $\alpha m_i$ for an MLP = parameter scaling | – | example objective $\langle m(u^\top),\mathbf 1\rangle$ does **not** reduce to (17) for linear $m$: gives $\nabla_M=\mathbf 1u^\top$ | A (E26) |
| (24) | nonlinearity on output; with NS and linear $m$ "equivalent to Muon" | approximate | – | – | Muon applies NS to the momentum buffer (not to $m(u)$), uses quintic coefficients, normalisation, Nesterov | U (E18b) |
| (25) | GD step, now indexed with $x_t$ | yes | ok | index convention changed vs (3) | – | OK |
| (26) | $\min_W\langle Wx_t,\nabla_y\mathcal L\rangle$ | yes as one GD step | ok | ok | unbounded | OK/A |
| (27) | $\min_W\lVert Wx_t-\nabla_y\mathcal L\rVert^2$ | definitional | ok | **target sign**: regressing onto $+\nabla_y$ moves the output *towards* the gradient | – | **E** (E8) |
| (28) | $W_{t+1}=W_t(I-x_tx_t^\top)-\eta\nabla_W\mathcal L$ | **no step size reproduces it** (§2.2.6) | ok | – | $I-xx^\top$ is a projector only if $\lVert x\rVert=1$; expansive if $\lVert x\rVert^2>2$ | **E** (E8) |
| (29) | = (28) with $\otimes$ | consistent with (28) | ok | – | – | E (inherits) |
| (30) | CMS = chain of MLPs | definition | $\mathbb{R}^d\to\mathbb{R}^d$ | order of $f_\ell$ unstated | normalisation omitted | A |
| §3 text | $C^{(\ell)}:=\max_tC^{(t)}/f_\ell$ | **circular** | units: [steps]/[updates per step] | index $t$ clashes with time | $f_\ell$ must be a *relative* frequency | **E/A** (E9) |
| (31) | CMS chunked update | – | ok | **sum over $t=i-C..i$ has $C+1$ terms**; at $i=0$ indices are negative | $f$ evaluated at stale (chunk-start) $\theta$ | **E** (E9) |
| (32) | = (12) | – | row convention | – | – | T |
| (33) | softmax attention = Nadaraya–Watson weighted LS | **yes** (verified) | $\mathcal M\in\mathbb{R}^{d_v}$, per query | ok | $s\ge0$, $\sum s>0$ | OK |
| (34) | SWA as windowed LS | yes, except index | ok | **$s(k_i,q_i)$ on the left, $s(k_i,q)$ on the right** | – | T (E10) |
| (35) | Hebbian with decay from $\tilde{\mathcal L}=-2\langle\mathcal Mk,v\rangle$ | yes up to factor 2 | $\mathcal M\in\mathbb{R}^{d\times n}$ needs $k\in\mathbb{R}^n$, but paper says $k\in\mathbb{R}^d$ | underbrace $-v\phi(k^\top)$ should be $-2v\phi(k)^\top$; $\eta$ vs $\eta_t$ | $\alpha_t=1-\eta\lambda$ (weight decay) | T (E11) |
| (36) | delta rule from $\lVert\mathcal Mk-v\rVert^2$ | yes up to **order** and factor 2 | **$(I-\eta kk^\top)\mathcal M_{t-1}$ invalid for $\mathcal M\in\mathbb{R}^{d\times n}$, $d\neq n$**; correct $\mathcal M_{t-1}(I-\eta kk^\top)$ | $\phi$ dropped on the right-hand side | – | **E** (E12) |
| (37) | OjaNet recurrence | – | **$\phi(k)^\top-\mathcal M^\top v$ = row minus column** | – | unit-norm property needs $v=\mathcal Mk$ | **E** (E13) |
| (38) | Oja as GD on $-2\langle\mathcal Mk,v\rangle+\lVert\mathcal M^\top v\rVert^2$ | **no**: true gradient is $2(vv^\top\mathcal M-v\phi(k)^\top)$; printed underbrace is shape-invalid; $\alpha_t$ in (37) has no counterpart | – | – | – | **E** (E13) |
| (39) | Omega rule | – | **subtracts loss values (scalars) from a matrix: $\nabla$ missing**; $\mathcal M_t$ on the right (implicit) | – | "collapse to online" only for quadratic losses (RLS) | **E/U** (E14) |
| (40) | nested CMS: meta-learned init | definitional | $\mathcal T\sim\mathcal C^{(s)}$ ill-typed; $\Theta,\Phi,\ell$ undefined | – | – | A (E15) |
| (41) | sequential CMS | same | same | – | – | A (E15) |
| (42) | head-wise CMS with Agg | definition | ok | – | – | OK |
| (43) | backprop: $\partial\mathcal L/\partial W_\ell=\delta_\ell\hat x_{\ell-1}^\top$, $\delta_\ell=J^\top W_{\ell+1}^\top\delta_{\ell+1}$ | **yes** (verified numerically, 2-layer tanh) | ok | ok | – | OK |
| (44) | per-layer GD | yes | ok | time index missing on $\hat x,\delta$ | – | OK |
| (45) | per-layer proximal form | **yes** | ok | ok | $\delta_\ell$ frozen at $W_t$ | OK |
| (46) | GD | yes | ok | $\eta_t$ vs $\eta_{t+1}$ in (3) | – | T (minor) |
| (47) | per-layer momentum | yes | ok | prose again swaps $\alpha$/$\eta$ | – | OK/T |
| (48) | $\min_m\langle m\hat x,\delta\rangle$; "$\alpha\ne1$ ⇔ + ℓ2 reg." | **yes** (verified: $\alpha=1-\eta\lambda$) | ok | ok | unbounded; $0<\alpha<1$ needs $0<\eta\lambda<1$ | OK |
| (49) | generalised momentum | definition | ok | ok | – | OK |
| (50) | **empty equation number** | – | – | – | – | T (E16) |
| (51) | $\min_m\tilde{\mathcal L}(m;\hat x,-\delta)$ | definitional | ok | value $-\delta$: correct descent sign, **inconsistent with (22), (27)** | – | OK |
| (52) | preconditioned GD | standard | $P\in\mathbb{R}^{d_{out}\times d_{out}}$ or acting on $\mathrm{vec}(g)$ | ok | $P\succ0$ | OK |
| (53) | $P^{-1}(g)$ as operator | – | – | – | – | OK/A |
| (54) | $\min_P\tilde{\mathcal L}(P(\hat g);g)$ | – | – | direction $\hat g\to g$ contradicts prose "$g\to\hat g$" | – | A |
| (55) | $P_{t+1}=P_{t+1}-\zeta\nabla_{P_t}\tilde{\mathcal L}$ | – | – | **$P_{t+1}$ on both sides** | – | T (E17) |
| (56) | Muon | simplified (no Nesterov, no normalisation) | ok | ok | – | OK |
| (57) | $\tilde{\mathcal L}=\lVert P(g)^\top P(g)-I\rVert_F^2$ | definitional | for $p<q$ the minimum is $q-p>0$ (Gram rank ≤ p); $OO^\top-I_p$ would be the natural choice | – | text claims a "closeness to $g$" term that (57) does not contain | A |
| (58) | one GD step on (57) gives the cubic NS polynomial | **no** (§2.2.10) | ok | factor 2 and extra $(O-g)$ term | needs $\lVert g\rVert_2<\sqrt3$ (normalisation) | **E/U** (E18) |
| (59) | $k,v,q,\eta_t,\alpha_t$ by projection | – | row convention; $\eta,\alpha$ scalar only if $W_\eta,W_\alpha\in\mathbb{R}^{d\times1}$ | no sign/range constraint on $\eta_t,\alpha_t$ | – | A |
| (60)–(61) | generic memory + readout | – | ok | – | – | OK |
| (62) | adaptive projections via memories | – | residual MLP (72) outputs $\mathbb{R}^d$, but $\eta_t,\alpha_t$ should be scalar | $q$ adaptive here | – | A (E23) |
| (63) | $\min\mathcal L(\mathcal M_\square;\square_t,v_t)$ | – | – | $\mathcal M_k$ maps $k_t\mapsto v_t$? keys of $\mathcal M_k$ are its own outputs | – | A |
| (64)–(65) | memory update; $y_t=\mathcal M_{mem,t}(q_t)$ | – | ok | post-update readout, while (66) uses $t-1$ | – | A |
| (66) | self-modifying: $y_t=\mathcal M_{memory,t-1}(q_t)$ | – | ok | – | – | OK |
| (67) | $\hat v_{\square,t}=\mathcal M_{\square,t-1}(v_t)$ | – | requires $\dim v=$ input dim of $\mathcal M_\square$ $=d$ | – | – | A |
| (68) | objective for all six memories | – | – | **text: "$q_t=x_tW_q$ is the only non-adaptive projection", but $q\in\square$ and (62) makes $q$ adaptive** | – | **A/E** (E19) |
| (69)–(70) | = (66)–(67) | – | – | – | – | – |
| (71) | DGD + decay: $\mathcal M_{t-1}(\alpha I-\eta kk^\top)-\eta\nabla\mathcal L(\mathcal M_{t-1};k,\hat v)$ | consistent with pattern (28), inherits its non-derivation | **for MLP memory, $\mathcal M(\alpha I-\eta kk^\top)$ is undefined** | with L2 inner loss the $kk^\top$ shrinkage is applied twice (§2.2.11) | $\eta_t,\alpha_t$ unconstrained | A/E (inherits E8) |
| (72) | $\mathcal M_\square(\cdot)=(\cdot)+W_1\sigma(W_2(\cdot))$ | definition | output dim = input dim | – | – | A (E23) |
| (73) | chunk-wise generation of $k,v,\eta,\alpha,\hat v$ | – | ok | **$C\lceil t/C\rceil$ = end of current chunk, i.e. future** | – | **E** (E20) |
| (74) | chunk-wise DGD | – | – | same index error; mixes sequential $\mathcal M_{t-1}$ with chunk state | parallel "dual form" asserted | **E/U** (E20) |
| (75) | = (72) | – | – | – | – | – |
| (76) | dot-product objective: "gradient is $vk^\top$", update $-\eta\hat vk^\top$ | **no**: $\nabla(-\langle\mathcal Mk,v\rangle)=-vk^\top$, so the update is $+\eta\hat vk^\top$ | ok | sign | – | **E** (E21) |
| (77) | L2 objective: gradient $(\mathcal Mk-v)k^\top$ | yes up to factor 2 | ok | **same $\lceil\cdot\rceil$ index error** | – | **E** (E20) |
| (78)–(80) | HOPE forward: $o_t$, $k,v,\eta,\alpha,\hat v$ | – | – | **$q_t$ is not defined in the HOPE block** | – | T (E29) |
| (81) | = (71) | inherits | – | – | – | A/E (inherits) |
| (82) | CMS chain on $o_t$ | definition | ok | – | CMS update rule (31) implicit; residuals and norms removed | OK |

### 2.2 Independent re-derivations of the key equations

Throughout, $W\in\mathbb{R}^{p\times q}$ ($p=d_{out}$, $q=d_{in}$), $x\in\mathbb{R}^q$, $u=\nabla_y\mathcal L(W_t;x)\in\mathbb{R}^p$, and $g=\nabla_W\mathcal L=ux^\top$.

#### 2.2.1 (3)–(6): GD as a proximal associative-memory step — **correct (up to typo in (6))**
$$\Phi(W)=\langle Wx,u\rangle+\tfrac1{2\eta}\lVert W-W_t\rVert_F^2,\qquad \nabla\Phi=ux^\top+\tfrac1\eta(W-W_t)=0\ \Rightarrow\ W^\star=W_t-\eta\,ux^\top .$$
This equals (3)–(4). It is strongly convex, so the minimiser is unique. Numerical stationarity check: PASS.

Points to note:
* The norm must be Frobenius. With the spectral norm the solution is not this one.
* $u$ is frozen at $W_t$, so this is the classical "linearised proximal / online gradient" view.
* (6) writes $x_t$ where $x_{t+1}$ is meant.

#### 2.2.2 (7)–(11): momentum as an inner optimisation — **sign and coefficient errors**

As printed, (7)+(8) give
$$W_{t+1}=W_t-m_t+\eta\nabla\mathcal L,$$
i.e. the update moves *up* the gradient.

[DERIVED, numerical] On the quadratic $\tfrac12w^\top Aw-b^\top w$ with $\eta=0.05$, the printed rule takes $\mathcal L$ from $0$ to $3.97\times10^{12}$ in 50 steps. The $W+m$ convention of (17) converges.

For (10), stationarity of $-\langle m,g\rangle+\eta\lVert m-m_t\rVert^2$ gives
$$-g+2\eta(m-m_t)=0\Rightarrow m^\star=m_t+\frac{g}{2\eta}.$$
This differs from (8) in both sign and scale (numerical check: FAIL vs (8)). One GD step of size $\eta$ on $-\langle m,g\rangle$ gives $m_t+\eta g$. That again has the opposite sign to (8), although it *would* be a consistent descent method with (9) $W-m$.

**Correct proximal statement:**
$$m_{t+1}=\arg\min_m\ \langle m,g\rangle+\tfrac1{2\eta}\lVert m-m_t\rVert_F^2=m_t-\eta g,\qquad W_{t+1}=W_t+m_{t+1}.$$
Equivalently, keep $W-m$ and use $-\langle m,g\rangle$ with coefficient $1/(2\eta)$.

[FACT] arXiv (10)–(13) adopts the second fix ($m_{t+1}=m_t+\eta\nabla$, coefficient $1/(2\eta)$).

The identity behind (11), $\langle mx,u\rangle=\langle m,ux^\top\rangle$, holds: PASS.

#### 2.2.3 (13)–(16): linear attention as GD on a dot-product objective — **right result, wrong intermediate signs**

$\tilde{\mathcal L}(\mathcal M)=-\langle\mathcal Mk,v\rangle\Rightarrow\nabla\tilde{\mathcal L}=-vk^\top$ (PASS). Then
$$\mathcal M_{t+1}=\mathcal M_t-\eta\nabla\tilde{\mathcal L}=\mathcal M_t+\eta vk^\top,$$
which is (16) with $\eta=1$.

The paper's note "$\nabla\tilde{\mathcal L}=vk^\top$" has the wrong sign. (15) uses $+\langle\mathcal Mk,v\rangle$, contradicting the definition of $\tilde{\mathcal L}$ given just before it. Moreover, the *exact* argmin of (15) as printed is $\mathcal M_t-\tfrac12vk^\top$ (PASS numerically), an anti-Hebbian update. A consistent proximal form is $\arg\min_{\mathcal M}-\langle\mathcal Mk,v\rangle+\tfrac12\lVert\mathcal M-\mathcal M_t\rVert_F^2$.

Separately, (12) uses row vectors ($x_tW_k$). Under that convention $v_tk_t^\top$ is a scalar (or undefined), not an outer product. arXiv (14) switches to $W_kx_t$.

#### 2.2.4 (17)–(18): momentum as GD on a linear objective — **correct as a single step**

$f(m)=\langle mg^\top,I\rangle=\mathrm{tr}(mg^\top)=\langle m,g\rangle\Rightarrow\nabla f=g$ (PASS). One step from $m_i$ with step $\eta$ gives $m_i-\eta g$, i.e. (17) with $\alpha=1$.

The "min" is formally meaningless because $f$ is unbounded below. Only the one-step reading holds.

(17)'s prose calls $\alpha$ the learning rate and $\eta$ the momentum rate, which is reversed. (47) repeats this.

#### 2.2.5 (19)–(22): delta-rule momentum — **(20) correct; (22) does not follow**

(19): $\nabla_m\langle mg^\top,P\rangle=Pg$ (PASS), so (20) holds with $P\in\mathbb{R}^{p\times p}$.

(21)–(22): the stated objective is $h(m)=\lVert mg^\top-P\rVert_F^2$ with $m,g\in\mathbb{R}^{p\times q}$, $P\in\mathbb{R}^{p\times p}$:
$$\nabla h=2(mg^\top-P)g=2\,m\,g^\top g-2Pg\quad(\text{PASS}),$$
$$m_{i+1}=m_i-\eta\nabla h=m_i\,(I_q-2\eta\,g^\top g)+2\eta\,Pg .$$
Compare with (22) as printed, $(\alpha I-g^\top g)\,m_i-\eta Pg$:

1. **Order.** $g^\top g\in\mathbb{R}^{q\times q}$ must multiply $m$ on the **right**. The printed left product is shape-invalid when $p\ne q$ (numpy raises a matmul error). In the square case it is a different operator (FAIL even after inserting $\eta$).
2. **Sign of the value term.** The derived term is $+2\eta Pg$; the printed term is $-\eta Pg$. With $W_{i+1}=W_i+m_{i+1}$ and $P=I$, the derived rule *ascends* the loss.
3. **Step size.** The $g^\top g$ term carries no $\eta$, and the factor 2 is dropped.

In the vector case ($g\in\mathbb{R}^d$), $g^\top g$ is a scalar and (1) disappears, but (2) and (3) remain.

**Consistent version:** objective $\lVert mg^\top+P\rVert_F^2$ (value $-P$, as in (51)) with retention $\alpha$:
$$m_{i+1}=m_i(\alpha I-2\eta g^\top g)-2\eta Pg .$$

[FACT] arXiv (49) moves $m$ to the left (fixing the order), still writes "$\alpha-g^\top g$" without $I$ and without $\eta$, and keeps $-\eta Pg$. **The sign error persists in arXiv.**

#### 2.2.6 (26)–(29): the "L2-regression" GD variant (DGD) — **(28) does not follow from (27)**

$$\nabla_W\lVert Wx-u\rVert^2=2(Wx-u)x^\top\ (\text{PASS})$$
$$W_{t+1}=W_t-\beta\nabla=W_t(I-2\beta\,xx^\top)+2\beta\,ux^\top .$$
Matching (28), $W_t(I-xx^\top)-\eta ux^\top$, requires $2\beta=1$ **and** $2\beta=-\eta$. No $\beta>0$ satisfies both when $\eta>0$.

There are two separate problems:
* **The target sign.** Regressing $Wx$ onto $+\nabla_y\mathcal L$ is gradient ascent on $\mathcal L$. The value should be $-\nabla_y\mathcal L$, as in (51) and as arXiv later defines ($u_t=-\nabla_y\mathcal L$).
* **The step-size split.** The projection term carries coefficient 1 while the gradient term carries $\eta$.

[DERIVED] (28) is exactly one **unit-step** GD on $\tfrac12\lVert Wx+\eta u\rVert^2$ (PASS). So it can be read as a delta-rule with target $-\eta u$ and unit inner step. That reading is a projection only when $\lVert x\rVert=1$.

For unnormalised $x$, the eigenvalue of $I-xx^\top$ along $x$ is $1-\lVert x\rVert^2$, which has modulus above 1 when $\lVert x\rVert^2>2$. In the random test, $\lVert x\rVert^2=5.6$ gives eigenvalue $-4.6$, so the iteration is **expansive**.

[DERIVED, checks2.py] The **implicit (proximal)** version, which arXiv (56)–(57) adopts, is
$$W_{t+1}=\arg\min_W\tfrac12\lVert Wx+u\rVert^2+\tfrac1{2\eta}\lVert W-W_t\rVert_F^2=W_t(I-\eta'xx^\top)-\eta'\,ux^\top,\qquad \eta'=\frac{\eta}{1+\eta\lVert x\rVert^2}$$
(Sherman–Morrison; numerical PASS).

Since $\eta'\lVert x\rVert^2<1$ for every $\eta>0$, the factor $I-\eta'xx^\top$ has eigenvalues in $(0,1]$. **The implicit form is unconditionally non-expansive.** This property matters for §6. The CR rule (28) corresponds to no admissible $\eta'$.

[FACT, spot check] arXiv Appendix C, eqs. (113)–(121), contains further coefficient inconsistencies. (114) uses $2\eta_t(W-W_t)$ for a $\tfrac1{2\eta_t}$ penalty and $\nabla_y\mathcal L$ in place of $u$. I did not audit it further.

#### 2.2.7 (31): the CMS update — **off-by-one and circular chunk size**

* $\sum_{t=i-C^{(\ell)}}^{i}$ has $C^{(\ell)}+1$ terms. With $C=4$ the sums at $i=4,8,12,16$ share tokens 8 and 12, so **boundary tokens are counted twice** (PASS of the counter-check).
* **Correct limits:** $t=i-C^{(\ell)}+1,\dots,i$.
* The gradient argument $\theta^{(f_\ell)}_t$ for $t$ inside the chunk equals the chunk-start value, since $\theta$ is frozen within the chunk. Writing $\theta^{(f_\ell)}_{i-C^{(\ell)}+1}$ removes the ambiguity.
* At $i=0$, $0\equiv0\pmod C$ triggers an update over negative indices.
* **Role of $C^{(\ell)}$.** $C^{(\ell)}:=\max_tC^{(t)}/f_\ell$ (confirmed at 300 dpi) defines $C^{(\ell)}$ through the maximum over all $C$'s, including itself. It reuses $t$ (time) as a level index. If $f_\ell$ is "updates per token" (Def. 2), the ratio has units of steps², and $C^{(\ell)}\ge C_{\max}$.
* **Self-consistent alternatives:** $C^{(\ell)}=1/f_\ell$ (with $f_\ell\le1$ updates/token), or $C^{(\ell)}=C_{\min}\,f_{\max}/f_\ell$ (relative frequencies).
* The "Transformer MLP = $k=1$, $f=0$" remark works only in the limit $C=\infty$, which (31) never reaches (no update ever).

#### 2.2.8 (33)–(36)

(33): $\nabla\sum_i s_i\lVert v_i-\mathcal M\rVert^2=-2\sum_is_i(v_i-\mathcal M)=0\Rightarrow\mathcal M^\star=\sum_is_iv_i/\sum_js_j$ (PASS). Requires $s_i\ge0$ and $\sum s>0$. $\mathcal M^\star$ is a per-query *vector*, not an operator.

(34): the left side has $s(k_i,q_i)$ and the right side $s(k_i,q)$. It should be $q_t$ on both.

(35): $\nabla(-2\langle\mathcal Mk,v\rangle)=-2vk^\top$ (PASS). The underbrace drops the 2 and writes $\phi(k^\top)$. The shapes require $k\in\mathbb{R}^n$, $v\in\mathbb{R}^d$; the paper states $k,v\in\mathbb{R}^d$.

(36): $\nabla\lVert\mathcal Mk-v\rVert^2=2(\mathcal Mk-v)k^\top$ (PASS, with factor 2). With the paper's (½-normalised) gradient:
$$\mathcal M_t=\mathcal M_{t-1}(I-\eta kk^\top)+\eta vk^\top\quad(\text{PASS}).$$
The printed $(I-\eta kk^\top)\mathcal M_{t-1}$ is shape-invalid for $\mathcal M\in\mathbb{R}^{d\times n}$, $d\ne n$ (matmul error), and in the square case it is wrong.

#### 2.2.9 (37)–(38): Oja — **the stated objective does not yield the printed gradient**

$$\tilde{\mathcal L}=-2\langle\mathcal Mk,v\rangle+\lVert\mathcal M^\top v\rVert^2\Rightarrow\nabla\tilde{\mathcal L}=-2vk^\top+2vv^\top\mathcal M\quad(\text{PASS})$$
$$\mathcal M_t=\mathcal M_{t-1}+2\eta_t\,v\big(\phi(k)-\mathcal M_{t-1}^\top v\big)^\top .$$
The printed underbrace $\mathcal M^\top v-v\phi(k)^\top$ subtracts an $n\times1$ vector from a $d\times n$ matrix. It is missing the outer product with $v$, a transpose, and the factor 2. (37) has the same row-minus-column problem and includes $\alpha_t$, which (38) lacks.

[DERIVED, numerical] Oja's normalisation property ($\lVert w\rVert\to1$) holds when the "value" is self-generated, $v=\mathcal Mk$: the test run gives $\lVert w\rVert=1.003$. With an **external** $v$, as in (37), it does not: $\lVert w\rVert=0.267$. The claim "enforcing a unit-norm constraint" is therefore unproven in the paper's setting.

#### 2.2.10 (45), (47)–(48)

* (45): proximal form of (44). Correct by the same argument as §2.2.1.
* (43) backprop: PASS on a 2-layer tanh net.
* (48): $\nabla_m\langle m\hat x,\delta\rangle=\delta\hat x^\top$. A step with added $\tfrac\lambda2\lVert m\rVert^2$ gives $(1-\eta\lambda)m-\eta\delta\hat x^\top$ (PASS), so "$\alpha\ne1$ ⇔ ℓ2 regularisation" holds with $\alpha=1-\eta\lambda$ (needs $0<\eta\lambda<1$).

#### 2.2.11 (52)–(58): preconditioning and the Newton–Schulz claim

(52)–(54) are definitional. (55) has $P_{t+1}$ on both sides (should be $P_t$ on the right).

**(57)→(58).** Let $S=O^\top O-I$ (symmetric):
$$d\lVert S\rVert_F^2=2\langle S,dO^\top O+O^\top dO\rangle=4\langle OS,dO\rangle\Rightarrow\nabla_O\tilde{\mathcal L}=4\,O(O^\top O-I)\quad(\text{PASS}).$$
The printed gradient $(O-g)+2O(O^\top O-I)$ is **not** this (FAIL: off by factor 2, plus the extra $(O-g)$). It is exactly the gradient of
$$\tfrac12\lVert O-g\rVert_F^2+\tfrac12\lVert O^\top O-I\rVert_F^2$$
(PASS), a proximity-regularised objective that the text describes but (57) does not contain.

First step from $O_0=g$. Singular values transform independently because $O$ and $g$ share singular vectors (sympy):

| Objective | $\sigma\mapsto$ | $\zeta$ giving the NS cubic $\tfrac32\sigma-\tfrac12\sigma^3$ |
|---|---|---|
| printed (58) | $(1+2\zeta)\sigma-2\zeta\sigma^3$ | $\zeta=1/4$ |
| true GD on (57) | $(1+4\zeta)\sigma-4\zeta\sigma^3$ | $\zeta=1/8$ |

So "recovers the 3-degree polynomial" holds **only for the first step and only with a specific $\zeta$**. Constant factors differ between the two readings.

For $k\ge2$ the anchor $-(O_i-g)$ keeps pulling back to $g$. The fixed points satisfy $2\sigma^3-\sigma-\sigma_g=0$, so $\sigma\ne1$ unless $\sigma_g=1$. **Iterating (58) does not converge to the polar factor.**

[DERIVED, numerical] Difference between iterated (58) and $k$-step cubic NS on a $4\times6$ matrix:

| $k$ | max abs difference | smallest singular value, NS | smallest singular value, iterated (58) |
|---|---|---|---|
| 1 | $1.1\times10^{-16}$ | – | – |
| 2 | $3.2\times10^{-2}$ | – | – |
| 5 | $0.13$ | 0.93 | 0.70 |
| 20 | – | 1.00 | 0.79 |

Two further points:
* NS itself needs $\lVert g\rVert_2<\sqrt3$. Unnormalised $g$ with $\lVert g\rVert_2=7.3$ diverges (max singular value $10^{170}$ after 5 steps). Muon normalises first; the paper omits this step.
* Muon's production NS is a tuned quintic, not the cubic (Jordan et al. blog, not verified here). "Equivalent to Muon" (24) is therefore approximate.

#### 2.2.12 (71), (74), (76)–(77), (81)–(82)

* **Double shrinkage.** For a linear memory with the paper's L2 gradient $(\mathcal Mk-\hat v)k^\top$ and no chunk lag ($C=1$), (71)/(81) give
$$\mathcal M_t=\mathcal M_{t-1}(\alpha I-2\eta kk^\top)+\eta\hat vk^\top .$$
The $kk^\top$ forgetting appears twice: once explicitly (DGD) and once through the gradient. With unit-norm $k$ the transition has spectral radius $\max(|\alpha|,|\alpha-2\eta|)$:

| $\alpha$ | $\eta$ | spectral radius |
|---|---|---|
| 0.99 | 0.1 | 0.99 |
| 0.99 | 0.9 | 0.99 |
| 0.99 | 1.2 | 1.41 (unstable) |
| 1.0 | 1.01 | 1.02 (unstable) |

  Stability needs $\eta_t\le(1+\alpha_t)/2$. But $\eta_t,\alpha_t$ are outputs of learned memories, (62)/(79), with no constraint stated.
* **Self-generated values add feedback.** For a linear proxy with $\hat v=\mathcal M_{t-1}v$, the transition is $\alpha I-2\eta kk^\top+\eta vk^\top$. For example, with $v=3k$, $\alpha=0.99$, $\eta=0.5$, it has eigenvalue $1.49$, so the state grows exponentially. [ANALYSIS] Boundedness of the self-modifying update therefore depends on $\lVert v\rVert/\lVert k\rVert$, which is itself produced by another adaptive memory.
* **Causality, (73)/(74)/(77).** For $t\in((i-1)C,iC]$, $\lceil t/C\rceil=i$, so $C\lceil t/C\rceil=iC$, the **last index of the current chunk**. For $t<iC$ that is a future state. For $t=iC$ it is the state being computed, so the equation becomes implicit.
  * Concrete case: with $C=4$, tokens 1–4 all read $\mathcal M_4$.
  * The text says "gradient with respect to the last state of the previous chunk". That is $C(\lceil t/C\rceil-1)$.
  * If read literally, (73) also makes $y_t$ depend on future tokens, i.e. information leakage.
  * [FACT] The same notation appears in arXiv (93).
  * I cannot tell from the paper whether the experiments used the correct causal index. No code was supplied.
* **(76)**: $\nabla(-\langle\mathcal Mk,v\rangle)=-vk^\top$, so $-\eta\nabla=+\eta\hat vk^\top$. The printed $-\eta\hat vk^\top$ is anti-Hebbian.
* **(74)** keeps the strictly sequential factor $\mathcal M_{t-1}(\alpha_tI-\eta_tk_tk_t^\top)$ inside the chunk. The paper asserts parallelisation ("accepts the fast parallelizable dual form") without showing it. It is plausible for matrix memories via DeltaNet-style chunkwise products [HYPOTHESIS] and unclear for MLP memories, where $\mathcal M(\alpha I-\eta kk^\top)$ is not even defined.

### 2.3 What was run

| Script | Checks | Outcome |
|---|---|---|
| `/tmp/claude-0/s/127954732872/scratchpad/a5/checks.py` | finite-difference gradients (central, $h=10^{-6}$) for (5), (10), (15), (18), (19), (22), (27), (33), (35), (36), (38), (43), (48), (57), (58); simulation of (7)–(8); (31) term counting; Adam moments vs discounted least squares; sympy singular-value maps for (58); iterated (58) vs NS; chunk-index table; spectral radii for (77); CMS cost reconstruction attempts | output in `/tmp/claude-0/s/127954732872/scratchpad/a5/checks_out.txt`; all PASS/FAIL results quoted above |
| `/tmp/claude-0/s/127954732872/scratchpad/a5/checks2.py` | implicit (proximal) DGD closed form via Sherman–Morrison | PASS; $\eta'\lVert x\rVert^2=0.44<1$ |

---

## 3. Catalogue of errors, inconsistencies, undefined symbols and unproven claims

Severity scale:
* **High**: changes the meaning, sign or causality, or the claimed derivation fails.
* **Medium**: the derivation is incomplete or a factor/shape is wrong, but the intended meaning is recoverable.
* **Low**: notation or typo.

| ID | Location | Issue | Class | Severity | Status in arXiv (spot check) |
|---|---|---|---|---|---|
| E1 | (7)–(8) | $W-m$ with $m=m-\eta\nabla$ is gradient ascent (verified numerically) | error | High | fixed (arXiv (10)–(11)) |
| E2 | (10)–(11) | proximal coefficient $\eta$ instead of $1/(2\eta)$, sign flipped; minimiser $m_t+\nabla/(2\eta)$; "equivalent to one GD step" false | error | High | fixed (arXiv (13)) |
| E3 | (6) | $x_t$ instead of $x_{t+1}$ | typo | Low | – |
| E4 | text before (15); (15) | $\nabla(-\langle\mathcal Mk,v\rangle)$ stated as $+vk^\top$; (15) uses $+\langle\cdot\rangle$; exact argmin anti-Hebbian with factor ½ | error | Medium | not checked |
| E5 | (12), (32), (59) | row-vector projections vs column outer products | typo/ambiguity | Low | fixed in (14) |
| E6 | (17), (47) prose | roles of $\alpha$ (momentum) and $\eta$ (learning rate) swapped; $\eta_t$ with index $i$ | typo | Low | – |
| E7 | (22) | not GD on the stated objective: wrong multiplication order (shape-invalid for non-square $W$), wrong sign of $P g$, missing $\eta$ and factor 2 | error | High | order fixed, sign persists (arXiv (49)) |
| E8 | (27)–(29) | (28) unreachable by GD on (27) for any step; regression target $+\nabla_y$ is ascent; $I-xx^\top$ expansive if $\lVert x\rVert^2>2$; needs unit-norm $x$ | error | High | replaced by implicit form (arXiv (56)–(57)) |
| E9 | §3 $C^{(\ell)}$; (31) | circular, unit-inconsistent chunk-size definition; sum has $C+1$ terms (double-counted boundaries); negative indices at $i=0$ | error + ambiguity | Medium | $C^{(\ell)}$ definition persists |
| E10 | (34) | $q_i$ vs $q$ | typo | Low | – |
| E11 | (35) | factor 2 dropped; $k\in\mathbb{R}^d$ vs $\mathcal M\in\mathbb{R}^{d\times n}$; $\phi(k^\top)$ | typo | Low | – |
| E12 | (36) | $(I-\eta kk^\top)\mathcal M$ should be $\mathcal M(I-\eta kk^\top)$ | error (transposition/order) | Medium | not checked |
| E13 | (37)–(38) | row-minus-column; gradient of stated objective is $2(vv^\top\mathcal M-v\phi(k)^\top)$; $\alpha_t$ missing in (38); unit-norm claim needs $v=\mathcal Mk$ | error + unproven claim | Medium | not checked |
| E14 | (39) | $\nabla$ missing (loss values subtracted from a matrix); $\mathcal M_t$ on the right side; "collapse to online" true only for quadratic losses | error + unproven claim | Medium | not checked |
| E15 | (40)–(41) | $\mathcal T\sim\mathcal C^{(s)}$ (sampling from a length); $\Theta,\Phi,\ell$ undefined | undefined symbols | Medium | not checked |
| E16 | (50) | empty numbered equation | typo | Low | – |
| E17 | (55) | $P_{t+1}$ on both sides | typo | Low | – |
| E18 | (57)–(58) | (58) is GD on $\tfrac12\lVert O-g\rVert^2+\tfrac12\lVert O^\top O-I\rVert^2$, not on (57) (factor 2, extra term); cubic NS recovered only at the first step with $\zeta=1/4$ (or $1/8$ for true (57)); later iterates diverge from NS; normalisation $\lVert g\rVert_2<\sqrt3$ omitted | error + unproven claim | High (claim) | persists (arXiv (44)) |
| E18b | (24) | "equivalent to Muon": NS applied to memory output, cubic vs tuned quintic, no normalisation | unproven claim | Medium | – |
| E19 | (62) vs (66)–(68) | $q$ called non-adaptive yet $q\in\square$ and adaptive in (62) | inconsistency | Medium | not checked |
| E20 | (73), (74), (77) | $C\lceil t/C\rceil$ = end of current chunk, i.e. a future/implicit state; contradicts text; should be $C(\lceil t/C\rceil-1)$ | error (causality) | High | persists (arXiv (93)) |
| E21 | (76) | gradient of $-\langle\mathcal Mk,v\rangle$ is $-vk^\top$; update sign flipped | error | Medium | not checked |
| E22 | (71)/(77) | $kk^\top$ shrinkage applied twice with L2 inner loss; stability needs $\eta\le(1+\alpha)/2$ for unit $k$; unstated | ambiguity (undocumented consequence) | Medium | – |
| E23 | (59), (62), (72) | residual MLP gives $\mathbb{R}^d$ outputs, but $\eta_t,\alpha_t$ must be scalars (or channel-wise); no range constraints | ambiguity | Medium | – |
| E24 | Fig. 2 caption vs §2.2 text vs App. B/E | Fig. 2: "first level = most outer loop (pre-training)", i.e. level 1 = lowest frequency. Text: "the higher the level, the lower its frequency". App. B: "higher frequency … lower level". Direction of level indexing is contradictory | ambiguity | Medium | – |
| E25 | App. C efficiency | $O(\frac1{\hat f}\times\frac{L_{layer}}5\times d_{in}^2)$: see analysis below | unproven claim (+ likely error) | Medium | persists |
| E26 | (23) | example inner objective $\langle m(u^\top),\mathbf 1\rangle$ does not reduce to momentum for linear $m$ (gives $\nabla_M=\mathbf 1u^\top$) | ambiguity | Medium | – |
| E27 | §2.2 | forward reference to an "AdamW" example of $\overset{f}{=}$ that is absent from the CR | undefined reference | Low | not checked |
| E28 | (5), (10), (15) | $\lVert\cdot\rVert_2^2$ on matrices must be Frobenius | ambiguity | Low | – |
| E29 | (78) | $q_t$ undefined in the HOPE block | undefined symbol | Low | – |

**Unproven claims (no proof in CR).**

| ID | Claim | Assessment | Severity |
|---|---|---|---|
| U1 | "Adam is the optimal associative memory for L2 regression on gradients … predict the variance of gradients" (§2.3, App. D.2) | **[DERIVED]** A weak version is true. The bias-corrected moments are exact discounted least-squares solutions, $\hat m_t=\arg\min_m\sum_{i\le t}\beta_1^{t-i}\lVert m-g_i\rVert^2$ and $\hat v_t=\arg\min_v\sum_{i\le t}\beta_2^{t-i}(v-g_i^2)^2$ (numerical PASS). However, (i) $v$ is the *uncentred second moment*, not the variance; (ii) the update $\hat m/(\sqrt{\hat v}+\epsilon)$ is not itself the solution of any stated regression; (iii) "optimal" is undefined. | Medium |
| U2 | RMSProp, SignSGD, NAdam, AMSGrad, RAdam, Lion, AdaGrad, Shampoo and SOAP "are associative memories" | Asserted. AMSGrad's max and Lion/SignSGD's sign are not GD steps on smooth objectives. A non-smooth or projection reading would be needed. | Medium |
| U3 | Levels "uniquely represent the model" (§2.2) | False without extra conventions (§4). | Medium |
| U4 | More levels give "more expressive", "higher-order in-context learning" | No expressivity theorem or definition of "order". | Medium |
| U5 | CMS "hardly forgetting important knowledge" via "a loop through time" (App. C) | No forgetting bound, not even for linear memories. | High for safety use |
| U6 | Chunk-wise updates (74) admit a "fast parallelizable dual form" | Not shown for MLP memories. | Low/Medium |
| U7 | Meta-learned initial states are "essential for fast adaptation, training stability, robustness to noise" (App. E) | No evidence in CR. | Low |
| U8 | Omega rule "collapses into an online case" for $\gamma=1$ and full context | True for linear least squares (recursive LS); not for general $\tilde{\mathcal L}$. | Low |
| U9 | DGD "considers the dependencies of data points" | The rule is a state-dependent decay along $x_t$. The link to statistical dependence between samples is informal. | Low |

**E25 in detail: the CMS cost claim.**

[ANALYSIS]

**Setup.** Let block $\ell$ have $P_\ell$ parameters, updated every $C_\ell=1/f_\ell$ tokens. Def. 2 gives $f_\ell\le1$ updates per token.

**Amortised cost scales with frequency.** The amortised per-token update volume is
$$L_{layer}\sum_\ell P_\ell f_\ell\le L_{layer}\hat f\sum_\ell P_\ell .$$
It grows **linearly in $\hat f$**, not as $1/\hat f$. Under Def. 2, $1/\hat f\ge1$, so the stated bound gets *larger* as updates get rarer.

**No natural schedule gives "/5".** For 4 levels I computed the coefficient of $\hat f\,L_{layer}d^2$ under four natural schedules. None equals $1/5$, and none is proportional to $1/\hat f$.

| Schedule (4 levels) | Coefficient of $\hat f\,L_{layer}d^2$ |
|---|---|
| ratio 2, equal parameter split | $15/32$ |
| ratio 2, full $d^2$ per level | $15/8$ |
| harmonic | $25/48$ |
| ratio 4 | $85/256$ |

**Possible readings.**
* [HYPOTHESIS] $\hat f$ may denote the *period* (chunk size) of the fastest level. Then $1/\hat f$ makes sense, but "/5" remains unexplained.
* [HYPOTHESIS] "/5" might come from splitting a layer's parameters into five groups (attention + four CMS levels) with only one group active per period. Nothing in the text supports this.

**Worst case.** All levels update at the same tick at multiples of $\mathrm{lcm}(C_\ell)$. That tick costs $L_{layer}\sum_\ell P_\ell$. For real-time control the worst case, not the average, is the binding quantity.

---

## 4. Formal structure of "levels" (Definition 2 and $\succ$)

### 4.1 Formalisation (my notation)

Let $\mathcal A$ be a finite set of components. Each $A\in\mathcal A$ has a state trajectory $(s_A(t))_{t\in\mathbb{N}}$ on the base clock, where one tick is "one update step over one data point" [FACT, §2.2]. Let $\mathcal T_A\subseteq\mathbb{N}$ be its set of update instants.

* **Frequency** (Def. 2, made precise):
$$f_A=\lim_{T\to\infty}\frac{|\mathcal T_A\cap[1,T]|}{T},$$
when the limit exists. Otherwise one must choose the upper or lower density.
* **Same-time dependency digraph** $G=(\mathcal A,E)$: $(A,B)\in E$ iff the map that computes $s_B(t)$ takes $s_A(t)$ as an input. $E^+$ denotes its transitive closure.
* **Paper's relation:** $A\succ B\iff f_A>f_B\ \lor\ \big(f_A=f_B\ \land\ \text{“}s_B(t)\text{ requires }s_A(t)\text{”}\big)$, and $A\overset{f}{=}B\iff A\nsucc B\land B\nsucc A$.

### 4.2 Properties [ANALYSIS]

**Proposition 1.** Read "requires" as $(A,B)\in E^+$. Then $\succ$ is a strict partial order iff, for every frequency value $\varphi$, the subgraph of $G$ induced by $\{A:f_A=\varphi\}$ is acyclic.

*Proof sketch.*
* Irreflexivity: $A\succ A$ requires $(A,A)\in E^+$, i.e. a same-frequency cycle through $A$.
* Transitivity, four cases:
  1. $>$ then $>$: transitive.
  2. $>$ then $=$: gives $f_A>f_C$.
  3. $=$ then $>$: gives $f_A>f_C$.
  4. $=$ then $=$: $(A,B),(B,C)\in E^+\Rightarrow(A,C)\in E^+$.
* Asymmetry follows from irreflexivity plus transitivity. ∎

**Counterexample without closure.** Take $f_A=f_B=f_C$, $A\to B\to C$, and no direct $A\to C$. Then $A\succ B$ and $B\succ C$, but $A\overset{f}{=}C$, even though $C$ needs $A$ indirectly. So the paper's wording must be read with closure.

**$\overset{f}{=}$ is not an equivalence relation.** With $f_A=f_B=f_C$, $A\to C$ and $B$ isolated: $A\overset{f}{=}B$ and $B\overset{f}{=}C$, but $A\succ C$. So "levels" cannot be the classes of $\overset{f}{=}$.

**What the paper's levels actually are.** The paper's rules are (1) same level means same frequency, and (2) higher level means lower frequency. These define levels as **frequency classes** $\Lambda_\varphi=\{A:f_A=\varphi\}$, totally ordered by $\varphi$. This is well-defined and unique *given* $f$. But it makes the dependency clause of $\succ$ irrelevant to level assignment.

The alternative "rank in the Hasse diagram of $\succ$" (longest chain ending at $A$) is also unique. It generally gives *more* levels than the frequency classes. The paper does not say which one is meant. Fig. 2 also reverses the numbering direction (E24).

**Uniqueness overall.** Levels are unique only after fixing:
1. the decomposition into components. For example, "GD with momentum" can be read as one component or two;
2. the time unit: per token, per sequence (§E.1 uses $f_\square=L/C_\square$, i.e. per sequence), or per mini-batch ($f=1/B$);
3. the phase: during pre-training an MLP has $f>0$; after it, $f=0$. Level membership is therefore phase-dependent, not architectural.

### 4.3 Edge cases

| Case | What happens under the definition | Consequence |
|---|---|---|
| Equal frequency, **mutual** same-time dependence (algebraic loop: implicit updates such as (39) with $\mathcal M_t$ on the right, fixed-point solves, a literal reading of (74)) | $A\succ B$ and $B\succ A$ | $\succ$ is not a partial order. One must merge the cycle into one component (condensation of $G$) |
| HOPE memories (78)–(81) | every $\mathcal M_{\square,t}$ uses only states at $t-1$; $k_t$ is a derived quantity, not a state | all six memories are pairwise $\overset{f}{=}$ and sit in one level, so the "self-referential" coupling is *across time*, not across levels |
| Frequency-0 components (frozen weights) | all tie at $f=0$ | all frozen parts collapse into one level, regardless of their internal dependency |
| Non-parametric components (softmax attention) | "update" = KV-cache append ($f=1$), solved exactly by (33) each step | well-defined if the state is the cache. If the "memory" is the per-query solution $\mathcal M^\star(q)$, it is recomputed per query, not "updated" |
| Same frequency, different **phase** (offset chunks) | indistinguishable by $f$ | asynchrony is not representable |
| Event-triggered or irregular updates (typical in power systems) | density may not exist | Def. 2 undefined; needs a rate process or upper/lower density |
| Data-dependent learning rate that can be $\approx0$ (e.g. $\eta_t=\mathcal M_\eta(x_t)$) | scheduled vs effective updates differ | effective frequency is data-dependent; level becomes stochastic |
| Variables with two roles: meta-learned initial state (slow) plus state updated in-context (fast), e.g. (40)/(41), $\mathcal M_{\square,0}$ | same tensor at two frequencies | components must be (variable, role) pairs, not parameters |

---

## 5. A clean abstraction of NL and its relation to known theory

### 5.1 Multi-clock nested learner (my notation; not the paper's)

* **Levels.** $\ell=1,\dots,K$, with $\ell=1$ the fastest. Base clock $t\in\mathbb{N}$.
* **State and clock of level $\ell$:**
  * parameters $\theta^\ell_t\in\Theta_\ell$;
  * period $\tau_\ell\in\mathbb{N}\cup\{\infty\}$, with $\tau_1\le\dots\le\tau_K$;
  * clock indicator $c_\ell(t)=\mathbb 1[\tau_\ell\mid t]$.
* **Context flow.** A buffer $\mathcal C^\ell_t=\{(\kappa_s,\nu_s)\}_{s\in(t-\tau_\ell,t]}$ of key/value pairs. They are produced from the data and from faster levels (tokens, gradients, local errors $\delta$, etc.).
* **Conditioning.** $\psi^\ell_t=(\theta^{\ell+1}_t,\dots,\theta^K_t)$. Slower levels supply projections, step sizes, gates and initial states to faster ones.
* **Surrogate (associative-memory) objective:**
$$g_\ell(\theta;\mathcal C,\psi)=\sum_{(\kappa,\nu)\in\mathcal C}w_\psi(\kappa,\nu)\,\lambda_\ell\big(\Phi_\ell(\theta,\kappa),\nu\big)+R_\ell(\theta;\psi).$$
  * $\lambda_\ell$ linear gives a Hebbian rule.
  * $\lambda_\ell$ quadratic gives a delta rule.
  * Weighted LS solved exactly gives attention.
* **Update operator** applied when $c_\ell(t)=1$:
$$\theta^\ell_t=\mathcal U_\ell(\theta^\ell_{t-1};\mathcal C^\ell_t,\psi^\ell_{t-1}),$$
  where $\mathcal U_\ell$ is one of:
  1. *explicit/mirror step*: $\arg\min_\theta\langle\nabla g_\ell(\theta_{t-1}),\theta\rangle+\tfrac1\eta D_h(\theta,\theta_{t-1})$;
  2. *implicit/proximal step*: $\arg\min_\theta g_\ell(\theta)+\tfrac1\eta D_h(\theta,\theta_{t-1})$;
  3. *exact minimisation* (non-parametric).
* **Gradient isolation (NL's "exclusive gradient flow").** $\mathcal U_\ell$ differentiates only with respect to $\theta^\ell$. All other levels are stop-gradient constants.
* **Exception: meta-learned initial states.** At the boundaries of a context window of length $T_\ell$, a slow level re-initialises a fast one, $\theta^\ell\leftarrow\rho_\ell(\theta^{\ell+1})$, and trains $\rho_\ell$ by differentiating through the unrolled fast updates. This is a bilevel hypergradient.
* **Output.** $y_t=\Psi(x_t;\theta^1_{t},\dots,\theta^K_{t})$.

**Instances.**
* SGD = $K=1$ (plus a frozen $\psi$).
* Momentum = $K=2$, with $\theta^1=m$ and $g_1=\langle m,\nabla\mathcal L\rangle$, $\theta^2=W$.
* Linear attention trained by SGD = $K=2$: $\theta^1=\mathcal M$, $g_1=-\langle\mathcal Mk,v\rangle$; $\theta^2=(W_k,W_v,W_q)$.
* CMS = $K$ levels with $\tau_\ell=C^{(\ell)}$.
* HOPE = one fast level containing six coupled memories, CMS levels, and an outer pre-training level supplying all $\rho_\ell$.

**[ANALYSIS] Structural facts that follow from this abstraction.**
1. **Effective time-scale.** Level $\ell$'s average drift per base tick is $\approx\eta_\ell/\tau_\ell$. Time-scale separation is controlled by $\varepsilon_\ell=(\eta_{\ell+1}/\tau_{\ell+1})/(\eta_\ell/\tau_\ell)$: by **sampling rate and step size together**, not by frequency alone.
2. **Several "levels" are not optimisation problems.** Linear surrogates (momentum, Hebbian) have no minimiser. They are one-step online-learning dynamics, not nested *optimisation*. The "nested optimisation" language is strictly valid only for levels with bounded-below $g_\ell$ (quadratic/delta, attention) or with an explicit prox term.
3. **Coupling across levels is one-directional within a tick.** Slow levels condition fast ones. Fast levels feed slow ones only through $\mathcal C$, plus hypergradients when initial states are meta-learned. This is the structure analysed by two-time-scale stochastic approximation and singular perturbation theory.

### 5.2 Relations to known theory

| Known theory | Correspondence with NL (my analysis) | What the theory provides | What NL lacks to inherit it | Canonical source | Verification |
|---|---|---|---|---|---|
| Bilevel optimisation | Meta-learned initial states (40)–(41), HOPE $\mathcal M_{\square,0}$: outer $\min_\rho F(\rho,\theta^\star(\rho))$, inner $\theta^\star$ ≈ $T$ steps of $\mathcal U_1$ | Optimality conditions, hypergradient formulas, complexity of approximate bilevel methods | Inner problems not solved to optimality; linear inner objectives have no $\theta^\star$; >2 levels = multilevel programming, much harder | Colson, Marcotte, Savard, *Ann. Oper. Res.* 153:235–256 (2007), doi:10.1007/s10479-007-0176-2. Ghadimi & Wang, arXiv:1802.02246. Hong, Wai, Wang, Yang, *SIAM J. Optim.* 33:147–180 (2023), doi:10.1137/20M1387341 | **VERIFIED** (Crossref API; arXiv API) |
| Two-time-scale stochastic approximation | Fast level ↔ fast iterate tracking its equilibrium $\lambda(\psi)$; slow level sees the averaged ODE $\dot\psi=h(\lambda(\psi),\psi)$ | a.s. convergence (Borkar) and rates (Konda–Tsitsiklis, linear case) under step-size ratio $\to0$, a globally asymptotically stable fast ODE, Lipschitz maps, bounded iterates | NL uses constant, data-dependent step sizes, separation by period not step ratio, non-stationary data, no stability of the fast ODE shown | Borkar, *Syst. Control Lett.* 29:291–294 (1997), doi:10.1016/S0167-6911(97)90015-3. Borkar, *Stochastic Approximation: A Dynamical Systems Viewpoint* (2008), doi:10.1007/978-93-86279-38-5. Konda & Tsitsiklis, *Ann. Appl. Probab.* 14:796–819 (2004), doi:10.1214/105051604000000116 | **VERIFIED** (Crossref) |
| Singular perturbation (continuous-time analogue; standard in power-system modelling) | Fast/slow learner–plant decomposition; reduced/boundary-layer models | Stability of the full system from stability of reduced and boundary-layer systems for small $\varepsilon$ | Needs a small explicit $\varepsilon$ and Lyapunov functions for each layer | Kokotović, Khalil, O'Reilly, *Singular Perturbation Methods in Control*, SIAM (1999), doi:10.1137/1.9781611971118 | **VERIFIED** (Crossref) |
| Fast weights / fast-weight programmers | (13)–(16): projections = slow weights, $\mathcal M_t$ = fast weights; HOPE's self-generated values ≈ self-referential weight matrices | Exact equivalence of linear attention and outer-product FWPs | The NL addition is the claim that optimisers and CMS fit the same frame; no new theory | Schmidhuber, *Neural Comput.* 4(1):131–139 (1992), doi:10.1162/neco.1992.4.1.131. Ba et al., arXiv:1610.06258. Schlag, Irie, Schmidhuber, arXiv:2102.11174. Katharopoulos et al., arXiv:2006.16236 | **VERIFIED** (Crossref; arXiv API) |
| Online convex optimisation / mirror descent / proximal methods | (5), (45) = linearised proximal (OGD) step; momentum = dual averaging-like accumulator; "more expressive objective" = change of surrogate $\lambda_\ell$; changing $D_h$ = mirror descent; implicit DGD = proximal point | Regret and dynamic-regret bounds; implicit steps are non-expansive (§2.2.6) | NL never states a regret, comparator or Bregman geometry; explicit DGD (28) lacks the non-expansiveness of the implicit form | Beck & Teboulle, *Oper. Res. Lett.* 31:167–175 (2003), doi:10.1016/S0167-6377(02)00231-6. Shalev-Shwartz, *Found. Trends ML* 4:107–194 (2012), doi:10.1561/2200000018. Parikh & Boyd, *Found. Trends Optim.* 1:127–239 (2014), doi:10.1561/2400000003. (Zinkevich 2003, ICML: **UNVERIFIED**, not checked) | **VERIFIED** (Crossref) except Zinkevich |
| Meta-learning | Outer level learns initial states / learning rules of inner levels; iMAML's proximal inner problem has exactly the (5) structure | Convergence of MAML-type methods under smoothness, implicit-gradient formulas | Multi-level (>2) meta-learning theory is thin | Finn, Abbeel, Levine, arXiv:1703.03400. Franceschi et al., arXiv:1806.04910. Rajeswaran et al., arXiv:1909.04630. Hospedales et al., *IEEE TPAMI*, doi:10.1109/TPAMI.2021.3079209 (Crossref lists 2021 early access) | **VERIFIED** (arXiv API; Crossref) |
| In-context learning as GD | Attention/linear attention as an inner learner on the context | Constructive equivalence for linear regression tasks | – | von Oswald et al., arXiv:2212.07677 | **VERIFIED** (arXiv API) |
| Hebbian/Oja, delta rule | (35)–(38) | Oja normalisation and PCA convergence for self-generated outputs | external values break the normalisation property (§2.2.9) | Oja, *J. Math. Biol.* 15:267–273 (1982), doi:10.1007/BF00275687 | **VERIFIED** (Crossref) |
| Polar decomposition / Newton–Schulz | (56)–(58) | Cubic NS converges quadratically to the polar factor for $\lVert X\rVert_2<\sqrt3$ | (58) is not NS beyond one step | Björck & Bowie, *SIAM J. Numer. Anal.* 8:358–364 (1971), doi:10.1137/0708036. Higham, *Functions of Matrices*, SIAM (2008), doi:10.1137/1.9780898717778. Bernstein & Newhouse, arXiv:2409.20325 | **VERIFIED** (Crossref; arXiv API) |
| Continual learning / forgetting | CMS forgetting claim (U5) | e.g. EWC as a quadratic consolidation penalty | No forgetting measure or bound in NL | Kirkpatrick et al., *PNAS* 114:3521–3526 (2017), doi:10.1073/pnas.1611835114 | **VERIFIED** (Crossref) |

---

## 6. Mathematical properties not established in the paper but needed for safety-critical control

The paper contains **no theorem** on stability, convergence, boundedness, robustness or forgetting [FACT: no theorem/lemma environments in the CR]. The table rates each missing property for a power-system use (e.g. adaptive frequency/voltage support, inverter-level adaptation, EMS forecasting inside a control loop).

| # | Property | Why needed | Status in NL | Plausible to prove in a power-system setting? | Notes [ANALYSIS] |
|---|---|---|---|---|---|
| P1 | **Boundedness / ISS of the fast memory recursion** | Unbounded internal state means unbounded control action | absent; (28) explicit DGD is expansive for $\lVert x\rVert^2>2$; (77) unstable for $\eta>(1+\alpha)/2$ | **Plausible** for linear/matrix memories with L2-normalised keys, gates squashed to $\alpha\in[0,\bar\alpha]$, $\eta\in[0,\bar\eta]$ with $\bar\eta<(1+\bar\alpha)/2$, and bounded values. **Unconditional** for the implicit DGD form, since $I-\eta'kk^\top$ has spectrum in $(0,1]$ | ISS with respect to bounded $\hat v$ follows from a uniform contraction. The retention gate $\alpha<1$ plays the role of leakage/$\sigma$-modification in adaptive control (standard concept; source not verified here) |
| P2 | Boundedness with **self-generated values** ($\hat v=\mathcal M_{t-1}(v)$) | Self-modification creates a feedback loop inside the learner | absent; linear proxy shows growth with eigenvalue 1.49 for $v=3k$ | **Partly plausible**: for linear memories with normalised $v$ or a norm-bounded $\mathcal M_\square$ (projection after each step), a small-gain argument should work. **Likely intractable** for residual-MLP memories without architectural constraints | A runtime projection or clipping step makes boundedness true by construction, but changes the algorithm |
| P3 | **Causality and latency** of chunk-wise computation | A controller cannot use future measurements; deadlines must be met | (73)/(74)/(77) index is non-causal as printed; worst-case tick cost when all CMS levels coincide is not discussed | **Straightforward**: fix the index to $C(\lceil t/C\rceil-1)$ and bound the worst-case per-tick FLOPs ($L_{layer}\sum_\ell P_\ell$) | Average-cost arguments (App. C) are insufficient for real-time guarantees |
| P4 | **Convergence/tracking of inner and outer loops under different frequencies** | Ensures slow adaptation does not destabilise fast tracking | absent | **Plausible** for convex quadratic surrogates (linearised grid sensitivities, ARX/state-space identification), via two-time-scale SA or dynamic-regret bounds of OGD/RLS under bounded drift. **Intractable in general** for nonconvex deep levels: only stationary-point or averaged results are realistic | Constant and data-dependent steps rule out a.s. convergence; aim for tracking-error bounds proportional to the drift rate |
| P5 | **Closed-loop stability, plant + learner** | Grid dynamics (inverter control in ms, frequency dynamics in s, AGC in s–min) interact with adaptation | absent | **Plausible when adaptation is much slower than the controlled dynamics** (singular perturbation / small gain; e.g. slow CMS levels adapting secondary-control or forecast models). **Likely intractable** when a nonlinear self-modifying memory adapts on the same time-scale as the inverter or primary-frequency dynamics | Time-scale assignment must respect plant bandwidths. This is a design constraint NL does not mention |
| P6 | **Forgetting / retention guarantees** | Rare events (faults, extreme weather) must not be overwritten by normal operation | U5 informal | **Plausible for linear memories**: the influence of sample $s$ at time $t$ is the product of transition matrices, bounded by $\bar\alpha^{(t-s)/\tau_\ell}$ in level $\ell$, so retention horizons can be stated per level. **Intractable in general** for deep nonlinear memories under distribution shift (no known general forgetting bounds) | The CMS "knowledge circling back via backprop" (App. C) relies on meta-learning of initial states, which happens offline. It gives no online guarantee |
| P7 | **Persistent excitation / identifiability** | Delta-rule memories converge to the true mapping only under sufficiently rich inputs; steady-state grid data is poorly exciting | absent | **Plausible** to state PE-type conditions for linear memories (adaptive-control theory); otherwise parameter drift ("bursting") is possible | Leakage ($\alpha<1$) trades bias for boundedness |
| P8 | **Robustness / Lipschitz bounds to measurement noise and corrupted data** (e.g. false-data injection) | Safety under attack or noise | absent | **Plausible (conservative)**: Lipschitz constants of residual-MLP memories and per-step sensitivity of implicit updates are computable. Tight certificates for the full nested system are **likely intractable** | Implicit/normalised updates have bounded per-sample influence; explicit (28) does not |
| P9 | **Well-posedness of levels** (unique decomposition, no same-time algebraic loops) | Verification needs a well-defined computation graph | §4: requires closure and acyclicity assumptions | **Straightforward** to enforce by construction (acyclic same-tick graph, explicit time units) | Event-triggered updates need a redefinition of frequency |
| P10 | **Correctness of the optimiser-level claims** (Muon/NS, Adam "optimality") | Only relevant if an NL-derived optimiser is used online | E18, U1 | **Plausible**: the correct NS analysis is classical. Discounted-LS characterisation of Adam's moments is exact (§3 U1) | – |

**Overall [ANALYSIS].**
* *Likely provable within a later phase:* a power-system study using matrix-valued memories with normalised keys, bounded gates, the implicit (proximal) DGD form and slow outer levels (P1, P3, P4-convex, P5-slow, P6-linear, P9). It would rest on ISS, two-time-scale SA and singular perturbation tools.
* *Likely out of reach analytically:* full HOPE-style deep, self-modifying memories (P2-MLP, P4-nonconvex, P5-fast, P6-nonlinear, P8-tight). These would need runtime safeguards (projection, safety filters) and empirical stress testing rather than proofs. Safe-learning control work with stability guarantees exists, e.g. Berkenkamp et al., arXiv:1705.08551 (VERIFIED via arXiv API), but it does not cover nested self-modifying learners [ANALYSIS].

---

## 7. Issues identified

1. **The CR contains several sign errors** in the core "optimiser as associative memory" derivations: (7)–(8), (10), (15), (22), (27), (76). If later phases reuse these formulas, they must use the corrected forms in §2.2, not the printed ones. Two of these errors survive into the arXiv version: the sign in (22)/(49) and the Newton–Schulz claim (58)/(44).
2. **Chunk-index causality, (73)/(74)/(77).** If anyone re-implements HOPE from the equations rather than from code, it would leak future tokens. The causal index is $C(\lceil t/C\rceil-1)$.
3. **DGD as printed, (28), is not derived and can be expansive.** The implicit form (arXiv) is the mathematically sound and unconditionally non-expansive version.
4. **Levels are not uniquely defined** without the conventions in §4. Fig. 2 contradicts the text on the direction of level numbering.
5. **The efficiency claim in App. C is unsupported.** It is inverted with respect to Def. 2, and the factor "/5" is unexplained.
6. **No theoretical guarantees** of any kind (§6). Every safety-relevant property would have to be established by the project itself.
7. **Notation overloading** ($L$, $k$, $\ell$, $f$, $\boldsymbol u$, $\mathbf m$) and mixed row/column conventions make faithful re-implementation error-prone.

## 8. Open questions

1. Does the released implementation, if any, use the causal chunk index and the implicit or explicit DGD? No code was in the inputs.
2. Which reading of $C^{(\ell)}$ and $\hat f$ did the authors intend? Is $f$ a relative frequency or updates per token?
3. Is the "Adam optimality" derivation present in the arXiv version, and does it go beyond the discounted-LS characterisation of the moments I derived? (Not checked; the arXiv version was only spot-checked.)
4. For a power-system use, which levels can be restricted to matrix memories, keeping provable properties P1/P4/P6, without losing the empirical benefit claimed for MLP memories? This is a question for the R&D Director / Phase 1 and needs data.
5. Should "levels" in a grid context be defined by physical time-scales (control bandwidths) rather than token counts? This would require redefining Def. 2 for event-triggered and irregularly sampled data.

## 9. What I could not do

* **arXiv full version:** not audited in full. I spot-checked only arXiv (10)–(13), (44), (49), (56)–(57), (93) and App. C (112)–(121), by text extraction and page images.
* **CMS cost "/5":** could not be reconstructed (§3 E25). The candidate explanations are labelled HYPOTHESIS.
* **Code:** no HOPE/NL code was available, so I could not check whether the printed errors also exist in the implementation.
* **References not verified:**
  * Paper-internal references [102] (Irie et al., OjaNet), [103] (Omega-rule collapse) and [66] (Newton–Schulz) were not checked.
  * Zinkevich (2003) and Ioannou & Sun (robust adaptive control, leakage) were not verified. They are marked UNVERIFIED or not cited.
  * The Muon blog (Jordan et al.) was not accessed. The statement that production Muon uses tuned quintic coefficients is from general knowledge and is **UNVERIFIED** here.
* **Symbolic proofs:** matrix-calculus results were checked numerically (finite differences with random instances), not by symbolic matrix calculus. Only the singular-value maps for (58) were done symbolically in sympy. Numerical PASS is strong evidence, not a formal proof.
* **Blocked hosts:** none needed. All hosts used (api.crossref.org, doi.org, export.arxiv.org, arxiv.org, PyPI) were reachable.

## 10. Sources consulted

| Source | Identifier | Verification |
|---|---|---|
| Behrouz, Razaviyayn, Zhong, Mirrokni, "Nested Learning: The Illusion of Deep Learning Architectures", NeurIPS 2025 camera-ready | `_inputs/nested_learning_neurips2025.{txt,pdf}` | Primary input (provided). Read in full; equation pages read as images |
| Same authors, full version | arXiv:2512.24695 | **VERIFIED** (export.arxiv.org API: title and authors match, published 2025-12-31). PDF downloaded to scratch for spot checks |
| Behrouz, Zhong, Mirrokni, "Titans" | arXiv:2501.00663 | **VERIFIED** (arXiv API) |
| Colson, Marcotte, Savard (2007) | doi:10.1007/s10479-007-0176-2 | **VERIFIED** (Crossref) |
| Borkar (1997), two time scales | doi:10.1016/S0167-6911(97)90015-3 | **VERIFIED** (Crossref) |
| Borkar (2008), *Stochastic Approximation* | doi:10.1007/978-93-86279-38-5 | **VERIFIED** (Crossref) |
| Konda & Tsitsiklis (2004) | doi:10.1214/105051604000000116 | **VERIFIED** (Crossref) |
| Hong, Wai, Wang, Yang (2023) | doi:10.1137/20M1387341 | **VERIFIED** (Crossref) |
| Ghadimi & Wang (2018) | arXiv:1802.02246 | **VERIFIED** (arXiv API) |
| Kokotović, Khalil, O'Reilly (1999) | doi:10.1137/1.9781611971118 | **VERIFIED** (Crossref) |
| Schmidhuber (1992) | doi:10.1162/neco.1992.4.1.131 | **VERIFIED** (Crossref; doi.org resolves to MIT Press) |
| Ba, Hinton, Mnih, Leibo et al. (2016) | arXiv:1610.06258 | **VERIFIED** (arXiv API) |
| Schlag, Irie, Schmidhuber (2021) | arXiv:2102.11174 | **VERIFIED** (arXiv API) |
| Katharopoulos et al. (2020) | arXiv:2006.16236 | **VERIFIED** (arXiv API) |
| Beck & Teboulle (2003) | doi:10.1016/S0167-6377(02)00231-6 | **VERIFIED** (Crossref) |
| Shalev-Shwartz (2012) | doi:10.1561/2200000018 | **VERIFIED** (Crossref) |
| Parikh & Boyd (2014) | doi:10.1561/2400000003 | **VERIFIED** (Crossref) |
| Finn, Abbeel, Levine (2017) | arXiv:1703.03400 | **VERIFIED** (arXiv API) |
| Franceschi et al. (2018) | arXiv:1806.04910 | **VERIFIED** (arXiv API) |
| Rajeswaran, Finn, Kakade, Levine (2019) | arXiv:1909.04630 | **VERIFIED** (arXiv API) |
| Hospedales et al., Meta-learning survey, IEEE TPAMI | doi:10.1109/TPAMI.2021.3079209 | **VERIFIED** (Crossref; record shows 2021 early-access pages "1-1") |
| von Oswald et al. (2023) | arXiv:2212.07677 | **VERIFIED** (arXiv API) |
| Oja (1982) | doi:10.1007/BF00275687 | **VERIFIED** (Crossref) |
| Björck & Bowie (1971) | doi:10.1137/0708036 | **VERIFIED** (Crossref) |
| Higham (2008), *Functions of Matrices* | doi:10.1137/1.9780898717778 | **VERIFIED** (Crossref) |
| Bernstein & Newhouse (2024) | arXiv:2409.20325 | **VERIFIED** (arXiv API) |
| Kirkpatrick et al. (2017), EWC | doi:10.1073/pnas.1611835114 | **VERIFIED** (Crossref) |
| Sontag (1989), ISS origin | doi:10.1109/9.28018 | **VERIFIED** (Crossref). Consulted as the canonical ISS reference for §6, not cited in a table row |
| Berkenkamp et al. (2017) | arXiv:1705.08551 | **VERIFIED** (arXiv API) |
| Zinkevich (2003), online convex programming | ICML 2003 | **UNVERIFIED** (not checked) |
| Jordan et al. (2024), Muon blog | kellerjordan.github.io | **UNVERIFIED** (not accessed) |
| Ioannou & Sun, *Robust Adaptive Control* | – | **UNVERIFIED**; concept mentioned only, not cited |
