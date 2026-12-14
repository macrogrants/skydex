import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Pixel vetting of capped UNKNOWN finalists (RULES frozen 2026-12-13):
in-eclipse vs out-of-eclipse L2 cal cutouts, aperture depth, deficit centroid,
single-pixel share, saturation proxy, preceding-exposure latent test.
Selection: N1_ALIAS_CONSISTENT first, CLEAN first, exact SNR desc, max 2/unit, max 12."""
import sys, numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import eblib as E
import calcut as CC
ROOT=E.ROOT; WORK=os.path.join(ROOT,"work","muse_bulgeebnative")

def apsum(data,conv,r=4):
    h,w=data.shape; cy,cx=h//2,w//2
    yy,xx=np.mgrid[0:h,0:w]; m=(xx-cx)**2+(yy-cy)**2<=r*r
    return float(np.nansum(data[m])*conv)
def peakoff(data):
    h,w=data.shape; cy,cx=h//2,w//2
    sub=data[max(0,cy-4):cy+5,max(0,cx-4):cx+5]
    if not np.isfinite(sub).any(): return np.nan,np.nan
    ij=np.unravel_index(np.nanargmax(sub),sub.shape)
    return float(ij[1]+max(0,cx-4)-cx),float(ij[0]+max(0,cy-4)-cy)

def select(C):
    U=C[C.unknown==True].copy()
    U["n1_rank"]=np.where(U.n1_flag=="N1_ALIAS_CONSISTENT",0,1)
    U["tier_rank"]=np.where(U.tier=="CLEAN",0,1)
    U=U.sort_values(["n1_rank","tier_rank","exact_snr"],ascending=[True,True,False])
    chosen=[]; per={}
    for _,r in U.iterrows():
        if len(chosen)>=12: break
        if per.get(r.unit,0)>=2: continue
        per[r.unit]=per.get(r.unit,0)+1; chosen.append(r)
    return pd.DataFrame(chosen)

def main():
    C=pd.read_csv(os.path.join(WORK,"candidates_excl.csv"),low_memory=False)
    sel=select(C)
    sel.to_csv(os.path.join(WORK,"pixel_selection.csv"),index=False)
    print("selected",len(sel),flush=True)
    if len(sel): print(sel[["unit","star","ra","dec","mag","tier","P_claim","depth_claim","eb_class","n1_flag","exact_snr"]].to_string(index=False),flush=True)
    rows=[]; cutdir=os.path.join(WORK,"cutouts"); os.makedirs(cutdir,exist_ok=True)
    cache={}
    for _,r in sel.iterrows():
        unit=str(r.unit); star=int(r.star); det=unit.split("_")[-1]
        rec=dict(unit=unit,star=star,ra=float(r.ra),dec=float(r.dec),mag=float(r.mag),tier=r.tier,
                 P_claim=float(r.P_claim),P_best=float(r.P_best),depth_claim=float(r.depth_claim),eb_class=r.eb_class,
                 n1_flag=r.n1_flag,exact_snr=float(r.exact_snr),known_sep=float(r.known_sep),known_id=r.known_id)
        try:
            if unit not in cache: cache[unit]=E.load_unit(unit)
            U=cache[unit]; pos={int(s):i for i,s in enumerate(U["selidx"])}
            gi=pos[star]; fr=U["f"][gi]; ee=U["e"][gi]; t_day=U["t_day"]
            st=E.fold_stats(t_day,fr,ee,float(r.P_best),float(r.t0_off),float(r.duty_best*r.P_best),dx=U["dx"][gi],dy=U["dy"][gi])
            stc=E.fold_stats(t_day,fr,ee,float(r.P_claim),float(r.t0_off),float(r.duty_best*r.P_best),dx=U["dx"][gi],dy=U["dy"][gi])
            rec["depth_prim_claim"]=float(stc["depth"]); rec["depth_sec_claim"]=float(stc["depth2"]); rec["snr_prim_claim"]=float(stc["snr"])
            inp=np.nonzero(st["inp"])[0]
            if len(inp)==0: raise ValueError("no in-eclipse points")
            z=fr/ee
            j_in=int(inp[np.argmin(z[inp])])
            u=st["u"]
            out_cand=np.nonzero(st["out"]&(u>=0.25)&(u<=0.75))[0]
            if len(out_cand)==0: out_cand=np.nonzero(st["out"])[0]
            order=out_cand[np.argsort(np.abs(t_day[out_cand]-t_day[j_in]))]
            j_outs=[int(x) for x in order[:2]]
            good=np.nonzero(U["P"]["g"])[0]
            exps=[str(x) for x in U["z"]["exp"]]
            x=float(U["x"][gi]); y=float(U["y"][gi])
            rec["nn_arcsec"]=float(U["nn"][gi])
            cuts={}
            def fetch(jj,label):
                gidx=int(good[jj]); exp=exps[gidx]
                key="roman/public/1054/L2/%s_%s_f146_cal.asdf"%(exp,det)
                cut=CC.fetch_cutout(exp,det,int(round(x)),int(round(y)),half=15,want_dq=True,key=key)
                ap=apsum(cut["data"],cut["njy_per_dn"])
                lcflu=float(U["z"]["aper04_flux"][gi,gidx])
                dxo,dyo=peakoff(cut["data"])
                h,w=cut["data"].shape; cy,cx=h//2,w//2
                c7=cut["data"][cy-3:cy+4,cx-3:cx+4]
                rec[label+"_exp"]=exp; rec[label+"_ap_njy"]=ap; rec[label+"_lc_aper04_njy"]=lcflu
                rec[label+"_ratio"]=ap/lcflu if lcflu>0 else np.nan
                rec[label+"_peak_dx"]=dxo; rec[label+"_peak_dy"]=dyo
                rec[label+"_satproxy"]=bool(np.nanmax(c7)>=900.0) if np.isfinite(c7).any() else np.nan
                rec[label+"_f"]=float(fr[jj])
                cuts[label]=cut["data"]; cuts[label+"_dq"]=cut.get("dq",np.full_like(cut["data"],np.nan)); cuts[label+"_conv"]=cut["njy_per_dn"]
                return cut
            cut_in=fetch(j_in,"in")
            out_cuts=[fetch(j,"out%d"%(k+1)) for k,j in enumerate(j_outs)]
            ap_out=float(np.median([c["ap"] if "ap" in c else apsum(c["data"],c["njy_per_dn"]) for c in out_cuts]))
            rec["ap_out_med"]=ap_out
            rec["pix_depth"]=float(1.0-rec["in_ap_njy"]/ap_out) if ap_out>0 else np.nan
            # deficit centroid + single pixel share (out1 - in, clipped)
            if out_cuts:
                diff=np.clip(out_cuts[0]["data"]-cut_in["data"],0,None)
                h,w=diff.shape; cy,cx=h//2,w//2
                sub=diff[cy-7:cy+8,cx-7:cx+8]
                tot=float(np.nansum(sub))
                rec["pix_share1"]=float(np.nanmax(sub)/tot) if tot>0 else np.nan
                yy,xx=np.mgrid[0:sub.shape[0],0:sub.shape[1]]
                rec["pix_cen_dx"]=float((sub*xx).sum()/tot-(sub.shape[1]//2)) if tot>0 and np.isfinite(sub).any() else np.nan
                rec["pix_cen_dy"]=float((sub*yy).sum()/tot-(sub.shape[0]//2)) if tot>0 and np.isfinite(sub).any() else np.nan
            # latent: preceding original exposure of in epoch
            rec["latent_flag"]=np.nan
            g_in=int(good[j_in])
            if g_in>0:
                expp=exps[g_in-1]
                keyp="roman/public/1054/L2/%s_%s_f146_cal.asdf"%(expp,det)
                cutp=CC.fetch_cutout(expp,det,int(round(x)),int(round(y)),half=15,want_dq=False,key=keyp)
                c3=cutp["data"][14:17,14:17]
                prev=float(np.nansum(c3)*cutp["njy_per_dn"])
                rec["prev_exp"]=expp; rec["prev_3x3_njy"]=prev
                rec["prev_3x3_mag"]=31.4-2.5*np.log10(prev) if prev>0 else np.nan
                rec["latent_flag"]=bool(rec["prev_3x3_mag"]<17)
            np.savez_compressed(os.path.join(cutdir,"%s_%d.npz"%(unit,star)),ra=float(r.ra),dec=float(r.dec),
                                P_claim=rec["P_claim"],depth_claim=rec["depth_claim"],**cuts)
            ok=True; reasons=[]
            for lab in ["in","out1"]:
                if lab+"_ratio" not in rec: continue
                if not (0.5<=rec[lab+"_ratio"]<=1.6): ok=False; reasons.append(lab+"_ratio")
                if abs(rec[lab+"_peak_dx"])>3 or abs(rec[lab+"_peak_dy"])>3: ok=False; reasons.append(lab+"_peak")
            if not (np.isfinite(rec.get("pix_depth",np.nan)) and rec["pix_depth"]>=0.5*rec["depth_claim"] and rec["pix_depth"]<=2.0*rec["depth_claim"]):
                ok=False; reasons.append("pix_depth")
            if not (np.isfinite(rec.get("pix_cen_dx",np.nan)) and abs(rec["pix_cen_dx"])<=1.5 and abs(rec["pix_cen_dy"])<=1.5):
                ok=False; reasons.append("centroid")
            if not (np.isfinite(rec.get("pix_share1",np.nan)) and rec["pix_share1"]<0.6):
                ok=False; reasons.append("single_pixel")
            if rec.get("out1_satproxy"): ok=False; reasons.append("satproxy_out")
            if rec.get("latent_flag") is True: ok=False; reasons.append("latent")
            rec["pixel_pass"]=bool(ok); rec["pixel_fail_reasons"]=";".join(reasons)
        except Exception as ex:
            rec["pixel_pass"]=False; rec["pixel_fail_reasons"]="error:"+repr(ex)[:160]
        rows.append(rec); print(rec,flush=True)
    out=pd.DataFrame(rows); out.to_csv(os.path.join(WORK,"pixel_results.csv"),index=False)
    print("pixel pass",int(out.pixel_pass.sum()) if len(out) else 0,"/",len(out),flush=True)
if __name__=="__main__": main()
