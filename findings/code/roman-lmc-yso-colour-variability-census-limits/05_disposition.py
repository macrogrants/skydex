import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Per-passer disposition: SIMBAD cones (<2 arcsec + shifted control), VSX
# TAP attempt, ext groups, pixel verdicts, Skydex input generation.
import numpy as np, pandas as pd, requests, urllib.parse, io
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcyso"
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
P=pd.read_csv(f"{W}/passers_U.csv"); PX=pd.read_csv(f"{W}/pixel_checks.csv")
p(f"TierU C passers={len(P)} pixel rows={len(PX)} amended pass={int(PX.pixel_pass_amended.sum())}")
pixmap={}
for _,r in PX.iterrows(): pixmap[(round(float(r.ra),6),round(float(r.dec),6))]=r
def match_arrays(conefile,ra,dec,radius_as):
    sim=pd.read_csv(f"{W}/{conefile}")
    sep=np.full(len(ra),np.nan); mid=np.array([""]*len(ra),dtype=object); ot=np.array([""]*len(ra),dtype=object)
    if len(sim)==0: return sep,mid,ot
    tree=cKDTree(unit(sim.ra.values,sim.dec.values)); rad=2*np.sin(np.radians(radius_as/3600)/2)
    d,j=tree.query(unit(ra,dec),distance_upper_bound=rad); ok=np.isfinite(d)
    sep[ok]=np.degrees(2*np.arcsin(np.minimum(d[ok]/2,1)))*3600
    mid[ok]=sim.main_id.values[j[ok]]; ot[ok]=sim.otype.values[j[ok]]
    return sep,mid,ot
sep,mid,ot=match_arrays("simbad_cone060.csv",P.ra.values,P.dec.values,2.0)
sep2,mid2,ot2=match_arrays("simbad_yso_cone2deg.csv",P.ra.values,P.dec.values,2.0)
seps,mids,ots=match_arrays("simbad_cone060.csv",P.ra.values,P.dec.values+60/3600,2.0)
p(f"SIMBAD cone060 <2as real={int(np.isfinite(sep).sum())} shifted+60as={int(np.isfinite(seps).sum())}")
p(f"YSO2deg <2as={int(np.isfinite(sep2).sum())}")
ext=pd.read_parquet(f"{ROOT}/work/lmcvar/ext/ext_all.parquet")
treeE=cKDTree(unit(ext.ra.values,ext.dec.values)); rad2=2*np.sin(np.radians(2.0/3600)/2)
dE,jE=treeE.query(unit(P.ra.values,P.dec.values),distance_upper_bound=rad2)
extlab=np.array([""]*len(P),dtype=object)
for i in range(len(P)):
    if np.isfinite(dE[i]): extlab[i]=f"{ext.cat.values[jE[i]]}:{ext.vtype.values[jE[i]]}"
p(f"ext <2as matches={int(np.sum(extlab!=chr(34)+chr(34)))}")
vsx_note="not checked"
try:
    q="SELECT TOP 5 oid, ra, dec FROM vsx.vsx"
    url="https://tap.cds.unistra.fr/TAPServer/sync?"+urllib.parse.urlencode({"request":"doQuery","lang":"ADQL","query":q,"format":"csv"})
    r=requests.get(url,headers={"User-Agent":"astro-catalog-client/1.0"},timeout=120)
    vsx_note=f"CDS TAP vsx.vsx probe status={r.status_code} head={r.text[:200]!r}"
    p(vsx_note)
    if r.status_code==200 and "oid" in r.text:
        qq="SELECT TOP 20000 oid, ra, dec, type FROM vsx.vsx WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE(80.3867,-69.5657,0.6))"
        url2="https://tap.cds.unistra.fr/TAPServer/sync?"+urllib.parse.urlencode({"request":"doQuery","lang":"ADQL","query":qq,"format":"csv"})
        r2=requests.get(url2,headers={"User-Agent":"astro-catalog-client/1.0"},timeout=180)
        p(f"VSX cone status={r2.status_code} len={len(r2.text)}"); vsx_note+=f"; cone status={r2.status_code}"
        if r2.status_code==200 and len(r2.text.splitlines())>=2:
            v=pd.read_csv(io.StringIO(r2.text)); v.to_csv(f"{W}/vsx_cone060.csv",index=False); p(f"VSX cone rows={len(v)} cols={list(v.columns)}")
except Exception as ex:
    vsx_note=f"VSX CDS TAP attempt failed {type(ex).__name__}: {ex}"; p(vsx_note)
open(f"{W}/vsx_note.txt","w").write(vsx_note+"\n")
sub=PX[PX.pixel_pass_amended==True].copy(); sub["id"]=[f"pix{i}" for i in range(len(sub))]
sub[["ra","dec","id"]].to_csv(f"{W}/skydex_input.csv",index=False)
p(f"skydex_input rows={len(sub)} (pixel-amended passers)")
YSO={"Y*O","Y*?","TT*","Or*"}
rows=[]
for ii,r in enumerate(P.itertuples()):
    if np.isfinite(sep[ii]): otype_use, id_use, sep_use = ot[ii], mid[ii], sep[ii]
    elif np.isfinite(sep2[ii]): otype_use, id_use, sep_use = ot2[ii], mid2[ii], sep2[ii]
    else: otype_use, id_use, sep_use = "", "", np.nan
    key=(round(float(r.ra),6),round(float(r.dec),6)); px=pixmap.get(key); inpix=px is not None
    pixa=bool(px.pixel_pass_amended) if inpix else False; pixf=bool(px.pixel_pass) if inpix else False
    if otype_use in YSO: disp="known_YSO_SimBad"
    elif otype_use!="" or extlab[ii]!="": disp="known_other"
    elif inpix and not pixa: disp="artefact_pixel_fail"
    elif inpix and pixa: disp="unmatched_pixel_pass_not_promoted"
    else: disp="colour_only_below_pixel_cap"
    cand=bool(disp=="unmatched_pixel_pass_not_promoted" and bool(r.V21))
    rows.append(dict(ra=r.ra,dec=r.dec,det=r.det,m_f158=r.m_f158,c158_213=r.c158_213,c158_184=r.c158_184,c106_158=r.c106_158,nn=r.nn,V21=bool(r.V21),V20=bool(r.V20),strong=bool(r.strong),simbad_id=id_use,simbad_otype=otype_use,simbad_sep=sep_use,ext_match=extlab[ii],in_pixel=inpix,pixel_pass_frozen=pixf,pixel_pass_amended=pixa,disposition=disp,candidate_YSO=cand))
D=pd.DataFrame(rows); D.to_csv(f"{W}/disposition.csv",index=False)
p(D.disposition.value_counts().to_dict()); p(f"candidates={int(D.candidate_YSO.sum())}")
PS=pd.read_csv(f"{W}/passers_S.csv")
sepS,midS,otS=match_arrays("simbad_cone060.csv",PS.ra.values,PS.dec.values,2.0)
p(f"TierS C passers={len(PS)} SIMBAD cone060 <2as={int(np.isfinite(sepS).sum())} otypes={pd.Series(otS[np.isfinite(sepS)]).value_counts().to_dict()}")
open(f"{W}/05_disposition.log.txt","w").write("\n".join(L)+"\n")
print("DONE05 disposition")
