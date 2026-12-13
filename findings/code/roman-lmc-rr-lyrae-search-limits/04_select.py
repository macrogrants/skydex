import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import sys, json, numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rrlib as R, vlib_copy as V
from scipy.spatial import cKDTree
OUT=os.path.join(R.WORK,"results")
th=json.load(open(os.path.join(OUT,"thresholds.json"))); Z0=float(th["Z0"])
D=pd.read_parquet(os.path.join(OUT,"pool_all_pre.parquet"))
D=D.reset_index(drop=True)  # coordinator fix: per-detector frames share RangeIndex labels; .at needs unique labels
print("pool",len(D),"Z0",Z0)
D["fluxamp"]=D.A1*D.med
# Cuts (frozen RULES sec4)
dphi=np.abs(((D.phi21-np.pi)+np.pi)%(2*np.pi)-np.pi) if "phi21" in D else np.nan
D["ecl_shape"]=(D.s2>=4)&(dphi<=0.6)&(D.w50<0.35)
D["eb_suspect"]=(D.Fodd>=30)&(D.depth2<0.9*D.depth1)
D["split_ok"]=np.where(D.P_ref<=0.8836/2, (D.split_ratio>=0.5)&(D.split_ratio<=2.0)&(D.split_dph<0.20), True)
base=(D.Z>=Z0)&(D.A1>=0.035)&(D.P_ref>=0.20)&(D.P_ref<=0.90)&(D.p2p>=0.08)&(D.p2p<=1.20)&(D.phase_cov>=0.8)&(~D.ecl_shape)&(D.split_ok)
D["base_pass"]=base.fillna(False)
# Copy rule among base+pre pool stars with Z>=Z0&A1>=0.035 in same det within 2arcsec, same f
def unit(ra,dec):
    ra=np.radians(ra); dec=np.radians(dec); return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
D["copy"]=False
T_B=0.88357073
for det,g in D.groupby("det"):
    cand=g[(g.Z>=Z0)&(g.A1>=0.035)]
    if len(cand)==0: continue
    tree=cKDTree(unit(cand.ra.values,cand.dec.values))
    chord=2*np.sin(np.radians(2/3600)/2)
    neigh=tree.query_ball_point(unit(cand.ra.values,cand.dec.values),chord)
    idxmap={idx:i for i,idx in enumerate(cand.index)}
    for i,idx in enumerate(cand.index):
        if not D.at[idx,"base_pass"]: continue
        f0=D.at[idx,"f_best"]; keep=True
        for j in neigh[i]:
            if j==i: continue
            oidx=cand.index[j]; fo=D.at[oidx,"f_best"]
            if abs(fo-f0)<1.0/T_B or abs(fo-2*f0)<1.0/T_B or abs(2*fo-f0)<1.0/T_B:
                if D.at[oidx,"fluxamp"]>D.at[idx,"fluxamp"]: keep=False; break
        if not keep: D.at[idx,"copy"]=True
D["cat_pass"]=D.base_pass&(~D["copy"])
print("base_pass",int(D.base_pass.sum()),"copy among base",int((D.base_pass&D["copy"]).sum()),"cat_pass",int(D.cat_pass.sum()))
print(D[D.cat_pass][["det","sid","ra","dec","mag","col","P_ref","Z","A1","p2p","ecl_shape","eb_suspect","nn"]].sort_values("Z",ascending=False).head(40).to_string(index=False) if D.cat_pass.sum() else "none")
# ---- date A
rowsA=[]
sa_all=[]
for di in range(1,19):
    det="wfi%02d"%di
    sa=pd.read_parquet(os.path.join(R.S1,det+"_d0_stars.parquet"),columns=["det","sid","ra","dec","mag","sig","searched","nval"])
    sa_all.append(sa)
