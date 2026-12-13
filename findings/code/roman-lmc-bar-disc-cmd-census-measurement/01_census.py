import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# muse_lmcbar frozen regional census. RULES.md frozen 2026-12-12 BEFORE this ran.
# Read-only matched flow from muse_lmcrgb; boxes G (lmcrgb) and H/H_rededge (lmchb) reused.
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_lmcbar"); WR=os.path.join(ROOT,"work/muse_lmcrgb")
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
df=pd.read_parquet(os.path.join(WR,"matched_all.parquet"))
p(f"matched_all(lmcrgb,read-only) rows {len(df)} cols_ok={all(c in df.columns for c in ['ra','dec','det','c106_158','c129_158','m_f158','sat1','sat2'])}")
common=df["common"].values.astype(bool)
valid=common&(df.n1.values>=150)&(df.n2.values>=450)
finite=np.isfinite(df.m_f106.values)&np.isfinite(df.m_f129.values)&np.isfinite(df.m_f158.values)
sn10=(df.sn_f106.values>=10)&(df.sn_f129.values>=10)&(df.sn_f158.values>=10)
sharpok=(df.sharp.values>=0.35)&(df.sharp.values<=1.10)
satok=(df.sat1.values<=0.2)&(df.sat2.values<=0.2)
parentP=valid&finite&sn10&sharpok&satok&(df.m_f158.values>=18.0)&(df.m_f158.values<=23.0)
parentS=valid&finite&sn10&sharpok
c106=df.c106_158.values; c129=df.c129_158.values; mag=df.m_f158.values
inG=(c106>=0.15)&(c106<=0.70)&(c129>=0.08)&(c129<=0.45)
inH=(mag>=18.5)&(mag<=20.5)&(c106>=-0.65)&(c106<=0.15)&(c129>=-0.38)&(c129<=0.10)
inHred=inH&(c106>=0.0)
inRC=(mag>=18.0)&(mag<=19.0)&(c106>=0.05)&(c106<=0.35)&(c129>=0.00)&(c129<=0.25)
def inG_shift(s):
    return (c106>=0.15+s)&(c106<=0.70+s)&(c129>=0.08)&(c129<=0.45)
def inH_shift(s):
    return (mag>=18.5)&(mag<=20.5)&(c106>=-0.65+s)&(c106<=0.15+s)&(c129>=-0.38)&(c129<=0.10)
inH_magshift=(mag>=20.5)&(mag<=22.5)&(c106>=-0.65)&(c106<=0.15)&(c129>=-0.38)&(c129<=0.10)
inH_redmirror=(mag>=18.5)&(mag<=20.5)&(c106>=0.15)&(c106<=0.95)&(c129>=0.10)&(c129<=0.50)
inG_bluemirror=(c106>=-0.70)&(c106<=-0.15)&(c129>=-0.45)&(c129<=-0.08)
Hwin=(mag>=18.5)&(mag<=20.5); RCwin=(mag>=18.0)&(mag<=19.0)
df["parentP"]=parentP; df["parentS"]=parentS; df["inG"]=inG; df["inH"]=inH; df["inHred"]=inHred; df["inRC"]=inRC; df["Hwin"]=Hwin; df["RCwin"]=RCwin
p(f"cutflow matched={len(df)} common={int(common.sum())} valid={int(valid.sum())} parentP={int(parentP.sum())} parentS={int(parentS.sum())}")
p(f"TierP totals G={int((parentP&inG).sum())} H={int((parentP&inH).sum())} Hred={int((parentP&inHred).sum())} RCcore={int((parentP&inRC).sum())}")
# geometry
C_LIT=(80.8958,-69.7561); C_FLD=(80.3472,-69.5552); PA_BAR=121.26; Q=0.54; A_OP=0.35
def proj(ra,dec,ra0,dec0):
    return (ra-ra0)*np.cos(np.radians(dec0)), dec-dec0
x,y=proj(df.ra.values,df.dec.values,*C_LIT); r_lit=np.hypot(x,y)
xf,yf=proj(df.ra.values,df.dec.values,*C_FLD); r_fld=np.hypot(xf,yf)
az=np.degrees(np.arctan2(x,y))%360.0
def rho_of(pa_deg,a,xx=None,yy=None):
    if xx is None: xx,yy=x,y
    pa=np.radians(pa_deg); u=xx*np.sin(pa)+yy*np.cos(pa); v=xx*np.cos(pa)-yy*np.sin(pa)
    return np.sqrt((u/a)**2+(v/(Q*a))**2)
