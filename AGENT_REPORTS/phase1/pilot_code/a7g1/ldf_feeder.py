import numpy as np, pandapower as pp, pandapower.networks as pn
def build():
    net = pn.case33bw()
    nb = len(net.bus); base = net.sn_mva
    vn = net.bus.vn_kv.values[0]; zb = vn**2/base
    # tree: parent of each bus
    par = -np.ones(nb, int); r = np.zeros(nb); x = np.zeros(nb)
    ln = net.line[net.line.in_service]
    for _, l in ln.iterrows():
        f, t = int(l.from_bus), int(l.to_bus)
        par[t] = f; r[t] = l.r_ohm_per_km*l.length_km/zb; x[t] = l.x_ohm_per_km*l.length_km/zb
    # path sets
    path = []
    for i in range(nb):
        s = set(); j = i
        while par[j] >= 0: s.add(j); j = par[j]
        path.append(s)
    R = np.zeros((nb, nb)); X = np.zeros((nb, nb))
    for i in range(nb):
        for j in range(nb):
            c = path[i] & path[j]
            R[i, j] = sum(r[k] for k in c); X[i, j] = sum(x[k] for k in c)
    pload = np.zeros(nb); qload = np.zeros(nb)
    for _, L in net.load.iterrows():
        pload[int(L.bus)] += L.p_mw/base; qload[int(L.bus)] += L.q_mvar/base
    return net, R[1:,1:], X[1:,1:], pload[1:], qload[1:], base
if __name__ == "__main__":
    net, R, X, p, q, base = build()
    # LinDistFlow V ~ 1 + R p_inj + X q_inj ; compare with AC FD sensitivity dV/dQ at base load
    pp.runpp(net); V0 = net.res_bus.vm_pu.values[1:]
    lin = 1 - R@p - X@q
    print("base: AC Vmin %.4f  LinDistFlow Vmin %.4f  max|diff| %.4f" % (V0.min(), lin.min(), abs(V0-lin).max()))
    inv = [8,13,17,24,29,32]
    dq = 0.1  # MVAr injection
    err = []
    for j in inv:
        g = pp.create_sgen(net, j, p_mw=0, q_mvar=dq)
        pp.runpp(net); s_ac = (net.res_bus.vm_pu.values[1:]-V0)/(dq/base)
        net.sgen.drop(g, inplace=True)
        s_ld = X[:, j-1]
        err.append(np.linalg.norm(s_ac[np.array(inv)-1]-s_ld[np.array(inv)-1])/np.linalg.norm(s_ld[np.array(inv)-1]))
        print("bus %d: X_jj(LDF)=%.4f  dV/dQ(AC)=%.4f pu/pu" % (j, s_ld[j-1], s_ac[j-1]))
    print("rel err LDF vs AC on inverter block columns:", np.round(err,3))
    print("sum loads P,Q (MW,MVAr):", p.sum()*base, q.sum()*base, " base MVA", base)
    print("r/x ratio range of lines:", )
