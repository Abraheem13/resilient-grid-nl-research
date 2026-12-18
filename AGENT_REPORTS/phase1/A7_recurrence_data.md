# A7 Phase 1: Real data with recurring operating regimes (entry condition 2)

| Field | Value |
|---|---|
| Agent | AGENT 7, Experimental Research Scientist |
| Date | 2026-12-18 |
| Deliverable | Phase 1 entry condition 2 (FR §7): a real dataset with recurring regimes and quantified recurrence, or an explicit declaration that sequences are synthetic |
| Status | **COMPLETE** for the reachable open sources (OPSD, SimBench). Frequency and inertia data could not be obtained (hosts blocked). See §8. |

**Evidence labels.** [FACT]: checked at the source named. [MEASURED]: computed in this container by the scripts in §10. [ANALYSIS]: my reasoning from the measurements. [HYPOTHESIS]: not tested.

**Notation.** τ_ℓ is the update period of level ℓ, in seconds (A9 glossary). "Regime" is defined in §2. Days are calendar days.

---

## 0. Summary

1. **Real recurring regimes exist at the daily scale in all 10 series analysed** [MEASURED]. The 10 series are 3 measured households with PV, 3 SimBench feeders and 4 national TSO areas.
   - Daily regimes are k-means clusters of daily profiles. With K=6, every regime returns after an absence of ≥7 days, and 3–6 of the 6 return after an absence of ≥90 days.
   - Regimes are persistent: the probability that tomorrow is in the same regime as today is 0.32–0.59, against 0.18–0.21 for an i.i.d. label sequence.
   - A clustering fitted on the first year still describes later years: 71–98 % of later days fall within the first year's 95th-percentile distance to a centroid.
2. **The regimes are partitions of a continuum, not discrete modes.** Silhouette is highest at K=2 (0.32–0.49), which is essentially a high-PV/low-PV or summer/winter split. At K=6, silhouette is only 0.16–0.29. Any "oracle regime bank" baseline therefore depends on a choice of K, and that choice has to be varied in a sensitivity study.
3. **Timescales.** Daily regimes have a median dwell of 1–2 days. The median absence before a regime returns is 2–5 days, and 20–32 % of returns come after ≥7 days. At τ=15 min, a single-rate forgetting learner with a 1-day memory horizon has therefore forgotten the regime at **63–91 % of returns**. This is the gap that multi-rate memory could exploit [ANALYSIS].
   - Within a day, the regimes are as follows. Reverse-flow episodes on the feeders last a median of 0.5–5.5 h. TSO generation-mix states last a median of 5–7 h, with 1.9–3.5 transitions per day.
4. **Key negative result (C-C and C-A):** I ran hourly AC power flow with real SimBench 2016 profiles. The voltage sensitivity dV/dQ at the remote bus varies by only **1.0 % (LV) and 2.3 % (MV)** between its 5th and 95th percentiles over the whole year. No hour leaves 0.95–1.05 p.u. at that bus.
   - So profile-driven regimes change the *disturbances and set-points*, but they barely change the *plant*.
   - Regimes in the estimand (dV/dQ, the target of C-C) and voltage-violation regimes (C-A) **must be created synthetically**, through topology/tap events or scaled PV penetration.
5. **C-B has no real data here.** No frequency, event or inertia data were reachable: OSF, Zenodo, ENTSO-E and the TSO portals are blocked. OPSD gives only a generation-mix proxy at 60-min resolution. All C-B disturbance sequences are synthetic.
6. **Drift is mixed with recurrence.** Two examples:
   - The German VRE share rises from 0.23 (2015) to 0.34 (2019). One DE daily regime (windy winter workday) grows from 13 to 53 days per year.
   - KPSS rejects level-stationarity for DE, GB and NL even after the annual cycle is removed.
   - This gives a natural continual-learning test. However, some of the apparent drift in NL and GB is a **data artefact** (§3.3).

---

## 1. Sources (checked at source on 2026-12-18)

