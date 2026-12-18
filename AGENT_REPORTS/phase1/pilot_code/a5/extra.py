import numpy as np, warnings; warnings.filterwarnings('ignore')
import pilot
from pilot import Xc
n=np.linalg.norm
def iv_err(sim, i0, i1):
    y=np.diff(sim['Vm'],axis=0)[i0:i1]; dq=np.diff(sim['q'],axis=0)[i0:i1]; dp=np.diff(sim['ppv'],axis=0)[i0:i1]; dd=np.diff(sim['d'],axis=0)[i0:i1]
    Phi=np.hstack([dq,dp]); Z=np.hstack([dd,dp]); th=np.linalg.lstsq(Z.T@Phi, Z.T@y, rcond=None)[0][:6].T
    V=sim['V']; sl=((V>0.92)&(V<0.98))|((V>1.02)&(V<1.08)); ex=np.where(sl.mean(0)>0.05)[0]
    return n(th[np.ix_(ex,ex)]-Xc[np.ix_(ex,ex)])/n(Xc[np.ix_(ex,ex)]), n(th-Xc)/n(Xc)
for a in [0.05, 0.1, 0.2]:
    for W in [360, 1440, 4319]:
        e=[]; e2=[]
        for seed in range(5):
            sim=pilot.simulate(1.0, a, 'static', seed)
            r=[iv_err(sim, i, i+W) for i in range(0, 4319-W+1, W)]
            e+= [x[0] for x in r]; e2 += [x[1] for x in r]
        print(f"static s=1 a={a}: IV window {W/60:4.0f} h -> rel err excited block median {np.median(e):.3f} (IQR {np.percentile(e,25):.3f}-{np.percentile(e,75):.3f}); all 6 inverters median {np.median(e2):.3f}")
# parametric pumping: M(t) w' = -D w - K d ; d' = w
from scipy.integrate import solve_ivp
for amp, D in [(0.6,0.02),(0.6,0.5),(0.0,0.02)]:
    M=lambda t: 1+amp*np.sin(2*t); Md=lambda t: 2*amp*np.cos(2*t)
    f=lambda t,x: [x[1], (-D*x[1]-x[0])/M(t)]
    s=solve_ivp(f,[0,200],[0.01,0],max_step=0.01); E=0.5*M(s.t)*s.y[1]**2+0.5*s.y[0]**2
    print(f"swing with M(t)=1+{amp}sin(2t), D={D}: max|Mdot|/(2D) = {2*amp/(2*D):.1f}; energy ratio E(200)/E(0) = {E[-1]/E[0]:.3g}")
