# A8 — Software and Compute Feasibility (part of Deliverable 7)

| Field | Value |
|---|---|
| Agent | AGENT 8 |
| Role | Software Engineering and Reproducibility Lead |
| Date | 2026-12-16 (tests run 2026-12-16; timing benchmarks re-run 2026-12-17 on an idle CPU after a worker restart, see §0) |
| Deliverable covered | Phase 0 Deliverable 7 "Research Feasibility Assessment", software/compute part only |
| Status | **COMPLETE**, with three caveats. (1) The RTX 5080 driver/toolkit minimums could not be checked against NVIDIA or PyTorch web pages, because `pytorch.org` and `docs.nvidia.com` are blocked; the wheel-level facts were verified empirically instead (§7). (2) The full grid2op datasets could not be downloaded, because `huggingface.co` is blocked; only the bundled test data was used (§4.2). (3) The Dockerfile and conda file in §7.4 were written but not built. |
| Scratch area | `/tmp/claude-0/s/127954732872/scratchpad/a8/` (venvs `v313`, `v313p`, `v312`, `vjax`, `vpin`; scripts in `/tmp/claude-0/s/127954732872/scratchpad/a8/scripts/`). Nothing was written into the repository except this file. No git commands were run. |

**Labels.** **[MEASURED]** is a result of a command run in this container. **[FACT]** is from a verified source. **[ANALYSIS]** is my reasoning. **[UNVERIFIED]** is plausible background that I could not check against an authoritative source in this session.

---

## 0. Measurement conditions (read first)

- The container is shared with the other Phase 0 agents. On 2026-12-16, another agent's CPU-heavy job (a CityLearn + SB3 run, about 200 % CPU) was running at the same time as my first benchmark pass (load average 5–7 on 4 cores). Under that contention, 4-thread PyTorch throughput collapsed by 10–30×: the MLP fell to 7–21 steps/s, against 235 steps/s idle.
- After the worker restart on 2026-12-17, the machine was idle (load average 0.07). I re-ran every timing benchmark then. **All timings in the tables below come from the idle re-run unless a row is marked "contended".**
- [ANALYSIS] Practical consequence: the experiment code must set `torch.set_num_threads(...)` / `OMP_NUM_THREADS` explicitly and must record the thread count. When several jobs share the 4 cores, 1 thread per process is the robust choice.

---

## 1. Environment inventory [MEASURED]

| Item | Value | Command |
|---|---|---|
| CPU | Intel Xeon Processor @ 2.30 GHz (family 6, model 173), KVM guest, 4 vCPU (1 thread/core), AVX-512 incl. bf16/fp16 and AMX flags | `lscpu` |
| RAM | 15 GiB, no swap | `free -h` |
| Disk | 252 GB volume. 60 GB free at start; **25 GB free after these tests** (see Issue I-7) | `df -h /` |
| OS / kernel | Ubuntu 24.04.5 LTS; Linux 6.18.44 (x86_64) | `/etc/os-release`, `uname -a` |
| Python | 3.13.18 (default `python3`), 3.12.3 (`/usr/bin/python3.12`) and 3.11.18 (`/usr/bin/python3.11`), all with working `venv`/`ensurepip` | `python3.x -V` |
| Package tools | pip 24.0 system (upgraded to 26.3.1 inside venvs); `uv` 0.11.32 at `/root/.local/bin/uv` | |
| Compilers / build | gcc/g++ 13.3.0, clang 18.1.3, cmake 3.28.3, GNU make 4.3. **No gfortran** | |
| Other | git 2.43.0, Docker CLI 29.9.3 (daemon not exercised), Java present | |
| GPU | None (`nvidia-smi` and `nvcc` absent) | |

Because system Python 3.11 and 3.12 already exist and every package tested supports 3.13, `uv python install` (python-build-standalone) was **not needed** and not tested.

---

## 2. PyTorch on CPU

### 2.1 Installation [MEASURED]

| Attempt | Result |
|---|---|
| `pip install torch --index-url https://download.pytorch.org/whl/cpu` | **FAIL**. The proxy rejects `download.pytorch.org:443` with HTTP 403 ("no rule or network setting allows this host"). |
| `pip install torch` (PyPI default) on Python 3.13 | **OK** in 294 s (CPU contended). Installs **torch 2.15.0+cu132**: the torch wheel is 539 MB, and the CUDA 13.2 runtime wheels (cuDNN 9.26, cuBLAS, NCCL, cuSPARSELt, NVSHMEM, …) come with it. Venv size **5.4 GB** (torch 1.1 GB plus `nvidia/` 3.0 GB). The CUDA libraries are unused on CPU but cause no harm. |
| `uv pip install torch==2.10.0 …` (Py 3.12) | OK. Without a cache, a torch install takes 86–101 s per version; with a warm uv cache, 12 s. |

