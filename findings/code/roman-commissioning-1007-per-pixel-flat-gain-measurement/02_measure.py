"""muse_1007flatpix 02_measure: per-pixel flat accumulators per
(filter,detector) group (frozen RULES.md). Group-by-group, resumable
per group. For each group: pointing E/L, random R1/R2, repeat2/3
(descriptive) and bright-E/L per-pixel sum/sumsq/count maps over its
8 exposures; then frozen per-group statistics (128-px high-pass,
clipped), spatial-shuffle nulls (20), thumbnails/crops/subsample and
stored 32x32 block grids. Full maps are NOT retained."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, time, traceback, warnings
sys.path.insert(0,"code/muse_1007flatpix")
import numpy as np, pandas as pd
import pixlib

W="work/muse_1007flatpix"; PROD=f"{W}/detprod"
FILTS=["F062","F087","F106","F129","F146","F158","F184","F213"]
DETS=[f"wfi{d:02d}" for d in range(1,19)]
MINCNT=3

def rms(vals):
    v=np.asarray(vals,dtype=np.float64); v=v[np.isfinite(v)]
    return float(np.sqrt(np.mean(v*v))) if v.size else np.nan

def mean_map(s,c,mincnt):
    out=np.full(s.shape,np.nan,dtype=np.float32); m=c>=mincnt
    out[m]=(s[m]/np.maximum(c[m].astype(np.float32),1.0)).astype(np.float32)
    return out,m

def main():
    os.makedirs(PROD,exist_ok=True)
    man=pd.read_csv(f"{W}/sample.csv",dtype={"exp":str})
    summ_path=f"{W}/summary_partial.csv"
    done=set()
    if os.path.exists(summ_path):
        old=pd.read_csv(summ_path)
        done=set(old.loc[old["status"]=="DONE","grp"].astype(str))
        print(f"resume: groups done {len(done)}",flush=True)
    frames_path=f"{W}/frames.csv"
    fout=open(frames_path,"a",buffering=1)
    fcols=["filt","exp","det","pointing_half","rhalf","repeat","pointing_idx","start","frac0","nblocks","plane_a","bx","by","conv","badq","status"]
    if fout.tell()==0:
        fout.write(",".join(fcols)+"\n")
    sub_rng=np.random.default_rng(20261216); sub_idx=None
    grp_index=0
    for filt in FILTS:
        manf=man[man["filt"]==filt].sort_values("start").reset_index(drop=True)
        assert len(manf)==8, (filt,len(manf))
        for det in DETS:
            grp=f"{filt}_{det}"
            gi=grp_index; grp_index+=1
            if grp in done and os.path.exists(f"{PROD}/{grp}.npz"):
                print(f"skip {grp} (done)",flush=True); continue
            t0=time.time(); acc={}; shape=None; Gb_stack=[]; frame_rows=[]
            n_ok={"early":0,"late":0}
            for _,r in manf.iterrows():
                exp=str(r["exp"]); half=str(r["pointing_half"]); rhalf=str(r["rhalf"]); rep=int(r["repeat"])
                try:
                    res=pixlib.measure_frame_full(exp,det,filt=filt)
                    if shape is None:
                        shape=res["shape"]
                        for name in ("sumE","sumL","sqE","sqL","sumR1","sumR2","sumRep2","sumRep3","sumEb","sumLb"):
                            acc[name]=np.zeros(shape,dtype=np.float32)
                        for name in ("cntE","cntL","cntR1","cntR2","cntRep2","cntRep3","cntEb","cntLb"):
                            acc[name]=np.zeros(shape,dtype=np.uint16)
                        if sub_idx is None:
                            sub_idx=np.sort(sub_rng.choice(shape[0]*shape[1],size=262144,replace=False))
                    badq=pixlib.is_badq(res)
                    frame_rows.append(dict(filt=filt,exp=exp,det=det,pointing_half=half,rhalf=rhalf,
                        repeat=rep,pointing_idx=int(r["pointing_idx"]),start=str(r["start"]),
                        frac0=res["frac0"],nblocks=res["nblocks"],plane_a=res["plane"][0],
                        bx=res["plane"][1],by=res["plane"][2],conv=res["conv"],
                        badq=("BADQ" if badq else ""),status="OK"))
                    Gb_stack.append(res["G"].astype(np.float32))
                    if badq:
                        continue
                    n_ok[half]+=1
                    f=res["f"]; u=res["usable"]
                    fz=np.where(u,f,np.float32(0.0)).astype(np.float32)
                    if half=="early":
                        acc["sumE"]+=fz; acc["sqE"]+=fz*fz; acc["cntE"]+=u.astype(np.uint16)
                    else:
                        acc["sumL"]+=fz; acc["sqL"]+=fz*fz; acc["cntL"]+=u.astype(np.uint16)
                    if rhalf=="R1":
                        acc["sumR1"]+=fz; acc["cntR1"]+=u.astype(np.uint16)
                    else:
                        acc["sumR2"]+=fz; acc["cntR2"]+=u.astype(np.uint16)
                    if rep==2:
                        acc["sumRep2"]+=fz; acc["cntRep2"]+=u.astype(np.uint16)
                    else:
                        acc["sumRep3"]+=fz; acc["cntRep3"]+=u.astype(np.uint16)
                    ub=res["usable_b"]
                    fzb=np.where(ub,f,np.float32(0.0)).astype(np.float32)
                    if half=="early":
                        acc["sumEb"]+=fzb; acc["cntEb"]+=ub.astype(np.uint16)
                    else:
                        acc["sumLb"]+=fzb; acc["cntLb"]+=ub.astype(np.uint16)
                    del res,f,fz,fzb
                except Exception:
                    traceback.print_exc()
                    frame_rows.append(dict(filt=filt,exp=exp,det=det,pointing_half=half,rhalf=rhalf,
                        repeat=rep,pointing_idx=int(r["pointing_idx"]),start=str(r["start"]),
                        frac0=np.nan,nblocks=0,plane_a=np.nan,bx=np.nan,by=np.nan,conv=np.nan,
                        badq=f"{type(sys.exc_info()[1]).__name__}: {str(sys.exc_info()[1])[:120]}",status="ERROR"))
                    Gb_stack.append(np.full((32,32),np.nan,dtype=np.float32))
            for row in frame_rows:
                fout.write(",".join(str(row.get(c,"")) for c in fcols)+"\n")
            fout.flush()
            if shape is None:
                print(f"{grp} NO FRAMES OK",flush=True); continue
            meanE,vE=mean_map(acc["sumE"],acc["cntE"],MINCNT)
            meanL,vL=mean_map(acc["sumL"],acc["cntL"],MINCNT)
            meanEb,vEb=mean_map(acc["sumEb"],acc["cntEb"],MINCNT)
            meanLb,vLb=mean_map(acc["sumLb"],acc["cntLb"],MINCNT)
            meanR1,vR1=mean_map(acc["sumR1"],acc["cntR1"],MINCNT)
            meanR2,vR2=mean_map(acc["sumR2"],acc["cntR2"],MINCNT)
            meanRep2,vRep2=mean_map(acc["sumRep2"],acc["cntRep2"],MINCNT)
            meanRep3,vRep3=mean_map(acc["sumRep3"],acc["cntRep3"],MINCNT)
            vall=(acc["cntE"]>=MINCNT)&(acc["cntL"]>=MINCNT)
            meanAll=np.full(shape,np.nan,dtype=np.float32)
            tot_c=acc["cntE"].astype(np.float32)+acc["cntL"].astype(np.float32)
            meanAll[vall]=((acc["sumE"][vall]+acc["sumL"][vall])/tot_c[vall]).astype(np.float32)
            HE,vHE=pixlib.highpass(meanE,vE); HL,vHL=pixlib.highpass(meanL,vL)
            HEb,vHEb=pixlib.highpass(meanEb,vEb); HLb,vHLb=pixlib.highpass(meanLb,vLb)
            HR1,vHR1=pixlib.highpass(meanR1,vR1); HR2,vHR2=pixlib.highpass(meanR2,vR2)
            HRep2,vHRep2=pixlib.highpass(meanRep2,vRep2); HRep3,vHRep3=pixlib.highpass(meanRep3,vRep3)
            Hall,vHall=pixlib.highpass(meanAll,vall)
            lo,hi,medH,sigH=pixlib.clip_bounds(Hall,vHall,nsig=5.0)
            C=lambda H: pixlib.apply_clip(H,lo,hi)
            Hall_c,HE_c,HL_c=C(Hall),C(HE),C(HL)
            HEb_c,HLb_c,HR1_c,HR2_c=C(HEb),C(HLb),C(HR1),C(HR2)
            HRep2_c,HRep3_c=C(HRep2),C(HRep3)
            A_pix=rms(Hall_c[vHall]); A_pix_unclipped=rms(Hall[vHall])
            maskEL=vHE&vHL
            DH=(HE_c-HL_c)[maskEL]; noise_rms=rms(DH)/2.0
            excess=float(np.sqrt(max(A_pix**2-noise_rms**2,0.0))) if np.isfinite(A_pix) else np.nan
            r_point=pixlib.pearson(HE_c[maskEL],HL_c[maskEL])
            r_rand=pixlib.pearson(HR1_c[vHR1&vHR2],HR2_c[vHR1&vHR2])
            r_repeat=pixlib.pearson(HRep2_c[vHRep2&vHRep3],HRep3_c[vHRep2&vHRep3])
            maskBb=vHEb&vHLb
            r_point_b=pixlib.pearson(HEb_c[maskBb],HLb_c[maskBb])
            vallb=(acc["cntEb"]>=MINCNT)&(acc["cntLb"]>=MINCNT)
            meanAllb=np.full(shape,np.nan,dtype=np.float32)
            tot_cb=acc["cntEb"].astype(np.float32)+acc["cntLb"].astype(np.float32)
            meanAllb[vallb]=((acc["sumEb"][vallb]+acc["sumLb"][vallb])/tot_cb[vallb]).astype(np.float32)
            Hallb,vHallb=pixlib.highpass(meanAllb,vallb)
            A_pix_b=rms(C(Hallb)[vHallb])
            r_rot=pixlib.pearson(Hall_c[vHall],np.rot90(Hall_c,2)[vHall])
            med_raw=float(np.nanmedian(meanAll[vall])) if vall.any() else np.nan
            rms_raw=rms((meanAll[vall]-med_raw).astype(np.float64)) if vall.any() else np.nan
            r_point_raw=pixlib.pearson(meanE[vE&vL],meanL[vE&vL])
            def frame_sigma(s,sq,c):
                mm=c>=MINCNT
                var=(sq[mm].astype(np.float64)-s[mm].astype(np.float64)**2/np.maximum(c[mm],1))/np.maximum(c[mm]-1,1)
                var=np.maximum(var,0.0)
                return float(np.median(np.sqrt(var))) if var.size else np.nan
            sig_frame=0.5*(frame_sigma(acc["sumE"],acc["sqE"],acc["cntE"])+frame_sigma(acc["sumL"],acc["sqL"],acc["cntL"]))
            hv=Hall[vHall&np.isfinite(Hall)] if vHall.any() else np.array([])
            frac5=float(np.mean(np.abs(hv-medH)>5*sigH)) if hv.size else np.nan
            frac10=float(np.mean(np.abs(hv-medH)>10*sigH)) if hv.size else np.nan
            a_vals=HE_c[maskEL].astype(np.float64); b_vals=HL_c[maskEL].astype(np.float64)
            # Amendment M1: algebraically identical shuffle correlation
            # (permuting a preserves its mean/var; corr = dot(perm(a_c),b_c)/denom)
            ac=a_vals-a_vals.mean(); bc=b_vals-b_vals.mean()
            denom=float(np.sqrt((ac*ac).sum()*(bc*bc).sum()))
            r_sh=[]
            for k in range(20):
                rng=np.random.default_rng(20261214+1000*gi+k)
                idx=rng.permutation(len(ac))
                r_sh.append(float((ac[idx]@bc)/denom) if denom>0 else np.nan)
            r_sh=np.array(r_sh,dtype=float)
            valid_frac=float(vHall.sum())/float(shape[0]*shape[1])
            crop=(slice(1532,2556),slice(1532,2556))
            with warnings.catch_warnings():
                warnings.simplefilter("ignore",category=RuntimeWarning)
                Hc=Hall_c[:4080,:4080]
                thumb=np.nanmean(Hc.reshape(255,16,255,16),axis=(1,3)).astype(np.float32)
            np.savez_compressed(f"{PROD}/{grp}.npz",thumb_Hall=thumb,
                crop_Hall=Hall_c[crop].astype(np.float32),crop_HE=HE_c[crop].astype(np.float32),
                crop_HL=HL_c[crop].astype(np.float32),sub_idx=sub_idx.astype(np.int64),
                sub_Hall=Hall_c.ravel()[sub_idx].astype(np.float32),
                sub_valid=(vHall.ravel()[sub_idx]&np.isfinite(Hall_c.ravel()[sub_idx])),
                block_grids=np.asarray(Gb_stack,dtype=np.float32),r_shuffle=r_sh)
            row=dict(grp=grp,filt=filt,det=det,grp_index=gi,status="DONE",shape0=int(shape[0]),shape1=int(shape[1]),
                n_ok_E=int(n_ok["early"]),n_ok_L=int(n_ok["late"]),
                n_err=int(sum(1 for r0 in frame_rows if r0["status"]=="ERROR")),
                n_badq=int(sum(1 for r0 in frame_rows if r0["status"]=="OK" and r0["badq"]=="BADQ")),
                valid_frac=valid_frac,A_pix_1e3=A_pix*1e3,A_pix_unclipped_1e3=A_pix_unclipped*1e3,
                robust_sigma_1e3=sigH*1e3,median_H_1e3=medH*1e3,noise_rms_1e3=noise_rms*1e3,
                excess_rms_1e3=excess*1e3,sig_frame=sig_frame,r_point=r_point,r_rand=r_rand,r_repeat=r_repeat,
                r_point_bright=r_point_b,A_pix_bright_1e3=A_pix_b*1e3,r_rot=r_rot,
                rms_raw_1e3=rms_raw*1e3,r_point_raw=r_point_raw,frac_gt5sig=frac5,frac_gt10sig=frac10,
                r_shuffle_med=float(np.nanmedian(r_sh)),
                r_shuffle_p95=float(np.nanpercentile(r_sh,95)) if np.isfinite(r_sh).any() else np.nan,
                clip_lo_1e3=lo*1e3,clip_hi_1e3=hi*1e3)
            wmode="a" if os.path.exists(summ_path) else "w"
            hdr=(not os.path.exists(summ_path)) or os.path.getsize(summ_path)==0
            with open(summ_path,wmode) as fh:
                if hdr: fh.write(",".join(row.keys())+"\n")
                fh.write(",".join(str(row.get(c,"")) for c in row)+"\n")
            print(f"{grp} DONE {time.time()-t0:.0f}s A={A_pix*1e3:.3f} noise={noise_rms*1e3:.3f} r_point={r_point:.3f} r_rand={r_rand:.3f} r_rep={r_repeat:.3f} valid={valid_frac:.3f}",flush=True)
            del acc,meanE,meanL,meanAll,HE,HL,Hall,Hall_c
    fout.close()
    print("MEASURE DONE",flush=True)

if __name__=="__main__":
    main()
