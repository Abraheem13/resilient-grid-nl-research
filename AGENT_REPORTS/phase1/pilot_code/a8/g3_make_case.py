"""Build 'Kundur-GFM25': kundur_full.xlsx with synchronous unit G2 (GENROU_2 + TGOV1_2 + EXDC2_2, bus 2, 900 MVA,
700 MW) replaced by a grid-forming inverter (REGF1 droop or REGF2 VSM) attached to the same PV static gen.
All GFM parameters are ANDES 2.0.0 model defaults unless given as key=value args.
usage: g3_make_case.py MODEL OUT.xlsx [key=value ...]"""
import sys, pandas as pd, andes
model, out = sys.argv[1], sys.argv[2]
over = {k: float(v) for k, v in (a.split('=') for a in sys.argv[3:])}
src = andes.get_case("kundur/kundur_full.xlsx")
x = pd.read_excel(src, sheet_name=None)
x['GENROU'] = x['GENROU'][x['GENROU'].idx != 2]
x['TGOV1'] = x['TGOV1'][x['TGOV1'].syn != 2]
x['EXDC2'] = x['EXDC2'][x['EXDC2'].syn != 2]
row = dict(idx=1, u=1, name='GFM_G2', bus=2, gen=2, Sn=900.0); row.update(over)
x[model] = pd.DataFrame([row])
with pd.ExcelWriter(out) as w:
    for k, d in x.items(): d.to_excel(w, sheet_name=k, index=False)
print("wrote", out, model, row)