Build info for `torch.__config__.show()` on 2.15.0: MKL 2024.2, oneDNN 3.13.3, OpenMP, CPU capability **AVX512**.

### 2.2 Micro-benchmarks [MEASURED, idle, torch 2.15.0+cu132, Python 3.13.18]

Scripts: `/tmp/claude-0/s/127954732872/scratchpad/a8/scripts/bench_torch.py` and `/tmp/claude-0/s/127954732872/scratchpad/a8/scripts/bench_mlp.py`.

| Benchmark | Setting | Result |
|---|---|---|
| 2-layer MLP (Linear 256→256, GELU, Linear 256→256), MSE + Adam, fwd+bwd+step | batch 1024, 200 steps, 5 repeats | **1 thread: 113–116 steps/s; 2 threads: 157–164; 4 threads: 223–247** (200 steps ≈ 0.85–0.98 s at 4 threads) |
| Same, **contended** (2026-12-16) | 4 threads | 7–21 steps/s; 1 thread 100–109; 2 threads 137–146 |
| Transformer encoder block (`nn.TransformerEncoderLayer`, d=256, 4 heads, FF 1024), Adam | batch 32 × seq 128, 50 steps | **13.0 steps/s** (4 threads) |
| Per-sample gradients, `torch.func.vmap(grad(...))` + `functional_call` on the MLP | batch 256, 65 k params/layer | **48 calls/s**. The per-sample gradient tensor is (256, 256, 256). It matches a Python-loop reference with atol 1e-5 (asserted). |
| **Toy 2-level nested update**: an inner loop of 4 GD steps on a per-sample fast-weight matrix W (64×64, associative k→v regression, `torch.autograd.grad(..., create_graph=True)`), inside an outer Adam loop that trains slow projections plus a learnable inner LR | B=64, context T=16 | **143–192 outer steps/s**. The second-order path is confirmed: the gradient reaches `log_eta` and is non-zero (asserted). |
| `torch.func` grad-of-grad through a 3-step functional inner loop | 8×8 | OK, finite |
| `torch.compile` on CPU (inductor, gcc 13) | MLP | Works. First call 17.2 s on a cold cache, 1.5 s with a warm cache. torch 2.10: 53 s cold. |
| Determinism | `torch.use_deterministic_algorithms(True)` + reseed | Repeat forward passes are bit-identical |

Torch 2.10.0+cu128 on Python 3.12 gives the same figures within noise (MLP 209 steps/s, transformer 14.0, vmap 45.9, nested toy 152).

### 2.3 Differentiable simulation (BPTT through a frequency model) [MEASURED, 2026-12-16, lightly contended]

The model is a 4-area swing/governor model with a learnable damping gain, unrolled for the full horizon with autograd (1 thread, N=64 parallel scenarios):

| Horizon | fwd+bwd wall | Peak RSS |
|---|---|---|
| 1 000 steps (10 s at h=10 ms) | 0.17 s | 777 MB |
| 6 000 steps (60 s) | 1.11 s | 894 MB |

[ANALYSIS] On CPU, end-to-end gradients through minute-long, 10 ms-resolution rollouts of reduced-order models are cheap. Memory, not time, becomes the limit for larger N × horizon.

---

## 3. JAX on CPU (optional) [MEASURED]

`pip install jax` on Python 3.13 installs **jax/jaxlib 0.12.1** in 15 s (venv 512 MB). It works: `jax.devices()` = `[CpuDevice(id=0)]`. Test: a jitted `grad` of a loss after two unrolled inner GD steps (second order) on W ∈ ℝ^{256×256}, batch 1024. JIT plus the first call took 0.14 s; steady state was **78 calls/s**. [ANALYSIS] JAX is viable, but having two frameworks doubles the maintenance load. SB3 and most grid RL code are PyTorch, so I recommend PyTorch only (see §8).

---

## 4. Power-system simulators

All were installed in one venv (`v313p`, Python 3.13.18) with `pip install pandapower grid2op lightsim2grid andes pypsa highspy gymnasium`. **Every package installed from binary wheels in 25 s, venv 1.2 GB** (1.5 GB after adding numba). The same set also installs on Python 3.12 via uv (29 s) and passes the same smoke tests.

