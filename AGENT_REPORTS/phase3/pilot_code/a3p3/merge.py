import csv,json,re,collections
base='/home/user/resilient-grid-nl-research/AGENT_REPORTS/'
fs=['phase0/A3_literature_map.csv','phase0/gate0/A3_literature_addendum.csv','phase1/gate1/A3_gate1_literature_addendum.csv']
cr=json.load(open('crossref_batch.json'))
COLS=['id','cluster','title','authors','year','venue','doi','arxiv_id','url','verified','verification_source','relevance_note']
EXTRA=['merged_ids','source_files','errata_applied','fr1_2_anchor','energies_mdpi','p3_check']
rows=[]
for f in fs:
    for x in csv.DictReader(open(base+f,encoding='utf-8')):
        x={k:x[k] for k in COLS}; x['source_files']=f; x['merged_ids']=x['id']; rows.append(x)
byid={x['id']:x for x in rows}
# merge groups: (primary, [absorbed]) ; DOI/arXiv dupes + title dupes (X12: one entry per work, archival version)
groups=[('E-C1-01',['C1-01'],'same arXiv 2512.24695; E-C1-01 is the Gate-0 erratum row (NeurIPS DOI)'),
        ('G1-039',['G0-123'],'same DOI 10.3390/en19041036'),
        ('G1-043',['G0-124'],'same DOI 10.3390/en19071789'),
        ('G0-017',['G0-033'],'same title; archival KDD DOI kept, arXiv id 2406.17818 carried from G0-033 (X12 rule)'),
        ('C5-07',['C5-14'],'same title; archival PESGM 2026 DOI kept, arXiv id 2511.22343 carried from C5-14 (X12 rule)')]
drop=set()
for p,abs_,why in groups:
    P=byid[p]
    for a in abs_:
        A=byid[a]; drop.add(a)
        assert re.sub(r'[^a-z0-9]','',P['title'].lower())==re.sub(r'[^a-z0-9]','',A['title'].lower()),(p,a)
        if not P['arxiv_id'] and A['arxiv_id']: P['arxiv_id']=A['arxiv_id']
        P['merged_ids']+=';'+a; P['source_files']+=';'+A['source_files'] if A['source_files'] not in P['source_files'] else ''
        P['relevance_note']=P['relevance_note']+' || ['+a+'] '+A['relevance_note']
        P['verification_source']=P['verification_source']+' || ['+a+'] '+A['verification_source']
    P['p3_merge']=why
rows=[x for x in rows if x['id'] not in drop]
# errata L1-L6 + Xu author fix (checked; all already applied at source in the Gate-1 addendum)
errata={'G1-028':'L1: EPSR 2027 (vol. 262, 113622), VERIFIED; checked, already applied at source',
 'G1-027':'L2: TCST issue year 2026 (vol. 34); PE strategy noted; checked, already applied at source',
 'G1-015':'L3: issue-year convention (2022); checked, already applied at source',
 'G1-010':'L3: issue-year convention (2024); checked, already applied at source',
 'G1-011':'L3: issue-year convention (2024); checked, already applied at source',
 'G1-017':'L3: issue-year convention (2024); checked, already applied at source',
 'G1-007':'L4/X12: cite CDC 2019 version 10.1109/cdc40024.2019.9029953 (arXiv 1905.07363 is the preprint); checked, already applied at source',
 'G1-058':'L5: no DOI, no abstract; "MPC" unsupported; status PARTIAL kept',
 'G1-049':'L6 + I-032 author fix: four authors incl. Peter W. Sauer; checked, already applied at source',
 'G1-006':'X12: archival CDC 2025 version; arXiv 2503.24151 twin carried',
 'E-C1-01':'Gate-0 erratum: cite NeurIPS 2025 proceedings DOI; arXiv 2512.24695 = long version'}
anchors={'G1-024':'Picallo 2022','G1-049':'Xu 2020','C7-13':'Yeh 2024','G1-008':'Amuda 2026','G1-027':'Li TCST 2026',
 'G1-013':'Zheng 2026','G1-002':'Jena 2025','G1-001':'Liu 2024','G1-003':'Ma 2021','G1-005':'Zagorowska 2023',
 'G1-006':'Chan 2025','G1-007':'Colombino 2019','G1-004':'Talkington 2024','G1-035':'Forssell-Ljung 1999'}
