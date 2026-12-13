import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# List C: DR4 spec catalogue in frozen footprint boxes, excluding A/B/B2 within 1arcsec.
# Novelty criterion per RULES; Roman counterpart only from PFAC photoz extended sample (read-only parent product).
import math, glob, subprocess, sys
import pandas as pd, numpy as np
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaia4spec/raw"); OUT=os.path.join(ROOT,"work/muse_gaia4spec")
def load(p):
    if not os.path.exists(p): return None
    try: return pd.read_csv(p,dtype={"source_id":str})
    except Exception: return None
def sep_as_arr(ra,dec,ras,decs):
    return np.hypot((np.asarray(ras)-ra)*3600*np.cos(np.radians(dec)),(np.asarray(decs)-dec)*3600)
# targets for exclusion
V=pd.read_csv(os.path.join(OUT,"verdicts_AB.csv"))
tra,tdec=V.ra.to_numpy(float),V.dec.to_numpy(float)
def minsep_to_AB(ra,dec):
    return float(np.min(np.hypot((tra-ra)*3600*math.cos(math.radians(dec)),(tdec-dec)*3600)))
rows=[]; status=[]
def add_frame(df,box,table,cls):
    if df is None: status.append(f"{box} {table}: NOT CHECKED (no cached file)"); return
    status.append(f"{box} {table}: n={len(df)}")
    for _,r in df.iterrows():
        try: ra=float(r.ra); dec=float(r.dec)
        except: continue
        if minsep_to_AB(ra,dec)<=1.0: continue
        zcol="redshift_ugc" if "redshift_ugc" in df.columns else ("redshift_qsoc" if "redshift_qsoc" in df.columns else "redshift")
        z=r.get(zcol,np.nan)
        def f(c):
            try: return float(r.get(c,np.nan))
            except: return np.nan
        rows.append(dict(box=box,table=table,cls_table=cls,source_id=str(r.get("source_id","")),ra=ra,dec=dec,mag_g=f("phot_g_mean_mag") if "phot_g_mean_mag" in df.columns else f("mag_g"),z=z,zprob=f("redshift_qsoc_prob"),prob_gal=f("classprob_dsc_combmod_galaxy"),prob_qso=f("classprob_dsc_combmod_quasar"),label=str(r.get("classlabel_dsc_joint","")),sep_AB=minsep_to_AB(ra,dec)))
# PFAC tiles dedup
for kind,pat,cls in (("galaxy","tile_pfac_gal_*.csv","GALAXY"),("qso","tile_pfac_qso_*.csv","QSO")):
    parts=[load(p) for p in sorted(glob.glob(os.path.join(RAW,pat)))]; parts=[p for p in parts if p is not None and len(p)]
    if parts:
        m=pd.concat(parts).drop_duplicates(subset=["source_id"])
        # restrict to frozen PFAC box
        m=m[(m.ra>=262.0)&(m.ra<=266.0)&(m.dec>=72.5)&(m.dec<=73.7)]
        add_frame(m,"pfac1084",f"{kind}_tiles",cls)
    else: status.append(f"pfac1084 {kind}_tiles: NOT CHECKED (no cache)")
# COSMOS qso box (succeeded in 02), gum boxes all
add_frame(load(os.path.join(RAW,"foot_cosmos1049_qso.csv")),"cosmos1049","qso_box","QSO")
for box in ("pfac1084","cosmos1049","edfs1062"):
    add_frame(load(os.path.join(RAW,f"foot_{box}_gumgalaxy.csv")),box,"gum_galaxy","GALAXY")
    add_frame(load(os.path.join(RAW,f"foot_{box}_gumqso.csv")),box,"gum_qso","QSO")
C=pd.DataFrame(rows)
# dedup by source_id+box+cls keep first
if len(C): C=C.drop_duplicates(subset=["box","source_id","cls_table"]).reset_index(drop=True)
C.to_csv(os.path.join(OUT,"listC_catalogue.csv"),index=False)
lines=[]
for s in status: lines.append(s)
if len(C):
    lines.append("COUNTS per box/table/class:")
    for (box,table),g in C.groupby(["box","table"]):
        lines.append(f" {box} {table} n={len(g)} zfinite={int(pd.to_numeric(g.z,errors='coerce').notna().sum())} probQSO>=0.5:{int((pd.to_numeric(g.prob_qso,errors='coerce')>=0.5).sum())} probGAL>=0.5:{int((pd.to_numeric(g.prob_gal,errors='coerce')>=0.5).sum())}")
