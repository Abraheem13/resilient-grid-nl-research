"""Workaround for I-014 (ANDES 2.0.0): floating-point 'micro-steps' in segmented TDS.

When TDS.run() is resumed with a new config.tf (as andes.rl.AndesEnv.step does), the accumulated
time dae.t can land a few ulps short of config.tf or of an event switch time (e.g. 0.19999999999999998
vs 0.2). TDS.calc_h then schedules a step of h ~ 1e-17..1e-13 s; the implicit-trapezoid Newton
iteration does not converge at that h (largest correction in IEEEST filter state F1_x), the step
is retried with the same clamped h until deltat < deltatmin, and the run aborts with
"Time step reduced to zero". Fix: after every accepted step (just before do_switch), snap dae.t to
config.tf or the next switch time when it is within EPS of it.
"""
import numpy as np
from andes.routines.tds import TDS

EPS = 1e-9
_orig_do_switch = TDS.do_switch

def _do_switch_snap(self):
    sysm = self.system
    t = float(sysm.dae.t)
    targets = [float(self.config.tf)]
    if self._switch_idx < sysm.n_switches:
        targets.append(float(sysm.switch_times[self._switch_idx]))
    for x in targets:
        if t != x and abs(x - t) < EPS:
            sysm.dae.t = np.array(x) if isinstance(sysm.dae.t, np.ndarray) else x
            break
    return _orig_do_switch(self)

def apply():
    TDS.do_switch = _do_switch_snap

def remove():
    TDS.do_switch = _orig_do_switch


def make_fixed_env_class():
    """AndesEnv subclass whose segment end times are computed on a rounded grid
    (k*dt rounded to 1e-9 s) instead of dae.t + dt, so they coincide exactly with event times."""
    from andes.rl import AndesEnv

    class AndesEnvFixed(AndesEnv):
        def step(self, action):
            self._apply_action(action)
            t_next = min(round((self._step_count + 1) * self._dt, 9), self._tf)
            self._ss.TDS.config.tf = t_next
            success = self._ss.TDS.run(no_summary=True)
            obs = self._get_obs()
            truncated = (self._tf - float(self._ss.dae.t)) < 0.5 * self._dt
            terminated = (not success) and (not truncated)
            reward = float(self._reward_fn(obs, action, self))
            if terminated:
                reward += self._crash_penalty
            self._step_count += 1
            info = {'t': float(self._ss.dae.t), 'success': success, 'step': self._step_count}
            return obs, reward, terminated, truncated, info

    return AndesEnvFixed
