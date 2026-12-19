import json, urllib.request, sys
UA = {'User-Agent': 'research-client/1.0'}
def get(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30) as r: return json.load(r)
    except Exception as e: return {'ERR': str(e)}
def inv(ab):
    if not ab: return None
    pos = sorted((p, w) for w, ps in ab.items() for p in ps); return ' '.join(w for _, w in pos)
dois = ['10.1016/j.epsr.2020.106782', '10.1016/j.arcontrol.2024.100941', '10.1016/j.epsr.2022.108405',
        '10.23919/ecc65951.2025.11186978', '10.1109/tcns.2019.2906916', '10.1109/tac.2026.3693174']
for d in dois:
    c = get('https://api.crossref.org/works/' + d)
    if 'ERR' in c: print(d, 'CROSSREF', c['ERR']); continue
    m = c['message']; au = '; '.join((a.get('family') or '') for a in m.get('author', []))
    dt = m.get('issued', {}).get('date-parts', [[None]])[0]
    print('CROSSREF', d, '|', (m.get('title') or [''])[0], '|', (m.get('container-title') or [''])[0], '|', dt, '|', au)
    o = get('https://api.openalex.org/works/doi:' + d)
    ab = inv(o.get('abstract_inverted_index')) if 'ERR' not in o else None
    print('  OPENALEX abstract:', (ab[:900] if ab else 'none'))
