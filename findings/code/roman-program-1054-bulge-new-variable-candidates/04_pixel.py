import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Pixel vetting of capped UNKNOWN finalists (RULES 2026-12-13): selection frozen
(CLEAN tier first, N1_CONSISTENT first, claiming dchi desc, at most 2/unit, max 12).
L2 cal cutouts at catalogue-flux maximum and minimum good exposures (night 2),
aperture/peak/saturation-proxy checks, preceding-exposure latent test.
Usage: 04_pixel.py"""
import sys, importlib, numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
WORK=os.path.join(ROOT,"work","muse_bulgevarnew")
sys.path.insert(0,os.path.join(ROOT,"code","bulge"))
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
S04=importlib.import_module("04_search")
V04=importlib.import_module("04b_varindex")
import calcut as CC
def apsum(data,conv,r=4):
    h,w=data.shape; cy,cx=h//2,w//2
    yy,xx=np.mgrid[0:h,0:w]
    m=(xx-cx)**2+(yy-cy)**2<=r*r
    return float(np.nansum(data[m])*conv)
def peakoff(data):
    h,w=data.shape; cy,cx=h//2,w//2
    sub=data[max(0,cy-4):cy+5,max(0,cx-4):cx+5]
    if not np.isfinite(sub).any(): return np.nan,np.nan,np.nan
    ij=np.unravel_index(np.nanargmax(sub),sub.shape)
    return float(ij[1]+max(0,cx-4)-cx),float(ij[0]+max(0,cy-4)-cy),float(sub[ij])
def select(C):
    U=C[C.unknown==True].copy()
    U["tier_rank"]=np.where(U.tier=="CLEAN",0,1)
    U["n1_rank"]=np.where(U.n1_flag=="N1_CONSISTENT",0,1)
    U["dchi_claim"]=np.where(U.claim=="1h",U.dchi1,U.dchi2)
    U=U.sort_values(["tier_rank","n1_rank","dchi_claim"],ascending=[True,True,False])
    chosen=[]; per={}
    for _,r in U.iterrows():
        if len(chosen)>=12: break
        if per.get(r.unit,0)>=2: continue
        per[r.unit]=per.get(r.unit,0)+1; chosen.append(r)
    return pd.DataFrame(chosen)
def main():
    C=pd.read_csv(os.path.join(WORK,"candidates_n1.csv"),low_memory=False)
    sel=select(C)
    sel.to_csv(os.path.join(WORK,"pixel_selection.csv"),index=False)
    print("selected",len(sel)); print(sel[["unit","star","ra","dec","mag","tier","claim","P1","P2","n1_flag","bycatchA"]].to_string(index=False),flush=True)
    rows=[]; cutdir=os.path.join(WORK,"cutouts"); os.makedirs(cutdir,exist_ok=True)
    for _,r in sel.iterrows():
        unit=str(r.unit); star=int(r.star); det=unit.split("_")[-1]
        rec=dict(unit=unit,star=star,ra=float(r.ra),dec=float(r.dec),mag=float(r.mag),tier=r.tier,
                 claim=r.claim,P_claim=float(r.P1 if r.claim=="1h" else r.P2),n1_flag=r.n1_flag,bycatchA=bool(r.bycatchA))
        try:
            z=np.load(os.path.join(ROOT,"work","bulge","lc",unit+".npz"))
            P=S04.prepare(z); selidx,f,nbad=V04.clean_f(z,P)
            pos={int(s):i for i,s in enumerate(selidx)}
            if star not in pos: raise ValueError("star not in clean sel")
            fr=f[pos[star]].astype(np.float64)
            good=np.nonzero(P["g"])[0]
            exps=[str(e) for e in z["exp"]]
            jmax=int(np.nanargmax(fr)); jmin=int(np.nanargmin(fr))
            rec["nn_arcsec"]=float(z["nn_distance"][star])
            cuts={}
            for lab,jj in (("max",jmax),("min",jmin)):
                gi=int(good[jj]); exp=exps[gi]
                x=float(z["x"][star]); y=float(z["y"][star])
                key="roman/public/1054/L2/%s_%s_f146_cal.asdf"%(exp,det)
                cut=CC.fetch_cutout(exp,det,int(round(x)),int(round(y)),half=15,want_dq=True,key=key)
                ap=apsum(cut["data"],cut["njy_per_dn"])
                lcflu=float(z["aper04_flux"][star,gi])
                dx,dy,pk=peakoff(cut["data"])
                h,w=cut["data"].shape; cy,cx=h//2,w//2
                c7=cut["data"][cy-3:cy+4,cx-3:cx+4]
                rec[lab+"_exp"]=exp; rec[lab+"_ap_njy"]=ap; rec[lab+"_lc_aper04_njy"]=lcflu
                rec[lab+"_ratio"]=ap/lcflu if lcflu>0 else np.nan
                rec[lab+"_peak_dx"]=dx; rec[lab+"_peak_dy"]=dy
                rec[lab+"_satproxy"]=bool(np.nanmax(c7)>=900.0) if np.isfinite(c7).any() else np.nan
                rec[lab+"_f_clean"]=float(fr[jj])
                cuts[lab]=cut["data"]; cuts[lab+"_dq"]=cut.get("dq",np.full_like(cut["data"],np.nan))
                cuts[lab+"_conv"]=cut["njy_per_dn"]
            # latent: preceding original exposure before max epoch, same detector pixel
            gi_max=int(good[jmax])
            rec["latent_flag"]=np.nan
            if gi_max>0:
                expp=exps[gi_max-1]
                keyp="roman/public/1054/L2/%s_%s_f146_cal.asdf"%(expp,det)
                cutp=CC.fetch_cutout(expp,det,int(round(x)),int(round(y)),half=15,want_dq=False,key=keyp)
                c3=cutp["data"][14:17,14:17]
                prev=float(np.nansum(c3)*cutp["njy_per_dn"])
                rec["prev_exp"]=expp; rec["prev_3x3_njy"]=prev
                rec["prev_3x3_mag"]=31.4-2.5*np.log10(prev) if prev>0 else np.nan
                rec["latent_flag"]=bool(rec["prev_3x3_mag"]<17)
            np.savez_compressed(os.path.join(cutdir,"%s_%d.npz"%(unit,star)),**cuts,
                                ra=float(r.ra),dec=float(r.dec),P_claim=rec["P_claim"])
            ok=True; reasons=[]
            for lab in ("max","min"):
                if not (0.5<=rec[lab+"_ratio"]<=1.6): ok=False; reasons.append(lab+"_ratio")
                if abs(rec[lab+"_peak_dx"])>3 or abs(rec[lab+"_peak_dy"])>3: ok=False; reasons.append(lab+"_peak")
            if rec.get("max_satproxy"): ok=False; reasons.append("satproxy_max")
            if rec.get("latent_flag") is True: ok=False; reasons.append("latent")
            rec["pixel_pass"]=bool(ok); rec["pixel_fail_reasons"]=";".join(reasons)
        except Exception as e:
            rec["pixel_pass"]=False; rec["pixel_fail_reasons"]="error:"+repr(e)[:160]
        rows.append(rec); print(rec,flush=True)
    out=pd.DataFrame(rows); out.to_csv(os.path.join(WORK,"pixel_results.csv"),index=False)
    print("pixel pass",int(out.pixel_pass.sum()),"/",len(out),flush=True)
if __name__=="__main__":
    main()
