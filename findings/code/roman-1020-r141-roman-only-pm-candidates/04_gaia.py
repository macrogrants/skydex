import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from astropy.time import Time
root="."; W=f"{root}/work/muse_eclipticpm"
assert float(open("/proc/loadavg").read().split()[0])<48
REFMJD=61341.64
REFYR=float(Time(REFMJD,format="mjd").decimalyear)
print("refyr",REFYR,flush=True)
def load_gaia(kind):
    tag="s1020_p04" if kind=="p04" else "1083_303stare"
    outs={}
    for ver in ("dr4","dr3"):
        p=f"{root}/work/muse_gaiadr4ecliptic/gaia/{ver}_{tag}.csv"
        g=pd.read_csv(p)
        dt=REFYR-g.ref_epoch.fillna(2017.5 if ver=="dr4" else 2016.0).values
        pra=g.ra.values+np.where(np.isfinite(g.pmra.values),g.pmra.values,0)*dt/3.6e6/np.cos(np.deg2rad(g.dec.values))
        pdec=g.dec.values+np.where(np.isfinite(g.pmdec.values),g.pmdec.values,0)*dt/3.6e6
        g["pra"]=pra; g["pdec"]=pdec
        g["pm_tot"]=np.hypot(g.pmra,g.pmdec)
        sig=np.sqrt((g.pmra.values*g.pmra_error.values)**2+(g.pmdec.values*g.pmdec_error.values)**2)/np.maximum(g.pm_tot.values,1e-9)
        g["pm_sig"]=sig; g["pm_snr"]=g.pm_tot.values/np.where(sig>0,sig,np.nan)
        outs[ver]=g
    return outs
def match(ra,dec,g):
    # tangent plane arcsec about each target approx via scaled ra
    xy=np.c_[(g.pra.values*np.cos(np.deg2rad(g.pdec.values)))*3600,g.pdec.values*3600]
    tree=cKDTree(xy); q=np.c_[(ra*np.cos(np.deg2rad(dec)))*3600,dec*3600]
    dist,idx=tree.query(q,k=3)
    return dist,idx

pm=pd.read_parquet(f"{W}/pm_p04.parquet")
G=load_gaia("p04")
for ver in ("dr4","dr3"):
    print(ver,len(G[ver]),"pm_snr>=5 & tot>=300:",int(((G[ver].pm_snr>=5)&(G[ver].pm_tot>=300)).sum()),flush=True)
# planted matching test: 20 synthetic DR4 rows at cluster positions with known PM
test=pm.iloc[:20].copy()
syn=pd.DataFrame({"pra":test.ra.values,"pdec":test.dec.values,"pmra":test.pmE.values,"pmdec":test.pmN.values,
                  "pmra_error":5.0,"pmdec_error":5.0,"pm_tot":test.mu.values})
syn["pm_snr"]=syn.pm_tot/7.07
dist,idx=match(test.ra.values,test.dec.values,syn.assign(pra=syn.pra,pdec=syn.pdec))
print("PLANTED match sep max (arcsec; expect ~0):",float(np.max(dist[:,0])),flush=True)
open(f"{W}/planted_match.txt","w").write(f"planted 20 synthetic Gaia rows at cluster positions; max nearest sep {float(np.max(dist[:,0])):.4f} arcsec; recovery@1arcsec {int((dist[:,0]<1).sum())}/20\n")

