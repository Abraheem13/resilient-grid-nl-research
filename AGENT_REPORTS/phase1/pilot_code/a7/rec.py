import numpy as np, pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from scipy.stats import chi2_contingency
from statsmodels.tsa.stattools import adfuller, kpss
import warnings; warnings.filterwarnings('ignore')

def runs(lab):
    lab=np.asarray(lab); ch=np.r_[0,np.flatnonzero(lab[1:]!=lab[:-1])+1,len(lab)]
    return [(lab[a],a,b-a) for a,b in zip(ch[:-1],ch[1:])]  # (label,start,len)

def recurrence(lab, unit=1.0, ks=(7,30,90)):
    """lab: labels on a regular grid (spacing `unit` days); -1 = missing (breaks runs, excluded from stats)."""
    lab=np.asarray(lab); r=[x for x in runs(lab)]
    rv=[x for x in r if x[0]>=0]; dw=np.array([l for _,_,l in rv])*unit
    last_end={}; gaps=[]; gap_lab=[]
    for g,s,l in rv:
        if g in last_end: gaps.append((s-last_end[g])*unit); gap_lab.append(g)
        last_end[g]=s+l
    gaps=np.array(gaps); gap_lab=np.array(gap_lab); v=lab[lab>=0]
    labs=np.unique(v); out=dict(n_regimes=len(labs), n_runs=len(rv),
        dwell_mean=dw.mean(), dwell_med=np.median(dw), dwell_p90=np.percentile(dw,90), dwell_max=dw.max(),
        gap_med=np.median(gaps) if len(gaps) else np.nan, gap_p90=np.percentile(gaps,90) if len(gaps) else np.nan,
        gap_max=gaps.max() if len(gaps) else np.nan)
    for k in ks:
        out[f'regimes_return_after_ge{k}']=int(len(set(gap_lab[gaps>=k]))) if len(gaps) else 0
        out[f'returns_ge{k}']=int((gaps>=k).sum())
    occ=pd.Series(v).value_counts(normalize=True); out['occ_min']=occ.min(); out['occ_max']=occ.max()
    a,b=lab[:-1],lab[1:]; m=(a>=0)&(b>=0)
    T=pd.crosstab(a[m],b[m]); T=T.loc[T.sum(1)>0, T.sum(0)>0]
    if T.shape[0]>1 and T.shape[1]>1:
        c,p,_,_=chi2_contingency(T); out['markov_chi2_p']=p
        n=T.values.sum(); out['cramers_v']=np.sqrt(c/(n*(min(T.shape)-1)))
    out['persistence']=float(np.mean(a[m]==b[m])); out['iid_persistence']=float((occ.values**2).sum())
    out['missing_frac']=float(np.mean(lab<0))
    return out

def choose_k(X, kmin=2, kmax=10, seed=0):
    sil={}
    for k in range(kmin,kmax+1):
        km=KMeans(k,n_init=10,random_state=seed).fit(X); sil[k]=silhouette_score(X,km.labels_,sample_size=min(len(X),5000),random_state=seed)
    kb=max(sil,key=sil.get); return kb,sil

def cluster(X,k,seed=0):
    return KMeans(k,n_init=20,random_state=seed).fit(X)

def stationarity(x):
    x=pd.Series(x).dropna().values
    a=adfuller(x,autolag='AIC')[1]
    k=kpss(x,regression='c',nlags='auto')[1]
    return dict(adf_p=a,kpss_p=k)

def deseason(x, period=365.25, nh=3):
    t=np.arange(len(x)); cols=[np.ones_like(t,float)]
    for h in range(1,nh+1): cols+= [np.sin(2*np.pi*h*t/period),np.cos(2*np.pi*h*t/period)]
    A=np.vstack(cols).T; m=~np.isnan(x); b=np.linalg.lstsq(A[m],x[m],rcond=None)[0]
    return x-A@b

def cross_period(Xtr, Xte, k, seed=0):
    km=cluster(Xtr,k,seed); dtr=np.min(km.transform(Xtr),1); dte=np.min(km.transform(Xte),1)
    thr=np.percentile(dtr,95)
    lab_te=km.predict(Xte)
    return dict(in_family=float(np.mean(dte<=thr)), dist_ratio=float(np.median(dte)/np.median(dtr)),
                regimes_seen_test=int(len(np.unique(lab_te))), k=k)

def acf_efold(x, maxlag):
    x=pd.Series(x).dropna(); x=x-x.mean(); v=(x*x).mean()
    for L in range(1,maxlag):
        if (x[:-L].values*x[L:].values).mean()/v < np.exp(-1): return L
    return np.nan
