import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, json, time, glob, sys
sys.path.insert(0,"code/muse_1007flare")
from calio import read_cal
W="work/muse_1007flare"; OUT=W+"/results"; FIG=W+"/figs"; os.makedirs(FIG,exist_ok=True)
t0=time.time()
def log(s): print("%.1f %s"%(time.time()-t0,s),flush=True)
en=pd.read_csv("work/diff1007/exposure_names_1007.csv")
expname_of=lambda ei: f"{en.visit.values[ei]}_{str(en.expnum.values[ei]).zfill(4)}"
S=pd.read_parquet(OUT+"/series.parquet")
real=pd.read_csv(OUT+"/passers_real_all.csv"); inv=pd.read_csv(OUT+"/passers_inverted_all.csv")
head=real[(real.base_mag>=17)&(real.base_mag<=25.5)&(real.nn_dist>=1.0)].sort_values(["z","amp"],ascending=False)
targets=[]
for _,r in head.head(12).iterrows(): targets.append(("real_headline",r))
nreal=len(targets)
if nreal<12:
    extra=real[(real.base_mag>=17)&(real.base_mag<=25.5)&(real.nn_dist<1.0)].sort_values(["z","amp"],ascending=False)
    for _,r in extra.head(12-nreal).iterrows(): targets.append(("real_blend_diag",r))
inv_head=inv[(inv.base_mag>=17)&(inv.base_mag<=25.5)].sort_values(["z","amp"],ascending=False)
for _,r in inv_head.head(4).iterrows(): targets.append(("inverted_control",r))
log("targets: "+" ".join(f"{k} sid{int(r.sid)} z{r.z:.0f}" for k,r in targets))

# latent scan (one pass over points_parts)
want={}
for ti,(lab,r) in enumerate(targets):
    want.setdefault(int(r.det),[]).append(ti)
lat=[dict() for _ in targets]
parts=sorted(glob.glob("work/muse_1007varnative/points_parts/part*.parquet"))
for pf in parts:
    d=pd.read_parquet(pf,columns=["det","expid","x","y","mag"])
    for det,tis in want.items():
        dd=d[d.det==det]
        if len(dd)==0: continue
        for ti in tis:
            r=targets[ti][1]; pe=int(r.expid_k)
            for back in (1,2):
                e=pe-back
                if e<0: continue
                q=dd[(dd.expid==e)&(np.abs(dd.x.values-float(r.x_k))<6)&(np.abs(dd.y.values-float(r.y_k))<6)]
                if len(q):
                    dist=np.sqrt((q.x.values-float(r.x_k))**2+(q.y.values-float(r.y_k))**2)
                    j=int(np.argmin(dist))
                    key=f"back{back}"
                    cand=dict(dist2px=float(dist[j]),mag=float(q.mag.values[j]),expid=int(e))
                    if key not in lat[ti] or cand["dist2px"]<lat[ti][key]["dist2px"]: lat[ti][key]=cand
    del d
log("latent scan done")

def ap_stats(img_njy,x,y):
    # restrict to window for speed
    x0,x1=int(max(0,x-20)),int(min(img_njy.shape[1],x+21)); y0,y1=int(max(0,y-20)),int(min(img_njy.shape[0],y+21))
    sub=img_njy[y0:y1,x0:x1]; sy,sx=np.mgrid[y0:y1,x0:x1]
    r2=np.sqrt((sx-x)**2+(sy-y)**2)
    ann=sub[(r2>=9)&(r2<=13)]; bg=np.median(ann); mad=np.median(np.abs(ann-bg))*1.4826
    out={}
    for rr in (2,3,5):
        m=r2<=rr; out[f"ap{rr}"]=float(np.sum(sub[m]-bg)); out[f"ap{rr}_n"]=int(m.sum()); out[f"ap{rr}_noise"]=float(mad*np.sqrt(m.sum()))
    # centroid r5 flux-weighted (bg subtracted, positive only)
    m=(r2<=5); w=np.clip(sub[m]-bg,0,None)
    if w.sum()>0:
        out["cx"]=float(np.sum(sx[m]*w)/w.sum()); out["cy"]=float(np.sum(sy[m]*w)/w.sum())
    else:
        out["cx"]=float("nan"); out["cy"]=float("nan")
    out["bg"]=float(bg); out["ann_mad"]=float(mad)
    return out

def load_img(row,expid,xk=None,yk=None):
    ename=expname_of(int(expid)); det=int(row.det); filt=str(row.filt)
    key=f"roman/public/1007/L2/{ename}_wfi{det:02d}_{filt}_cal.asdf"
    arr,meta=read_cal(key,names=("data",),nchunk=1)
    return arr["data"].astype(float)*meta["njy_per_pix"], key