| # | Source | What I used | Licence / terms [FACT] | Access, size [MEASURED] |
|---|---|---|---|---|
| S1 | **OPSD Household Data**, version 2020-04-15 (CoSSMic project, "11 households in southern Germany", Konstanz) | 15-min cumulative energy for grid import, grid export and PV of residential3, residential4 and residential6. These are the only residential units with all three meters. I also used the `interpolated` flag column. | `datapackage.json`: **CC-BY-4.0**. Scripts are MIT. Attribution: "Open Power System Data. 2020. Data Package Household Data. Version 2020-04-15." The package has **no DOI**: `doi.org/10.25832/household_data/2020-04-15` returned 404, so cite the URL. | Reachable. The 15-min CSV is 60.5 MB (sha256 `eca7dee5…db8857c58`). It was deleted after extraction; the extracts are 30 MB. A 1-min CSV exists but was not downloaded. |
| S2 | **OPSD Time series**, version 2020-10-06 | 60-min ENTSO-E load and solar/wind generation for DE, NL, GB_GBN and ES, 2015-01-01 to 2019-12-31 UTC | No explicit data licence; an attribution requirement only. DOI 10.25832/time_series/2020-10-06 resolves (doi.org 302). **ENTSO-E primary terms are still unchecked** (host blocked; carried over from Phase 0). | Reachable. The CSV is 130.3 MB (sha256 `6a7f2bc5…35c704c8`). It was deleted after extraction; the extract is 6.9 MB. |
| S3 | **SimBench** 1.6.3 (PyPI), complete dataset bundled in the wheel | Year-2016, 15-min load, RES and storage profiles (35 136 steps). Feeders: `1-LV-rural1--0-sw` (15 buses, 13 loads, 4 PV), `1-LV-semiurb4--0-sw` (44 buses, 41 loads, 1 PV) and `1-MV-rural--0-sw` (97 buses, 96 loads, 102 sgens). | LICENSE in the wheel: database under **ODbL 1.0**, contents under **DbCL 1.0**, code under BSD-3. ODbL is **share-alike** for derived databases (see Issues). | `pip install simbench`. The package directory is 381 MB. |
| – | Frequency data: Rydin Gorjão et al. (osf.io), Kruse et al. (zenodo), power-grid-frequency.org, NESO/NG ESO, Fingrid, ENTSO-E Transparency | Not obtained | – | **Blocked** by the session proxy (HTTP 403 at connect). Not bypassed. |
| – | GitHub repositories with "power grid frequency data" (found via the api.github.com search, top 10) | Not used | Provenance and licence are unclear (small personal repositories) | Not downloaded: not citable as primary data |
| – | MAPDN and L2RPN feeder/PV data (huggingface), NREL OEDI/OpenEI | Not obtained | – | huggingface.co and data.openei.org are blocked. `oedi-data-lake.s3.amazonaws.com` answered 200 at its root, but it is not on the project's list of hosts, so I did not use it (see Open questions). |

---

## 2. Method

### 2.1 Operational regime definitions

| Code | Definition | Grid | Used for |
|---|---|---|---|
| **R-D** (daily regime) | k-means cluster of the day's profile.<br>• Feeders and households: 24 hourly means of net load (load − PV − other DER), scaled by the 99th percentile of \|x\|. Households also get 24 hourly PV means.<br>• TSO areas: 24 h each of load, wind and solar, scaled by the 99th percentile of load (72 features).<br>• K\* = argmax silhouette over K=2…10. A fixed **K=6** is used for comparability (a plausible regime-bank size). | 1 day | C-A, C-C (feeders); C-B context (TSO) |
| **R-F** (flow-direction regime) | Reverse power flow: net load < 0 (households: < −0.05 kW) | 15 min | C-A (overvoltage-prone state) |
| **R-H** (generation-mix state) | Hourly VRE share v = (wind+solar)/load, binned at 0.15, 0.30 and 0.50 into 4 states.<br>This is an inertia proxy, **not inertia**: it ignores imports, HVDC, storage and must-run units. | 1 h | C-B, C-C (inertia) context |
| **R-S** (estimand regime) | dV/dQ at the lowest-voltage bus, by finite difference (ΔQ = 10 kvar on LV, 0.1 Mvar on MV), from a pandapower AC power flow on each of the 8 784 hours of SimBench 2016. Daily 24-h profiles of dV/dQ are then clustered as for R-D. | 1 h | C-C, C-A |

### 2.2 Recurrence metrics