| Package | Version | Python 3.13 | Smoke test | Result |
|---|---|---|---|---|
| pandapower | 3.5.6 | OK | AC power flow on `case_ieee30`, `case39`, `case118`; AC OPF (PIPS) on `case30` | **OK.** All converge (min |V| 0.9922 / 0.982 / 0.943 pu). Repeated `runpp` takes ≈ **24–26 ms** per call for all three sizes (the cost is dominated by Python data-model overhead). `runpp(..., lightsim2grid=True)` on case118 takes 26 ms, so no gain at this size. The case30 OPF converged in 0.16 s. **numba is not pulled in automatically**, and pandapower warns "numba cannot be imported … execution is slow" until `pip install numba` (numba 0.68.1 / llvmlite 0.50.0 install fine on 3.13). |
| grid2op + lightsim2grid | 1.13.0 + 1.3.2 | OK | `grid2op.make("l2rpn_case14_sandbox", backend=LightSimBackend())` | **Default call FAILS**: `URLError(... Tunnel connection failed: 403 Forbidden ...)`. grid2op reads its dataset index from `api.github.com` (`Grid2Op/grid2op-datasets/contents/datasets.json`), but the tarball is hosted on **`huggingface.co`, which the proxy blocks**. **With `test=True` it works**, using the data bundled in the wheel (only 3 chronics, `0000`–`0002`, 22 MB total for all bundled envs). `make` took 0.8–1.4 s. Do-nothing stepping ran at **1 315–1 347 steps/s** (20 lines, 14 substations). The gymnasium wrapper `grid2op.gym_compat.GymEnv` works (54-key Dict observation). |
| ANDES | 2.0.0 | OK | Power flow plus time-domain simulation (TDS) on the bundled `ieee14/ieee14_full.xlsx` and `kundur/kundur_full.xlsx`, tf = 10 s, default step 1/30 s | **OK.** IEEE 14: PF converged, TDS ok, 10 s simulated in 0.86 s wall (302 steps). Kundur: TDS ok in 0.46 s. Note: ANDES' generated-code cache `~/.andes/pycode` had already been created by another agent 7 min earlier, so the one-time code-generation cost is **not** included. |
| PyPSA + HiGHS | 1.2.4 + highspy 1.16.1 (linopy 0.10.1) | OK | 3-bus, 24-snapshot linear OPF with gas, wind (time-varying p_max_pu), a 20 MW/4 h battery and lines limited to 60 MVA | **OK**: status `('ok','optimal')`, objective 36 006.17, 0.75 s. The same objective was obtained on Py 3.12/torch-2.10 env. |
| gymnasium | 1.4.0 | OK | CartPole-v1 random policy, 10 k steps | **OK**, 179 k steps/s |

Install footprint per environment [MEASURED]: power stack plus numba 1.5 GB; torch stack (torch + SB3 + TensorBoard + Hydra + pytest) 5.4 GB; full combined Py 3.12 env 6.6 GB.

---

## 5. RL tooling [MEASURED]

### 5.1 stable-baselines3

SB3 **2.9.2** (with gymnasium 1.4.0 and torch 2.15.0) installs in 5 s together with TensorBoard 2.22.0, hydra-core 1.3.8 and pytest 9.2.0. Test: PPO `MlpPolicy` on CartPole-v1, 10 000 steps, seed 0, `device="cpu"` (script `/tmp/claude-0/s/127954732872/scratchpad/a8/scripts/sb3_ppo.py`).

| torch threads | Wall (idle) | Env steps/s | Eval return (10 ep, deterministic) | Wall (contended, 12-16) |
|---|---|---|---|---|
| 1 | **5.0 s** | 1 990 | 449.1 ± 76.5 | 5.1 s |
| 2 | 6.0 s | 1 667 | 449.7 ± 75.5 | — |
| 4 | 6.4 s | 1 553 | 449.7 ± 75.5 | **27.8 s** |

Findings. (a) For small RL networks, 1 thread is the fastest setting. (b) **The thread count changes the numerical result** (449.1 vs 449.7) at a fixed seed, so the thread count must be part of the recorded configuration. (c) The Py 3.12 / torch 2.10 env gives exactly 449.1 ± 76.5 at 1 thread, so results reproduce across these two Python/torch versions in this case.

### 5.2 CleanRL-style single-file scripts

- The PyPI `cleanrl` package exists only as a 0.4.8 sdist. Its scripts import legacy `gym` (not installed and unmaintained) and `distutils` (removed from the stdlib in Py 3.12; a setuptools shim makes the import succeed here). **It is not usable as-is.**
- Fetching the current upstream `cleanrl/ppo.py` via `https://github.com/vwxyzjn/cleanrl/raw/master/cleanrl/ppo.py` returned **HTTP 403** (most likely the redirect target `raw.githubusercontent.com` is blocked; the exact host was not reported).
- **Feasibility check instead:** I wrote a from-scratch, ~90-line CleanRL-style single-file PPO (gymnasium `SyncVectorEnv`, GAE, clipped objective, JSONL logging; script `/tmp/claude-0/s/127954732872/scratchpad/a8/scripts/single_file_ppo.py`). 51 200 steps take 6.0–7.0 s; mean return over the last 10 episodes is 182.6. **Three seeded runs produced bit-identical learning curves.** [ANALYSIS] The single-file style is fully feasible and is the most transparent option for a paper's reproducibility package.

