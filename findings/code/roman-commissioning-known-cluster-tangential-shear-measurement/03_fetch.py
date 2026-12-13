import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import csv, io, urllib.request, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1)
BASE="https://stpubdata.s3.amazonaws.com/roman/public"
COLS=["ra","dec","x_psf","y_psf","ellipticity","orientation_sky","orientation_pix","semimajor","semiminor","fwhm","sharpness","nn_distance","is_extended","psf_flux","psf_flux_err","kron_flux","kron_flux_err","psf_flags","image_flags","segment_area"]
def sep_arcsec(ra,dec,ra0,dec0):
    return np.hypot((np.asarray(ra)-ra0)*np.cos(np.deg2rad(dec0)),np.asarray(dec)-dec0)*3600.0
CL=pd.read_csv("work/muse_clusterLF/results/clusters_final.csv",dtype={"prog":str})
def select(prog):
    g=CL[CL.prog.astype(str)==prog]
    rows=[r for r in csv.DictReader(open(f"data/index/exposures_{prog}.csv")) if r["filt"]=="F158" and r["quality"]=="OK"]
    chosen={}
    for _,c in g.iterrows():
        cand=[]
        for r in rows:
            d=np.hypot((float(r["ra_ref"])-c.ra_used)*np.cos(np.deg2rad(c.dec_used)),float(r["dec_ref"])-c.dec_used)
            cand.append((d,r["exp"]))
        cand.sort()
        for d,e in cand[:6]: chosen[e]=min(d,chosen.get(e,9e9))
    return sorted(chosen),g
def slim_from(d,det,prog,exp,g):
    d=d.copy(); d["det"]=det; d["prog"]=prog; d["exp"]=exp
    flux=d.psf_flux.values.astype(float)
    with np.errstate(all="ignore"): magpsf=31.4-2.5*np.log10(np.where(flux>0,flux,np.nan))
    d["mag_psf"]=magpsf
    near=np.zeros(len(d),bool)
    for _,c in g.iterrows():
        near |= sep_arcsec(d.ra.values,d.dec.values,c.ra_used,c.dec_used)<=1100.0
    keep=((~d.is_extended.fillna(False).values.astype(bool))&(magpsf<=21.5))|near
    return d[keep]
def main():
    import sys
    progs=sys.argv[1:] or ["1049","1061","1062","1084"]
    meta=[]
    for prog in progs:
        exps,g=select(prog); print(prog,"exposures",len(exps),exps,flush=True)
        os.makedirs(f"work/muse_clustershear/slim/{prog}",exist_ok=True)
        for exp in exps:
            for det in range(1,19):
                out=f"work/muse_clustershear/slim/{prog}/{exp}_wfi{det:02d}_f158.parquet"
                if os.path.exists(out): meta.append(dict(prog=prog,exp=exp,det=det,status="cached")); continue
                # reuse audit slim if this is an audit exposure
                audit=f"work/muse_clustershear/audit_raw/{prog}_{exp}_f158_slim.parquet"
                try:
                    if os.path.exists(audit):
                        dall=pd.read_parquet(audit); d=dall[dall.det==det]
                        if len(d)==0: d=pd.DataFrame(columns=COLS)
                        else: d=slim_from(d[[c for c in COLS if c in d.columns]],det,prog,exp,g)
                        status=f"audit_reuse rows={len(d)}"
                    else:
                        key=f"{BASE}/{prog}/L4/{exp}_wfi{det:02d}_f158_cat.parquet"
                        with urllib.request.urlopen(urllib.request.Request(key,headers={"User-Agent":"muse-clustershear-fetch/1.0"}),timeout=300) as r: raw=r.read()
                        t=pq.read_table(io.BytesIO(raw),columns=COLS); d=slim_from(t.to_pandas(),det,prog,exp,g)
                        status=f"ok rows={len(d)}"
                except Exception as e:
                    print(prog,exp,det,"FAIL",repr(e)[:200],flush=True); meta.append(dict(prog=prog,exp=exp,det=det,status=f"FAIL {e}")); continue
                pq.write_table(pa.Table.from_pandas(d,preserve_index=False),out+".tmp"); os.replace(out+".tmp",out)
                print(prog,exp,det,status,flush=True); meta.append(dict(prog=prog,exp=exp,det=det,status=status))
        pd.DataFrame(meta).to_csv("work/muse_clustershear/results/fetch_log.csv",index=False)
    print("done")
if __name__=="__main__": main()