All are computed on label sequences. A missing day is coded as −1: it breaks runs and is excluded from the statistics.
- **Dwell:** run length.
- **Revisit gap:** absence between the end of a run and the next run of the same regime.
- **Regimes returning after ≥k days:** k = 7, 30, 90.
- **Markov dependence:** χ² test on the transition table and Cramér's V. Persistence P(l_{t+1} = l_t) is compared with the i.i.d. value Σπ².
- **Cross-period recurrence ("in-family"):** fit centroids on the first period (households: first ≤365 valid days; SimBench: Jan–Jun; TSO: 2015–16). Report the share of later days whose distance to the nearest centroid is ≤ the first period's 95th percentile, and the ratio of median distances.
- **Stationarity:** ADF and KPSS (level) on the daily mean, raw and after removing 3 annual harmonics. Note that statsmodels truncates KPSS p at 0.01 and 0.10.

Households: days containing any interpolated value in the meters used are dropped. The OPSD README says gaps were "filled with data of prior days", which would create false recurrence. DST days are dropped (local time).

---

## 3. Results [MEASURED]

### 3.1 Daily regimes R-D: recurrence

Units are days. K\* is the silhouette-optimal K. "Persist." is P(same regime next day), with the i.i.d. value in brackets. All Markov χ² p < 1e-10.

| Dataset | Valid days | K\* (sil) | sil at K=6 | K=6 dwell med/p90 | K=6 gap med/p90/max | Regimes (of 6) returning after ≥7/30/90 d | Returns after ≥30 d | Persist. (i.i.d.) | In-family K\*/K6 | Dist. ratio K6 |
|---|---|---|---|---|---|---|---|---|---|---|
| Household res3 | 456 | 2 (0.45) | 0.16 | 1/3 | 3/17/221 | 6/6/5 | 12 | 0.49 (0.19) | 0.80/0.90 | 0.99 |
| Household res4 (37 % missing days) | 505 | 2 (0.49) | 0.23 | 1/3 | 4/21/269 | 6/6/5 | 23 | 0.46 (0.19) | 0.98/0.91 | 1.18 |
| Household res6 | 690 | 2 (0.46) | 0.23 | 1/3 | 2/11/236 | 6/5/5 | 13 | 0.48 (0.18) | 0.93/0.93 | 1.05 |
| SimBench LV-rural1 | 366 | 2 (0.46) | 0.23 | 1/3 | 3/16/43 | 6/3/0 | 5 | 0.38 (0.19) | 0.89/0.89 | 1.09 |
| SimBench LV-semiurb4 | 366 | 4 (0.45) | 0.29 | 2/5 | 4/10/263 | 6/5/3 | 6 | 0.55 (0.20) | 0.87/0.89 | 1.12 |
| SimBench MV-rural | 366 | 2 (0.46) | 0.26 | 1/2 | 5/16/80 | 6/3/0 | 7 | 0.32 (0.21) | 0.97/0.92 | 1.19 |
| TSO DE 2015–19 | 1821 | 2 (0.35) | 0.28 | 2/4 | 5/19/270 | 6/6/4 | 47 | 0.50 (0.20) | 0.85/0.78 | 1.31 |
| TSO NL 2015–19 (16 % missing) | 1538 | 2 (0.37) | 0.24 | 1/4 | 5/13/315 | 6/6/6 | 42 | 0.48 (0.19) | 0.93/0.90 | 1.24 |
| TSO GB 2015–19 | 1819 | 2 (0.36) | 0.21 | 2/5 | 4/16/277 | 6/6/5 | 47 | 0.59 (0.18) | 0.75/0.71 | 1.27 |
| TSO ES 2015–19 | 1822 | 3 (0.32) | 0.25 | 1/4 | 5/18/178 | 6/6/3 | 47 | 0.45 (0.18) | 0.93/0.94 | 0.98 |

**Share of K=6 revisits after an absence of ≥2 / ≥7 / ≥30 days:**

| Dataset | ≥2 d | ≥7 d | ≥30 d |
|---|---|---|---|
| Households | 0.63–0.75 | 0.20–0.32 | 0.04–0.08 |
| SimBench | 0.72–0.85 | 0.12–0.32 | 0.02–0.04 |
| TSO | 0.85–0.91 | 0.23–0.31 | 0.05–0.06 |

Only one year of SimBench is available, so seasonal returns there are bounded by 366 days.

**Interpretation of the DE K=6 regimes** (mean scaled load L, solar S and wind W; weekend share; summer share):

