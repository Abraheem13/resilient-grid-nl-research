import json, urllib.request, urllib.parse, ssl, statistics, re
UA={'User-Agent':'research-client/1.0'}; ctx=ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
def J(u): return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120,context=ctx))
# Crossref: 500 newest Energies research articles since 2026-10-01
p={'filter':'issn:1996-1073,type:journal-article,from-pub-date:2026-10-01','rows':500,'sort':'published','order':'desc','select':'title'}
T=[(i.get('title') or [''])[0] for i in J('https://api.crossref.org/works?'+urllib.parse.urlencode(p))['message']['items']]
T=[t for t in T if t]; w=[len(t.split()) for t in T]
print(f"Crossref Energies newest {len(T)}: median words {statistics.median(w)}, >18 words {sum(x>18 for x in w)/len(w):.0%}, colon {sum(':' in t for t in T)/len(T):.0%}, gerund-first {sum(t.split()[0].endswith('ing') for t in T)/len(T):.0%}")
for ph in ['sensitivity learning','learning voltage sensitivities','sensitivity estimation','recurring operating regimes','operating regimes','post-fault reconfiguration','post-fault','PV-rich distribution','inverter-dominated distribution','stability-certified','certified volt']:
    u='https://api.openalex.org/works?'+urllib.parse.urlencode({'filter':f'title.search:"{ph}",from_publication_date:2018-01-01','per-page':1})
    try: print(f'OpenAlex title "{ph}" (2018+): {J(u)["meta"]["count"]}')
    except Exception as e: print(ph,'ERR',e)