---

## 6. Throughput for a realistic small experiment [MEASURED, idle]

Script: `/tmp/claude-0/s/127954732872/scratchpad/a8/scripts/throughput.py`. The target is 60 s of simulated time at h = 10 ms (6 000 steps) per episode.

### 6.1 ANDES full-order dynamics (fixed step 10 ms, `fixt=1`, `shrinkt=0`)

| Case | Buses | DAE vars | Wall per simulated minute |
|---|---|---|---|
| Kundur 2-area (`kundur_full`) | 10 | 196 | **7.3–7.5 s** |
| IEEE 14 (`ieee14_full`) | 14 | 277 | **15.7–16.8 s** |
| IEEE 39 (`ieee39_full`) | 39 | 699 | **8.0–8.1 s** |

Parallel episodes (`multiprocessing.Pool`, `OMP_NUM_THREADS=1`, Kundur): 1 process gave 7.2 simulated s per wall s; **4 processes gave 27.4 simulated s per wall s** (each run still about 7.3–7.9 s). That is close to linear scaling on 4 cores.

[ANALYSIS] Budget examples on this container (4 cores): 1 000 Kundur episodes of 60 s take about 31 min; 1 000 IEEE 14 episodes take about 70 min. Full-order ANDES is therefore fine for **evaluation** (hundreds to thousands of scenarios) but too slow as the inner environment of on-policy RL that needs ≥10⁶ control steps. Stepping ANDES interactively (pause / act / resume every control interval) adds overhead that I **did not measure**. That interface must be prototyped in Phase 1 before any design commits to it.

### 6.2 Reduced-order multi-area swing/governor model (4 areas, batched)

| Implementation | N episodes in parallel | Wall per batch (60 s sim) | Episode-minutes per wall-second |
|---|---|---|---|
| NumPy | 1 | 0.045 s | 22 |
| NumPy | 64 | 0.077 s | 835 |
| NumPy | 1 024 | 0.47 s | 2 162 |
| PyTorch, 1 thread | 1 024 | 0.24 s | **4 194** |
| PyTorch, 4 threads | 1 024 | 0.30 s | 3 389 |

[ANALYSIS] A batched reduced-order model is 3–4 orders of magnitude faster than full-order ANDES per simulated minute. It also supports BPTT (§2.3). A plausible workflow is to train against batched reduced-order or surrogate dynamics on CPU/GPU, then validate on ANDES / pandapower / grid2op. This is a feasibility observation, not a research proposal.

### 6.3 grid2op

grid2op with lightsim2grid does about 1.3 k env steps/s (do-nothing policy, 5-minute steps, case 14). A 1 M-step PPO run would spend about 13 min in the environment alone, plus agent cost. This is feasible on CPU, but the full datasets are needed (Issue I-2).

---

## 7. RTX 5080 (Blackwell, consumer) target

### 7.1 What I verified empirically [MEASURED / FACT via PyPI JSON API]

I installed each PyPI wheel and read the compiled CUDA architectures with `torch._C._cuda_getArchFlags()` (no GPU needed):

| torch (PyPI, Linux x86_64) | Upload date (PyPI) | Bundled CUDA runtime (PyPI `requires_dist`) | Compiled arch list (measured) | Contains **sm_120**? |
|---|---|---|---|---|
| 2.6.0 | 2025-01-29 | nvidia-cuda-runtime-cu12==12.4.127 | not measured | — |
| 2.7.1 | 2025-06-04 | nvidia-cuda-runtime-cu12==12.6.77 | sm_50 sm_60 sm_70 sm_75 sm_80 sm_86 sm_90 | **No** |
| 2.8.0 | 2025-08-06 | nvidia-cuda-runtime-cu12==12.8.90 | sm_70 sm_75 sm_80 sm_86 sm_90 sm_100 sm_120 | **Yes** |
| 2.10.0 | 2026-01-21 | nvidia-cuda-runtime-cu12==12.8.90 | sm_70 … sm_100 sm_120 | **Yes** |
| 2.11.0–2.14.x | 2026-03 to 2026-09 | cuda-toolkit==13.0.x | not measured | — |
| 2.15.0 | 2026-10-28 | cuda-toolkit==13.2.2 | sm_75 sm_80 sm_86 sm_90 sm_100 sm_120 | **Yes** |