| Regime | Description | Days per year, 2015 → 2019 |
|---|---|---|
| R0 | Summer workday, low wind (0 % weekend, 91 % Apr–Sep) | 118 → 99 |
| R1 | Windy weekend (W 0.26, 78 % weekend) | – |
| R2 | Windy winter workday (W 0.39) | 13 → 53 |
| R3 | Calm winter workday | 72 → 34 |
| R4 | Summer weekend | – |
| R5 | Moderately windy workday | – |

### 3.2 Intra-day regimes, stationarity, and the plant (R-F, R-H, R-S)

| Feeder | Reverse-flow share of time | Days with reverse flow | Episode dwell, median (h) | Episodes | ADF p / KPSS p, daily mean (raw) | Same, deseasoned |
|---|---|---|---|---|---|---|
| Household res3 | 0.30 | 91 % | 1.0 | 2315 | 0.84 / 0.03 | 0.21 / 0.01 |
| Household res4 | 0.32 | 96 % | 0.5 | 4649 | 0.20 / 0.01 | 0.002 / ≥0.10 |
| Household res6 | 0.12 | 53 % | 3.5 | 1248 | 0.46 / 0.01 | <0.001 / ≥0.10 |
| SimBench LV-rural1 | 0.20 | 293/366 | 5.5 | 939 | 0.13 / ≤0.01 | <0.001 / ≥0.10 |
| SimBench LV-semiurb4 | 0.00 | 0 | – | – | 0.54 / ≤0.01 | <0.001 / ≥0.10 |
| SimBench MV-rural | 0.56 | 342/366 | 2.75 | 1086 | <0.001 / 0.09 | <0.001 / ≥0.10 |

The ACF e-folding time of net load is about 4 h for the households and LV feeders (dominated by the PV diurnal shape) and 27 h for MV-rural.

| TSO area | Mean VRE share, 2015…2019 | State occupancy [<0.15, 0.15–0.3, 0.3–0.5, >0.5] | R-H dwell med/p90/max (h) | Gap med/p90 (h); max (d) | States returning after ≥7/30/90 d | Transitions per day | Persist. (i.i.d.) | \|Δv\| p99 per h | ACF e-fold (h) | KPSS p, deseasoned daily v |
|---|---|---|---|---|---|---|---|---|---|---|
| DE | .23 .23 .28 .30 .34 | .23 .31 .31 .15 | 5/14/93 | 9/44; 39.6 | 4/1/0 | 3.46 | 0.86 (0.27) | 0.110 | 16 | ≤0.01 |
| NL | .09 .09 .12 .12 .06 (artefact) | .73 .25 .02 0 | 6/21/225 | 8/40; 30.8 | 2/1/0 | 1.89 | 0.92 (0.60) | 0.054 | 8 | ≤0.01 |
| GB | .12 .13 .17 .18 .20 | .60 .38 .02 0 | 6/21/217 | 6/35; 114.9 | 3/2/2 | 2.27 | 0.91 (0.50) | 0.084 | 14 | ≤0.01 |
| ES | .25 .24 .24 .24 .27 | .23 .49 .26 .03 | 7/20/117 | 8/59; 146.7 | 3/1/1 | 2.51 | 0.90 (0.36) | 0.069 | 30 | ≥0.10 |

The R-H statistics use the longest contiguous valid stretch: DE 26 809 h, NL 5 573 h, GB 20 052 h, ES 40 741 h. For DE over all valid hours, the share of state revisits after an absence of ≥6 h / ≥24 h / ≥168 h is 0.74 / 0.15 / 0.014.

**R-S: the plant barely moves.** Hourly dV/dQ at the remote bus over 2016:

| Quantity | LV-rural1 | MV-rural |
|---|---|---|
| Mean dV/dQ | 0.348 p.u./MVAr | 0.0087 p.u./MVAr |
| p95/p5 | 1.010 | 1.023 |
| Coefficient of variation | 0.3 % | 0.7 % |
| Variance within days / between days | 87 % / 13 % | 63 % / 37 % |
| Correlation with net load | 0.78 | 0.75 |
| Voltage range at that bus | 1.011–1.028 p.u. | 1.008–1.046 p.u. |
| Silhouette of daily dV/dQ clusters, best K=2 | 0.26 | 0.38 |

