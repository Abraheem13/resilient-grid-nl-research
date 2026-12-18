import numpy as np, pandapower as pp, warnings; warnings.filterwarnings('ignore')
from feeder import build
net, R, X, p, q, base = build(); inv=[8,13,17,24,29,32]; Xl=X[np.ix_(np.array(inv)-1,np.array(inv)-1)]
p0=net.load.p_mw.copy(); q0=net.load.q_mvar.copy()
for lf in [1.0, 0.5]:
    net.load.p_mw=p0*lf; net.load.q_mvar=q0*lf; pp.runpp(net); V0=net.res_bus.vm_pu.values.copy(); S=np.zeros((6,6))
    for c,j in enumerate(inv):
        g=pp.create_sgen(net,j,p_mw=0,q_mvar=0.05); pp.runpp(net); S[:,c]=(net.res_bus.vm_pu.values[inv]-V0[inv])/(0.05/base); net.sgen.drop(g,inplace=True)
    print("load x%.1f: Vmin %.3f  ||X_AC-X_LDF||2/||X_LDF||2 = %.3f" % (lf, V0.min(), np.linalg.norm(S-Xl,2)/np.linalg.norm(Xl,2)))
    if lf==1.0: S1=S
    else: print("change of X_AC between load x1.0 and x0.5: %.3f of ||X||" % (np.linalg.norm(S1-S,2)/np.linalg.norm(Xl,2)))
