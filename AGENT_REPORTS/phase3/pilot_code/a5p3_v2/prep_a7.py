# A7 case33bw profile layout (FR R3): aggregate SimBench MV-rural load shape lm and one aggregate PV shape pm (peak PV/peak load 1.05)
import sys, numpy as np; sys.path.insert(0, '/tmp/claude-0/s/127954732872/scratchpad/a7p3')
import g1lib as g; F = g.Feeder('case33bw'); X0 = None
np.savez('../prof_a7.npz', lm=F.lm, pm=F.pm)
print(len(F.lm), 'steps; mean lm %.4f pm %.4f; peak PV/peak load %.3f' % (F.lm.mean(), F.pm.mean(), 6*F.pv_mw/F.L0p.sum()))
