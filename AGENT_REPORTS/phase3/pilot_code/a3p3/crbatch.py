import csv,json,urllib.request,urllib.parse,time,sys
UA={'User-Agent':'research-client/1.0'}
base='/home/user/resilient-grid-nl-research/AGENT_REPORTS/'
fs=['phase0/A3_literature_map.csv','phase0/gate0/A3_literature_addendum.csv','phase1/gate1/A3_gate1_literature_addendum.csv']
dois=sorted({x['doi'].strip().lower() for f in fs for x in csv.DictReader(open(base+f,encoding='utf-8')) if x['doi'].strip()})
print(len(dois))
out={}
for i in range(0,len(dois),40):
    chunk=dois[i:i+40]
    q=','.join('doi:'+d for d in chunk)
    u='https://api.crossref.org/works?'+urllib.parse.urlencode({'filter':q,'rows':100,'select':'DOI,title,issued,published-print,published-online,container-title,author,type'})
    for t in range(4):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read(); break
        except Exception as e:
            print('ERR',e,file=sys.stderr); time.sleep(10)
    else: continue
    for it in json.loads(b)['message']['items']:
        out[it['DOI'].lower()]=it
    time.sleep(2)
json.dump(out,open('crossref_batch.json','w'))
print('found',len(out),'missing',[d for d in dois if d not in out])
