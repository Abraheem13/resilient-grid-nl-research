d33=dict(B0=.241,B2=.640,B6=1.113,proj=.105,plant=.091); dmv=dict(B0=.484,B2=.801,B6=.800,proj=.156,plant=.124)
def per_day(a,d,cons):
    if a=="B1": return d["B0"]-d["proj"]
    if a in("B5","B8"): return d["B0"]
    if a in("B2","B3","B4"): return d["B2"]
    if a=="B6": return d["B6"]
    return (max(d["B2"],d["B6"]) if cons else d["B2"])+0.30
off33c=dict(B4=.1,B9=17.5,B10=197.0,N0=22.9,N1=98.5,N2=29.5,N3=108.1)
off33k=dict(B4=.1,B9=17.5,B10=197.0,N0=22.9,N1=110.1,N2=36.8,N3=130.4)
offmvc=dict(B4=0.0,N3=83.5); offmvk=dict(B4=0.0,N3=83.5*130.4/108.1)
T=lambda a: 64 if a.startswith("N") else 32
def tp(arms,d,setup,offc,offk):
    rows=[];tot=[0,0,0,0]
    for a in arms:
        c=[T(a)*(3*30*per_day(a,d,k)+3*setup)/3600 for k in(0,1)]
        o=[T(a)*oc.get(a,0)/3600 for oc in(offc,offk)]
        rows.append((a,T(a),c[0],c[1],o[0],o[1]))
        tot=[tot[0]+c[0],tot[1]+c[1],tot[2]+o[0],tot[3]+o[1]]
    ref=3*(30*(d["plant"]+d["B0"])+2*setup)/3600
    for r in rows: print("%-4s %3d run %.2f/%.2f  offline %.2f/%.2f"%r)
    print("refs %.2f"%ref); print("TOTAL run %.1f/%.1f offline %.1f/%.1f all %.1f/%.1f"%(tot[0]+ref,tot[1]+ref,tot[2],tot[3],tot[0]+ref+tot[2],tot[1]+ref+tot[3]))
tp(["B1","B2","B3","B4","B5","B6","B8","B9","B10","N0","N1","N2","N3"],d33,8.6,off33c,off33k)
tp(["B1","B2","B4","B5","B6","N3"],dmv,20,offmvc,offmvk)
print("B3 calib", 32*3*(30*.64+8.6)/3600)
print("eval offline once/arm", sum(off33k.values())/3600, sum(offmvk.values())/3600)