- **[FACT, measured]** On Linux, the default PyPI `torch` wheel ships sm_120 kernels from 2.8.0 onward (CUDA 12.8 builds) and in 2.15.0 (CUDA 13.2 build). The default PyPI 2.7.x wheel (CUDA 12.6) does **not**.
- **[FACT, PyPI metadata]** In torch 2.15.0, every CUDA dependency (`cuda-toolkit`, `nvidia-cudnn-cu13`, `nvidia-nccl-cu13`, `triton`, …) carries the marker `platform_system == "Linux"`. The `win_amd64` wheels are only 114–127 MB (2.10.0 / 2.15.0). **[ANALYSIS] The PyPI torch wheel for Windows is therefore CPU-only.** A Windows workstation must install from the PyTorch CUDA index (`https://download.pytorch.org/whl/cu128` or the matching cu13x index). I could not inspect that index here because the host is blocked.
- torch 2.15.0 requires Python ≥ 3.11; 2.10.0 requires ≥ 3.10. Both ship cp312 and cp313 wheels.

### 7.2 Not verifiable here [UNVERIFIED]

`pytorch.org` and `docs.nvidia.com` fail DNS resolution in this session, so the following could not be checked. As far as I know:

- GeForce RTX 5080 has compute capability 12.0 (sm_120).
- CUDA 12.8 is the first toolkit with sm_120 support.
- The PyTorch 2.7.0 release notes announced Blackwell support through the separate cu128 wheels.
- The minimum NVIDIA driver is the R570 branch for CUDA 12.8 and the R580 branch for CUDA 13.x.

All four statements must be verified on the user's machine with `nvidia-smi` (driver and "CUDA Version") and with the self-check in §7.3. The measured arch lists in §7.1 are consistent with the first two.

### 7.3 Recommended pinned environment

**Primary pin (tested on CPU in this container, all smoke tests pass; venv `vpin`):**

```text
# requirements-core.txt  (Python 3.12.x)
torch==2.10.0          # Linux: PyPI default = +cu128, includes sm_120 (verified). Windows: install from the cu128 index, see below
numpy==2.4.6
scipy==1.18.1
pandas==2.3.3
gymnasium==1.4.0
stable-baselines3==2.9.2
pandapower==3.5.6
numba==0.68.1
grid2op==1.13.0
lightsim2grid==1.3.2
andes==2.0.0
pypsa==1.2.4
linopy==0.10.1
highspy==1.16.1
tensorboard==2.22.0
pytest==9.2.0
```

(The full transitive freeze from the tested env, 130 lines, is at `/tmp/claude-0/s/127954732872/scratchpad/a8/runs/vpin_freeze.txt`. Phase 1 should commit it as a lock file, generated with `uv pip compile`.)

| Target | Install command |
|---|---|
| CPU container (this machine) | `uv venv -p 3.12 .venv && uv pip install -r requirements-core.txt`. Pulls the CUDA libraries (~3 GB, unused). The lean CPU index `download.pytorch.org/whl/cpu` is blocked here. |
| RTX 5080, Linux | Same command. PyPI torch 2.10.0 is cu128 with sm_120. Needs a driver that supports CUDA 12.8 (R570+ [UNVERIFIED]). |
| RTX 5080, Windows | `uv pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cu128`, then `uv pip install -r requirements-core.txt` [UNVERIFIED that this exact wheel exists on the index; it could not be checked here]. |
| CI (GitHub Actions, CPU) | `--index-url https://download.pytorch.org/whl/cpu` for torch (smaller, ~200 MB). GitHub-hosted runners can reach it. |

**Why 2.10.0 / cu128 rather than the newest 2.15.0 / cu132.** [ANALYSIS] cu128 needs an older minimum driver than CUDA 13.x, so it carries less risk on a consumer machine. Its sm_120 support is verified, and it gives the same CPU results. **Alternative pin:** torch 2.15.0 (cu132), which I tested more extensively here, if `nvidia-smi` reports a driver that supports CUDA ≥ 13.2.

**GPU self-check to run first on the RTX 5080** (to be committed in Phase 1 as `scripts/check_gpu.py`):

```python
import torch
assert torch.cuda.is_available(), "CUDA not available: check driver / wheel"
print(torch.__version__, torch.version.cuda, torch.cuda.get_device_name(0), torch.cuda.get_device_capability(0))
assert "sm_120" in torch.cuda.get_arch_list(), "wheel lacks sm_120 kernels"
x = torch.randn(4096, 4096, device="cuda"); torch.cuda.synchronize(); print(float((x @ x).sum()))
```

### 7.4 Container and conda alternatives (written, **not built or tested**)

