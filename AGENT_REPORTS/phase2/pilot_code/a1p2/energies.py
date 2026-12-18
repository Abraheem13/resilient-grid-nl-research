import json, urllib.request, urllib.parse, re
UA={"User-Agent":"research-client/1.0"}
out=[]
for q in ["Volt/VAR","volt-var control","voltage regulation distribution network"]:
    u="https://api.crossref.org/works?"+urllib.parse.urlencode({"query.bibliographic":q,"filter":"issn:1996-1073,type:journal-article,from-pub-date:2023-01-01","sort":"published","order":"desc","rows":100,"select":"DOI,title,issued,container-title"})
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60))
    print("query",q,"total",d["message"]["total-results"])
    for w in d["message"]["items"]:
        t=(w.get("title") or [""])[0]
        if re.search(r"volt[\s\-/]*v?ar", t, re.I) and w["DOI"] not in [x[0] for x in out]:
            out.append((w["DOI"],t,w["issued"]["date-parts"][0]))
    if len(out)>=10: break
out.sort(key=lambda x:x[2], reverse=True)
ws=[]
for doi,t,d in out[:10]:
    n=len(t.split()); ws.append(n)
    print(f"{d}|{doi}|w={n}|c={len(t)}|colon={':' in t}|{t}")
import statistics
print("median words",statistics.median(ws),"min",min(ws),"max",max(ws),"mean",round(statistics.mean(ws),1))
