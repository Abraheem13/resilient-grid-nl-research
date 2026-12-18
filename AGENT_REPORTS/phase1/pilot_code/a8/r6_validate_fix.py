"""Validate the I-014 workaround: AndesEnv IEEE-39 zero action, full 20 s incl. GENROU_1 trip at 12 s;
compare against one continuous TDS with the same integration step."""
import sys, time, numpy as np, andes
sys.path.insert(0, __file__.rsplit('/',1)[0]); import andes_snap_patch as P
AndesEnv = P.make_fixed_env_class()
andes.config_logger(stream_level=50)
CASE = andes.get_case("ieee39/ieee39_full.xlsx"); TF = 20.0
def continuous(tstep, criteria=1):
    ss = andes.load(CASE, default_config=True, no_output=True); ss.PFlow.run()
    ss.TDS.config.tf = TF; ss.TDS.config.tstep = tstep; ss.TDS.config.no_tqdm = 1
    w=time.time(); ok = ss.TDS.run(); w=time.time()-w
    return ss.dae.ts.t, ss.dae.ts.x[:, np.array(ss.GENROU.omega.a)], ok, w
P.apply()
for dt, tstep in [tuple(map(float, s.split(":"))) for s in sys.argv[1:]]:
    env = AndesEnv(case=CASE, obs=[('GENROU','omega')], acts=[('SynGen','paux')], reward_fn=lambda o,a,e: 0.0,
                   dt=dt, tf=TF, tds_config={'tstep': tstep})
    tc, xc, okc, wc = continuous(tstep)
    for ep in range(2):
        env.reset(seed=ep); a = np.zeros(env.action_space.shape); ts, os_ = [], []; n=0; w=time.time()
        while True:
            obs, r, term, trunc, info = env.step(a); n+=1; ts.append(info['t']); os_.append(obs.astype(float))
            if term or trunc: break
        w=time.time()-w; ts=np.array(ts); os_=np.array(os_)
        ref = np.stack([np.interp(ts, tc, xc[:, j]) for j in range(xc.shape[1])], 1)
        err = np.max(np.abs(os_-ref))*60; dev = np.max(np.abs(os_-1))*60
        print(f"dt={dt} tstep={tstep:.4g} ep{ep}: t_end={info['t']:.4f} term={term} trunc={trunc} steps={n} "
              f"wall={w:.2f}s ({1000*w/n:.2f} ms/step, {w/TF:.3f} s/sim-s) max|df| vs continuous={err:.2e} Hz "
              f"(max freq dev {dev:.3f} Hz) | continuous ok={okc} wall={wc:.2f}s")
P.remove()