```dockerfile
# Dockerfile (Linux host with NVIDIA driver + NVIDIA Container Toolkit; run: docker run --gpus all ...)
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1 OMP_NUM_THREADS=1 CUBLAS_WORKSPACE_CONFIG=:4096:8
RUN apt-get update && apt-get install -y --no-install-recommends build-essential git && rm -rf /var/lib/apt/lists/*
WORKDIR /work
COPY requirements-core.txt .
RUN pip install -r requirements-core.txt   # PyPI torch wheels bundle the CUDA runtime; only the host driver is needed
COPY . .
ENTRYPOINT ["python", "-m", "rgnl.run"]
```

```yaml
# environment.yml (conda/mamba; torch via pip so the same wheel is used everywhere)
name: rgnl
channels: [conda-forge]
dependencies:
  - python=3.12
  - pip
  - pip:
      - -r requirements-core.txt
```

---

## 8. Proposed repository engineering plan (for Phase 1+; not implemented now)

### 8.1 Layout

```text
src/rgnl/            # installable package (pyproject.toml, src layout)
  envs/              # simulator adapters: swing (numpy/torch batched), andes_env, grid2op_env, pandapower utils
  models/            # learning modules (incl. any nested / multi-timescale components)
  agents/            # single-file-style training loops (PPO etc.), SB3 baselines wrapper
  utils/             # seeding.py, logging.py (JSONL/CSV), env_capture.py, config.py
configs/             # YAML experiment configs (one file per experiment), defaults.yaml
scripts/             # run_experiment.py, run_gpu.sh, check_gpu.py, make_figures.py, aggregate.py
tests/               # pytest: unit + smoke (fast, CPU) ; marks: slow, gpu, network
results/             # committed small artefacts only: results/<run_id>/{metrics.jsonl, summary.json, env.json, config.yaml}
paper/               # figures/tables generated from results/ only by scripts
requirements-core.txt, requirements-lock.txt, pyproject.toml, Dockerfile, environment.yml, CITATION.cff
```

### 8.2 Configuration

Use **plain YAML plus typed `dataclasses`**, loaded by a ~50-line loader that supports CLI overrides of the form `key.sub=value` and writes the fully resolved config to the run folder. hydra-core 1.3.8 installs and imports on 3.13, but its multirun / working-directory changes add complexity, and the latest version on PyPI (resolved here) is still 1.3.8 [ANALYSIS: a slow-moving dependency; release history not checked]. OmegaConf (2.3.1) is an acceptable optional dependency if interpolation is needed.

### 8.3 Seeding and determinism

- `seed_everything(seed)`: Python `random`, NumPy (`np.random.default_rng(seed)` passed explicitly, never global state), `torch.manual_seed`, and `torch.cuda.manual_seed_all`. Environment seeds come from `reset(seed=...)` and `env.seed()`. Use a separate RNG stream per scenario generator.
- CPU: `torch.use_deterministic_algorithms(True)`. **Fix and record the thread count** (`torch.set_num_threads`, `OMP_NUM_THREADS`), because §5.1 shows that the thread count changes results.
- CUDA: `CUBLAS_WORKSPACE_CONFIG=:4096:8`, `torch.backends.cudnn.benchmark=False`, `torch.use_deterministic_algorithms(True, warn_only=True)` so that unsupported ops are logged, not hidden. Disable TF32 for the reported runs (`torch.backends.cuda.matmul.allow_tf32=False`, `cudnn.allow_tf32=False`), or record that it was enabled.
- Policy: CPU runs must reproduce bit-for-bit. CPU-vs-GPU and GPU-vs-GPU runs are treated as statistically equivalent, not bitwise. Report means ± 95 % CI over ≥ 5–10 seeds; the seed list goes in the config.

### 8.4 Offline experiment tracking (no accounts or services)

- Per run: `metrics.jsonl` (one JSON object per log step), `summary.json` (final metrics), `config.yaml` (resolved), `env.json` (see §8.6), `stdout.log`. CSV is produced by `aggregate.py`.
- Optional TensorBoard (2.22.0 installs fine) writing to `results/<run_id>/tb/`, which is ignored by git by default.
- `run_id = <yyyymmdd-hhmmss>_<exp-name>_<seed>_<short-git-sha>`. Never overwrite an existing run.

### 8.5 Testing and CI

- pytest (9.2.0 tested to install). Unit tests cover dynamics (e.g. energy and steady-state checks of the swing model, a closed-form single-area response), seeding reproducibility (two runs give an identical first-N metrics), config round-trip, and gradient checks (`torch.autograd.gradcheck` on small float64 cases).
- Smoke tests: 1 short episode per simulator (ANDES Kundur 2 s; grid2op `test=True`; pandapower case30; PyPSA 3-bus), 1 PPO iteration. The target is a full fast suite in < 3 min on 4 cores.
- GitHub Actions: `ubuntu-latest`, Python 3.12, CPU torch index, uv cache. Run `pytest -m "not slow and not gpu and not network"` on every push. A weekly job runs the slow suite. There is no GPU CI; GPU checks run on the user's machine (§8.6).

