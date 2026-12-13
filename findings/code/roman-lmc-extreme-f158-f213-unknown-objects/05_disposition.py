import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Per-passer disposition: fresh SIMBAD cones (<2 arcsec + shifted control),
# ext_all on disk (OGLE/VMC/VSX/Gaia/EROS/MACHO), pixel verdicts, Skydex
# input for headline unknowns. TierS aggregates only.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_lmc213excess"
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
P=pd.read_csv(f"{W}/passers_P.csv"); PX=pd.read_csv(f"{W}/pixel_checks.csv")
p(f"TierP passers={len(P)} pixel rows={len(PX)} primary pass={int(PX.pixel_pass.sum()) if len(PX) else 0}")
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
sep,mid,ot=match_arrays("simbad_cone060_all.csv",P.ra.values,P.dec.values,2.0)
sep2,mid2,ot2=match_arrays("simbad_cone2deg_red.csv",P.ra.values,P.dec.values,2.0)
seps,mids,ots=match_arrays("simbad_cone060_all.csv",P.ra.values,P.dec.values+60/3600,2.0)
p(f"SIMBAD cone060all <2as real={int(np.isfinite(sep).sum())} shifted+60as={int(np.isfinite(seps).sum())}")
p(f"SIMBAD cone2degred <2as={int(np.isfinite(sep2).sum())}")
ext=pd.read_parquet(f"{ROOT}/work/lmcvar/ext/ext_all.parquet")
treeE=cKDTree(unit(ext.ra.values,ext.dec.values)); rad2=2*np.sin(np.radians(2.0/3600)/2)
dE,jE=treeE.query(unit(P.ra.values,P.dec.values),distance_upper_bound=rad2)
extlab=np.array([""]*len(P),dtype=object); extname=np.array([""]*len(P),dtype=object)
for i in range(len(P)):
    if np.isfinite(dE[i]): extlab[i]=f"{ext.cat.values[jE[i]]}:{ext.vtype.values[jE[i]]}"; extname[i]=str(ext.name.values[jE[i]])
p(f"ext_all <2as matches={int(np.sum([len(x)>0 for x in extlab]))} labels={[x for x in extlab if len(x)>0]}")
rows=[]
for ii,r in enumerate(P.itertuples()):
    key=(round(float(r.ra),6),round(float(r.dec),6)); px=pixmap.get(key); inpix=px is not None
    nocov=bool(inpix and "no_coverage" in px and str(px.no_coverage).strip().lower()=="true")
    pixa=bool(px.pixel_pass) if inpix else False
    known=bool(np.isfinite(sep[ii]) or np.isfinite(sep2[ii]) or len(extlab[ii])>0)
    if known: disp="known_catalogued"
    elif nocov: disp="no_pixel_coverage"
    elif inpix and not pixa: disp="artefact_pixel_fail"
    elif inpix and pixa: disp="unknown_pixel_pass"
    else: disp="colour_only_below_pixel_cap"
    rows.append(dict(ra=r.ra,dec=r.dec,det=r.det,sid=int(r.sid),m_f158=r.m_f158,m_f184=r.m_f184,m_f213=r.m_f213,c158_213=r.c158_213,c158_184=r.c158_184,c106_158=r.c106_158,c129_158=r.c129_158,nn=r.nn,sig213=r.sig213,sig184=r.sig184,simbad_id=mid[ii],simbad_otype=ot[ii],simbad_sep=sep[ii],simbad2deg_id=mid2[ii],simbad2deg_otype=ot2[ii],simbad2deg_sep=sep2[ii],ext_match=extlab[ii],ext_name=extname[ii],in_pixel=inpix,no_coverage=nocov,pixel_pass_primary=pixa,pixel_pass_frozenform=bool(px.pixel_pass_frozenform) if inpix else False,disposition=disp,unknown_headline=bool(disp=="unknown_pixel_pass")))
D=pd.DataFrame(rows); D.to_csv(f"{W}/disposition.csv",index=False)
p(D.disposition.value_counts().to_dict()); p(f"unknowns={int(D.unknown_headline.sum())}")
sub=D[D.unknown_headline].copy(); sub["id"]=[f"unk{i}" for i in range(len(sub))]
sub[["ra","dec","id"]].to_csv(f"{W}/skydex_input.csv",index=False)
p(f"skydex_input rows={len(sub)}")
PS=pd.read_csv(f"{W}/passers_S.csv")
sepS,midS,otS=match_arrays("simbad_cone060_all.csv",PS.ra.values,PS.dec.values,2.0)
dES,jES=treeE.query(unit(PS.ra.values,PS.dec.values),distance_upper_bound=rad2)
p(f"TierS X passers={len(PS)} SIMBAD cone060all <2as={int(np.isfinite(sepS).sum())} otypes={pd.Series(otS[np.isfinite(sepS)]).value_counts().to_dict()} ext<2as={int(np.isfinite(dES).sum())} (diagnostic aggregate only)")
open(f"{W}/05_disposition.log.txt","w").write("\n".join(L)+"\n")
print("DONE05 disposition")