rows=[]; stamps={}
for ti,(lab,r) in enumerate(targets):
    k=int(r.peak_k)
    mags=np.array([r.magc0,r.magc1,r.magc2,r.magc3]); oth=[j for j in range(4) if j!=k]
    kb=int(oth[np.argmin(np.abs(mags[oth]-r.base_mag))])
    srow=S[S.sid==int(r.sid)]
    expids=[int(srow.iloc[0][f"expid{j}"]) for j in range(4)]
    xs=[float(srow.iloc[0][f"x{j}"]) for j in range(4)]; ys=[float(srow.iloc[0][f"y{j}"]) for j in range(4)]
    img_pk,key_pk=load_img(r,expids[k]); img_bs,key_bs=load_img(r,expids[kb])
    pk=ap_stats(img_pk,xs[k],ys[k]); bs=ap_stats(img_bs,xs[kb],ys[kb])
    # template neighbours in peak exposure
    nb=S[(S.vidx==int(r.vidx))&(S.det==int(r.det))&(S.nn_dist>=2.0)].copy()
    nb["dm"]=np.abs(nb.mag_med_all-float(r.base_mag)); nb=nb.sort_values("dm").head(20)
    cs=[]
    for _,nr in nb.iterrows():
        xx=float(nr[f"x{k}"]); yy=float(nr[f"y{k}"])
        if np.isnan(xx): continue
        a=ap_stats(img_pk,xx,yy)
        if a["ap5"]>0: cs.append(a["ap2"]/a["ap5"])
    c_tmpl=float(np.median(cs)) if cs else np.nan
    c_pk=pk["ap2"]/pk["ap5"] if pk["ap5"]!=0 else np.nan
    def magdiff(a,b):  # mag(a)-mag(b) aperture r3
        return float(-2.5*np.log10(a["ap3"]/b["ap3"])) if a["ap3"]>0 and b["ap3"]>0 else np.nan
    pix_amp = magdiff(bs,pk) if lab!="inverted_control" else magdiff(pk,bs)  # + = brightening (real) / dip depth (inv toy check)
    centoff=float(np.hypot(pk["cx"]-xs[k],pk["cy"]-ys[k])) if not np.isnan(pk["cx"]) else np.nan
    if lab=="inverted_control": centoff=float(np.hypot(bs["cx"]-xs[kb],bs["cy"]-ys[kb])) if not np.isnan(bs["cx"]) else np.nan
    if lab=="inverted_control": c_main=bs["ap2"]/bs["ap5"] if bs["ap5"]!=0 else np.nan
    else: c_main=c_pk
    snr_bs=bs["ap3"]/bs["ap3_noise"] if bs["ap3_noise"]>0 else np.nan
    ratio=pix_amp/float(r.amp) if float(r.amp)!=0 else np.nan
    criteria=dict(pix_amp_ge015=bool(pix_amp>=0.15), ratio_ok=bool(0.3<=ratio<=3.0),
                  cent_ok=bool(centoff<=1.5), conc_ok=bool(abs(c_main-c_tmpl)<=0.20 and c_main<0.92),
                  base_snr_ok=bool(snr_bs>=5))
    pixpass=all(criteria.values())
    # latent verdicts
    L=lat[ti]; latent="PASS"
    b1=L.get("back1"); b2=L.get("back2")
    if b1 and b1["dist2px"]<2.0 and b1["mag"]<17: latent="FAIL"
    if b2 and b2["dist2px"]<2.0 and b2["mag"]<15: latent="FAIL"
    if k==0 and b1 and b1["dist2px"]<2.0 and b1["mag"]<19: latent="FAIL_FIRST"
    watch = bool((b1 and b1["dist2px"]<2.0 and 17<=b1["mag"]<19) or (b2 and b2["dist2px"]<2.0 and b2["mag"]<19))
    if latent=="PASS" and watch: latent="WATCH"
    rows.append(dict(ti=ti,label=lab,sid=int(r.sid),visit=r.visit,filt=r.filt,det=int(r.det),ra=float(r.ra),dec=float(r.dec),
        peak_k=k,base_k=kb,amp_cat=float(r.amp),z_cat=float(r.z),base_mag=float(r.base_mag),nn_dist=float(r.nn_dist),
        pix_amp_r3=float(pix_amp),ratio=float(ratio),pix_pass=bool(pixpass),centoff_px=centoff,
        conc_peak=float(c_pk),conc_base=float(bs["ap2"]/bs["ap5"] if bs["ap5"]!=0 else np.nan),conc_tmpl=c_tmpl,
        base_ap_snr=float(snr_bs),ap3_peak=float(pk["ap3"]),ap3_base=float(bs["ap3"]),
        latent=latent,lat_back1=str(b1),lat_back2=str(b2),
        key_peak=key_pk,key_base=key_bs,**{f" crit_{kk}":vv for kk,vv in criteria.items()}))
    stamps[ti]=(img_pk,xs[k],ys[k],img_bs,xs[kb],ys[kb])
    log(f"[{ti}] {lab} sid{int(r.sid)} pixamp={pix_amp:.2f} ratio={ratio:.2f} cent={centoff:.2f} conc={c_main:.2f} tmpl={c_tmpl:.2f} pass={pixpass} latent={latent}")
    del img_pk,img_bs

R=pd.DataFrame(rows); R.to_csv(OUT+"/pixel_latent.csv",index=False)
# montage
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
n=len(rows); fig,axes=plt.subplots(n,2,figsize=(6,3*n))
if n==1: axes=axes[None,:]
for ti in range(n):
    img_pk,xk,yk,img_bs,xb,yb=stamps[ti]
    for ax,img,xx,yy,ttl in zip(axes[ti],[img_pk,img_bs],[xk,xb],[yk,yb],["peak","baseline"]):
        xi,yi=int(round(xx)),int(round(yy)); h=15
        sub=img[max(0,yi-h):yi+h+1,max(0,xi-h):xi+h+1]
        v=np.percentile(sub,99.5) if sub.size else 1
        ax.imshow(np.arcsinh(sub/max(v,1e-9)*3),cmap="viridis",origin="lower")
        ax.plot(h if xi-h>=0 else xi, h if yi-h>=0 else yi, "+",color="red",ms=8)
        ax.set_title(f"#{ti} {rows[ti]['label']} sid{rows[ti]['sid']} {ttl}",fontsize=8); ax.set_xticks([]); ax.set_yticks([])
fig.tight_layout(); fig.savefig(FIG+"/pixel_montage.png",dpi=110)
plt.close(fig)
log("PIXEL DONE")
print(R.to_string())
