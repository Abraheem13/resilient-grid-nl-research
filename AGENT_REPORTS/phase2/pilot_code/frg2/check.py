import csv, re, sys, difflib
L = ["/home/user/resilient-grid-nl-research/AGENT_REPORTS/phase0/A3_literature_map.csv",
     "/home/user/resilient-grid-nl-research/AGENT_REPORTS/phase0/gate0/A3_literature_addendum.csv",
     "/home/user/resilient-grid-nl-research/AGENT_REPORTS/phase1/gate1/A3_gate1_literature_addendum.csv"]
lit=[]
for f in L:
    for r in csv.DictReader(open(f, encoding="utf-8")):
        if r.get("title"): lit.append((r["id"], r["title"]))
STOP=set("a an the of for in on under with and to by via at from after does help is".split())
def toks(s): return [w for w in re.findall(r"[a-z0-9/]+", s.lower().replace("-"," ")) if w not in STOP]
FORB=["grid-forming","grid forming","nested learning","first","novel","real-world","real world","hil","hardware-in-the-loop","real-time","real time","improve","outperform","memory-enhanced","resilient "]
print("n_lit", len(lit))
for line in open(sys.argv[1]):
    tid,cls,fb,t=line.rstrip("\n").split("|")
    words=len(t.split()); chars=len(t)
    tt=set(toks(t)); best=[]
    for i,lt in lit:
        lw=set(toks(lt)); j=len(tt&lw)/len(tt|lw) if tt|lw else 0
        r=difflib.SequenceMatcher(None,t.lower(),lt.lower()).ratio()
        best.append((max(j,r),j,r,i,lt))
    best.sort(reverse=True)
    hits=[f for f in FORB if f in t.lower()]
    b=best[0]
    print(f"{tid}|{cls}|w={words}|c={chars}|forbidden={hits}|maxJacc={max(x[1] for x in best):.2f}|maxSeq={max(x[2] for x in best):.2f}|nearest={b[3]}:{b[4][:90]}")
