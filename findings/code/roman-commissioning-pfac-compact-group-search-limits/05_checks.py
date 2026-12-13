import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, requests, csv, io, urllib.parse, time, subprocess
V=pd.read_csv("work/muse_compactgroups/pixel_verdicts.csv")
S=pd.read_csv("work/muse_compactgroups/system_verdicts.csv")
U=V.drop_duplicates("sid").copy()
def sep_as(ra1,dec1,ra2,dec2):
    return 3600*np.hypot((np.asarray(ra1)-np.asarray(ra2))*np.cos(np.radians(np.asarray(dec2))), np.asarray(dec1)-np.asarray(dec2))
M=pd.read_csv("work/muse_mergers/classifications.csv"); M=M[M.prog==1084]
C700=pd.read_csv("work/muse_clusters/results/candidates3_1084.csv")
try:
    S854=pd.read_csv("work/muse_triplets/system_verdicts.csv"); s854=set()
    for m in S854.members.astype(str):
        s854.update(int(x) for x in m.split(";") if x.strip().isdigit())
except Exception as e:
    s854=set(); print("PR854 overlap read fail",e)
hits=[]
for r in U.itertuples():
    d=sep_as(r.ra,r.dec,M.ra.values,M.dec.values); j=int(np.argmin(d)) if len(d) else -1
    h=f"{M.code.values[j]}@{d[j]:.1f}as" if j>=0 and d[j]<10 else f"none<10as nearest {d[j]:.1f}as" if j>=0 else "no1084rows"
    h+=f" | PR854member={'yes' if int(r.sid) in s854 else 'no'}"
    hits.append(h)
U["mergers_match_10as"]=hits
grp700={}
for r in S.itertuples():
    d=sep_as(r.ra_cen,r.dec_cen,C700.ra.values,C700.dec.values); j=int(np.argmin(d))
    grp700[int(r.sysidx)]=f"OVERLAP-PR700 nearest {d[j]:.1f}as" if d[j]<90 else f"none<90as nearest {d[j]:.1f}as"
U.rename(columns={"sid":"id"})[["id","ra","dec"]].to_csv("work/muse_compactgroups/skydex_input.csv",index=False)
r=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv","work/muse_compactgroups/skydex_input.csv","--ra-col","ra","--dec-col","dec","--id-col","id","--radius","10","--out","work/muse_compactgroups/skydex_matches.csv"],capture_output=True,text=True)
print("skydex rc",r.returncode); print(r.stdout[-3000:]); print(r.stderr[-1000:])
sky=""
try: sky=open("work/muse_compactgroups/skydex_matches.csv").read()
except Exception as e: sky=f"FAIL {e}"
H={"User-Agent":"astro-catalog-client/1.0"}
def tap(q):
    url="https://simbad.harvard.edu/simbad/sim-tap/sync?"+urllib.parse.urlencode({"request":"doQuery","lang":"ADQL","query":q,"format":"csv"})
    rr=requests.get(url,headers=H,timeout=120)
    if rr.status_code!=200: return f"HTTP {rr.status_code}"
    txt=rr.text.strip(); return list(csv.DictReader(io.StringIO(txt))) if txt else []
try: ctrl=tap("SELECT main_id, ra, dec, otype FROM basic WHERE main_id='NGC 6543'")
except Exception as e: ctrl=f"FAIL {e}"
print("SIMBAD CONTROL",ctrl,flush=True)
srows=[]
for r in U.itertuples():
    q=f"SELECT TOP 5 main_id, ra, dec, otype FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r.ra},{r.dec},{10/3600}))"
    try: res=tap(q)
    except Exception as e: res=f"FAIL {e}"
    srows.append(dict(sid=int(r.sid),simbad_10as=str(res))); print(int(r.sid),res,flush=True); time.sleep(0.3)
cenrows=[]
for r in S.itertuples():
    q=f"SELECT TOP 5 main_id, ra, dec, otype FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r.ra_cen},{r.dec_cen},{60/3600}))"
    try: res=tap(q)
    except Exception as e: res=f"FAIL {e}"
    cenrows.append(dict(sysidx=int(r.sysidx),centroid_simbad_60as=str(res))); print("cen",int(r.sysidx),res,flush=True); time.sleep(0.3)
U["simbad_10as"]=[x["simbad_10as"] for x in srows]
def group_suspect(resstr):
    t=str(resstr); return any(k in t for k in ["ClG","CGG","[SPD2011]","[SDSSCGB","NSC J","GClG"])
gmap={x["sid"]:group_suspect(x["simbad_10as"]) for x in srows}
cenmap={x["sysidx"]:group_suspect(x["centroid_simbad_60as"]) for x in cenrows}
V["simbad_10as"]=[next((x["simbad_10as"] for x in srows if x["sid"]==s),"not checked") for s in V.sid]
V["group_suspect_member"]=[bool(gmap.get(int(s),False)) for s in V.sid]
gs=V.groupby("sysidx")["group_suspect_member"].max()
V["group_known_group_suspect"]=[bool(gs.get(si,False) or cenmap.get(int(si),False)) for si in V.sysidx]
mm=dict(zip(U.sid,U.mergers_match_10as)); V["mergers_match_10as"]=[mm.get(s,"") for s in V.sid]
V["pr700_overlap"]=[grp700.get(int(si),"") for si in V.sysidx]
cmap={x["sysidx"]:x["centroid_simbad_60as"] for x in cenrows}; V["centroid_simbad_60as"]=[cmap.get(int(si),"") for si in V.sysidx]
V.to_csv("work/muse_compactgroups/pixel_verdicts_checked.csv",index=False)
S2=S.copy()
S2["known_group_suspect"]=[bool(gs.get(int(si),False) or cenmap.get(int(si),False)) for si in S2.sysidx]
S2["pr700_overlap"]=[grp700.get(int(si),"") for si in S2.sysidx]
S2["centroid_simbad_60as"]=[cmap.get(int(si),"") for si in S2.sysidx]
S2.to_csv("work/muse_compactgroups/system_verdicts_checked.csv",index=False)
with open("work/muse_compactgroups/simbad_log.txt","w") as f:
    f.write(f"control NGC6543 2026-12-13: {ctrl}\nskydex_matches.csv---\n{sky}\n")
    for x in srows: f.write(f"{x['sid']}: {x['simbad_10as']}\n")
    f.write("\ncentroids 60as:\n")
    for x in cenrows: f.write(f"{x['sysidx']}: {x['centroid_simbad_60as']}\n")
    susp=[int(k) for k,v in S2.set_index("sysidx")["known_group_suspect"].items() if v]
    f.write(f"\nknown-group suspect groups (sysidx): {susp}\nPR700 overlaps: {grp700}\n")
print("done",len(V),len(U),"suspect",[int(k) for k,v in S2.set_index("sysidx")["known_group_suspect"].items() if v])