dV/dQ is therefore a near-constant with a small diurnal ripple. The ripple tracks net load, and it would be easily absorbed by a single slow estimator [ANALYSIS]. Both feeders show a small level shift around late October / early November 2016. It is visible in Fig. 5; I did not investigate it.

### 3.3 Data-quality flags [MEASURED]

| Area | Flag | Consequence |
|---|---|---|
| NL | Annual mean load jumps +16 % from 2015 to 2016 (11.2 → 13.0 GW). Solar reported as about 0 in 2019 (67 % coverage). Onshore wind halves in 2019. | NL "drift" is a **reporting artefact**. NL must not be used without cleaning. |
| GB | Mean load drops 7.5 % from 2016 to 2017 (37.2 → 34.4 GW). Two load-heavy K=6 regimes collapse in the same year. | This may be partly an accounting change. Unverified. |
| Households | Up to 37 % of days were dropped as interpolated (res4). The periods covered differ by household, so there is no common window for an aggregated mini-feeder. | – |

### 3.4 Figures (scratchpad only, not in the repository)

All figures are in `/tmp/claude-0/s/127954732872/scratchpad/a7p1/fig/`.

| Figure | Content |
|---|---|
| `fig1_hh6_centroids.png` | Household res6, K=6 centroids. Two deep-midday-export regimes (18 % and 12 % of days, net-load minimum −0.95 and −0.6 scaled), one moderate-export regime, two low-PV evening-peak regimes and one winter regime (24 %, almost no PV). The regimes differ mainly in PV magnitude. |
| `fig2_de_regime_calendar.png` | DE regime per day, years × day-of-year. A clear summer block with a weekday/weekend alternation (R0/R4). A mixed winter block whose wind regimes become denser from 2017. |
| `fig3_de_vre_states.png` | DE hourly VRE share in March 2019, swinging between 0.05 and 0.9 within days. Dwell-time histogram of R-H states on a log scale: roughly geometric decay with mode 2 h and a tail to about 48 h (the maximum is 93 h). |
| `fig4_revisit_gaps.png` | Survival curves of K=6 revisit gaps. All four datasets overlap up to about 30 days. Households and TSO areas have tails to 180–270 days (seasonal returns). SimBench is cut off at about 43 days. |
| `fig5_dvdq_year.png` | Daily min/mean/max of dV/dQ through 2016. The band is ±0.5 % (LV) and ±1.5 % (MV) around a flat mean. |

---

## 4. Are regime changes fast enough, relative to τ_ℓ, for multi-rate memory to matter? [ANALYSIS]

Assumed update periods. These are illustrative; the final values belong to A4/A5.
- **C-A:** τ_1 = 1–60 s (local Q(V)), τ_2 = 15 min (learner or dispatch), τ_3 = 1 day.
- **C-B:** τ_1 = ms–s (GFM inner loops), τ_2 = minutes, τ_3 = hours to days.

| Scale | Measured fact | Implication |
|---|---|---|
| **Daily regimes vs τ_2 = 15 min** | A regime lasts 1–2 days (96–192 updates). It returns after a median 2–5 days, and 20–32 % of returns come after ≥7 days. | A forgetting-factor learner with memory N = 1/(1−λ) ≈ 96 steps (one day) has lost the regime at 63–91 % of returns. A slow level with a horizon of weeks to a season would retain it. **Multi-rate memory is meaningful here, provided the optimal action actually differs between regimes.** |
| **Intra-day (R-F, R-H) vs τ_2** | Reverse-flow episodes last a median 0.5–5.5 h (2–22 steps). Mix states last a median 5–7 h, with about 2–3.5 switches per day. | A fast level adapting at 15 min sees each episode for only 2–22 updates. Remembering the per-state solution across days (gap median 6–9 h, often ≥24 h) is the useful part. |
| **τ_1 (seconds) vs data** | The data are 15-min and 60-min. Nothing below 15 min is real here. | Fast-level (τ_1) behaviour is driven entirely by synthetic sub-interval disturbances unless the OPSD 1-min household data (S1, not downloaded) are used. |
| **Plant parameters (C-C)** | dV/dQ varies by ≤2.3 % over a year. | Profile regimes do not create estimand regimes. A multi-rate *estimator* has nothing to remember on real profiles alone. A falsification test would correctly return "no benefit" (K2 would kill it). |
| **C-B** | Mix states change over hours. GFM dynamics run over ms–s. | Regimes are 4–7 orders of magnitude slower than τ_1. Recurrence can only be exploited *across disturbance episodes*, and those episodes are synthetic. |

