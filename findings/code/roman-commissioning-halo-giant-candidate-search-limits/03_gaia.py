import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import io, time, requests, numpy as np, pandas as pd
from scipy.spatial import cKDTree
UA={"User-Agent":"muse-halogiants/1.0"}
def tap(adql):
    url="https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY="+requests.utils.quote(adql)
    r=requests.get(url,headers=UA,timeout=600); r.raise_for_status(); return r.text
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float)); return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
try:
    can=tap("SELECT TOP 5 source_id,ra,dec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',101.287,-16.716,0.1))=1")
    cr=pd.read_csv(io.StringIO(can)); print("CANARY Sirius rows",len(cr),flush=True); assert len(cr)>0
    open("work/muse_halogiants/gaia_canary.txt","w").write(can); canary_ok=True
except Exception as e:
    print("CANARY FAILED",repr(e),flush=True); open("work/muse_halogiants/gaia_canary.txt","w").write(f"FAILED {e!r}"); canary_ok=False
BOXES={"1062":(57.5,60.5,-50.5,-48.2),"1084":(260.5,268.0,71.7,74.4),"1049":(149.5,151.0,1.5,3.0)}
P=pd.read_csv("work/muse_halogiants/box_passers.csv",dtype={"prog":str})
outs=[]
for prog,(ra0,ra1,dc0,dc1) in BOXES.items():
    p=P[P.prog==prog].copy()
    if not canary_ok:
        p["gaia_tier"]="NOT_CHECKED"; p["gaia_G"]=np.nan; outs.append(p); print(prog,"NOT CHECKED canary failed",flush=True); continue
    adql=(f"SELECT TOP 300000 source_id, ra, dec, parallax, parallax_error, pmra, pmdec, "
          f"phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag FROM gaiadr3.gaia_source "
          f"WHERE ra BETWEEN {ra0} AND {ra1} AND dec BETWEEN {dc0} AND {dc1}")
    try:
        txt=tap(adql); open(f"work/muse_halogiants/gaia_box_{prog}.csv","w").write(txt)
        g=pd.read_csv(io.StringIO(txt)); print(prog,"gaia box rows",len(g),flush=True)
    except Exception as e:
        print(prog,"GAIA QUERY FAILED",repr(e),flush=True)
        p["gaia_tier"]="NOT_CHECKED"; p["gaia_G"]=np.nan; outs.append(p); continue
    time.sleep(0.5)
    med_t0=np.nanmedian(p.t0_f158.values); dt_med=(med_t0-57388.5)/365.25
    pmra=np.nan_to_num(g.pmra.values); pmdec=np.nan_to_num(g.pmdec.values)
    ra_p=g.ra.values+(pmra*dt_med/3.6e6)/np.cos(np.radians(g.dec.values)); dec_p=g.dec.values+pmdec*dt_med/3.6e6
    tree=cKDTree(sph(np.nan_to_num(ra_p),dec_p))
    dist,idx=tree.query(sph(p.ra.values,p.dec.values),k=1); sep0=dist*206265
    gg=g.iloc[idx].reset_index(drop=True)
    dt_s=(p.t0_f158.values-57388.5)/365.25
    gra=gg.ra.values+(np.nan_to_num(gg.pmra.values)*dt_s/3.6e6)/np.cos(np.radians(gg.dec.values))
    gdec=gg.dec.values+np.nan_to_num(gg.pmdec.values)*dt_s/3.6e6
    sep=np.hypot((gra-p.ra.values)*np.cos(np.radians(p.dec.values)), gdec-p.dec.values)*3600
    sep=np.where(np.isfinite(sep),sep,sep0)
    hit=(sep0<5.0)&(sep<2.0)
    p["gaia_sep"]=np.where(hit,sep,np.nan); p["gaia_source_id"]=np.where(hit,gg.source_id.values,np.nan)
    for col,src in [("gaia_G","phot_g_mean_mag"),("gaia_plx","parallax"),("gaia_plxerr","parallax_error"),("gaia_pmra","pmra"),("gaia_pmdec","pmdec")]:
        p[col]=np.where(hit,gg[src].values,np.nan)
    p["gaia_bp_rp"]=np.where(hit,(gg.phot_bp_mean_mag-gg.phot_rp_mean_mag).values,np.nan)
    plx=p.gaia_plx.values; G=p.gaia_G.values
    with np.errstate(invalid="ignore",divide="ignore"): MG=G+5*np.log10(plx/1000.0)+5
    p["gaia_MG"]=MG; plxsn=plx/p.gaia_plxerr.values; p["gaia_plxsn"]=plxsn
    p["gaia_pm_tot"]=np.hypot(p.gaia_pmra.values,p.gaia_pmdec.values)
    tier=np.full(len(p),"TIER_P",dtype=object)
    matched=hit&np.isfinite(G)
    tierG=matched&(plxsn>=3)&np.isfinite(MG)&(MG>=-2.5)&(MG<=2.5)
    refuted=matched&(plxsn>=3)&~(np.isfinite(MG)&(MG>=-2.5)&(MG<=2.5))
    # matched plxsn>=3 but MG nan (plx<=0) -> neither; treat as P only if plxsn<3 else REFUTED_OTHER handled below
    tier[tierG]="TIER_G"; tier[refuted]="REFUTED"
    nomatch=~hit
    flagged=nomatch&(p.m_f158.values<20.5)
    tier[flagged]="FLAGGED_BRIGHT"
    # Tier P claim-eligible flag per RULES sec5
    elig=((matched&(plxsn<3))|((matched&~np.isfinite(plxsn)))|(nomatch&(p.m_f158.values>=20.5)))
    p["tierP_eligible"]=elig&(~tierG)&(~refuted)
    p["gaia_tier"]=tier
    print(prog,"passers",len(p),"matched",int(hit.sum()),pd.Series(tier).value_counts().to_dict(),"P_elig",int(p.tierP_eligible.sum()),flush=True)
    for t in ("A","B"):
        q=p[p._tier==t]; print(f"  tier{t} n={len(q)}",pd.Series(q.gaia_tier.values).value_counts().to_dict(),"P_elig",int(q.tierP_eligible.sum()),flush=True)
    if tierG.any():
        print(p[tierG][["ra","dec","m_f158","_tier","gaia_G","gaia_plx","gaia_plxsn","gaia_MG","gaia_bp_rp"]].to_string(),flush=True)
    outs.append(p)
O=pd.concat(outs,ignore_index=True)
# ensure tierP_eligible exists for NOT_CHECKED rows
if "tierP_eligible" not in O.columns: O["tierP_eligible"]=False
O["tierP_eligible"]=O["tierP_eligible"].fillna(False)
O.to_csv("work/muse_halogiants/gaia_passers.csv",index=False)
print("DONE03"); print(O.groupby(["prog","gaia_tier"]).size().to_string())
