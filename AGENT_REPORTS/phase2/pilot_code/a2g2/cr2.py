import time, json, urllib.request, urllib.parse, re, statistics, ssl
UA={'User-Agent':'research-client/1.0'}
ctx=ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
def get(q,rows=1000,frm='2024-01-01',sort=True):
    p={'filter':f'issn:1996-1073,type:journal-article,from-pub-date:{frm}','rows':rows,'select':'DOI,title,published'}
    if q: p['query.bibliographic']=q
    if sort: p['sort']='published'; p['order']='desc'
    u='https://api.crossref.org/works?'+urllib.parse.urlencode(p)
    time.sleep(3)
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120,context=ctx))['message']
    return d['total-results'],[(i['DOI'],(i.get('title') or [''])[0],'-'.join(map(str,i['published']['date-parts'][0]))) for i in d['items']]
def wc(t): return len(t.split())
out=open('cr_out.txt','a')
def P(*a): print(*a); print(*a,file=out)
# 1. general style sample: 1000 most recent Energies articles
n,items=0,[('x','a b','x')]
T=[t for _,t,_ in items if t]
w=[wc(t) for t in T]
P(f"[S1] recent Energies sample: {len(T)} titles (from 2026-09-01, newest 1000; total since date {n})")
P(f"  words median {statistics.median(w)}, mean {statistics.mean(w):.1f}, p90 {sorted(w)[int(.9*len(w))]}, max {max(w)}; share >18 words {sum(x>18 for x in w)/len(w):.0%}; share >20 {sum(x>20 for x in w)/len(w):.0%}")
P(f"  colon subtitle share {sum(':' in t for t in T)/len(T):.0%}; question-mark {sum('?' in t for t in T)/len(T):.1%}")
P(f"  leading gerund ('-ing' first word) {sum(t.split()[0].endswith('ing') for t in T)/len(T):.0%}")
# 2. term-specific title hits since 2024 (title must contain regex)
pats={'benchmark':r'benchmark','inverter-dominated':r'inverter[- ]dominated','DER-rich':r'\bDER[- ]rich','PV-rich':r'PV[- ]rich','high PV penetration':r'(high|PV)[- ]penetration','certified':r'certif','safe/safety':r'\bsafe|safety','continual':r'continual','sensitivity estimation':r'sensitivit','online feedback optimization':r'feedback optimi','reconfiguration':r'reconfigur','restoration':r'restoration','evaluation protocol':r'protocol','recurring':r'recurr','regime':r'regime','meta-learning':r'meta[- ]?learn','physics-informed':r'physics[- ]informed','voltage regulation':r'voltage regulation'}
qs={'benchmark':'benchmark','inverter-dominated':'inverter-dominated','DER-rich':'DER-rich','PV-rich':'PV-rich','high PV penetration':'high PV penetration distribution','certified':'certified','safe/safety':'safe safety-constrained voltage','continual':'continual learning','sensitivity estimation':'voltage sensitivity estimation','online feedback optimization':'online feedback optimization','reconfiguration':'reconfiguration distribution network','restoration':'service restoration','evaluation protocol':'evaluation protocol','recurring':'recurring','regime':'operating regimes','meta-learning':'meta-learning','physics-informed':'physics-informed','voltage regulation':'voltage regulation distribution'}
for k,rx in list(pats.items())[13:]:
    n,items=get(qs[k],rows=300,frm='2024-01-01',sort=False)
    hits=[(d,t,p) for d,t,p in items if re.search(rx,t,re.I)]
    P(f"[S2] {k}: {len(hits)} titles in top-300 relevance results (2024+)")
    for d,t,p in sorted(hits,key=lambda x:x[2],reverse=True)[:3]: P(f"     {p} {d} | {t}")
# 3. Volt/VAR spelling across all Energies titles
n,items=get('volt var',rows=300,frm='2008-01-01',sort=False)
from collections import Counter
c=Counter()
for d,t,p in items:
    m=re.search(r'volt\s*[-/–]\s*v?ar',t,re.I)
    if m: c[m.group(0)]+=1
P("[S3] Volt/VAR spellings in Energies titles (all years):",dict(c))
out.close()