sa=pd.concat(sa_all)
C=D[D.cat_pass].copy()
def chord_arcsec(a): return 2*np.sin(np.radians(a/3600)/2)
ta=cKDTree(unit(sa.ra.values,sa.dec.values))
d,j=ta.query(unit(C.ra.values,C.dec.values),distance_upper_bound=chord_arcsec(1.0)); ok=np.isfinite(d)
dra=np.median((sa.ra.values[j[ok]]-C.ra.values[ok])*np.cos(np.radians(C.dec.values[ok])))*3600
dde=np.median((sa.dec.values[j[ok]]-C.dec.values[ok]))*3600
print("dateA offset arcsec",dra,dde,"n",int(ok.sum()))
d,j=ta.query(unit(C.ra.values+dra/3600/np.cos(np.radians(C.dec.values)),C.dec.values+dde/3600),distance_upper_bound=chord_arcsec(0.3)); ok=np.isfinite(d)
C["A_det"]=""; C["A_sid"]=-1; C["A_meas"]=False
C.loc[ok,"A_det"]=sa.det.values[j[ok]]; C.loc[ok,"A_sid"]=sa.sid.values[j[ok]]; C.loc[ok,"A_meas"]=sa.searched.values[j[ok]]
C["A_Z"]=np.nan; C["A_amp"]=np.nan; C["A_Zctl"]=np.nan; C["A_ampctl"]=np.nan
rng=np.random.default_rng(4242); allf=D.f_ref.values
mt0=np.load(os.path.join(R.S1,"wfi01_d0_meta.npz")); T_A=float(mt0["T"])
for det in sorted(C.A_det.unique()):
    if det=="": continue
    ci=np.where((C.A_det.values==det)&C.A_meas.values)[0]
    if len(ci)==0: continue
    mt=np.load(os.path.join(R.S1,det+"_d0_meta.npz")); t=mt["t"]; good=mt["good"]; tg=t[good]
    row=R.row_index(det,0); r=np.load(os.path.join(R.S1,det+"_d0_r.npy"),mmap_mode="r")
    rr=np.array(r[[row[int(s)] for s in C.A_sid.values[ci]]][:,good],"f8")
    yy=np.nansum((rr-np.nanmean(rr,axis=1,keepdims=True))**2,axis=1)
    fc=C.f_ref.values[ci]
    fctl=np.empty(len(ci))
    for nn_ in range(len(ci)):
        for _try in range(1000):
            x=float(allf[rng.integers(len(allf))])
            if abs(x-fc[nn_])>=2.0/T_B:
                chosen=x; break
        else:
            chosen=float(allf[rng.integers(len(allf))])
        fctl[nn_]=chosen
    for lab,f0_ in (("",fc),("ctl",fctl)):
        best=np.full(len(ci),-1.0); bamp=np.zeros(len(ci))
        for k in range(-8,9):
            ft=f0_+k/(8*T_A)
            c,_mod,rss,n_=V.sinfit(tg,rr,ft)
            p=1-rss/np.maximum(yy,1e-30); Z=(n_-3)/2.0*p/np.maximum(1-p,1e-9); am=np.hypot(c[:,1],c[:,2])
            up=Z>best; best[up]=Z[up]; bamp[up]=am[up]
        C.loc[C.index[ci],"A_Z"+lab]=best; C.loc[C.index[ci],"A_amp"+lab]=bamp
am=C.A_meas.values
ratio_ok=lambda amp:(amp/C.A1.values>=0.5)&(amp/C.A1.values<=2.0)
ZA0=float(np.nanpercentile(np.where(ratio_ok(C.A_ampctl.values),C.A_Zctl.values,0)[am],99)) if am.sum() else np.nan
C["A_conf"]=am&(C.A_Z.values>=ZA0)&ratio_ok(C.A_amp.values)
C["A_conf_ctl"]=am&(C.A_Zctl.values>=ZA0)&ratio_ok(C.A_ampctl.values)
print("dateA ZA0",ZA0,"measured",int(am.sum()),"confirmed",int(C.A_conf.sum()),"ctl",int(C.A_conf_ctl.sum()))
json.dump(dict(ZA0=ZA0),open(os.path.join(OUT,"dateA_threshold.json"),"w"),indent=1)
D.to_parquet(os.path.join(OUT,"pool_scored.parquet"))
C.to_csv(os.path.join(OUT,"catalogue_passers.csv"),index=False)
# cutflow
cf=[]
steps=[("pool HB",np.ones(len(D),bool)),("Z>=Z0",D.Z.values>=Z0),("A1>=0.035",(D.Z.values>=Z0)&(D.A1.values>=0.035)),("P_ref in claim",(D.Z.values>=Z0)&(D.A1.values>=0.035)&(D.P_ref.values>=0.2)&(D.P_ref.values<=0.9)),("p2p range",base.values|False)]
cf.append(dict(step="pool HB",n=int(len(D))))
cf.append(dict(step="Z>=Z0",n=int((D.Z>=Z0).sum())))
cf.append(dict(step="+A1>=0.035",n=int(((D.Z>=Z0)&(D.A1>=0.035)).sum())))
cf.append(dict(step="+Pclaim+p2p+phasecov+shape+split (base)",n=int(D.base_pass.sum())))
cf.append(dict(step="+not copy =cat_pass",n=int(D.cat_pass.sum())))
pd.DataFrame(cf).to_csv(os.path.join(OUT,"cutflow.csv"),index=False)
print(pd.DataFrame(cf).to_string(index=False))
