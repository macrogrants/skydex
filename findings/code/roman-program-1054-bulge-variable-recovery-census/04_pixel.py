import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Pixel spot-check of up to 12 recovered known variables (frozen selection
in RULES 2026-12-12). L2 F146 range-request cutouts at one E2 and one E1
exposure plus the preceding E2 exposure at the same detector pixel
(latent check). Aperture sum r=4px, peak offset, neighbour distance.
Usage: 04_pixel.py"""
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
WORK=os.path.join(ROOT,"work","muse_bulgecross")
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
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

def select():
    pool=[]
    for fn in ("flagged_VSX.csv","flagged_VIVACE.csv","flagged_OGLE_OCVS.csv"):
        d=pd.read_csv(os.path.join(WORK,fn),low_memory=False)
        d=d[d.recovered_any==True]
        d=d[d.match_varindex==True]
        pool.append(d)
    P=pd.concat(pool,ignore_index=True)
    P["grp"]=P.catalogue+"|"+P.cls.astype(str)
    chosen=[]; used_units=set()
    # round-robin: top-vchi2 row of each group, groups ordered by that vchi2 desc
    tops=[]
    for g,sub in P.groupby("grp"):
        r=sub.sort_values("roman_vchi2",ascending=False).iloc[0]
        tops.append((float(r.roman_vchi2),g))
    tops.sort(reverse=True)
    for v,g in tops:
        if len(chosen)>=12: break
        cand=P[P.grp==g].sort_values("roman_vchi2",ascending=False)
        for _,r in cand.iterrows():
            if str(r.unit) not in used_units:
                chosen.append(r); used_units.add(str(r.unit)); break
    return pd.DataFrame(chosen)

def main():
    sel=select()
    sel.to_csv(os.path.join(WORK,"pixel_selection.csv"),index=False)
    print("selected",len(sel)); print(sel[["catalogue","cat_id","cls","unit","star","roman_vchi2","roman_mag"]].to_string(index=False),flush=True)
    rows=[]
    for _,r in sel.iterrows():
        unit=str(r.unit); star=int(r.star)
        field=int(unit[1]); det=unit.split("_")[-1]
        rec=dict(catalogue=r.catalogue,cat_id=r.cat_id,cls=r.cls,ra=r.ra,dec=r.dec,Period=r.Period,
                 unit=unit,star=star,vchi2=r.roman_vchi2,roman_mag=r.roman_mag)
        try:
            z=np.load(os.path.join(ROOT,"work","bulge","lc",unit+".npz"))
            x=float(z["x"][star]); y=float(z["y"][star]); rec["nn_arcsec"]=float(z["nn_distance"][star])
            exps=[str(e) for e in z["exp"]]
            ji=min(17,len(exps)-1)
            key="roman/public/1054/L2/%s_%s_f146_cal.asdf"%(exps[ji],det)
            cut=CC.fetch_cutout(exps[ji],det,int(round(x)),int(round(y)),half=15,want_dq=False,key=key)
            rec["E2_exp"]=exps[ji]; rec["E2_ap_njy"]=apsum(cut["data"],cut["njy_per_dn"])
            dx,dy,pk=peakoff(cut["data"]); rec["E2_peak_dx_px"]=dx; rec["E2_peak_dy_px"]=dy
            rec["E2_lc_aper04_njy"]=float(z["aper04_flux"][star,ji])
            if ji>0:
                keyp="roman/public/1054/L2/%s_%s_f146_cal.asdf"%(exps[ji-1],det)
                cutp=CC.fetch_cutout(exps[ji-1],det,int(round(x)),int(round(y)),half=15,want_dq=False,key=keyp)
                c3=cutp["data"][14:17,14:17]
                prev_njy=float(np.nansum(c3)*cutp["njy_per_dn"])
                rec["prev_E2_exp"]=exps[ji-1]; rec["prev_3x3_njy"]=prev_njy
                rec["prev_3x3_mag"]=31.4-2.5*np.log10(prev_njy) if prev_njy>0 else np.nan
                rec["latent_flag"]=bool(rec["prev_3x3_mag"]<17)
        except Exception as e:
            rec["E2_error"]=repr(e)[:200]
        try:
            unit1="f%d_n1_%s"%(field,det)
            z1=np.load(os.path.join(ROOT,"work","bulge","lc",unit1+".npz"))
            dd=np.hypot((z1["ra"]-r.ra)*np.cos(np.radians(r.dec)),z1["dec"]-r.dec)*3600
            j1=int(np.argmin(dd)); rec["E1_nearest_sep_as"]=float(dd[j1])
            x1=float(z1["x"][j1]); y1=float(z1["y"][j1])
            exps1=[str(e) for e in z1["exp"]]
            j=min(5,len(exps1)-1)
            key1="roman/public/1054/L2/%s_%s_f146_cal.asdf"%(exps1[j],det)
            cut1=CC.fetch_cutout(exps1[j],det,int(round(x1)),int(round(y1)),half=15,want_dq=False,key=key1)
            rec["E1_exp"]=exps1[j]; rec["E1_ap_njy"]=apsum(cut1["data"],cut1["njy_per_dn"])
            rec["E1_lc_aper04_njy"]=float(z1["aper04_flux"][j1,j])
            dx,dy,pk=peakoff(cut1["data"]); rec["E1_peak_dx_px"]=dx; rec["E1_peak_dy_px"]=dy
        except Exception as e:
            rec["E1_error"]=repr(e)[:200]
        rows.append(rec); print(rec,flush=True)
    out=pd.DataFrame(rows)
    out.to_csv(os.path.join(WORK,"pixel_spotcheck.csv"),index=False)
    print("WROTE pixel_spotcheck.csv",len(out))

if __name__=="__main__":
    main()
