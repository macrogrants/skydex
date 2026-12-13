import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# muse_lmcbar Amendment A1 descriptive diagnostic (after primary census, see RULES.md):
# bar vs rot90 fractions within the same circular annuli about C_lit, and bar NW/SE halves.
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_lmcbar"); WR=os.path.join(ROOT,"work/muse_lmcrgb")
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
df=pd.read_parquet(os.path.join(WR,"matched_all.parquet"),columns=["det","ra","dec","common","n1","n2","sat1","sat2","sharp","m_f158","m_f106","m_f129","sn_f106","sn_f129","sn_f158","c106_158","c129_158"])
common=df["common"].values.astype(bool); valid=common&(df.n1.values>=150)&(df.n2.values>=450)
finite=np.isfinite(df.m_f106.values)&np.isfinite(df.m_f129.values)&np.isfinite(df.m_f158.values)
sn10=(df.sn_f106.values>=10)&(df.sn_f129.values>=10)&(df.sn_f158.values>=10)
sharpok=(df.sharp.values>=0.35)&(df.sharp.values<=1.10); satok=(df.sat1.values<=0.2)&(df.sat2.values<=0.2)
parentP=valid&finite&sn10&sharpok&satok&(df.m_f158.values>=18.0)&(df.m_f158.values<=23.0)
c106=df.c106_158.values; c129=df.c129_158.values; mag=df.m_f158.values
inG=(c106>=0.15)&(c106<=0.70)&(c129>=0.08)&(c129<=0.45)
inH=(mag>=18.5)&(mag<=20.5)&(c106>=-0.65)&(c106<=0.15)&(c129>=-0.38)&(c129<=0.10)
inRC=(mag>=18.0)&(mag<=19.0)&(c106>=0.05)&(c106<=0.35)&(c129>=0.00)&(c129<=0.25)
Hwin=(mag>=18.5)&(mag<=20.5); RCwin=(mag>=18.0)&(mag<=19.0)
C=(80.8958,-69.7561); Q=0.54; A=0.35
x=(df.ra.values-C[0])*np.cos(np.radians(C[1])); y=df.dec.values-C[1]; r=np.hypot(x,y)
def rho(pa):
    pr=np.radians(pa); u=x*np.sin(pr)+y*np.cos(pr); v=x*np.cos(pr)-y*np.sin(pr); return np.sqrt((u/A)**2+(v/(Q*A))**2)
rho_bar=rho(121.26); rho_rot=rho(211.26)
pr=np.radians(121.26); u_bar=x*np.sin(pr)+y*np.cos(pr)
p(f"parentP={int(parentP.sum())} bar&rot overlap parentP={int((parentP&(rho_bar<=1)&(rho_rot<=1)).sum())}")
rows=[]
annuli=[("r0_015",0,0.15),("r015_030",0.15,0.30),("r030_045",0.30,0.45),("r045_060",0.45,0.60),("r_gt060",0.60,np.inf)]
for lab,lo,hi in annuli:
    am=(r>=lo)&(r<hi if np.isfinite(hi) else r>=lo)
    sub={}
    for nm,mask in [("bar",rho_bar<=1),("rot90",rho_rot<=1)]:
        m=parentP&am&mask; n=int(m.sum()); hw=m&Hwin; rcw=m&RCwin
        sub[nm]=dict(n=n,nG=int((m&inG).sum()),fracG=float((m&inG).sum()/n) if n else np.nan,
                     nHw=int(hw.sum()),nH=int((hw&inH).sum()),fracH=float((hw&inH).sum()/hw.sum()) if hw.sum() else np.nan,
                     nRCw=int(rcw.sum()),nRC=int((rcw&inRC).sum()),fracRC=float((rcw&inRC).sum()/rcw.sum()) if rcw.sum() else np.nan)
        p(f"ann {lab} {nm}: nP={n} G={sub[nm]['nG']}({sub[nm]['fracG']:.4f}) H {sub[nm]['nH']}/{sub[nm]['nHw']}({sub[nm]['fracH']:.4f}) RC {sub[nm]['nRC']}/{sub[nm]['nRCw']}({sub[nm]['fracRC']:.4f})")
    for box,kk,dd in [("G","nG","n"),("H","nH","nHw"),("RC","nRC","nRCw")]:
        ka,na=sub["bar"][kk],sub["bar"][dd]; kb,nb=sub["rot90"][kk],sub["rot90"][dd]
        pa,pb=(ka/na if na else np.nan),(kb/nb if nb else np.nan)
        se=np.sqrt(pa*(1-pa)/na+pb*(1-pb)/nb) if na and nb and np.isfinite(pa) else np.nan
        z=(pa-pb)/se if se and np.isfinite(se) else np.nan
        rows.append(dict(annulus=lab,box=box,n_bar=ka,den_bar=na,frac_bar=pa,n_rot=kb,den_rot=nb,frac_rot=pb,diff=pa-pb,se=se,z=z))
        p(f"  matched {lab} {box}: diff={pa-pb:+.5f} se={se:.5f} z={z:.2f}" if np.isfinite(z) else f"  matched {lab} {box}: diff nan (empty)")
    rows.append(dict(annulus=lab,box="nP_bar",n_bar=sub["bar"]["n"],den_bar=np.nan,frac_bar=np.nan,n_rot=sub["rot90"]["n"],den_rot=np.nan,frac_rot=np.nan,diff=np.nan,se=np.nan,z=np.nan))
pd.DataFrame(rows).to_csv(os.path.join(W,"matched_radius_bar_rot.csv"),index=False)
# bar halves along major axis (u>0 SE side, u<0 NW side for PA121)
for lab,mask in [("bar_NW_u_lt0",rho_bar<=1),("bar_SE_u_gt0",rho_bar<=1)]:
    pass
rows=[]
for lab,m in [("bar_u_neg_NW",u_bar<0),("bar_u_pos_SE",u_bar>=0)]:
    mm=parentP&(rho_bar<=1)&m; n=int(mm.sum()); hw=mm&Hwin
    rrow=dict(half=lab,n_parentP=n,n_G=int((mm&inG).sum()),frac_G=float((mm&inG).sum()/n) if n else np.nan,n_H=int((hw&inH).sum()),n_Hwin=int(hw.sum()),frac_H=float((hw&inH).sum()/hw.sum()) if hw.sum() else np.nan)
    rows.append(rrow); p(f"half {rrow}")
pd.DataFrame(rows).to_csv(os.path.join(W,"bar_halves.csv"),index=False)
open(os.path.join(W,"01b_matched.log.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE01b descriptive matched-radius diagnostic (Amendment A1)")
