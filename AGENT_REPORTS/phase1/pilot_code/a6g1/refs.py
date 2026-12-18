import json, urllib.request, urllib.parse, sys
UA={'User-Agent':'research-client/1.0'}
def get(u):
    try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30))
    except Exception as e: return {'err':str(e)}
for d in ['10.1109/MCS.2006.1636313','10.1109/TSP.2016.2568161','10.1109/TSG.2016.2571982','10.1175/MWR-D-12-00281.1','10.1109/tsg.2024.3383804']:
    r=get('https://api.crossref.org/works/'+d); m=r.get('message',{})
    print(d,'|',(m.get('title') or ['?'])[0][:110],'|',(m.get('container-title') or ['?'])[0][:40],'|',m.get('issued',{}).get('date-parts'),'|',(m.get('author') or [{}])[0].get('family'), r.get('err',''))
for q in ['iterative learning control voltage distribution network photovoltaic','repetitive control reactive power voltage regulation distribution','meta-learning service restoration distribution network','meta-learning voltage control topology change','feedback optimization prediction correction voltage','reinforcement learning service restoration distribution topology','learning-based voltage control after reconfiguration restoration']:
    r=get('https://api.openalex.org/works?per-page=5&filter=from_publication_date:2015-01-01,title_and_abstract.search:'+urllib.parse.quote(q))
    print('\nOA',q,'->',r.get('meta',{}).get('count'),r.get('err',''))
    for w in r.get('results',[]): print('   ',w.get('publication_year'),(w.get('title') or '')[:100],'|',w.get('doi'))
r=get('http://export.arxiv.org/api/query?id_list=1706.08840')
print('\narXiv 1706.08840', 'Gradient Episodic Memory' in str(r) if isinstance(r,dict) else '')