### 8.6 Hand-off protocol for GPU runs (RTX 5080)

1. A tagged commit (`exp-<name>-v1`) contains the config(s) and a single entry point: `scripts/run_gpu.sh <config> [seeds]`. That script creates or uses `.venv`, runs `check_gpu.py`, runs the experiment, and writes to `results/<run_id>/`.
2. **Environment capture** (`env.json`, written automatically) records: git SHA and dirty flag; `uv pip freeze`; Python version; torch / CUDA / cuDNN versions; `torch.cuda.get_device_name`, capability and arch list; `nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv`; OS; CPU; thread settings; determinism flags; seeds; start/end time; wall-clock per phase.
3. Results stay small and text-based (JSONL/CSV/JSON/YAML plus PNG figures ≤ 1 MB each) and come with a `MANIFEST.sha256`. Checkpoints over 50 MB are not committed; they go to a GitHub Release asset or Git LFS, referenced by hash.
4. The user commits `results/<run_id>/` on a branch and pushes (or opens a PR). The CPU container then validates the manifest, re-runs `aggregate.py` and the figure scripts, and re-runs one seed of a small configuration on CPU as a cross-device sanity check.

---

## 9. Summary of feasibility

| Component | Works in container? | Notes |
|---|---|---|
| PyTorch CPU (2.15.0 / 2.10.0) incl. `create_graph`, `torch.func`, `vmap`, `compile` | **Yes** | Only through the PyPI CUDA-bundled wheel (5+ GB). `download.pytorch.org` is blocked. |
| JAX CPU 0.12.1 on Py 3.13 | **Yes** | Not recommended as a second framework |
| pandapower 3.5.6 | **Yes** | Add `numba` explicitly |
| grid2op 1.13.0 + lightsim2grid 1.3.2 | **Partly** | Only the bundled `test=True` data (3 chronics). The full dataset download from `huggingface.co` is blocked. |
| ANDES 2.0.0 | **Yes** | 7–17 s wall per simulated minute at 10 ms, about linear across 4 processes |
| PyPSA 1.2.4 + HiGHS 1.16.1 | **Yes** | |
| gymnasium 1.4.0, SB3 2.9.2 | **Yes** | PPO CartPole 10 k steps in 5 s (1 thread) |
| CleanRL upstream scripts | **No** (as packaged) | Obsolete PyPI sdist; GitHub raw returned 403. A self-written single-file PPO works and is bit-reproducible. |
| RTX 5080 readiness | **Verified at wheel level** | sm_120 is present in PyPI torch ≥ 2.8.0 (Linux). Driver minimums are UNVERIFIED. The Windows PyPI wheel is CPU-only. |

---

## Issues identified

| ID | Severity | Issue | Recommended action |
|---|---|---|---|
| I-1 | High (if the user is on Windows) | The PyPI torch wheel for Windows is CPU-only (CUDA dependencies are Linux-only; 114–127 MB wheel), so a naive `pip install torch` on a Windows RTX 5080 machine silently runs on CPU. | Use the cu128 index on Windows; make `check_gpu.py` mandatory in `run_gpu.sh`. |
| I-2 | High (for grid2op-based work) | grid2op dataset tarballs are hosted on `huggingface.co`, which this container blocks. Only 3 bundled test chronics are available. | Either allow `huggingface.co`, or download on the user's workstation and run grid2op-heavy experiments there. Do not base claims on 3 chronics. |
| I-3 | Medium | `download.pytorch.org` is blocked, so the container must use the 539 MB + ~2.5 GB CUDA-bundled PyPI wheel. | Accept this (it works), or ask for the host to be allowed. |
| I-4 | Medium | CPU contention from parallel agents distorted the 2026-12-16 timings by up to 30× at 4 threads. | Benchmarks for the paper must be run on an otherwise idle machine, with thread counts fixed and reported. |
| I-5 | Medium | The thread count changes numerical results (SB3: 449.1 vs 449.7). | Record threads in the config; use a fixed thread count for every reported run. |
| I-6 | Medium | The cost of interactive control-step stepping of ANDES (for RL) was not measured; full-order TDS is ~10³–10⁴× slower than a batched reduced-order model. | Prototype an ANDES step-wise env wrapper in Phase 1 and measure it before committing to ANDES-in-the-loop RL. |
| I-7 | Low (housekeeping) | My tests left a **24 GB uv cache** (`/root/.cache/uv`, mostly torch 2.7.1 / 2.8.0 / 2.10.0 / 2.15.0 wheels and their CUDA deps) and a 3.3 GB pip cache; free disk went from 60 GB to 25 GB. I did not clean the shared caches because other agents may be using them. | The orchestrator may run `uv cache clean` / `pip cache purge`, and may delete `/tmp/claude-0/s/127954732872/scratchpad/a8/v312` and `/tmp/claude-0/s/127954732872/scratchpad/a8/vjax` (~7 GB). |
| I-8 | Low | pandapower does not install numba automatically and runs slowly without it. | Pin `numba` explicitly. |
| I-9 | Low | torch 2.15.0 dropped sm_70 (Volta) and requires Python ≥ 3.11. Irrelevant for the RTX 5080, but it limits portability to older GPUs. | Not significant for this project. |

