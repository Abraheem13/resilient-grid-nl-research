import json,sys,urllib.request,time,re
UA={'User-Agent':'research-client/1.0'}
def get(u):
    for i in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read()
        except Exception as e:
            print('ERR',u,e,file=sys.stderr); time.sleep(3)
    return None
dois=sys.argv[1:]
for d in dois:
    out={}
    b=get('https://api.crossref.org/works/'+d)
    if b:
        m=json.loads(b)['message']
        out['crossref']={'title':m.get('title'),'authors':[(a.get('given'),a.get('family')) for a in m.get('author',[])],
          'container':m.get('container-title'),'issued':m.get('issued'),'published-print':m.get('published-print'),'published-online':m.get('published-online'),'volume':m.get('volume'),'page':m.get('page'),'article-number':m.get('article-number'),'type':m.get('type'),'abstract':(m.get('abstract') or '')[:3000]}
    b=get('https://api.openalex.org/works/doi:'+d)
    if b:
        w=json.loads(b)
        inv=w.get('abstract_inverted_index') or {}
        pos={}
        for k,v in inv.items():
            for p in v: pos[p]=k
        out['openalex']={'id':w.get('id'),'title':w.get('title'),'year':w.get('publication_year'),'venue':(w.get('primary_location') or {}).get('source',{}) and w['primary_location']['source'].get('display_name'),'abstract':' '.join(pos[i] for i in sorted(pos))}
    fn='raw/'+re.sub(r'[^a-z0-9]','_',d.lower())+'.json'
    json.dump(out,open(fn,'w'),indent=1,ensure_ascii=False)
    print(fn, json.dumps(out,ensure_ascii=False)[:2500]); print()
    time.sleep(1)
