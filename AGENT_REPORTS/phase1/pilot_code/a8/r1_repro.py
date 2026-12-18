"""Reproduce I-014: AndesEnv on IEEE-39 with zero action."""
import sys, time, numpy as np, andes, logging
from andes.rl import AndesEnv
andes.config_logger(stream_level=int(sys.argv[3]) if len(sys.argv)>3 else 40)
case = sys.argv[1] if len(sys.argv)>1 else "ieee39/ieee39_full.xlsx"
dt = float(sys.argv[2]) if len(sys.argv)>2 else 0.1
env = AndesEnv(case=andes.get_case(case), obs=[('GENROU','omega')], acts=[('SynGen','paux')],
               reward_fn=lambda o,a,e: 0.0, dt=dt, tf=20.0)
obs, info = env.reset(seed=0)
a = np.zeros(env.action_space.shape)
t0=time.time(); n=0
while True:
    obs, r, term, trunc, info = env.step(a); n+=1
    if term or trunc: break
print(f"case={case} dt={dt} steps={n} t={info['t']:.3f} term={term} trunc={trunc} success={info['success']} wall={time.time()-t0:.2f}s")