n=lambda t: re.sub(r'[^a-z0-9]','',re.sub('<[^>]+>','',t.lower()))
for x in rows:
    x['errata_applied']=errata.get(x['id'],'')
    x['fr1_2_anchor']=anchors.get(x['id'],'')
    d=x['doi'].strip().lower()
    x['energies_mdpi']=('Energies' if x['venue'].strip()=='Energies' else 'MDPI (other journal)') if d.startswith('10.3390') else ''
    if d and d in cr:
        it=cr[d]; t=(it.get('title') or [''])[0]
        pp=(it.get('published-print') or it.get('issued'))['date-parts'][0][0]
        ok = (n(t)==n(x['title']) or n(t) in n(x['title']) or n(x['title']) in n(t)) and str(pp)==x['year'].strip()
        x['p3_check']=('Crossref batch query 2026-12-18 (A3 P3): title and issue year match' if ok else 'Crossref batch 2026-12-18: MISMATCH')
    elif d:
        x['p3_check']='Not in Crossref (DataCite DOI); source verification kept, not re-checked in P3'
    else:
        x['p3_check']='No DOI; not re-checked in P3; source verification kept'
    if x.get('p3_merge'): x['p3_check']+=' | merge: '+x.pop('p3_merge')
    x.pop('p3_merge',None)
