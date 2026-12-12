import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
# Frozen R5: pixel check ONLY for colour outliers (|z|>=3.5, err<=0.30, N>=30, S/N>=3 both).
# If none qualify, writes NOT_TRIGGERED and downloads nothing. Pixel code below is the
# copied movers pattern (code/movers/06_vet_pixels.py constants/formula, read-only source).
import numpy as np, pandas as pd, json, math
OUT="work/muse_kbocolors"
L=pd.read_csv(OUT+"/locus_per_visit.csv")
F=pd.read_csv(OUT+"/per_filter_means.csv")
M=pd.read_csv(OUT+"/measurements.csv")
out=[]
cand=L[(L.z_aper04.abs()>=3.5)&(L.mover_aper04_err<=0.30)&(L.locus_n>=30)].copy()
cand=cand.sort_values("z_aper04",key=lambda s: s.abs(),ascending=False).head(3)
print("frozen outliers:",len(cand))
if len(cand)==0:
    pd.DataFrame([dict(status="NOT_TRIGGERED",reason="no visit-pair meets frozen R5 outlier rule; max_abs_z=%.3f"%(L.z_aper04.abs().max() if len(L) else np.nan))]).to_csv(OUT+"/pixel_check.csv",index=False)
    json.dump(dict(triggered=0,n_candidates=0,max_abs_z=float(L.z_aper04.abs().max()) if len(L) else None),open(OUT+"/pixel_meta.json","w"),indent=1)
    raise SystemExit(0)
# --- triggered path (not expected on this sample; kept per frozen rules) ---
import io, requests, asdf
B="https://stpubdata.s3.amazonaws.com/roman/public/"
UA={"User-Agent":"RomanMoverColourMeasurement/1.0 (public-data research)"}
YY,XX=np.mgrid[-20:21,-20:21]; RR=np.hypot(XX,YY); ANN=(RR>=10)&(RR<=20)
def apsum(img,x,y,r=4.0):
    x0,y0=int(round(x)),int(round(y)); k=int(np.ceil(r))+1
    ys,xs=np.mgrid[y0-k:y0+k+1,x0-k:x0+k+1]; sub=(np.arange(5)+0.5)/5-0.5; w=np.zeros(ys.shape)
    for dy in sub:
        for dx in sub: w+=((xs+dx-x)**2+(ys+dy-y)**2)<=r*r
    w/=25.0; return float((img[y0-k:y0+k+1,x0-k:x0+k+1]*w).sum()),float(w.sum())
def phot(img,x,y):
    x0,y0=int(round(x)),int(round(y)); b=np.nanmedian(img[y0-20:y0+21,x0-20:x0+21][ANN]); s,a=apsum(img,x,y,4.0); return s-b*a
def measure_pixel(exp,filt,det,x,y,prog):
    name="%s_wfi%02d_%s"%(exp,det,filt)
    rq=requests.get(B+"%d/L2/%s_cal.asdf"%(prog,name),headers=UA,timeout=900); rq.raise_for_status(); buf=io.BytesIO(rq.content)
    with asdf.open(buf) as af:
        R=af["roman"]; m=R["meta"]; scale=float(m["photometry"]["conversion_megajanskys"])*float(m["photometry"]["pixel_area"])*1e15
        img=np.asarray(R["data"],dtype=np.float64)*scale; dq=np.asarray(R["dq"])
    buf.close(); med=np.nanmedian(img[::7,::7]); imgf=np.where(np.isfinite(img)&((dq&1)==0),img,med)
    fn=("work/movers/cat/1020/%s_%s.parquet"%(exp,filt)) if prog==1020 else ("work/transients/cat/1049/%s_%s.parquet"%(exp,filt))
    c=pd.read_parquet(fn); c=c[c.det==det]
    s=c[(~c.is_extended)&(c.psf_flux/c.psf_flux_err>50)&(c.image_flags==0)&(c.psf_flags==0)&(c.nn_distance>2.5)&(c.x_psf>60)&(c.x_psf<4027)&(c.y_psf>60)&(c.y_psf<4027)].nlargest(60,"psf_flux")
    apc=float(np.median([q.psf_flux/phot(imgf,q.x_psf,q.y_psf) for q in s.itertuples()])) if len(s)>=5 else np.nan
    f=phot(imgf,x,y)
    rng=np.random.default_rng(12345); v=[]
    for _ in range(200):
        px,py=x+rng.uniform(-100,100),y+rng.uniform(-100,100)
        if 25<px<4062 and 25<py<4062 and np.hypot(px-x,py-y)>12: v.append(phot(imgf,px,py))
    v=np.array(v); v=v[np.isfinite(v)]
    for _ in range(4):
        md=np.median(v); mad=1.4826*np.median(np.abs(v-md)); v=v[np.abs(v-md)<3*mad]
    e=1.4826*np.median(np.abs(v-np.median(v)))
    return float(f*apc),float(e*apc)
for _,t in cand.iterrows():
    pix={}
    ok=True
    for filt in (t.filt_a,t.filt_b):
        g=M[(M.visit==t.visit)&(M.filt==filt)&(M.match_ok==1)].copy()
        g=g[np.isfinite(g.aper04_flux)]; 
        if len(g)==0: ok=False; break
        r=g.loc[g.aper04_flux.idxmax()]; prog=int(str(r.exp_id)[1:6])
        try: pix[filt]=measure_pixel(str(r.exp_id),filt,int(r.det),float(r.x_psf),float(r.y_psf),prog)
        except Exception as e: ok=False; pix[filt]=(np.nan,np.nan); print("pixel fail",t.object,filt,str(e)[:150],flush=True)
    if ok and pix[t.filt_a][0]>0 and pix[t.filt_b][0]>0:
        cpix=float(-2.5*math.log10(pix[t.filt_a][0]/pix[t.filt_b][0])); epix=float((2.5/math.log(10))*math.sqrt((pix[t.filt_a][1]/pix[t.filt_a][0])**2+(pix[t.filt_b][1]/pix[t.filt_b][0])**2))
        dev_cat=float(t.mover_aper04_colour-t.locus_median); dev_pix=float(cpix-t.locus_median)
        passed=bool(np.sign(dev_pix)==np.sign(dev_cat) and abs(cpix-t.mover_aper04_colour)<=max(0.35,2.5*math.sqrt(epix**2+t.mover_aper04_err**2)))
        out.append(dict(object=t.object,visit=t.visit,filt_a=t.filt_a,filt_b=t.filt_b,pixel_colour=cpix,pixel_err=epix,catalogue_colour=float(t.mover_aper04_colour),locus_median=float(t.locus_median),pixel_pass=str(passed)))
    else:
        out.append(dict(object=t.object,visit=t.visit,filt_a=t.filt_a,filt_b=t.filt_b,pixel_colour=np.nan,pixel_err=np.nan,catalogue_colour=float(t.mover_aper04_colour),locus_median=float(t.locus_median),pixel_pass="False"))
pd.DataFrame(out).to_csv(OUT+"/pixel_check.csv",index=False)
json.dump(dict(triggered=1,n_candidates=int(len(cand))),open(OUT+"/pixel_meta.json","w"),indent=1)
print(pd.DataFrame(out).to_string(index=False))
