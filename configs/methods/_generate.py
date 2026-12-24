import yaml
from cvvbench.estimators.registry import ARMS
from cvvbench.protocol import budget as B
from cvvbench.control import droop
FIXED = {
  "all_fiv_arms": {"lambda_Gamma": "1 - 1/1440", "Gamma_refresh_ticks": 15, "pinv_rtol": 1e-10, "e_kappa_tau_ticks": 60},
  "no_fiv_arms": ["B_nc", "B0", "B1", "B2", "B3", "U1", "U2"],   # D-024: no F_IV front-end, no Gamma_0 (pinned to uses_fiv by tests/test_equal_start.py)
  "OE": {"E_off": 200, "N_pass": 3, "dwell_min": [120, 360], "bootstrap_block_ticks": 60},
  "key": {"d_h": 8, "r_fingerprint": 4, "lambda_fp": "1e-6 tr(S_fp)/n"},
  "B3": {"a_x": "calibrate so RMS(xi) = a_d Qbar/sqrt(3) (after the freeze, R-10)"},
  "B6": {"P0": 0.01, "se2_0": "2 sigma_n^2"},
  "B7": {"feature_tau_ticks": 15, "Pc0": 0.01}, "B8": {"L_ticks": [30, ".inf"]},
  "B9": {"T_h_ticks": 60, "inducing": "k-means on standardised OE chunk features"},
  "B10": {"C_key_ticks": 15, "T_h_ticks": 60, "meta_window_ticks": 60, "adam_lr": 1e-3, "cusum_in_meta_training": False},
  "NL": {"composition": "cascade", "readout": "top-k_w RBF, renormalised"},
}
out = {"_note": "GENERATED from cvvbench.estimators (hyperparameter_space) and cvvbench.protocol.budget (KNOBS, trials); "
                "tests/test_estimators_a6.py checks that this file equals the code. Owner A6.",
       "sampling": {"method": "scrambled Sobol, scramble seed fixed per arm", "log": "log-uniform on [low, high]",
                    "lin": "uniform on [low, high]", "choice": "equal-width bins of the unit interval",
                    "zero_or_log": "u < 1/4 -> 0, else log-uniform on [low, high] over u in [1/4, 1) (R-25)",
                    "inf_or_log": "u < 1/4 -> inf, else log-uniform on [low, high] over u in [1/4, 1) (R-25)",
                    "lin_abs_centre": "B1 d_c: v_ref + d_c uniform on [low, high] p.u. absolute (D-028 §4.3)"},
       "trial_rule": "max(32, 2^ceil(log2(8 d))) (D-019 item 5)", "feeders": B.KNOBS, "fixed": FIXED, "arms": {}}
# B1 droop has no estimator class: its space lives in control/droop.py RANGES (D-026; one place, A3 may widen it)
out["arms"]["B1"] = {"class": "cvvbench.control.droop.Droop", "access": "Access.NONE", "tuned_dims": B.TUNED_DIMS["B1"],
                     "trials": B.trials(B.TUNED_DIMS["B1"]),
                     "ranges": {k: list(v) for k, v in droop.hyperparameter_space().items()},
                     "map": "control.droop.hp_from_unit(u, v_ref=feeder v_ref): w_s on [w_lo, min(w_hi, d_s_max - d_db)], d_c on [0.95 - v_ref, 1.05 - v_ref]",
                     "d_s_max": droop.D_S_MAX, "v_c_abs": list(droop.V_C_ABS)}
for aid, cls in sorted(ARMS.items()):
    sp = {k: list(v) for k, v in cls.hyperparameter_space().items()}
    d = B.TUNED_DIMS[aid]
    out["arms"][aid] = {"class": f"{cls.__module__}.{cls.__name__}", "access": str(cls.access), "tuned_dims": d,
                        "trials": B.trials(d), "ranges": sp}
# A6 §1.4 (D-022): L is swept, not tuned. B8 is tuned at L = 30 min; B7 (L = 0) and B8 (L = inf) reuse that
# configuration and run no trials of their own (A10 F-5: declared here so the matrix can read it).
out["arms"]["B7"].update(own_trials=0, config_from="B8", config_from_variant="L30")
out["arms"]["B8"].update(tuned_variant="L30", reused_by=["B7", "B8/Linf"])
print(yaml.safe_dump(out, sort_keys=False, width=140))
