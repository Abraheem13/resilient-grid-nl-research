import urllib.request, urllib.parse, json, sys, re
def inv(ab):
    if not ab: return ''
    pos=[(p,w) for w,ps in ab.items() for p in ps]; return ' '.join(w for p,w in sorted(pos))
def q(search, n=8, flt=''):
    url='https://api.openalex.org/works?'+urllib.parse.urlencode({'search':search,'per-page':n,'filter':flt} if flt else {'search':search,'per-page':n})
    r=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'research-client/1.0'}),timeout=60))
    print(f'### "{search}" hits={r["meta"]["count"]}')
    for w in r['results']:
        ab=inv(w.get('abstract_inverted_index'))
        src=(w.get('primary_location') or {}).get('source') or {}
        print(f"- {w['publication_year']} | {w['title']} | {w.get('doi')} | {src.get('display_name')} | cites {w['cited_by_count']}")
        kw=re.findall(r'[^.]*(?:topolog|communicat|latenc|unknown|real time|real-time)[^.]*\.', ab, re.I)[:3]
        for k in kw: print('    >', k.strip()[:300])
for s in sys.argv[1:]: q(s)
