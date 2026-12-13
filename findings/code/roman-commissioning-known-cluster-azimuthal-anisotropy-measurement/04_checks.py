import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import io, time, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests
UA={"User-Agent":"sky-research-client/1.0 (public-data research; read-only)"}
URL="https://simbad.harvard.edu/simbad/sim-tap/sync"
def cone(ra,dec,rad):
    q="SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1"%(ra,dec,rad/3600)
    try:
        r=requests.post(URL,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=180)
    except Exception as e:
        print("CONE FAIL",ra,dec,e,flush=True); return None
    if r.status_code!=200 or r.text.lstrip().startswith("<"): return None
    try: return pd.read_csv(io.StringIO(r.text))
    except Exception: return None
W="work/muse_clusteraz"; R=W+"/results"
real=pd.read_csv(R+"/harmonics_with_p.csv")
cent=pd.read_csv("work/muse_clusterLF/results/clusters_final.csv")
ctrl=cone(52.46083,-52.58,600); print("CONTROL Abell cone rows:",0 if ctrl is None else len(ctrl),flush=True)
rows=[]
strong=real[real.strong==True] if "strong" in real else real.iloc[0:0]
print("strong rows:",len(strong))
for _,t in strong.iterrows():
    sec=np.array([int(v) for v in str(t.sectors).split(";")],float) if isinstance(t.sectors,str) else np.zeros(8)
    k=int(np.argmax(sec)); ang=np.radians(k*45+22.5); rmid=(t.r0+t.r1)/2
    cra=t.ra0+rmid*np.cos(ang)/np.cos(np.radians(t.dec0))/3600; cdec=t.dec0+rmid*np.sin(ang)/3600
    # nearest other verified centre (used centres)
    g=cent[cent.cluster_id!=t.cid]
    dx=(g.ra_used.values-t.ra0)*np.cos(np.radians(t.dec0))*3600; dy=(g.dec_used.values-t.dec0)*3600
    dd=np.hypot(dx,dy); j=int(np.argmin(dd)); pa=float(np.degrees(np.arctan2(dy[j],dx[j]))%360)
    d=cone(float(cra),float(cdec),120); time.sleep(0.3)
    if d is None or len(d)==0:
        nm="NOT CHECKED (cone failed/empty)"; ncl=np.nan; nname=""
    else:
        cl=d[d.otype.astype(str).str.contains("ClG|Crel|Cl*|Group",case=False,na=False)]
        if len(cl):
            sep=np.hypot((cl.ra.values-cra)*np.cos(np.radians(cdec))*3600,(cl.dec.values-cdec)*3600); jj=int(np.argmin(sep))
            ncl=float(sep[jj]); nname=str(cl.main_id.values[jj]); nm="ClG in 120arcsec cone"
        else:
            ncl=np.nan; nname="none within 120arcsec"; nm="no ClG-type row"
    rows.append(dict(prog=int(t.prog),cid=t.cid,r0=int(t.r0),r1=int(t.r1),m=int(t.m),A=float(t.A),S=float(t.S),
                     max_sector=k,max_sector_pa_deg=k*45+22.5,max_sector_N=int(sec[k]),mean_sector_N=float(sec.mean()),
                     centroid_ra=float(cra),centroid_dec=float(cdec),nn_centre=str(g.cluster_id.values[j]),
                     nn_centre_arcsec=float(dd[j]),nn_centre_pa_deg=pa,
                     points_at_nn=bool(abs((pa-(k*45+22.5)+180)%360-180)<=45 and dd[j]<=(t.r1+360)),
                     simbad_nearest_ClG_arcsec=ncl,simbad_nearest_name=nname,simbad_note=nm))
    print(rows[-1],flush=True)
pd.DataFrame(rows).to_csv(R+"/strong_checks.csv",index=False)
if os.path.exists(R+"/tables.txt"):
    with open(R+"/tables.txt","a") as fh:
        fh.write("### strong_checks.csv\n"); fh.write(pd.DataFrame(rows).to_csv(index=False)); fh.write("\n")
# skydex match at centroids (control: Abell centre path already in results)
if rows:
    q=pd.DataFrame(rows); q[["centroid_ra","centroid_dec"]].to_csv(R+"/skydex_centroid_input.csv",index=False)
print("done")
