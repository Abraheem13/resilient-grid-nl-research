import urllib.request, json, sys, time
H={'User-Agent':'research-client/1.0'}
def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60))
def inv(ab):
    if not ab: return ''
    pos=[(p,w) for w,ps in ab.items() for p in ps]; return ' '.join(w for p,w in sorted(pos))
for doi in sys.argv[1:]:
    try:
        c=get('https://api.crossref.org/works/'+doi)['message']
        au='; '.join(f"{a.get('given','')} {a.get('family','')}".strip() for a in c.get('author',[]))
        yr=(c.get('published-print') or c.get('published-online') or c.get('issued'))['date-parts'][0][0]
        print(f"CROSSREF OK {doi} | {c['title'][0]} | {au} | {(c.get('container-title') or [''])[0]} | {yr} | type {c['type']}")
    except Exception as e: print('CROSSREF FAIL', doi, e)
    try:
        o=get('https://api.openalex.org/works/doi:'+doi); print('  ABSTRACT:', inv(o.get('abstract_inverted_index'))[:2500] or '(none in OpenAlex)')
    except Exception as e: print('  OPENALEX FAIL', e)
    time.sleep(1)
