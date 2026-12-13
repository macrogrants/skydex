import os, sys
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[v]="1"
sys.path.insert(0,"./code/muse_eclipticpm")
import numpy as np, pandas as pd, io, time, subprocess, json
import requests
root="."; W=f"{root}/work/muse_eclipticpm"
assert float(open("/proc/loadavg").read().split()[0])<48
V=pd.read_csv(f"{W}/gaia_verdicts.csv"); vet=pd.read_csv(f"{W}/passer_vet_p04.csv").set_index("id")
pm=pd.read_parquet(f"{W}/pm_p04.parquet").set_index("id")
absent=V[(V.gate)&(V.verdict=="ABSENT")].copy()
absent["split_diff_sig"]=absent.id.map(vet.split_diff_sig)
absent["headline"]=(absent.split_diff_sig<3)
print("ABSENT gate passers & headline (A3):\n",absent[["id","mu","S","split_diff_sig","headline"]].to_string(),flush=True)
# --- SIMBAD TAP (pattern copied from muse_gaiadr4ecliptic/08_disposition.py, own UA)
TAP="https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
HDR={"User-Agent":"sky-eclipticpm/1.0 read-only TAP"}
os.makedirs(f"{W}/simbad",exist_ok=True)
def simtap(name,ra,dec,radius_arcsec=10.0,tries=2):
    cf=f"{W}/simbad/{name}.csv"
    if os.path.exists(cf):
        try: return pd.read_csv(cf)
        except Exception: pass
    rad=radius_arcsec/3600.0
    adql=(f"SELECT main_id, otype, ra, dec, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{float(ra):.6f},{float(dec):.6f}))*3600 AS sep_arcsec "
          f"FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{float(ra):.6f},{float(dec):.6f},{rad:.6f})) ORDER BY sep_arcsec")
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=adql),headers=HDR,timeout=90)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                print(name,"FAILED",r.status_code,r.text[:150],flush=True); time.sleep(3); continue
            df=pd.read_csv(io.StringIO(r.text)); df.to_csv(cf,index=False); return df
        except Exception as e:
            print(name,"FAILED",repr(e),flush=True); time.sleep(3)
    return None
can=simtap("canary_sirius",101.287,-16.716,10)
canok=can is not None and len(can)>=1 and can.main_id.astype(str).str.contains("Sirius|alf CMa",regex=True).any()
print("SIMBAD canary pass:",canok, None if can is None else can.main_id.tolist()[:3],flush=True)
rows=[]
for _,r in absent.iterrows():
    sid=int(r.id); ra=float(pm.loc[sid].ra); dec=float(pm.loc[sid].dec)
    if not canok: verdict="NOT CHECKED (SIMBAD canary failed)"
    else:
        df=simtap(f"simbad_{sid}",ra,dec,10)
        if df is None: verdict="NOT CHECKED (SIMBAD query failed)"
        elif len(df)==0: verdict="no SIMBAD within 10as"
        else:
            s=df.sort_values("sep_arcsec").iloc[0]; verdict=f"nearest {s.main_id} ({s.otype}) sep {float(s.sep_arcsec):.2f}as"
    rows.append({"id":sid,"ra":ra,"dec":dec,"headline":bool(r.headline),"simbad":verdict})
    print(sid,verdict,flush=True)
S=pd.DataFrame(rows)
# --- Skydex cones for headline 4 via match.py (existing index, no rebuild)
skyrows=[]
for _,r in S[S.headline].iterrows():
    try:
        out=subprocess.run([f"{root}/.venv/bin/python",f"{root}/code/skydex/match.py",str(r.ra),str(r.dec),"10"],
                           capture_output=True,text=True,timeout=120,cwd=root)
        txt=(out.stdout+out.stderr).strip()
    except Exception as e:
        txt=f"FAILED {e!r}"
    open(f"{W}/skydex_{int(r.id)}.txt","w").write(txt+"\n")
    hit = ("no match" not in txt.lower()) and ("FAILED" not in txt) and len(txt)>0
    skyrows.append({"id":int(r.id),"skydex_raw_head":txt[:300],"skydex_any_output":txt})
    print("SKYDEX",int(r.id),txt[:200].replace("\n"," | "),flush=True)
SK=pd.DataFrame(skyrows)
S=S.merge(SK,on="id",how="left")
S.to_csv(f"{W}/disposition_absent.csv",index=False)
# --- Pixel stamps for headline 4
from pixlib import fetch_cutout
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
os.makedirs(f"{W}/pixel",exist_ok=True)
head_ids=S[S.headline].id.astype(int).tolist()
d=pd.read_parquet(f"{root}/work/ucd/s1020_p04/det.parquet",columns=["lab","ie","det","filt","epoch","x_psf","y_psf","sn"])
d=d[d.lab.isin(head_ids)]
E=pd.read_csv(f"{root}/work/ucd/s1020_p04/exposures.csv").set_index("ie")
pixrows=[]
for cid in head_ids:
    g=d[d.lab==cid]
    for ep in (0,1):
        ge=g[g.epoch==ep]
        if len(ge)==0:
            pixrows.append({"id":cid,"epoch":ep,"pixel":"NOT CHECKED (no det)"}); continue
        # prefer f158 best sn
        gf=ge[ge.filt.astype(str)=="f158"]
        r=(gf if len(gf) else ge).sort_values("sn",ascending=False).iloc[0]
        ie=int(r.ie); exp=str(E.loc[ie].exp); filt=str(E.loc[ie].filt).lower()
        key=f"roman/public/1020/L2/{exp}_wfi{int(r.det):02d}_{filt}_cal.asdf"
        try:
            cut=fetch_cutout(key,float(r.x_psf),float(r.y_psf),half=25)
            arr=cut["data"]; yy,xx=np.unravel_index(np.nanargmax(arr),arr.shape)
            dy=yy-25; dx=xx-25
            peak=float(np.nanmax(arr)); med=float(np.nanmedian(arr)); mad=float(np.nanmedian(np.abs(arr-med)))*1.4826
            snr=(peak-med)/mad if mad>0 else np.nan
            verdict="PASS" if (abs(dx)<=3 and abs(dy)<=3 and snr>8) else f"FAIL (peak offset dx={dx} dy={dy} peakSN={snr:.1f})"
            fig,ax=plt.subplots(figsize=(3,3))
            v=np.nanpercentile(arr,[50,99.5]); ax.imshow(np.log10(np.clip(arr-v[0]+1,1,None)),cmap="viridis",vmin=0,vmax=np.log10(max(v[1]-v[0],2)))
            ax.set_title(f"id{cid} ep{ep} {filt}"); fig.tight_layout(); fig.savefig(f"{W}/pixel/id{cid}_ep{ep}.png",dpi=110); plt.close(fig)
            pixrows.append({"id":cid,"epoch":ep,"pixel":verdict,"exp":exp,"filt":filt,"det":int(r.det),"peak_snr":snr,"dx":dx,"dy":dy})
        except Exception as e:
            pixrows.append({"id":cid,"epoch":ep,"pixel":f"NOT CHECKED ({e!r})","exp":exp,"filt":filt})
        print(cid,ep,pixrows[-1],flush=True)
PX=pd.DataFrame(pixrows); PX.to_csv(f"{W}/pixel_verdicts.csv",index=False)
print("DONE disposition")
