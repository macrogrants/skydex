import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import io, time, datetime, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests
UA={"User-Agent":"sky-gaiadr4ucool/1.0"}
URL="https://gea.esac.esa.int/tap-server/tap/sync"
def utc(): return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def tap(q):
    for attempt in range(3):
        try:
            r=requests.post(URL,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=180)
            if r.status_code==200 and not r.text.lstrip().startswith("<"):
                return pd.read_csv(io.StringIO(r.text)),200
            print("tap status",r.status_code,r.text[:200],flush=True)
        except Exception as e: print("tap exc",e,flush=True)
        time.sleep(5)
    return None,-1
log=open("work/muse_gaiadr4ucool/results/bprp_tap_log.txt","w")
def L(s): print(s,flush=True); log.write(utc()+" "+s+"\n"); log.flush()
# canary Barnard
q="SELECT TOP 50 source_id, ra, dec, pmra, pmdec, phot_g_mean_mag, bp_rp FROM gaiadr4.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',269.454,4.734,0.02))=1"
df,st=tap(q); canary_ok=False
if df is not None and len(df):
    pm=np.hypot(df.pmra,df.pmdec); canary_ok=bool((pm>1000).any())
    L(f"CANARY Barnard status={st} rows={len(df)} max_pm={pm.max() if len(pm) else None} ok={canary_ok}")
else: L(f"CANARY FAILED status={st} => BP-RP errors NOT CHECKED")
p=pd.read_csv("work/muse_gaiadr4ucool/results/preliminary_passers.csv")
rows=[]
if canary_ok:
    for _,r in p.iterrows():
        sid=int(r.source_id)
        q=(f"SELECT source_id, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, "
           f"phot_bp_mean_flux_over_error, phot_rp_mean_flux_over_error, phot_g_mean_flux_over_error, "
           f"phot_bp_n_obs, phot_rp_n_obs FROM gaiadr4.gaia_source WHERE source_id={sid}")
        df,st=tap(q)
        if df is None or len(df)==0:
            rows.append(dict(source_id=sid,prog=r.prog,tap_status=st,sigma_bprp=np.nan)); L(f"{sid} NO ROW status={st}"); continue
        d=df.iloc[0]
        with np.errstate(divide="ignore",invalid="ignore"):
            sig=1.0857*np.sqrt(1.0/float(d.phot_bp_mean_flux_over_error)**2+1.0/float(d.phot_rp_mean_flux_over_error)**2)
        rows.append(dict(source_id=sid,prog=r.prog,tap_status=st,bp_rp_tap=float(d.bp_rp),bp_foe=float(d.phot_bp_mean_flux_over_error),rp_foe=float(d.phot_rp_mean_flux_over_error),g_foe=float(d.phot_g_mean_flux_over_error),bp_nobs=float(d.phot_bp_n_obs),rp_nobs=float(d.phot_rp_n_obs),sigma_bprp=float(sig)))
        L(f"{sid} sigma_bprp={sig:.4f} bp_foe={d.phot_bp_mean_flux_over_error} rp_foe={d.phot_rp_mean_flux_over_error}")
        time.sleep(0.5)
else:
    for _,r in p.iterrows(): rows.append(dict(source_id=int(r.source_id),prog=r.prog,tap_status="NOT CHECKED canary fail",sigma_bprp=np.nan))
out=pd.DataFrame(rows); out["bprp_err_pass_le0p20"]=out.sigma_bprp<=0.20
out.to_csv("work/muse_gaiadr4ucool/results/bprp_errors.csv",index=False)
print(out.to_string(index=False))
