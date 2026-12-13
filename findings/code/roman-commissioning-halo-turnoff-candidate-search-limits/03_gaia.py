import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import io, time, requests, numpy as np, pandas as pd
from scipy.spatial import cKDTree
UA={"User-Agent":"muse-metalpoorstars/1.0"}
def tap(adql):
    url="https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY="+requests.utils.quote(adql)
    r=requests.get(url,headers=UA,timeout=600); r.raise_for_status(); return r.text
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float)); return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
# must-return canary (proven in muse_gaiaorphans): Sirius-field cone 0.1 deg
can=tap("SELECT TOP 5 source_id,ra,dec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',101.287,-16.716,0.1))=1")
cr=pd.read_csv(io.StringIO(can)); print("CANARY Sirius rows",len(cr),"\n",can[:500],flush=True)
assert len(cr)>0, "CANARY FAILED -> Gaia not checked"
open("work/muse_metalpoorstars/gaia_canary.txt","w").write(can)
time.sleep(0.5)
BOXES={"1062":(57.5,60.5,-50.5,-48.2),"1084":(260.5,268.0,71.7,74.4),"1049":(149.5,151.0,1.5,3.0)}
P=pd.read_csv("work/muse_metalpoorstars/box_passers.csv",dtype={"prog":str})
outs=[]
for prog,(ra0,ra1,dc0,dc1) in BOXES.items():
    adql=(f"SELECT TOP 300000 source_id, ra, dec, parallax, parallax_error, pmra, pmdec, "
          f"phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag FROM gaiadr3.gaia_source "
          f"WHERE ra BETWEEN {ra0} AND {ra1} AND dec BETWEEN {dc0} AND {dc1}")
    txt=tap(adql); open(f"work/muse_metalpoorstars/gaia_box_{prog}.csv","w").write(txt)
    g=pd.read_csv(io.StringIO(txt)); print(prog,"gaia box rows",len(g),flush=True)
    time.sleep(0.5)
    p=P[P.prog==prog].copy()
    # propagate Gaia to field median Roman epoch (MJD->yr since J2016.0=57388.5), then per-source refine
    med_t0=np.nanmedian(p.t0_f158.values); dt_med=(med_t0-57388.5)/365.25
    pmra=np.nan_to_num(g.pmra.values); pmdec=np.nan_to_num(g.pmdec.values)
    ra_p=g.ra.values+(pmra*dt_med/3.6e6)/np.cos(np.radians(g.dec.values)); dec_p=g.dec.values+pmdec*dt_med/3.6e6
    tree=cKDTree(sph(np.nan_to_num(ra_p),dec_p))
    dist,idx=tree.query(sph(p.ra.values,p.dec.values),k=1); sep0=dist*206265
    gg=g.iloc[idx].reset_index(drop=True)
    # per-source exact propagation sep for candidates within 5 arcsec (median-epoch)
    dt_s=(p.t0_f158.values-57388.5)/365.25
    gra=gg.ra.values+(np.nan_to_num(gg.pmra.values)*dt_s/3.6e6)/np.cos(np.radians(gg.dec.values))
    gdec=gg.dec.values+np.nan_to_num(gg.pmdec.values)*dt_s/3.6e6
    sep=np.hypot((gra-p.ra.values)*np.cos(np.radians(p.dec.values)), gdec-p.dec.values)*3600
    # where t0 nan use median-epoch sep
    sep=np.where(np.isfinite(sep),sep,sep0)
    hit=(sep0<5.0)&(sep<2.0)
    p["gaia_sep"]=np.where(hit,sep,np.nan); p["gaia_source_id"]=np.where(hit,gg.source_id.values,np.nan)
    for col,src in [("gaia_G","phot_g_mean_mag"),("gaia_plx","parallax"),("gaia_plxerr","parallax_error"),("gaia_pmra","pmra"),("gaia_pmdec","pmdec")]:
        p[col]=np.where(hit,gg[src].values,np.nan)
    p["gaia_bp_rp"]=np.where(hit,(gg.phot_bp_mean_mag-gg.phot_rp_mean_mag).values,np.nan)
    plx=p.gaia_plx.values; G=p.gaia_G.values
    with np.errstate(invalid="ignore",divide="ignore"): MG=G+5*np.log10(plx/1000.0)+5
    p["gaia_MG"]=MG; plxsn=plx/p.gaia_plxerr.values; p["gaia_plxsn"]=plxsn
    pm_tot=np.hypot(p.gaia_pmra.values,p.gaia_pmdec.values); p["gaia_pm_tot"]=pm_tot
    tier=np.full(len(p),"INCONCLUSIVE",dtype=object)
    bprp=p.gaia_bp_rp.values
    matched=hit&np.isfinite(G)
    refute=matched&(((plxsn>=3)&np.isfinite(plx)&((MG>7.5)|(MG<-2)))|((bprp>1.2)&(plxsn>=3))|(bprp>1.5))
    supp=matched&~refute&((bprp<1.2)|~np.isfinite(bprp))&(((plxsn>=3)&(MG>=-2)&(MG<=7.5))|((plxsn<3)&((plx<2.0)|~np.isfinite(plx))&(pm_tot<50)))
    # matched but neither supp nor refute (e.g. plxsn>=3 MG in range but bprp>=1.2 handled refute; pm>=50) -> INCONCLUSIVE-matched
    tier[supp]="SUPPORTED"; tier[refute]="REFUTED"
    nomatch=~hit
    tier[nomatch&(p.m_f158.values<22.3)]="FLAGGED_BRIGHT"
    p["gaia_tier"]=tier
    print(prog,"passers",len(p),"matched",int(hit.sum()),pd.Series(tier).value_counts().to_dict(),flush=True)
    for t in ("A","B","C"):
        q=p[p._tier==t]; print(f"  tier{t} n={len(q)}",pd.Series(q.gaia_tier.values).value_counts().to_dict(),flush=True)
    outs.append(p)
O=pd.concat(outs,ignore_index=True)
O.to_csv("work/muse_metalpoorstars/gaia_passers.csv",index=False)
print("DONE03")
print(O.groupby(["prog","gaia_tier"]).size().to_string())
