import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, time, warnings, numpy as np, pandas as pd, requests
warnings.simplefilter("ignore")
UA={"User-Agent":"sky-research-client/1.0 (public-data research; read-only)"}
URLS=["https://simbad.harvard.edu/simbad/sim-tap/sync","https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]
def tap(url,q):
    try:
        r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=180)
        if r.status_code!=200 or r.text.lstrip().startswith("<"): return None,r.status_code
        return pd.read_csv(io.StringIO(r.text)),200
    except Exception as e: return None,type(e).__name__
def cone(url,ra,dec,rad):
    q="SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1"%(ra,dec,rad/3600)
    return tap(url,q)
log=[]; url_ok=None
for u in URLS:
    df,st=cone(u,52.725,-52.39,600)
    if df is not None and len(df)>0: url_ok=u; break
if url_ok:
    cl=df[df.otype.astype(str).str.contains("ClG",case=False,na=False)]
    log.append(f"CONTROL OK via {url_ok}: Abell3128 600arcsec {len(df)} rows, ClG {len(cl)}, first {df.main_id.iloc[0]}")
else: log.append(f"CONTROL FAILED NOT CHECKED status {st}")
print(log[-1],flush=True)
CLA=("ClG","Cld","GClstr","Grp","Pair")
def sep_as(ra1,dec1,ra2,dec2): return float(np.hypot((ra1-ra2)*np.cos(np.radians(dec1)),dec1-dec2)*3600)
rows=[]
for prog in ("1049","1062"):
    cand=pd.read_csv(f"work/muse_satclumps/results/candidates_{prog}.csv")
    cand=cand[cand["mode"]=="real"].sort_values("S",ascending=False).reset_index(drop=True)
    # wave1 lists
    w1=pd.read_csv("work/muse_clusters/results/candidates3_%s.csv"%prog)
    w1=w1[w1["mode"]=="real"] if "mode" in w1 else w1
    ncl=pd.read_csv("work/muse_clusters/results/nearest_clg_all.csv"); ncl=ncl[ncl.prog.astype(str)==prog]
    for k,r in cand.iterrows():
        ra,dec=float(r.ra),float(r.dec)
        d_w1=min([sep_as(ra,dec,float(a),float(b)) for a,b in zip(w1.ra,w1.dec)],default=np.nan)
        d_clg=float(ncl.apply(lambda s: sep_as(ra,dec,float(s.ra),float(s.dec)),axis=1).min()) if len(ncl) else np.nan
        d619=sep_as(ra,dec,52.7008,-47.3705); d658=sep_as(ra,dec,52.9079,-52.3916)
        sim=""
        if url_ok:
            d,st2=cone(url_ok,ra,dec,600); time.sleep(0.3)
            if d is None: sim=f"NOT CHECKED status {st2}"
            else:
                cl=d[d.otype.astype(str).str.contains("|".join(CLA),case=False,na=False)]
                if len(cl):
                    ss=[sep_as(ra,dec,float(a),float(b)) for a,b in zip(cl.ra,cl.dec)]
                    j=int(np.argmin(ss)); sim=f"nearest cluster-like {cl.main_id.iloc[j]} ({cl.otype.iloc[j]}) at {ss[j]:.1f}arcsec; n_clusterlike={len(cl)}"
                else: sim=f"no cluster-like within 600arcsec (n_obj={len(d)})"
        else: sim="NOT CHECKED"
        rows.append(dict(k=int(k),prog=prog,ra=ra,dec=dec,R=r.R,S=r.S,N=int(r.N),
                         wave1_sep_arcsec=d_w1,nearestClG_sep_arcsec=d_clg,PR619_sep_arcsec=d619,PR658_sep_arcsec=d658,
                         simbad600=sim,known_cluster_excluded=bool(d_w1<=180 or d_clg<=180)))
        print(prog,k,rows[-1]["wave1_sep_arcsec"],rows[-1]["nearestClG_sep_arcsec"],sim[:100],flush=True)
os.makedirs("work/muse_satclumps/results",exist_ok=True)
pd.DataFrame(rows).to_csv("work/muse_satclumps/results/checks_all.csv",index=False)
open("work/muse_satclumps/results/simbad_log.txt","w").write("\n".join(log))
print("done",flush=True)
