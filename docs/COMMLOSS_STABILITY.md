# Stability of the local loop between central commands

Maths note for `src/cvvbench/commloss/certificate.py` (design contract: `docs/COMMLOSS_DESIGN.md`, section 9).
Units: `q` in MVAr, `v` in p.u., slopes `K_i` in MVAr per p.u., sensitivities `X` in p.u. per MVAr.

## 1. System

`m = 6` inverters, one tick per minute, `0 < gamma <= 1` (here 0.35):

```
q_i(t+1) = (1 - gamma) q_i(t) + gamma * phi_i(v_i(t); u_i(t)),     phi_i = clip(f_i, -qmax_i, +qmax_i),
v(t) = h(q(t); theta(t)).
```

`u_i(t)` collects what inverter `i` uses besides its own voltage: the stored command data `(q0_i, v0_i, p0_i)`, the
command age, its PV power and `qmax_i(t) = min(0.44 S_i, sqrt(S_i^2 - p_i^2))`. `theta(t)` is the grid state (loads,
PV, topology). `u` and `theta` are inputs: they do not depend on `q`. (For `v0_i` this needs care: section 5.)

`Bbar = prod_i [-0.44 S_i, 0.44 S_i]` is the static box. If `q(0)` is in `Bbar`, so is every `q(t)`, because `q(t+1)`
is a convex combination of `q(t)` and of a clipped target and `qmax_i(t) <= 0.44 S_i`. (`q(t)` can be outside the
*current* box for a few minutes after `qmax` falls; this is why the box of the certificate is the static one.)

## 2. Assumptions

- **A1 (slope).** For every fixed `u_i`, `v -> f_i(v; u_i)` is non-increasing and `K_i`-Lipschitz. No smoothness is
  needed: dead bands and kinks are allowed.
- **A2 (grid).** For every `theta` in the operating set, `h(.; theta)` is continuously differentiable on a convex
  set containing `Bbar`, with Jacobian `X(q; theta)`.
- **A3 (covering; checked by sampling, NOT proved).** There are samples `X_1..X_N`, an invertible `T` and
  `delta >= 0` such that for every `theta` in the operating set and every `q` in `Bbar`, `X(q; theta)` lies within
  `delta` of the convex hull of the samples, in the norm `||T . T^-1||_2`.
- **A4 (numerical check).** With `K = diag(K_i)` and `||x||_T = ||T x||_2`,

```
rho       = max_s max_{d in {0,1}^m} || T ((1 - gamma) I - gamma diag(d) K X_s) T^-1 ||_2
rho_delta = rho + gamma * kappa * delta  <  1,      kappa = max_{d in {0,1}^m} || T diag(d) K T^-1 ||_2
```

  `kappa = max_i K_i` when `T` is the identity or diagonal. `rho >= 1 - gamma` always (pattern `d = 0`).

## 3. Proposition

Under A1 to A4, for trajectories that start in `Bbar`:

1. **Contraction.** Two trajectories `q, q'` under the same inputs satisfy
   `||q(t+1) - q'(t+1)||_T <= rho_delta ||q(t) - q'(t)||_T` at every tick, for every sequence of ages, received or
   lost commands, limits, and topology changes inside the operating set. No dwell time is required.
2. **Constant inputs.** There is exactly one fixed point `q*(u, theta)`, it lies in the current box, and
   `||q(t) - q*||_T <= rho_delta^t ||q(0) - q*||_T`.
3. **Changing inputs (input-to-state bound).** For two input sequences `(u, theta)` and `(u', theta')`, let
   `e(t) = phi(h(q'(t); theta(t)); u(t)) - phi(h(q'(t); theta'(t)); u'(t))` be the change of the clipped targets at
   the state of the second trajectory. Then

```
||q(t) - q'(t)||_T <= rho_delta^t ||q(0) - q'(0)||_T + gamma / (1 - rho_delta) * sup_{s<t} ||e(s)||_T .
```

   Two consequences: fixed points move by at most `gamma / (1 - rho_delta) * ||e||_T`, and a trajectory follows the
   moving fixed point `q*_t = q*(u(t), theta(t))` with
   `||q(t) - q*_t||_T <= rho_delta^t ||q(0) - q*_0||_T + sup_s ||q*_{s+1} - q*_s||_T / (1 - rho_delta)`.

