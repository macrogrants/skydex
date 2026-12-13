import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Per-deduped-passer disposition: SIMBAD box-sample nearest <2as, pixel/latent
# verdicts for cap-48 subset, Skydex match.py, +60as shifted SIMBAD control.
import numpy as np, pandas as pd, subprocess, sys, collections
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_bulgepn"
P=pd.read_parquet(f"{W}/passers_allcols.parquet")
try: PX=pd.read_csv(f"{W}/pixel_checks.csv")
except Exception: PX=pd.DataFrame()
px={}; lat={}
if len(PX):
    for _,r in PX.iterrows():
        px[(round(float(r.ra),6),round(float(r.dec),6))]=bool(r.pixel_pass)
        lat[(round(float(r.ra),6),round(float(r.dec),6))]=bool(r.latent_pass) if "latent_pass" in PX.columns else ""
sim=pd.read_csv(f"{W}/simbad_box.csv")
def nearest(ra,dec,off=0.0):
    if not len(sim): return ("",np.nan,np.nan)
    dra=ra; ddec=dec+off/3600.
    xy=np.c_[sim.ra.to_numpy()*np.cos(np.radians(sim.dec.to_numpy())),sim.dec.to_numpy()]*3600
    q=np.array([dra*np.cos(np.radians(ddec)),ddec])*3600
    d,j=cKDTree(xy).query(q,k=1)
    return (str(sim.main_id.iloc[j]),str(sim.otype.iloc[j]),float(d))
rows=[]
for _,r in P.iterrows():
    sid,ot,sep=nearest(float(r.ra),float(r.dec))
    if not np.isfinite(sep) or sep>=2.0: oc="unmatched (box sample)"
    elif ot=="PN": oc="known PN"
    elif ot=="HII": oc="known HII"
    elif ot in ("Be*","Em*","WR"): oc="known emission star"
    else: oc="other catalogued (box sample)"
    key=(round(float(r.ra),6),round(float(r.dec),6)); checked=key in px; pp=px.get(key,False)
    cn="c106_158" if r.subfield=="P1" else ("c_062_184" if r.subfield=="P2" else "c_087_213")
    c2=float(r.c129_158) if r.subfield=="P1" else np.nan
    nn=float(r.nn158) if r.subfield=="P1" else float(r.nn_ref)
    sharp=float(r.sharp158) if r.subfield=="P1" else float(r.sharp_ref)
    ext=bool(r.ext158) if r.subfield=="P1" else bool(r.ext_ref)
    if checked and not pp: disp="artefact (pixel fail)"
    elif checked and pp and oc!="unmatched (box sample)": disp=oc+" (pixel pass)"
    elif checked and pp: disp="unmatched pixel-pass (not promoted)"
    elif oc!="unmatched (box sample)": disp=oc+" (catalogue only; pixel not checked, cap 48)"
    else: disp="unmatched (catalogue only; pixel not checked)"
    rows.append(dict(subfield=r.subfield,ra=r.ra,dec=r.dec,m_ref=r.m_ref,c_primary=float(r[cn]),c_secondary=c2,
        sig=r.sig,nn_as=nn,sharp_ref=sharp,ext_ref=ext,simbad_id=sid if sep<2 else "",simbad_otype=ot if sep<2 else "",
        simbad_sep=sep,pixel_checked=checked,pixel_pass=(pp if checked else ""),latent_pass=(lat.get(key,"") if checked else ""),
        disposition=disp))
D=pd.DataFrame(rows); D.to_csv(f"{W}/disposition.csv",index=False)
print("dispositions:",collections.Counter(D.disposition).most_common() if len(D) else {},flush=True)
print("by subfield:",D.groupby(["subfield","disposition"]).size().to_dict() if len(D) else {},flush=True)
def n_real(off):
    n=0
    for _,r in P.iterrows():
        _,_,sep=nearest(float(r.ra),float(r.dec),off)
        if sep<2: n+=1
    return n
srows=[dict(control="simbad_lt2as_real",n=n_real(0)),dict(control="simbad_lt2as_decplus60as",n=n_real(60))]
if len(PX):
    inp=PX[["ra","dec"]].copy(); inp["id"]=[f"pix{i}" for i in range(len(inp))]
    inp.to_csv(f"{W}/skydex_input.csv",index=False)
    try:
        out=subprocess.run([sys.executable,f"{ROOT}/code/skydex/match.py","--csv",f"{W}/skydex_input.csv","ra","dec","id","10"],capture_output=True,text=True,timeout=600,cwd=ROOT)
        open(f"{W}/skydex_matches.txt","w").write(out.stdout+"\nSTDERR\n"+out.stderr)
        srows.append(dict(control="skydex_match_lines_lt10as_pixel_subset",n=int(out.stdout.count("roman-"))))
        print("skydex rc",out.returncode,"lines",len(out.stdout.splitlines()),flush=True)
    except Exception as ex: print("skydex match failed",type(ex).__name__,ex,flush=True)
pd.DataFrame(srows).to_csv(f"{W}/known_checks.csv",index=False); print(srows,flush=True)
print("done disposition",flush=True)