regions={}  # name -> (mask, group)
for pa,lab in [(121.26,"bar"),(211.26,"rot90"),(166.26,"rot45"),(256.26,"rot135")]:
    regions[f"ellipse_{lab}_a035"]=(rho_of(pa,A_OP)<=1.0,"ellipse_primary" if lab in("bar","rot90") else "ellipse_sensitivity")
for a,lab in [(0.25,"a025"),(0.50,"a050")]:
    regions[f"ellipse_bar_{lab}"]=(rho_of(121.26,a)<=1.0,"ellipse_sensitivity")
    regions[f"ellipse_rot90_{lab}"]=(rho_of(211.26,a)<=1.0,"ellipse_sensitivity")
rb=rho_of(121.26,A_OP)
for lab,lo,hi in [("rho_le1",0,1),("rho_1_15",1,1.5),("rho_15_25",1.5,2.5),("rho_gt25",2.5,np.inf)]:
    regions[f"ellann_bar_{lab}"]=((rb>lo if lo>0 else rb>=0)&(rb<=hi if np.isfinite(hi) else rb>lo),"elliptical_annulus")
    if lab=="rho_gt25": regions[f"ellann_bar_{lab}"]=(rb>2.5,"elliptical_annulus")
for lab,lo,hi in [("r0_015",0,0.15),("r015_030",0.15,0.30),("r030_045",0.30,0.45),("r045_060",0.45,0.60),("r_gt060",0.60,np.inf)]:
    regions[f"circann_lit_{lab}"]=((r_lit>=lo)&(r_lit<hi if np.isfinite(hi) else r_lit>=lo),"disc_annulus_lit")
for i in range(8):
    lo=i*45.0; hi=lo+45.0
    regions[f"sector_{int(lo):03d}_{int(hi):03d}"]=((r_lit>=0.15)&(r_lit<0.60)&(az>=lo)&(az<hi),"azimuth_sector")
for lab,lo,hi in [("r_lt015",0,0.15),("r015_025",0.15,0.25),("r025_035",0.25,0.35),("r_gt035",0.35,np.inf)]:
    regions[f"circann_field_{lab}"]=((r_fld>=lo)&(r_fld<hi if np.isfinite(hi) else r_fld>=lo)," annulus_field_descriptive".strip())
regions["whole_field"]=(np.ones(len(df),bool),"whole")
# projected hull areas
from scipy.spatial import ConvexHull
from matplotlib.path import Path
subP=df[parentP]
xs,ys=proj(subP.ra.values,subP.dec.values,*C_LIT)
samp=np.c_[xs[::20],ys[::20]]; hull=samp[ConvexHull(samp).vertices]
gx,gy=np.meshgrid(np.arange(-0.85,0.851,0.01),np.arange(-0.85,0.851,0.01))
gpts=np.c_[gx.ravel(),gy.ravel()]; inside=Path(hull).contains_points(gpts)
p(f"projected hull area deg2={float(inside.sum()*0.0001):.4f} (approx, gaps inflate)")
gr=np.hypot(gpts[:,0],gpts[:,1]); gaz=np.degrees(np.arctan2(gpts[:,0],gpts[:,1]))%360.0
def grid_mask(name):
    if name.startswith("ellipse_bar_a035") or name=="ellipse_bar_a035": return rho_of(121.26,A_OP,gpts[:,0],gpts[:,1])<=1
    if name=="ellipse_rot90_a035": return rho_of(211.26,A_OP,gpts[:,0],gpts[:,1])<=1
    if name=="ellipse_rot45_a035": return rho_of(166.26,A_OP,gpts[:,0],gpts[:,1])<=1
    if name=="ellipse_rot135_a035": return rho_of(256.26,A_OP,gpts[:,0],gpts[:,1])<=1
    if name=="ellipse_bar_a025": return rho_of(121.26,0.25,gpts[:,0],gpts[:,1])<=1
    if name=="ellipse_rot90_a025": return rho_of(211.26,0.25,gpts[:,0],gpts[:,1])<=1
    if name=="ellipse_bar_a050": return rho_of(121.26,0.50,gpts[:,0],gpts[:,1])<=1
    if name=="ellipse_rot90_a050": return rho_of(211.26,0.50,gpts[:,0],gpts[:,1])<=1
    if name.startswith("ellann_bar"):
        r=rho_of(121.26,A_OP,gpts[:,0],gpts[:,1])
        lohi={"ellann_bar_rho_le1":(0,1),"ellann_bar_rho_1_15":(1,1.5),"ellann_bar_rho_15_25":(1.5,2.5),"ellann_bar_rho_gt25":(2.5,np.inf)}[name]
        return (r>=lohi[0])&(r<=lohi[1]) if np.isfinite(lohi[1]) else (r>lohi[0])
    if name.startswith("circann_lit"):
        lohi={"circann_lit_r0_015":(0,0.15),"circann_lit_r015_030":(0.15,0.30),"circann_lit_r030_045":(0.30,0.45),"circann_lit_r045_060":(0.45,0.60),"circann_lit_r_gt060":(0.60,np.inf)}[name]
        return (gr>=lohi[0])&(gr<lohi[1]) if np.isfinite(lohi[1]) else (gr>=lohi[0])
    if name.startswith("sector"):
        lo=int(name.split("_")[1]); return (gr>=0.15)&(gr<0.60)&(gaz>=lo)&(gaz<lo+45)
    if name.startswith("circann_field"):
        # grid is about C_lit; field-centre radius on grid:
        cosd=np.cos(np.radians(C_LIT[1])); fx=gpts[:,0]+ (C_LIT[0]-C_FLD[0])*cosd; fy=gpts[:,1]+(C_LIT[1]-C_FLD[1]); fr=np.hypot(fx,fy)
        lohi={"circann_field_r_lt015":(0,0.15),"circann_field_r015_025":(0.15,0.25),"circann_field_r025_035":(0.25,0.35),"circann_field_r_gt035":(0.35,np.inf)}[name]
        return (fr>=lohi[0])&(fr<lohi[1]) if np.isfinite(lohi[1]) else (fr>=lohi[0])
    if name=="whole_field": return np.ones(len(gpts),bool)
    return np.zeros(len(gpts),bool)