## Open questions

1. What OS and NVIDIA driver version does the RTX 5080 workstation run? The output of `nvidia-smi` decides between the cu128 pin (2.10.0) and the cu13x alternative (2.15.0), and between the Linux and Windows install paths.
2. Should `huggingface.co` (grid2op data), `download.pytorch.org` and `docs.nvidia.com` / `pytorch.org` be allowed for this environment? These hosts would resolve I-2, I-3 and §7.2.
3. Will grid2op (L2RPN topology control) be in scope at all? If not, I-2 is moot. That depends on the research direction chosen in Deliverable 6.
4. Are there any constraints on licensing of the code release (MIT/BSD vs. GPL), given that ANDES is GPL-3.0 and grid2op is MPL-2.0 [UNVERIFIED from package metadata in this session]?

## What I could not do

- I could not read the PyTorch release notes or blog, or NVIDIA's CUDA release notes / compute-capability tables (`pytorch.org` and `docs.nvidia.com` fail DNS). I also could not query the PyTorch GitHub releases via `gh api`, because the session has no access to the `pytorch/pytorch` repository. Hence §7.2 is UNVERIFIED.
- I could not install from `download.pytorch.org` (HTTP 403), which also means I could not check whether the Windows cu128 wheel for torch 2.10.0 exists.
- I could not download the full `l2rpn_case14_sandbox` dataset (`huggingface.co` blocked), and I could not fetch upstream CleanRL scripts (GitHub raw URL returned 403).
- I did not build or run the Dockerfile and conda environment. The Docker daemon was not exercised.
- I did not measure ANDES code-generation cold-start time (its cache had been created by another agent) or ANDES interactive stepping overhead.
- I did not test `uv python install` (not needed: system 3.11 and 3.12 are present and every package supports 3.13).
- No GPU was available, so no GPU benchmark was run. All RTX 5080 statements are wheel-level checks or UNVERIFIED.

## Sources consulted

| Source | What was used | Verification status |
|---|---|---|
| Commands run in this container (scripts in `/tmp/claude-0/s/127954732872/scratchpad/a8/scripts/`, logs `/tmp/claude-0/s/127954732872/scratchpad/a8/install_power.log`, `/tmp/claude-0/s/127954732872/scratchpad/a8/uv312.log`, freeze `/tmp/claude-0/s/127954732872/scratchpad/a8/runs/vpin_freeze.txt`) | All [MEASURED] results | VERIFIED (first-hand) |
| PyPI JSON API, `https://pypi.org/pypi/torch/json` and `https://pypi.org/pypi/torch/<ver>/json` for 2.6.0–2.15.0 | Release dates, `requires_python`, CUDA runtime pins and platform markers, wheel file names and sizes | VERIFIED (fetched 2026-12-16/17) |
| Installed torch wheels 2.7.1, 2.8.0, 2.10.0, 2.15.0 (`torch._C._cuda_getArchFlags()`, `torch.cuda.get_arch_list()`, `torch.__config__.show()`) | sm_120 presence, CUDA/cuDNN versions | VERIFIED (empirical inspection) |
| grid2op 1.13.0 installed source (`grid2op/MakeEnv/Make.py`, `grid2op/Download/DownloadDataset.py`) and proxy log | Dataset index on `api.github.com`; tarball host `huggingface.co` (blocked) | VERIFIED (source read and proxy refusal observed) |
| CleanRL 0.4.8 sdist from PyPI (`setup.py`, `cleanrl/ppo.py` imports) | Obsolete dependencies (legacy `gym`, `distutils`) | VERIFIED (inspected) |
| PyTorch 2.7 release blog / release notes (`pytorch.org`, `github.com/pytorch/pytorch/releases`) | Blackwell / cu128 announcement | **UNVERIFIED** (host blocked / no repo access) |
| NVIDIA CUDA Toolkit release notes and CUDA GPU compute-capability list (`docs.nvidia.com`, `developer.nvidia.com`) | RTX 5080 = CC 12.0; first toolkit with sm_120; driver minimums | **UNVERIFIED** (host blocked) |