S='A3 P3 2026-12-18'
new=[
 dict(id='P3-001',cluster='C7',title='Adaptive Volt-VAR Control Using Real-Time Grid Sensitivity Estimation for Grid-Connected PV Inverters',authors='D.G. Tharaka; Y.M.Yasiru Navodya; Mandira K.A.S; et al.',year='2026',venue='2026 13th International Conference on Electrical Engineering, Computer Science and Informatics (EECSI)',doi='10.1109/eecsi71504.2026.11801480',arxiv_id='',url='https://doi.org/10.1109/eecsi71504.2026.11801480',verified='YES',verification_source=f'Crossref /works/DOI (title, authors as given in record, 2026-09, pp. 809-813); abstract read via OpenAlex W7241627656 ({S})',relevance_note='Gate 2 (A1/A10/FR). Single-inverter adaptive Volt-VAR: replaces the fixed droop curve by one driven by the real-time PCC dV/dQ sensitivity from incremental V/Q measurements; PSCAD/EMTDC; compared with fixed-characteristic Volt-VAR. No network-level OFO, no stability certificate, no recurring-regime or revisit evaluation in the abstract. Prior art for "adaptive sensitivity-based Volt/VAR"; candidate baseline family (adaptive droop).'),
 dict(id='P3-002',cluster='C8',title='PowerGym: A Reinforcement Learning Environment for Volt-Var Control in Power Distribution Systems',authors='Ting-Han Fan; Xian Yeow Lee; Yubo Wang',year='2022',venue='Learning for Dynamics and Control Conference (L4DC), PMLR 168, pp. 21-33',doi='',arxiv_id='2109.03970',url='https://proceedings.mlr.press/v168/fan22a.html',verified='YES',verification_source=f'arXiv API id_list (title, authors; v1 2021-09-08; comment "L4DC 2022"); OpenAlex W3197610447; PMLR landing page citation meta (L4DC, pp. 21-33, 2022-05-11) ({S})',relevance_note='Gate 2 (A4). Open-source Gym environment for RL Volt-Var control (IEEE 13/34/123/8500-node), objective = losses + voltage violations. Owns "Volt/VAR benchmark/environment"; our paper benchmarks estimators feeding a fixed certified OFO, not RL policies. Cite as related benchmark; title must say what is benchmarked.'),
 dict(id='P3-003',cluster='C3',title='Learning Provably Stable Local Volt/Var Controllers for Efficient Network Operation',authors='Zhenyi Yuan; Guido Cavraro; Manish K. Singh; Jorge Cortés',year='2024',venue='IEEE Transactions on Power Systems',doi='10.1109/tpwrs.2023.3268684',arxiv_id='',url='https://doi.org/10.1109/tpwrs.2023.3268684',verified='YES',verification_source=f'Crossref /works/DOI (title, 4 authors, issue 2024-01, vol. 39, pp. 2066-2079); abstract read via OpenAlex W4366503821 (OpenAlex year 2023 = online) ({S})',relevance_note='Gate 2 (A4/FR). NN surrogates of the ORPF optimal manifold per DER, with conditions enforced in training so local Volt/Var controllers converge globally (stability under linearised PF; AC tests IEEE-37). Owns "provably stable learned Volt/Var"; certificate is on a trained controller, not on an estimator-independent projected OFO. Use "stability-certified" with care; cite as nearest competitor on wording.'),
 dict(id='P3-004',cluster='C7',title='Measurement - Based/Model-Less Estimation of Voltage Sensitivity Coefficients by Feedforward and LSTM Neural Networks in Power Distribution Grids',authors='Robin Henry; Rahul K. Gupta',year='2024',venue='2024 IEEE Texas Power and Energy Conference (TPEC)',doi='10.1109/tpec60005.2024.10472179',arxiv_id='',url='https://doi.org/10.1109/tpec60005.2024.10472179',verified='YES',verification_source=f'Crossref /works/DOI (title, authors, 2024-02-12, pp. 1-6); abstract read via OpenAlex W4393078899 ({S})',relevance_note='Gate 2 (A4). FFNN/LSTM estimation of voltage-magnitude sensitivity coefficients from V, P, Q measurements; robust to measurement noise vs regression (CIGRE benchmark). Estimation-only (no closed loop, no regimes/revisits in abstract). Learned-sensitivity prior art; possible offline-learned estimator baseline.'),
 dict(id='P3-005',cluster='C2',title='Gradient Episodic Memory for Continual Learning',authors="David Lopez-Paz; Marc'Aurelio Ranzato",year='2017',venue='Advances in Neural Information Processing Systems 30 (NIPS 2017)',doi='',arxiv_id='1706.08840',url='https://proceedings.neurips.cc/paper_files/paper/2017/hash/f87522788a2be2d171666752f97ddebb-Abstract.html',verified='YES',verification_source=f'arXiv API id_list (title, authors, comment "Published at NIPS 2017"); OpenAlex W2734314755; NeurIPS proceedings landing page citation meta (NeurIPS vol. 30, 2017); FULL TEXT read (arXiv v6 PDF) ({S})',relevance_note='FR1-3. Defines the continual-learning protocol: accuracy matrix R (R_ij = test performance on task j after task i), ACC, BWT (forgetting), FWT; single-pass, task-descriptor setting; GEM as episodic-memory method. Source of the protocol metrics mapped to J_rev / J_mix / post-event metrics (see A3_bibliography_and_protocol.md section 3).'),
 dict(id='P3-006',cluster='C6',title='Impact of Information and Communication Technology Limitations on Microgrid Operation',authors='Mahmoud Saleh; Yusef Esa; Mohamed El Hariri; Ahmed Mohamed',year='2019',venue='Energies',doi='10.3390/en12152926',arxiv_id='',url='https://doi.org/10.3390/en12152926',verified='YES',verification_source=f'Crossref /works/DOI (title, 4 authors, Energies 12, 2926, 2019-07-30); abstract read via OpenAlex ({S}); also FR-checked at Gate 1',relevance_note='Gate 1 (A2/FR). Review of ICT degradation effects on microgrid control plus a DC-microgrid latency case study. Energies source for the degraded-communication premise; it does NOT establish switch-state label latency to local DER controllers after restoration (KR-1 needs a separate source; see A7).'),
 dict(id='P3-007',cluster='C8',title='Benchmarking Physics-Guided Learning Against Explicit Control for Fuel Cell Hybrid Vehicle Energy Management: A Vehicle-Level Evaluation Protocol at Moderate Ambient Temperature',authors='Noussiba Hadil Alleug; Said Khoudiri; Abdelkader Khoudiri; et al.',year='2026',venue='Energies',doi='10.3390/en19235922',arxiv_id='',url='https://doi.org/10.3390/en19235922',verified='YES',verification_source=f'Crossref /works/DOI (title, authors, Energies 19, 5922, 2026-12-04); abstract read via OpenAlex ({S}); also FR-checked at Gate 1',relevance_note='Gate 1 (FR). Energies precedent for an outcome-neutral benchmarking/evaluation-protocol article in which the explicit prior beats the learned policy (Holm-adjusted p = 0.002) and the null is reported. Not grid control, not in this SI. Supports the C-O2R article type and the honest-null reporting.'),
]
for x in new:
    x.update(merged_ids=x['id'],source_files='new in phase3 (A3 P3)',errata_applied='',fr1_2_anchor='',
             energies_mdpi=('Energies' if x['venue']=='Energies' else ''),p3_check='Verified in this phase (see verification_source)')
rows+=new
# anchor note for Forssell-Ljung
for x in rows:
    if x['id']=='G1-035': x['p3_check']+=' | abstract not available (OpenAlex/Semantic Scholar elided; ScienceDirect 403; DiVA OA copy host blocked)'
w=csv.DictWriter(open(base+'phase3/A3_bibliography_master.csv','w',encoding='utf-8',newline=''),fieldnames=COLS+EXTRA)
w.writeheader(); [w.writerow(x) for x in rows]
c=collections.Counter(x['verified'] for x in rows)
print(len(rows),c,'energies',sum(1 for x in rows if x['energies_mdpi']=='Energies'),'mdpi',sum(1 for x in rows if x['energies_mdpi']),'anchors',sum(1 for x in rows if x['fr1_2_anchor']))
print(collections.Counter(x['p3_check'].split(' |')[0] for x in rows))