def frac_err(k,n):
    if n==0: return np.nan
    pr=k/n; return float(np.sqrt(pr*(1-pr)/n)) if 0<pr<1 else float(np.sqrt(max(k,0.5))/n)
rows=[]
for name,(mask,grp) in regions.items():
    mP=mask&parentP; nP=int(mP.sum())
    gsub=df[mP]
    nG=int(gsub.inG.sum()); hw=gsub.Hwin.values.astype(bool); nHw=int(hw.sum()); nH=int((gsub.inH.values&hw).sum()) if nP else 0
    nHred=int(gsub.inHred.sum()); rcw=gsub.RCwin.values.astype(bool); nRCw=int(rcw.sum()); nRC=int((gsub.inRC.values&rcw).sum()) if nP else 0
    gm=grid_mask(name); area=float(np.sum(inside&gm)*0.0001)
    mS=mask&parentS; gS=df[mS]
    r=dict(region=name,group=grp,n_parentP=nP,hull_area_deg2_approx=area,
      surfden_parentP_per_deg2_approx=(nP/area if area>0 else np.nan),
      n_G=nG,frac_G=(nG/nP if nP else np.nan),frac_G_err_binom=frac_err(nG,nP),
      n_parentP_Hwin=nHw,n_H=nH,frac_H_inwin=(nH/nHw if nHw else np.nan),frac_H_err_binom=frac_err(nH,nHw),
      n_Hrededge=nHred,frac_Hred_inwin=(nHred/nHw if nHw else np.nan),
      n_parentP_RCwin=nRCw,n_RCcore=nRC,frac_RC_inwin=(nRC/nRCw if nRCw else np.nan),frac_RC_err_binom=frac_err(nRC,nRCw),
      n_Gshift_p030=int(inG_shift(0.30)[mP].sum()),n_Gshift_m030=int(inG_shift(-0.30)[mP].sum()),
      n_Hshift_p030=int(inH_shift(0.30)[mP].sum()),n_Hshift_m030=int(inH_shift(-0.30)[mP].sum()),
      med_m158_P=float(np.nanmedian(gsub.m_f158.values)) if nP else np.nan,
      med_c106_P=float(np.nanmedian(gsub.c106_158.values)) if nP else np.nan,
      med_c129_P=float(np.nanmedian(gsub.c129_158.values)) if nP else np.nan,
      n_parentS=int(mS.sum()),n_G_S=int(gS.inG.sum()),n_H_S=int(gS.inH.sum()),
      frac_sat_either_S=float(np.mean((gS.sat1.values>0.2)|(gS.sat2.values>0.2))) if len(gS) else np.nan,
      frac_sat_either_inH_S=float(np.mean((gS.sat1.values[gS.inH.values]>0.2)|(gS.sat2.values[gS.inH.values]>0.2))) if gS.inH.sum() else np.nan)
    rows.append(r)
    p(f"region {name} [{grp}] nP={nP} area={area:.3f} dens={r['surfden_parentP_per_deg2_approx']:.0f} G={nG}({r['frac_G']:.4f}) Hwin n={nHw} H={nH}({r['frac_H_inwin']:.4f}) Hred={nHred} RC={nRC}({r['frac_RC_inwin']:.4f}) medc106={r['med_c106_P']:.3f}")
