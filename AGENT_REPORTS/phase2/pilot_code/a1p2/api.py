import json, urllib.request, urllib.parse, re, difflib, time
UA={"User-Agent":"research-client/1.0"}
def get(u):
    for k in range(3):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40))
        except Exception as e:
            err=e; time.sleep(3)
    return {"error":str(err)}
def sim(a,b): return difflib.SequenceMatcher(None,a.lower(),b.lower()).ratio()
top={l.split("|")[0]:l.strip().split("|")[3] for l in open("titles.txt")}
queries=[]
for tid in ["T1","T1-R","T3"]:
    queries.append((tid,"full-title",top[tid]))
queries += [("T1","phrase","adaptive sensitivity estimation Volt/VAR benchmark"),
            ("T1-R","phrase","Volt/VAR sensitivity estimation reconfiguration restoration benchmark"),
            ("T3","phrase","safe adaptive voltage regulation sensitivity estimators benchmark recurring")]
for tid,kind,q in queries:
    oa=get("https://api.openalex.org/works?"+urllib.parse.urlencode({"search":q,"per-page":5}))
    cr=get("https://api.crossref.org/works?"+urllib.parse.urlencode({"query.bibliographic":q,"rows":5,"select":"DOI,title,container-title,issued"}))
    t=top[tid]
    print(f"## {tid} [{kind}] q='{q}'")
    if "error" in oa: print(" OpenAlex ERROR",oa["error"])
    else:
        print(f" OpenAlex count={oa['meta']['count']}")
        for w in oa["results"][:5]:
            print(f"   OA {sim(t,w['title'] or ''):.2f} | {w['title']} | {w.get('publication_year')} | {w.get('doi')}")
    if "error" in cr: print(" Crossref ERROR",cr["error"])
    else:
        print(f" Crossref total={cr['message']['total-results']}")
        for w in cr["message"]["items"][:5]:
            ti=(w.get('title') or [''])[0]
            print(f"   CR {sim(t,ti):.2f} | {ti} | {(w.get('container-title') or [''])[0]} | {w['DOI']}")
    time.sleep(1)
