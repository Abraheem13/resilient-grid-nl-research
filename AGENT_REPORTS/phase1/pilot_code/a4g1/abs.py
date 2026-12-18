import json,sys,urllib.request,urllib.parse,time
UA={'User-Agent':'research-client/1.0'}
for d in sys.argv[1:]:
    u='https://api.openalex.org/works/doi:'+d+'?select=title,publication_year,authorships,primary_location,abstract_inverted_index,doi,cited_by_count'
    try:
        j=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40))
    except Exception as e:
        print('##',d,'ERR',e);continue
    inv=j.get('abstract_inverted_index') or {}
    pos={}
    for w,ps in inv.items():
        for p in ps: pos[p]=w
    ab=' '.join(pos[k] for k in sorted(pos))
    au=', '.join(a['author']['display_name'] for a in j['authorships'][:5])
    src=((j.get('primary_location') or {}).get('source') or {}).get('display_name')
    print('##',d,'|',j['publication_year'],'|',j['title'],'|',au,'|',src)
    print(ab[:1300] if ab else '(no abstract)'); print()
    time.sleep(0.3)