reg=pd.DataFrame(rows); reg.to_csv(os.path.join(W,"regional_counts.csv"),index=False)
# global controls
rows=[]
for tier,mask in [("P",parentP),("S",parentS)]:
    g=df[mask]; rows.append(dict(tier=tier,n_parent=int(mask.sum()),n_G=int(g.inG.sum()),frac_G=float(g.inG.mean()),
      n_Gshift_p030=int(inG_shift(0.30)[mask].sum()),n_Gshift_m030=int(inG_shift(-0.30)[mask].sum()),n_G_bluemirror=int(inG_bluemirror[mask].sum()),
      n_H=int(g.inH.sum()),n_Hshift_p030=int(inH_shift(0.30)[mask].sum()),n_Hshift_m030=int(inH_shift(-0.30)[mask].sum()),
      n_H_magshift_p20=int(inH_magshift[mask].sum()),n_H_redmirror=int(inH_redmirror[mask].sum()),
      n_Hred=int(g.inHred.sum()),n_RC=int(g.inRC.sum()),
      frac_sat_either_inG=float(np.mean((g.sat1.values[g.inG.values]>0.2)|(g.sat2.values[g.inG.values]>0.2))) if g.inG.sum() else np.nan))
    p(f"global control tier{tier} {rows[-1]}")
pd.DataFrame(rows).to_csv(os.path.join(W,"global_controls.csv"),index=False)
# primary bar vs rot90 comparison
def getreg(nm): return reg[reg.region==nm].iloc[0]
rows=[]
for box,nkey,dkey,ekey in [("G","n_G","n_parentP","frac_G_err_binom"),("H_inwin","n_H","n_parentP_Hwin","frac_H_err_binom"),("Hred_inwin","n_Hrededge","n_parentP_Hwin",None),("RCcore_inwin","n_RCcore","n_parentP_RCwin","frac_RC_err_binom")]:
    a=getreg("ellipse_bar_a035"); b=getreg("ellipse_rot90_a035")
    ka,na=int(a[nkey]),int(a[dkey]); kb,nb=int(b[nkey]),int(b[dkey])
    pa,pb=ka/na if na else np.nan,kb/nb if nb else np.nan
    se=np.sqrt(pa*(1-pa)/na+pb*(1-pb)/nb) if na and nb else np.nan; z=(pa-pb)/se if se and np.isfinite(se) else np.nan
    rows.append(dict(box=box,n_bar=ka,den_bar=na,frac_bar=pa,n_rot=kb,den_rot=nb,frac_rot=pb,diff_frac=pa-pb,se_diff=se,z=z))
    p(f"BARvsROT90 {box}: bar {ka}/{na}={pa:.5f} rot {kb}/{nb}={pb:.5f} diff={pa-pb:+.5f} se={se:.5f} z={z:.2f}")
a=getreg("ellipse_bar_a035"); b=getreg("ellipse_rot90_a035")
lr=np.log((a.n_parentP/a.hull_area_deg2_approx)/(b.n_parentP/b.hull_area_deg2_approx)); selr=np.sqrt(1/a.n_parentP+1/b.n_parentP)
rows.append(dict(box="density_parentP_hullapprox_ratio_bar_over_rot",n_bar=int(a.n_parentP),den_bar=float(a.hull_area_deg2_approx),frac_bar=float(a.n_parentP/a.hull_area_deg2_approx),n_rot=int(b.n_parentP),den_rot=float(b.hull_area_deg2_approx),frac_rot=float(b.n_parentP/b.hull_area_deg2_approx),diff_frac=float(np.exp(lr)),se_diff=float(selr),z=float(lr/selr)))
p(f"BARvsROT90 density ratio={np.exp(lr):.4f} logratio_se={selr:.5f} z_log={lr/selr:.2f} (hull approx)")
pd.DataFrame(rows).to_csv(os.path.join(W,"bar_vs_rot90.csv"),index=False)
# chi2 vs constant fraction for annulus/sector sets (H inwin and G)
from scipy.stats import chi2 as chi2dist
def chi2test(subset,den_col,num_col,label):
    s=reg[reg.region.isin(subset)].copy(); s=s[s[den_col]>0]
    if len(s)<2: return
    ftot=float(s[num_col].sum()/s[den_col].sum()); chi=0.0
    for _,r in s.iterrows():
        exp=ftot*float(r[den_col]); chi+=float((r[num_col]-exp)**2/exp) if exp>0 else 0.0
    dof=len(s)-1; pval=float(chi2dist.sf(chi,dof)) if dof>0 else np.nan
    p(f"chi2[{label}] vs constant frac={ftot:.4f} chi2={chi:.1f} dof={dof} p={pval:.3g} bins={list(s.region)} (deviation diagnostic; mag mix/footprint differ)")
    return dict(label=label,frac_const=ftot,chi2=chi,dof=dof,p=pval)