---

## 5. Suitability per candidate [ANALYSIS]

| Candidate | Real data that carry recurring regimes | What it supports | What it does not support | Verdict |
|---|---|---|---|---|
| **C-A** (multi-rate continual Volt/VAR) | SimBench LV/MV feeders, 2016 (feeder-native, ODbL). OPSD households with PV, ~1.3–2.2 years of valid data (CC-BY), giving cross-year recurrence. | Recurring daily and reverse-flow regimes with quantified dwell and revisit statistics. Cross-period stability 0.80–0.98. The exogenous inputs (load, PV) are real. | Real voltage stress: no overvoltage at the remote bus with the base SimBench PV. Real topology or tap changes. Multi-year feeder data: SimBench has one year; households are single customers, not feeders. | **Usable**, with **real profiles + synthetic stress** (PV scaling, topology events). Recommend SimBench feeder + 2016 profiles as the primary set, and OPSD households to supply multi-year recurrence (scaled onto feeder PV nodes, disclosed as such). |
| **C-B** (GFM inertia/damping, microgrid) | OPSD household load/PV as microgrid loading regimes. OPSD TSO mix states only as an inertia *proxy* context. | Regime sequence of operating points (mix states, about 2–3.5 switches per day, strong persistence). | Any real frequency, event or inertia data. The proxy is not inertia. | **Synthetic sequences required.** Real data can only schedule the operating point of synthetic events. |
| **C-C** (keyed multi-rate estimator: dV/dQ or inertia) | As C-A or C-B | Real input sequences | **The estimand barely varies under real profiles** (dV/dQ p95/p5 ≤ 1.023). No real inertia ground truth. | **Synthetic estimand regimes required** (topology/tap/PV-penetration switching for dV/dQ; modelled H per technology for inertia). This is the weakest data position of the three. |

---

## 6. Declaration: where sequences must be synthetic

The following parts of any Phase 2 experiment will be **synthetic**. The paper must state this explicitly.

1. **All frequency and disturbance event sequences, and all inertia values** (C-B, C-C-inertia). No reachable open source holds them.
2. **Plant/estimand regime changes on feeders.** Examples: network reconfiguration and line switching (`case33bw` has 0 switch elements; SimBench `-sw` variants exist but switching schedules are not data), OLTC tap changes, and PV-penetration scaling that creates overvoltage (C-A, C-C).
3. **Sub-15-min variability** (cloud transients) for τ_1-level dynamics, unless the OPSD 1-min household data are adopted later.
4. **Mapping of household or TSO profiles onto feeder nodes** (scaling and assignment). The profiles are real; the assignment is a modelling choice.
5. **Multi-year feeder sequences** beyond SimBench's single year, if they are built by concatenating or resampling real days. The regime labels and transition statistics in §3 can serve as the generator, which keeps the synthetic sequences anchored to measured recurrence.

**What is real:** the exogenous load/PV/wind time series and their regime recurrence (§3.1–3.2).

---

## 7. Issues identified

| # | Issue |
|---|---|
| I-a | **dV/dQ invariance (§3.2).** With real profiles, the estimand of C-C is near-constant. Any C-C benefit would come from synthetic switching. This is a pre-registered null for K0/K2: identifiability of a *changing* sensitivity exists only under synthetic events. |
| I-b | **No base-case voltage stress** at the remote bus of SimBench LV-rural1 or MV-rural (max 1.028 / 1.046 p.u.). C-A needs a stated PV scaling or another feeder/bus choice. |
| I-c | **Regimes are weakly separated** (silhouette 0.16–0.29 at K=6). Oracle-regime-bank results will depend on K and features. A K-sensitivity study is required. |
| I-d | **SimBench is ODbL (share-alike).** Releasing a derived profile database must use ODbL. Code stays BSD/MIT. |
| I-e | **OPSD NL and GB series contain level breaks** (§3.3). They must not be read as "drift" without cleaning. ENTSO-E primary terms are still unchecked. |
| I-f | **The OPSD household README says gaps were filled with prior-day data.** I removed flagged days, but any unflagged copying would inflate recurrence. |

