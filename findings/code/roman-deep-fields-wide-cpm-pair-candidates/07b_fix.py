import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import csv, io, math
import pandas as pd
h=pd.read_csv("work/muse_deepwidebin/headline_candidates.csv")
sim=pd.read_csv("work/muse_deepwidebin/simbad_headline.csv")
sim4=pd.read_csv("work/muse_deepwidebin/simbad_dr4pos_headline.csv")
pool=pd.concat([pd.read_parquet(f"work/muse_deepwidebin/pool_{p}.parquet") for p in (1049,1062,1084)])
by={int(r.source_id):r for r in pool.itertuples()}
def parse(txt,ra,dec):
    cands=[]
    if not txt or "no rows" in txt: return cands
    for ln in txt.split(" | "):
        ln=ln.split(" [d=")[0]
        try:
            row=list(csv.reader(io.StringIO(ln)))[0]
            name,otype,r2,d2=row[0],row[1],float(row[2]),float(row[3])
        except Exception: continue
        dist=math.hypot((r2-ra)*math.cos(math.radians(dec)),d2-dec)*3600
        cands.append((dist,name,otype))
    return cands
def best(pair,who,ra,dec):
    cand=[]
    a=sim[(sim.pair==pair)&(sim.who==who)].simbad.values
    b=sim4[(sim4.pair==pair)&(sim4.who==who)].simbad_dr4pos.values
    if len(a): cand+=parse(a[0],ra,dec)
    if len(b): cand+=parse(b[0],ra,dec)
    star=[c for c in cand if c[2] in ("*","PM*","WD*","**")]
    star.sort(key=lambda c:c[0])
    if star: return f"{star[0][1]} ({star[0][2]}, {star[0][0]:.1f}arcsec)"
    return "no SIMBAD row"
tab=pd.read_csv("work/muse_deepwidebin/headline_table.csv")
for i,r in h.iterrows():
    lab=f"{int(r.prog)}_{int(r.rank_in_field)}"
    g1=by[int(r.sid1)]; g2=by[int(r.sid2)]
    m=tab.pair==lab
    tab.loc[m,"simbad1"]=best(lab,"comp1",float(g1.ra),float(g1.dec))
    tab.loc[m,"simbad2"]=best(lab,"comp2",float(g2.ra),float(g2.dec))
tab.to_csv("work/muse_deepwidebin/headline_table.csv",index=False)
print(tab[["pair","simbad1","simbad2"]].to_string(index=False))
print("DONE07b")