chirows=[]
for den,num,lab in [("n_parentP_Hwin","n_H","H_disc_annuli_lit"),("n_parentP","n_G","G_disc_annuli_lit"),("n_parentP_Hwin","n_H","H_sectors"),("n_parentP","n_G","G_sectors"),("n_parentP_Hwin","n_H","H_ellann_bar"),("n_parentP","n_G","G_ellann_bar"),("n_parentP_RCwin","n_RCcore","RC_disc_annuli_lit")]:
    if "sectors" in lab: subset=[f"sector_{i:03d}_{i+45:03d}" for i in range(0,360,45)]
    elif "ellann" in lab: subset=["ellann_bar_rho_le1","ellann_bar_rho_1_15","ellann_bar_rho_15_25","ellann_bar_rho_gt25"]
    else: subset=["circann_lit_r0_015","circann_lit_r015_030","circann_lit_r030_045","circann_lit_r045_060","circann_lit_r_gt060"]
    o=chi2test(subset,den,num,lab)
    if o: chirows.append(o)
pd.DataFrame(chirows).to_csv(os.path.join(W,"chi2_tests.csv"),index=False)
# per-detector bar/rot
rows=[]
for det,g in df[parentP].groupby("det"):
    idx=g.index.values
    def cnt(mask_full):
        m=mask_full.loc[idx].values if hasattr(mask_full,"loc") else mask_full[idx]
        return int(m.sum())
    # masks are numpy arrays aligned to df order; use positional via df index positions
    pos=np.where(parentP)[0][df[parentP]["det"].values==det] if False else None
    rows.append(dict(det=det,n_parentP=len(g)))
# simpler positional per-detector (redo with boolean arrays)
detvals=df.det.values
rows=[]
for det in sorted(set(detvals[parentP])):
    base=parentP&(detvals==det); nP=int(base.sum())
    def c(mask): return int((base&mask).sum())
    hwmask=base&Hwin
    rows.append(dict(det=det,n_parentP=nP,
      n_bar=int((base&regions["ellipse_bar_a035"][0]).sum()),n_rot90=int((base&regions["ellipse_rot90_a035"][0]).sum()),
      n_G_bar=int(c(inG)&regions["ellipse_bar_a035"][0].sum() if False else (base&inG&regions["ellipse_bar_a035"][0]).sum()),
      n_parentP_Hwin=int(hwmask.sum()),n_H=int((hwmask&inH).sum()),n_G=int((base&inG).sum()),
      frac_G=float((base&inG).sum()/nP) if nP else np.nan))
pd.DataFrame(rows).to_csv(os.path.join(W,"per_detector_counts.csv"),index=False)
p(f"per-detector rows {len(rows)}")
# slim TierP for figures (deleted-regenerable intermediate, not staged)
cols=["det","ra","dec","m_f158","m_f106","m_f129","c106_158","c129_158","sat1","sat2"]
slim=df[parentP][cols].copy(); slim["x_lit"]=x[parentP]; slim["y_lit"]=y[parentP]; slim["r_lit"]=r_lit[parentP]; slim["az_lit"]=az[parentP]; slim["rho_bar"]=rb[parentP]; slim["rho_rot90"]=rho_of(211.26,A_OP)[parentP]; slim["inG"]=inG[parentP]; slim["inH"]=inH[parentP]; slim["inHred"]=inHred[parentP]; slim["inRC"]=inRC[parentP]
slim.to_parquet(os.path.join(W,"tierP_box.parquet"))
open(os.path.join(W,"01_census.log.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE01 census")
