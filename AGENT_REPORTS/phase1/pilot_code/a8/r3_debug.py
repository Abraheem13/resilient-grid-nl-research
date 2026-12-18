"""Debug log of segmented stepping on IEEE-39 around the failure."""
import sys, logging, numpy as np, andes
andes.config_logger(stream_level=10)
ss = andes.load(andes.get_case(sys.argv[1]), default_config=True, no_output=True)
ss.PFlow.run(); ss.TDS.config.no_tqdm=1; ss.TDS.config.save_every=0; ss.TDS.init()
print("switch_times:", ss.switch_times[:20], "n_switches", ss.n_switches)
print("Toggle:", ss.Toggle.n, list(zip(ss.Toggle.model.v, ss.Toggle.dev.v, ss.Toggle.t.v)) if ss.Toggle.n else None)
print("Fault:", ss.Fault.n, "Alter:", ss.Alter.n)
for tf in (0.1, 0.2):
    print("==== RUN to", tf, "t=", ss.dae.t, "h=", ss.TDS.h, "deltat", ss.TDS.deltat, "deltatmin", ss.TDS.deltatmin, "deltatmax", ss.TDS.deltatmax)
    ss.TDS.config.tf=tf; ok=ss.TDS.run(no_summary=True); print("ok", ok)