cand=pm[(pm.S>=6)&(pm.mu>=250)].copy().sort_values("S",ascending=False)
print("S/mu candidates (pre-isol):",len(cand),flush=True)
rows=[]
for _,r in cand.iterrows():
    rec={"id":int(r.id),"ra":r.ra,"dec":r.dec,"gate":bool(r.gate),"isol":bool(r.isol),"pmE":r.pmE,"pmN":r.pmN,"mu":r.mu,"S":r.S}
    for ver in ("dr4","dr3"):
        g=G[ver]; dd,ii=match(np.array([r.ra]),np.array([r.dec]),g)
        rec[f"{ver}_sep1"]=float(dd[0,0]); rec[f"{ver}_n1"]=int((dd[0]<1.0).sum()); rec[f"{ver}_n2"]=int((dd[0]<2.0).sum())
        j=ii[0,0]; grow=g.iloc[j]
        rec[f"{ver}_id"]=int(grow.source_id) if np.isfinite(grow.source_id) else np.nan
        rec[f"{ver}_pmra"]=grow.pmra; rec[f"{ver}_pmdec"]=grow.pmdec; rec[f"{ver}_pm_tot"]=grow.pm_tot; rec[f"{ver}_pm_snr"]=grow.pm_snr
        rec[f"{ver}_G"]=grow.phot_g_mean_mag
    # verdict DR4 primary
    if rec["dr4_n2"]==0 and rec["dr3_n2"]==0: v="ABSENT"
    elif rec["dr4_n1"]>=2: v="AMBIGUOUS"
    elif rec["dr4_n1"]==1:
        if not np.isfinite(rec["dr4_pmra"]): v="NOPM"
        elif rec["dr4_pm_snr"]>=3:
            sc=np.sqrt(r.sE**2+ (rec["dr4_pm_tot"]/max(rec["dr4_pm_snr"],1e-9))**2)
            ok=(abs(r.pmE-rec["dr4_pmra"])<=max(3*np.sqrt(r.sE**2+25.0),60)) and (abs(r.pmN-rec["dr4_pmdec"])<=max(3*np.sqrt(r.sN**2+25.0),60))
            v="CONSISTENT" if ok else "INCONSISTENT"
        else: v="NOPM"
    else: v="ABSENT_DR4_ONLY" if rec["dr3_n2"]>0 else "ABSENT"
    rec["verdict"]=v
    rows.append(rec)
V=pd.DataFrame(rows); V.to_csv(f"{W}/gaia_verdicts.csv",index=False)
print(V[["id","gate","verdict","mu","S","dr4_sep1","dr4_pm_tot","dr4_pm_snr","dr4_pmra","dr4_pmdec","pmE","pmN","dr3_sep1"]].to_string(),flush=True)
print(V.verdict.value_counts().to_dict(),flush=True)
print("gate & ABSENT:",V[(V.gate)&(V.verdict=="ABSENT")].id.tolist(),flush=True)
# Positive control C3
g4=G["dr4"]; hi=g4[(g4.pm_tot>=300)&(g4.pm_snr>=5)].copy()
dist,idx=match(pm.ra.values,pm.dec.values,hi)
sel=dist[:,0]<1.0
sub=pm[sel].copy(); grows=hi.iloc[idx[sel,0]].reset_index(drop=True)
sub["g_pmE"]=grows.pmra.values; sub["g_pmN"]=grows.pmdec.values; sub["g_mu"]=grows.pm_tot.values; sub["g_id"]=grows.source_id.values
recov=(sub.S>=6)&(sub.mu>=250)
print(f"POSCONTROL Gaia hiPM matched clusters {len(sub)} recovered@frozenSIgates {int(recov.sum())} ({recov.mean():.2f})",flush=True)
if len(sub):
    print("diff mas/yr median abs E/N:",float(np.median(np.abs(sub.pmE-sub.g_pmE))),float(np.median(np.abs(sub.pmN-sub.g_pmN))),flush=True)
sub.to_csv(f"{W}/positive_control.csv",index=False)
open(f"{W}/positive_control.txt","w").write(f"Gaia DR4 mu>=300 SNR>=5 matched to eligible p04 clusters (<1arcsec propagated): {len(sub)}; recovered S>=6&mu>=250: {int(recov.sum())} ({recov.mean() if len(sub) else 0:.3f}); median|dE| {float(np.median(np.abs(sub.pmE-sub.g_pmE))) if len(sub) else float('nan'):.1f} median|dN| {float(np.median(np.abs(sub.pmN-sub.g_pmN))) if len(sub) else float('nan'):.1f} mas/yr\n")
print("DONE gaia")