## 8. Open questions

1. Should C-A adopt **SimBench LV-rural1 or MV-rural, plus a declared PV scaling**, as the primary testbed, with OPSD households as the multi-year exogenous source? The decision belongs to A4/RD.
2. Should the OPSD 1-min household data be downloaded? It is larger and would give real τ_1-scale variability for C-A.
3. `oedi-data-lake.s3.amazonaws.com` (NREL OEDI; it may host SMART-DS feeder time series) answered at its root. Should it be formally added to the allowed hosts and checked? I did not use it.
4. For C-B and C-C-inertia: is a modelled inertia, mapped from real mix states, acceptable to TSG reviewers as "real-data-driven"? [HYPOTHESIS: only with explicit disclosure.]

## 9. What I could not do

- **Frequency and inertia data:** I could not obtain any. osf.io, zenodo.org, power-grid-frequency.org, transparency.entsoe.eu, data.fingrid.fi, NESO/NG ESO portals, www.simbench.net and data.openei.org were refused by the proxy (HTTP 403). I did not try to bypass them.
  - I ran one connectivity check across these hosts. I learned afterwards that the proxy asks not to probe hosts.
- **SimBench profile provenance:** I could not verify which SimBench profiles are measured and which are synthetic (simbench.net blocked). I could only verify the licence and the reference paper.
- **ENTSO-E terms of use:** still unchecked.
- **OPSD weather data (233 MB) and the 1-min household data:** not downloaded, to keep downloads small. Weather regimes are therefore represented only through PV and wind output.
- **Not done:** no clustering-free change-point analysis and no bootstrap confidence intervals on the recurrence statistics. They should be added before any number is quoted in the paper.

## 10. Reproduction (throwaway, scratchpad only)

Scripts are in `/tmp/claude-0/s/127954732872/scratchpad/a7p1/code/`:

| Script | Purpose |
|---|---|
| `extract.py` | OPSD column extraction |
| `sb_prep.py` | SimBench feeder aggregation |
| `rec.py` | Metrics |
| `feeder.py` | Feeder-level analysis |
| `tso.py` | TSO-level analysis |
| `sens.py` / `sens_an.py` | dV/dQ, ~17.6k AC power flows per feeder, about 8–9 min each |
| `figs.py` | Figures |
| `table.py` | Tables |

- **Summary JSON:** `/tmp/claude-0/s/127954732872/scratchpad/a7p1/dl/feeder_summary.json` and `/tmp/claude-0/s/127954732872/scratchpad/a7p1/dl/tso_summary.json`.
- **Environment:** Python 3.13 with `uv pip install simbench pandas scikit-learn matplotlib statsmodels scipy pvlib` (simbench 1.6.3, pandapower 3.5.6). The venv was deleted afterwards (921 MB).
- **Settings:** k-means with `n_init` = 10/20 and random_state = 0. There was no seed study (see §9).

## 11. Sources consulted

| Source | Status |
|---|---|
| OPSD Household Data 2020-04-15: `data.open-power-system-data.org/household_data/2020-04-15/` (datapackage.json, README.md, 15-min CSV) | **VERIFIED** at source (licence CC-BY-4.0 read from datapackage.json). No DOI (doi.org 404). |
| OPSD Time series 2020-10-06: DOI 10.25832/time_series/2020-10-06 | **VERIFIED** (doi.org 302 to the OPSD page). README and 60-min CSV fetched. |
| SimBench 1.6.3: PyPI wheel METADATA and LICENSE; `raw.githubusercontent.com/e2nIEE/simbench/master/README.rst` | **VERIFIED** at source (ODbL/DbCL/BSD-3) |
| Meinecke S. et al., "SimBench—A Benchmark Dataset of Electric Power Systems to Compare Innovative Solutions Based on Power Flow Analysis", *Energies* 2020 (8 authors), DOI 10.3390/en13123290 | **VERIFIED** via the Crossref API (title, journal, date 2020-06-26, first author) |
| GitHub search API (`api.github.com/search/repositories`, query "power grid frequency data") | Consulted. No repository used. |
| Phase 0 frequency-data references (Rydin Gorjão 2020, Kruse 2020) | Carried over from A7 Phase 0, which verified them via Crossref. The data themselves were not accessed. |
