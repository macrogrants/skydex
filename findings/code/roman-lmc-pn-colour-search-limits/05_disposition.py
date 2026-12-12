import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Per-passer catalogue disposition (frozen in RULES.md): nearest SIMBAD cone
# object <2 arcsec (own cone sample: PN/HII/Be*/Em*/WR only), pixel verdict
# for the cap-172 subset, Skydex match.py for the pixel-checked subset, and a
# +60 arcsec Dec-shifted SIMBAD control. No passer is promoted here.
import numpy as np, pandas as pd, subprocess, sys, collections
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcpn"
P=pd.read_csv(f"{W}/passers.csv")
try: PX=pd.read_csv(f"{W}/pixel_checks.csv")
except Exception: PX=pd.DataFrame()
pxpass={}
if len(PX):
    for _,r in PX.iterrows(): pxpass[(round(float(r.ra),6),round(float(r.dec),6))]=bool(r.pixel_pass)
def oclass(ot,sep):
    if not np.isfinite(sep) or sep>=2.0: return "unmatched (cone sample)"
    if ot=="PN": return "known PN"
    if ot=="HII": return "known HII"
    if ot in ("Be*","Em*","WR"): return "known emission star"
    return "other catalogued (cone sample)"
rows=[]
for _,r in P.iterrows():
    oc=oclass(r.simbad_otype,r.simbad_sep)
    key=(round(float(r.ra),6),round(float(r.dec),6))
    checked=key in pxpass; pp=pxpass.get(key,False)
    if checked and not pp: disp="artefact (pixel fail)"
    elif checked and pp and oc!="unmatched (cone sample)": disp=oc+" (pixel pass)"
    elif checked and pp: disp="unmatched pixel-pass (not promoted)"
    elif oc!="unmatched (cone sample)": disp=oc+" (catalogue only; pixel not checked, cap 172)"
    else: disp="unmatched (catalogue only; pixel not checked)"
    rows.append(dict(ra=r.ra,dec=r.dec,det=r.det,m_f158=r.m_f158,c062_158=r.c062_158,c087_158=r.c087_158,
        c106_158=r.c106_158,c129_158=r.c129_158,c158_184=r.c158_184,c158_213=r.c158_213,
        sigmin_ir=r.sigmin_ir,nn_as=r.nn_as,sharp_f146=r.sharp_f146,ext_f146=r.ext_f146,r50_f146=r.r50_f146,
        simbad_id=r.simbad_id,simbad_otype=r.simbad_otype,simbad_sep=r.simbad_sep,
        pixel_checked=checked,pixel_pass=(pp if checked else ""),disposition=disp))
D=pd.DataFrame(rows); D.to_csv(f"{W}/disposition.csv",index=False)
print("dispositions:",collections.Counter(D.disposition).most_common(),flush=True)
# shifted +60as control using the same cone sample
sim=pd.read_csv(f"{W}/simbad_cone045.csv")
tree=cKDTree(np.c_[sim.ra.to_numpy()*np.cos(np.radians(sim.dec.to_numpy())),sim.dec.to_numpy()]*3600)
def nmatch(dec_off):
    if not len(P): return 0
    q=np.c_[P.ra.to_numpy()*np.cos(np.radians(P.dec.to_numpy()+dec_off/3600.))*3600,(P.dec.to_numpy()+dec_off/3600.)*3600]
    sd,_=tree.query(q,k=1); return int((sd<2).sum())
srows=[dict(control="simbad_lt2as_real",n=nmatch(0)),dict(control="simbad_lt2as_decplus60as",n=nmatch(60))]
if len(PX):
    inp=PX[["ra","dec"]].copy(); inp["id"]=[f"pix{i}" for i in range(len(inp))]
    inp.to_csv(f"{W}/skydex_input.csv",index=False)
    try:
        out=subprocess.run([sys.executable,f"{ROOT}/code/skydex/match.py","--csv",f"{W}/skydex_input.csv","ra","dec","id","10"],
                           capture_output=True,text=True,timeout=600,cwd=ROOT)
        open(f"{W}/skydex_matches.txt","w").write(out.stdout+"\nSTDERR\n"+out.stderr)
        srows.append(dict(control="skydex_match_lines_lt10as_pixel_subset",n=int(out.stdout.count("roman-"))))
        print("skydex rc",out.returncode,"lines",len(out.stdout.splitlines()),flush=True)
    except Exception as ex:
        print("skydex match failed",type(ex).__name__,ex,flush=True)
pd.DataFrame(srows).to_csv(f"{W}/known_checks.csv",index=False)
print(srows,flush=True); print("done disposition")