For a single symmetric positive definite `X` and `T = X^(1/2)` the check is exact: `rho = max(1 - gamma,
gamma (1 + lambda_max(K X)) - 1)`, so `rho < 1` if and only if `lambda_max(K X) < 2/gamma - 1` (4.71 at
`gamma = 0.35`; the non-incremental rule `gamma = 1` gives the classical `lambda_max(K X) < 1`). No norm can do
better, because with `d = 1` the matrix has the eigenvalue `1 - gamma - gamma lambda_max(K X)`.

## 4. Proof

**(i) Each local rule has a secant slope in `[-K_i, 0]`.** `clip` is non-decreasing and 1-Lipschitz, so `phi_i` is
non-increasing and `K_i`-Lipschitz in `v`. Hence for any `v, v'` there is `d_i` in `[0, 1]` with
`phi_i(v) - phi_i(v') = -d_i K_i (v - v')`. This is a secant identity, not a derivative: saturation and dead band only
make `d_i` smaller. For a blend `f = w * anchor + (1 - w) * rule` with slopes `-k1` and in `[-k2, 0]`, and a weight
`w` in `[0, 1]` that does not depend on `v` (it depends on age and on `|p - p0|`), the slope lies in
`[-(w k1 + (1 - w) k2), 0]`, inside `[-max(k1, k2), 0]`: take `K_i = max(k1_i, k2_i)`.

**(ii) Mean-value form of the grid.** By A2, `h(q) - h(q') = Xbar (q - q')` with
`Xbar = int_0^1 X(q' + s (q - q'); theta) ds`. The segment stays in `Bbar` (convex). By A3 every `X` on it is within
`delta` of the hull `C` of the samples; the set of matrices within `delta` of a convex set is convex and closed, so
`Xbar = X_c + E` with `X_c` in `C` and `||T E T^-1||_2 <= delta`. **This is where A3 enters.** Sampling can refute A3
(a hold-out point far from the samples) but cannot prove it.

**(iii) One step.** From (i) and (ii), `q(t+1) - q'(t+1) = M (q(t) - q'(t))` with
`M = (1 - gamma) I - gamma D K Xbar`, `D = diag(d)`, `d` in `[0, 1]^m`. `D` multiplies from the left because the
slope of inverter `i` scales row `i`.

**(iv) Corners.** Write `N(D, X) = ||T ((1 - gamma) I - gamma D K X) T^-1||_2`. The matrix inside is affine in `D`
for fixed `X` and affine in `X` for fixed `D`, and a norm is convex, so `N` is convex in each argument separately. It
is *not* jointly convex (the product `D K X` is bilinear), and joint convexity is not needed: first
`N(D, X_c) <= max_{d in {0,1}^m} N(diag d, X_c)` (a convex function on a box is largest at a vertex), then for each
vertex `N(diag d, X_c) <= max_s N(diag d, X_s)` (`X_c` is a convex combination of the samples). So `N(D, X_c) <= rho`.
The same vertex argument gives `||T D K T^-1||_2 <= kappa`. Therefore

```
||T M T^-1||_2 <= N(D, X_c) + gamma ||T D K T^-1||_2 ||T E T^-1||_2 <= rho + gamma kappa delta = rho_delta .
```

Nothing here uses symmetry or positivity of `X`: a non-symmetric `X` only affects how small `rho` can be made by the
choice of `T`, not the validity of the bound. `||q(t+1) - q'(t+1)||_T = ||T M T^-1 T (q - q')||_2` gives item 1.

**(v) Arbitrary switching.** The bound of (iv) holds for every admissible `D` and `Xbar`, in one fixed norm.
Whichever links are down and however ages, commands and topologies change from tick to tick, each step multiplies the
`T`-norm of the difference by at most `rho_delta`; a product of such matrices has norm at most `rho_delta^t`. A common
norm is a common Lyapunov function, which is why no dwell-time condition appears (Liberzon 2003, ch. 2).