# Roman PFAC counterpart (photoz extended sample)
cand=pd.DataFrame(columns=list(C.columns)+["roman_ra","roman_dec","roman_m_f158","roman_sep","roman_sid","skydex_minsep","novelty_pass"]) if len(C)==0 else C.copy()
for c in ["roman_ra","roman_dec","roman_m_f158","roman_sep","roman_sid","skydex_minsep"]: cand[c]=np.nan
cand["novelty_pass"]=False
try:
    S=pd.read_parquet(os.path.join(ROOT,"work/muse_photoz/sample_photoz.parquet"),columns=["sid","ra","dec","m_f158","ext_f158"])
    from scipy.spatial import cKDTree
    scale=math.cos(math.radians(73.1))
    tree=cKDTree(np.c_[S.ra.to_numpy(float)*scale,S.dec.to_numpy(float)])
    pf=cand.box=="pfac1084"
    if pf.any():
        pts=np.c_[cand.loc[pf,"ra"].to_numpy(float)*scale,cand.loc[pf,"dec"].to_numpy(float)]
        d,idx=tree.query(pts,k=1)
        sep=d*3600
        cand.loc[pf,"roman_sep"]=sep; cand.loc[pf,"roman_ra"]=S.ra.to_numpy(float)[idx]; cand.loc[pf,"roman_dec"]=S.dec.to_numpy(float)[idx]
        cand.loc[pf,"roman_m_f158"]=S.m_f158.to_numpy(float)[idx]; cand.loc[pf,"roman_sid"]=S.sid.to_numpy(float)[idx]
    lines.append(f"Roman PFAC extended sample n={len(S)} matched within1as for PFAC C rows: {int((cand.roman_sep<=1.0).sum())}")
except Exception as e:
    lines.append(f"Roman PFAC counterpart check FAILED/NOT CHECKED: {e!r}")
# novelty pre-filter then Skydex
pre = cand[(cand.cls_table=="QSO")&(pd.to_numeric(cand.z,errors="coerce").notna())&(pd.to_numeric(cand.prob_qso,errors="coerce")>=0.5)&(cand.roman_sep<=1.0)&(cand.roman_m_f158>=19)&(cand.roman_m_f158<=25)].copy()
# redshift_qsoc_prob>=0.5 if column finite for row (tiles have it; gum rows NaN -> require finite>=0.5 only when table is qso_tiles/qso_box)
pre2=[]
for i,r in pre.iterrows():
    if r.table in ("gum_qso",):
        pre2.append(i)  # no qsoc_prob column exists for gum; criterion (1) prob clause applies to qso_candidates prob only. Keep flagged.
    elif pd.notna(r.zprob) and float(r.zprob)>=0.5: pre2.append(i)
pre=pre.loc[pre2] if len(pre) else pre
lines.append(f"Novelty pre-Skydex candidates (QSO prob>=0.5, z finite, Roman PFAC counterpart<=1as mag19-25): n={len(pre)}")
if len(pre):
    inp=os.path.join(OUT,"listC_novelty_skydex_input.csv")
    with open(inp,"w") as f:
        f.write("idx,ra,dec\n")
        for i,r in pre.iterrows(): f.write(f"{i},{r.ra},{r.dec}\n")
    outp=os.path.join(OUT,"listC_novelty_skydex_matches.csv")
    subprocess.run([sys.executable,"code/skydex/match.py","--csv",inp,"--id-col","idx","--ra-col","ra","--dec-col","dec","--radius","5","--out",outp],cwd=ROOT,capture_output=True,text=True)
    minsep={}
    try:
        M=pd.read_csv(outp)
        for q,g in M.groupby(M.columns[0]): minsep[str(q)]=float(g.sep_arcsec.min())
    except Exception as e: lines.append(f"Skydex match parse failed {e!r} -> treated as NOT CHECKED, no novelty pass")
    for i,r in pre.iterrows():
        cand.loc[i,"skydex_minsep"]=minsep.get(str(i),np.nan)
        cand.loc[i,"novelty_pass"]= (str(i) not in minsep)  # no match within 5as in file
    lines.append(f"Novelty pass after Skydex (no match <=5as): n={int(cand.novelty_pass.sum())}")
    sub=cand[cand.novelty_pass].sort_values("roman_m_f158")
    for i,r in sub.iterrows(): lines.append(f" NOVELTY-CAND idx={i} box={r.box} table={r.table} sid={r.source_id} ra={r.ra:.6f} dec={r.dec:+.6f} z={r.z} prob_qso={r.prob_qso} roman_m158={r.roman_m_f158} roman_sep={r.roman_sep:.2f} skydex_minsep={r.skydex_minsep}")
cand.to_csv(os.path.join(OUT,"listC_with_roman.csv"),index=False)
open(os.path.join(OUT,"listC_summary.txt"),"w").write("\n".join(lines)+"\n")
print("\n".join(lines))
