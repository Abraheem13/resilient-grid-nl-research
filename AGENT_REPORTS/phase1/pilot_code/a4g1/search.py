import json, sys, time, urllib.parse, urllib.request, re
UA={'User-Agent':'research-client/1.0'}
def get(url, tries=5):
    d=4
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=40) as r:
                return r.read().decode('utf-8','replace')
        except Exception as e:
            err=str(e)
            if '429' in err or 'timed out' in err or '50' in err:
                time.sleep(d); d*=2; continue
            return 'ERR '+err
    return 'ERR retries'
def openalex(q):
    u='https://api.openalex.org/works?filter=title_and_abstract.search:'+urllib.parse.quote(q)+'&per_page=8&select=id,doi,title,publication_year,primary_location,cited_by_count&sort=relevance_score:desc'
    t=get(u)
    if t.startswith('ERR'): return None,[],t
    j=json.loads(t); res=[]
    for w in j['results']:
        src=((w.get('primary_location') or {}).get('source') or {}).get('display_name')
        res.append([w.get('publication_year'),w.get('title'),w.get('doi'),src,w.get('cited_by_count')])
    return j['meta']['count'],res,None
def crossref(q):
    u='https://api.crossref.org/works?query.bibliographic='+urllib.parse.quote(q)+'&rows=0'
    t=get(u)
    if t.startswith('ERR'): return None
    return json.loads(t)['message']['total-results']
def arxiv(q):
    terms=' AND '.join('all:%s'%w for w in q.split())
    u='https://export.arxiv.org/api/query?search_query='+urllib.parse.quote(terms)+'&max_results=5'
    t=get(u)
    if t.startswith('ERR'): return None,[]
    m=re.search(r'<opensearch:totalResults[^>]*>(\d+)',t)
    titles=re.findall(r'<entry>.*?<id>(.*?)</id>.*?<title>(.*?)</title>',t,re.S)
    return (int(m.group(1)) if m else None),[(i.strip(),' '.join(x.split())) for i,x in titles]
def s2(q):
    u='https://api.semanticscholar.org/graph/v1/paper/search?query='+urllib.parse.quote(q)+'&limit=8&fields=title,year,venue,externalIds'
    t=get(u,tries=4)
    if t.startswith('ERR'): return None,[],t
    j=json.loads(t)
    return j.get('total'),[[p.get('year'),p.get('title'),(p.get('externalIds') or {}).get('DOI'),p.get('venue')] for p in j.get('data',[])],None
qs=json.load(open(sys.argv[1])); out=[]
for cand,q in qs:
    oa_n,oa,e1=openalex(q); time.sleep(0.3)
    cr=crossref(q); time.sleep(0.3)
    ax_n,ax=arxiv(q); time.sleep(3.2)
    s_n,s,e2=s2(q); time.sleep(4)
    out.append(dict(cand=cand,q=q,oa_n=oa_n,cr_n=cr,ax_n=ax_n,s2_n=s_n,oa=oa,ax=ax,s2=s,err=[e1,e2]))
    print(cand,'|',q,'|',oa_n,cr,ax_n,s_n,flush=True); json.dump(out,open(sys.argv[2],'w'),indent=0)