**(vi) Items 2 and 3.** For constant inputs the map `F(q) = (1 - gamma) q + gamma phi(h(q))` sends the current box
(compact, convex, inside `Bbar`) into itself and is a `rho_delta`-contraction there in `||.||_T`: Banach's fixed-point
theorem gives item 2. For item 3, with `F_t` the map of the first input sequence and `F'_t` that of the second,
`q(t+1) - q'(t+1) = [F_t(q) - F_t(q')] + [F_t(q') - F'_t(q')]`. The first bracket is bounded by item 1, the second
equals `gamma e(t)`. Summing the geometric series gives the bound. The fixed-point statement follows from
`q* - q*' = F(q*) - F'(q*')`, and the tracking statement from `||q(t+1) - q*_t||_T <= rho_delta ||q(t) - q*_t||_T`
and the triangle inequality.

## 5. Remark: the stored voltage `v0`

Rules with the term `-k1_i (v_i - v0_i)` (`setpoint_droop`, `aware`) store `v0_i`. The proposition treats it as an
input. That is exact if `v0_i` does not depend on the local loop, for example if it is the voltage the central
controller predicts for its own command and sends with it (this is what `simulate.py` does: `v0 = v_star`; the
design contract, section 5, describes a local measurement instead). If instead `v0_i` is the voltage the inverter measures
when the command arrives, then `v0_i = h_i(q(t_c))` depends on the state, two trajectories store different values,
and item 1 covers only the minutes between two arrivals. With a diagonal `T = W`, the stored term adds to the
difference at most `gamma kappa_F max_{s <= t} ||dq(s)||_W`, where
`kappa_F^2 = sum_i max_s ||row_i(W K1 X_s W^-1)||_2^2` (each row may refer to a different arrival time), so

```
||dq(t+1)||_W <= rho ||dq(t)||_W + gamma kappa_F max_{s <= t} ||dq(s)||_W .
```

If `rho + gamma kappa_F <= 1` the difference never exceeds its past maximum; if the sum is below 1 and the memory is
finite (ages at most `A` minutes) it decays like `r^t`, `r` the root in `(0, 1)` of `r^(A+1) = rho r^A + gamma
kappa_F`. This is a small-gain condition on `k1` (`certificate.anchor_memory_gain`) and it is much stricter than the
slope cap. It is sufficient, not necessary.

## 6. Remark: clipping the state to the current limit

The simulator also clips the state itself every minute, `q <- clip(q, -qmax(t), qmax(t))`, before the voltages are
measured (`simulate.py`). This clip acts on each component separately and is 1-Lipschitz, so the difference of two
trajectories is multiplied by a diagonal matrix with entries in `[0, 1]`, whose norm is at most 1 in `||.||_T` when
`T` is the identity or diagonal. The proposition then holds unchanged, and the state stays in the current box. For a
full (non-diagonal) `T` the clip can expand the `T`-norm, so a full `T` certifies only the loop of section 1 without
this extra clip. The reported caps use the identity or a diagonal `T`.

## 7. What is not claimed

- Voltage limits. The fixed point can violate 0.95 to 1.05 p.u.; violations are measured, not excluded.
- Dynamics below one minute (inverter current loops, measurement filters, delays), and asynchronous updates.
- Operating points outside the sampled set: other load or PV ranges, other topologies (family (iii) restorations),
  voltages where the power-flow Jacobian is close to singular. A3 is an assumption supported by a hold-out check.
- Optimality of the fixed point, and anything about the central controller.
- The classical conditions (`||K X||_2 < 1`, or the row-sum form `X K 1 <= (1 - eps) 1`) are reported for comparison
  only. They belong to the rule without the relaxation `gamma`.

## 8. References

- D. Liberzon, *Switching in Systems and Control*, Birkhäuser, 2003 (common Lyapunov functions and arbitrary
  switching).
- X. Zhou, M. Farivar, Z. Liu, L. Chen, S. H. Low, "Reverse and forward engineering of local voltage control in
  distribution networks", IEEE Transactions on Automatic Control, 2021. TO VERIFY: volume and pages, and the exact
  form of their convergence conditions for the non-incremental and the incremental rule before quoting them.
- S. Gupta, V. Kekatos, S. Chatzivasileiadis, optimal design of Volt/VAR control rules of inverters using deep
  learning. TO VERIFY: exact title, venue, arXiv number (candidate 2211.09557), and that the polytopic row-sum
  condition quoted in section 7 is the one they use.
