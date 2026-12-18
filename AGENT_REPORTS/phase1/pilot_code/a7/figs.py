import sys; sys.path.insert(0,sys.argv[1]); from rec import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
D,F=sys.argv[2],sys.argv[3]
PAL=['#257de0','#f47230','#00b894','#f2a600','#ee7fac','#008a17']; TX='#191919'; T2='#666666'
plt.rcParams.update({'font.size':9,'axes.edgecolor':T2,'axes.labelcolor':TX,'xtick.color':T2,'ytick.color':T2,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#e6e6e6','grid.linewidth':0.6,'lines.linewidth':2})
# Fig1: residential6 K=6 centroids (net-load part)
c=np.load(f'{D}/hh_residential6_cent6.npy'); lab=pd.read_pickle(f'{D}/hh_residential6_lab6.pkl')
occ=lab[lab>=0].value_counts(normalize=True)
fig,ax=plt.subplots(1,2,figsize=(9,3.2))
for i in range(6):
    ax[0].plot(range(24),c[i,:24],color=PAL[i],label=f'R{i} ({occ.get(i,0):.0%})'); ax[1].plot(range(24),c[i,24:],color=PAL[i])
ax[0].axhline(0,color=T2,lw=0.8); ax[0].set(title='Net load (scaled), hourly mean',xlabel='hour (local)'); ax[1].set(title='PV (scaled)',xlabel='hour (local)')
ax[0].legend(frameon=False,fontsize=7,ncol=2); fig.suptitle('OPSD household residential6: K=6 daily-profile regime centroids',color=TX); fig.tight_layout(); fig.savefig(f'{F}/fig1_hh6_centroids.png',dpi=130)
# Fig2: DE K6 calendar
st=pd.read_pickle(f'{D}/tso_store.pkl'); l6=st['DE']['lab6']
fig,ax=plt.subplots(figsize=(9,2.6)); yrs=sorted(set(l6.index.year))
M=np.full((len(yrs),366),np.nan)
for i,y in enumerate(yrs):
    s=l6[l6.index.year==y]; M[i,s.index.dayofyear.values-1]=np.where(s.values>=0,s.values,np.nan)
ax.imshow(M,aspect='auto',cmap=ListedColormap(PAL),interpolation='nearest',vmin=-0.5,vmax=5.5); ax.grid(False)
ax.set_yticks(range(len(yrs)),yrs); ax.set_xlabel('day of year'); ax.set_title('DE (OPSD 60-min): daily generation-mix regime (K=6) per day, 2015-2019',color=TX)
for i in range(6): ax.plot([],[],'s',color=PAL[i],label=f'R{i}')
ax.legend(frameon=False,ncol=6,fontsize=7,loc='upper center',bbox_to_anchor=(0.5,-0.3)); fig.tight_layout(); fig.savefig(f'{F}/fig2_de_regime_calendar.png',dpi=130)
# Fig3: DE hourly VRE share sample + dwell distribution
v=st['DE']['v']; s=v.loc['2019-03-01':'2019-03-28']
fig,ax=plt.subplots(1,2,figsize=(9,3),gridspec_kw={'width_ratios':[2.2,1]})
ax[0].plot(s.index,s.values,color=PAL[0]); [ax[0].axhline(b,color=T2,lw=0.8,ls='--') for b in (0.15,0.3,0.5)]
ax[0].set(title='DE (wind+solar)/load, Mar 2019; dashed = state bounds',ylabel='VRE share'); ax[0].tick_params(axis='x',rotation=30)
vv=v.dropna(); labh=np.digitize(vv.values,[0,0.15,0.3,0.5,np.inf])-1; d=np.array([l for _,_,l in runs(labh)])
ax[1].hist(d,bins=np.arange(1,49),color=PAL[0],edgecolor='white'); ax[1].set(title='State dwell time, 2015-2019',xlabel='hours',ylabel='count'); ax[1].set_yscale('log')
fig.tight_layout(); fig.savefig(f'{F}/fig3_de_vre_states.png',dpi=130)
# Fig4: ECDF of K6 revisit gaps
def gaps(lab):
    last={}; g=[]
    for a,s0,l in runs(np.asarray(lab)):
        if a<0: continue
        if a in last: g.append(s0-last[a])
        last[a]=s0+l
    return np.sort(np.array(g))
sets={'household res6':pd.read_pickle(f'{D}/hh_residential6_lab6.pkl').values,'SimBench LV-rural1':np.load(f'{D}/sb_1-LV-rural1--0-sw_lab6.npy'),'DE TSO':st['DE']['lab6'].values,'ES TSO':st['ES']['lab6'].values}
fig,ax=plt.subplots(figsize=(6,3.2))
for i,(n,l) in enumerate(sets.items()):
    g=gaps(l); ax.step(g,1-np.arange(1,len(g)+1)/len(g),where='post',color=PAL[i],label=n)
ax.set_xscale('log'); ax.set_yscale('log'); ax.set(xlabel='absence before return (days)',ylabel='P(gap > x)',title='K=6 daily regimes: survival of revisit gaps'); ax.legend(frameon=False,fontsize=7)
fig.tight_layout(); fig.savefig(f'{F}/fig4_revisit_gaps.png',dpi=130)
print('ok')
