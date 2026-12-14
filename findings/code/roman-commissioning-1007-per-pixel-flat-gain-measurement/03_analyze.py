"""muse_1007flatpix 03_analyze: frozen verdicts from 02_measure summaries
(RULES.md). Cross-detector (same filter) and cross-filter (same detector)
correlations from the frozen subsample; block-grid identity pilot vs the
published muse_1007skyflat F062 wfi01 values."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys
sys.path.insert(0,"code/muse_1007flatpix")
import numpy as np, pandas as pd
import pixlib
W="work/muse_1007flatpix"; PROD=f"{W}/detprod"

def skyflat_A8_r(F):
    # F: (8,32,32) fractional block grids in sample order (first 4 = early half)
    B=np.full((F.shape[0],8,8),np.nan)
    for i in range(F.shape[0]):
        for by in range(8):
            for bx in range(8):
                sub=F[i,by*4:(by+1)*4,bx*4:(bx+1)*4]
                if np.isfinite(sub).sum()>=8:
                    B[i,by,bx]=float(np.nanmedian(sub))
    cross=np.isfinite(B).sum(axis=0)>=6
    def half_mean(idxs):
        cnt=np.isfinite(B[idxs]).sum(axis=0)
        with np.errstate(invalid="ignore"):
            m=np.nanmean(np.where(np.isfinite(B[idxs]),B[idxs],np.nan),axis=0)
        return np.where(cnt>=2,m,np.nan)
    with np.errstate(invalid="ignore"):
        mean_map=np.nanmean(np.where(cross[None]&np.isfinite(B),B,np.nan),axis=0)
    h1=half_mean([0,1,2,3]); h2=half_mean([4,5,6,7])
    A8=float(np.sqrt(np.nanmean(mean_map[cross]**2))) if cross.any() else np.nan
    m=cross&np.isfinite(h1)&np.isfinite(h2)
    r=pixlib.pearson(h1[m],h2[m])
    return A8*1e3,r,int(cross.sum())

def block_pilot():
    z=np.load(f"{PROD}/F062_wfi01.npz")
    G=np.asarray(z["block_grids"],dtype=np.float64)
    F=np.full_like(G,np.nan)
    for i in range(G.shape[0]):
        if not np.isfinite(G[i]).any(): continue
        a,bx,by,nb=pixlib.plane_from_grid(G[i])
        if np.isfinite(a) and a!=0:
            ys,xs=np.where(np.isfinite(G[i]))
            u=(xs*128.0+64.0-2043.5)/2043.5; v=(ys*128.0+64.0-2043.5)/2043.5
            F[i,ys,xs]=(G[i,ys,xs]-(a+bx*u+by*v))/a
    return skyflat_A8_r(F)

def main():
    S=pd.read_csv(f"{W}/summary_partial.csv")
    S=S[S["status"]=="DONE"].copy()
    subs={}
    for grp in S["grp"]:
        z=np.load(f"{PROD}/{grp}.npz")
        subs[grp]=(np.asarray(z["sub_Hall"],dtype=float),np.asarray(z["sub_valid"],dtype=bool))
    def corr_between(g1,g2):
        v1,val1=subs[g1]; v2,val2=subs[g2]
        m=val1&val2&np.isfinite(v1)&np.isfinite(v2)
        return pixlib.pearson(v1[m],v2[m]) if m.sum()>=1000 else np.nan
    rx={}; rf={}
    for r in S.itertuples():
        g=r.grp
        rx[g]=float(np.nanmedian([corr_between(g,o) for o in S.grp if o!=g and o.split("_")[0]==r.filt])) 
        rf[g]=float(np.nanmedian([corr_between(g,o) for o in S.grp if o!=g and o.split("_")[1]==r.det]))
    S["r_xdet"]=S["grp"].map(rx); S["r_xfilt"]=S["grp"].map(rf)
    S["measurable"]=(S["valid_frac"]>=0.80)&(S["n_ok_E"]>=3)&(S["n_ok_L"]>=3)
    S["gate_amp"]=S["A_pix_1e3"]>2.0*S["noise_rms_1e3"]
    S["gate_point"]=(S["r_point"]>=0.5)&(S["r_point"]>S["r_shuffle_p95"])
    S["gate_rand"]=S["r_rand"]>=0.5
    S["gate_bright"]=(S["A_pix_bright_1e3"]/S["A_pix_1e3"]>=0.5)&(S["r_point_bright"]>=0.5)
    def verdict(r):
        if not r["measurable"]: return "UNMEASURABLE"
        if r["gate_amp"] and r["gate_point"] and r["gate_rand"] and r["gate_bright"]:
            return "REPRODUCIBLE-PER-PIXEL-FLAT"
        return "NO-REPRODUCIBLE-PER-PIXEL-FLAT"
    S["verdict"]=S.apply(verdict,axis=1)
    def classify(r):
        if r["verdict"]!="REPRODUCIBLE-PER-PIXEL-FLAT": return ""
        if r["r_point"]-r["r_xdet"]>=0.2: return "DETECTOR-SPECIFIC"
        if r["r_xdet"]>=r["r_point"]-0.05: return "FIELD-COMMON"
        return "ORIGIN-UNRESOLVED"
    S["classification"]=S.apply(classify,axis=1)
    S["symmetric"]=(S["verdict"]=="REPRODUCIBLE-PER-PIXEL-FLAT")&(S["r_rot"]>=S["r_point"])
    S["filter_common_flag"]=(S["verdict"]=="REPRODUCIBLE-PER-PIXEL-FLAT")&(S["r_xfilt"]>=0.5)
    cols=["grp","filt","det","n_ok_E","n_ok_L","n_err","n_badq","valid_frac","measurable",
          "A_pix_1e3","noise_rms_1e3","excess_rms_1e3","A_pix_unclipped_1e3","robust_sigma_1e3",
          "sig_frame","r_point","r_shuffle_med","r_shuffle_p95","r_rand","r_repeat",
          "r_point_bright","A_pix_bright_1e3","r_xdet","r_xfilt","r_rot","rms_raw_1e3",
          "r_point_raw","frac_gt5sig","frac_gt10sig","gate_amp","gate_point","gate_rand",
          "gate_bright","verdict","classification","symmetric","filter_common_flag"]
    Scols=[c for c in cols if c in S.columns]
    S[Scols].sort_values("grp").to_csv(f"{W}/maps_summary.csv",index=False)
    A8p,rp,nbin=block_pilot()
    pilot_ok=np.isfinite(A8p) and abs(A8p-14.75915)<=2.0 and np.isfinite(rp) and abs(rp-0.659358)<=0.05
    mm=S[S["measurable"]]; rep=S[S["verdict"]=="REPRODUCIBLE-PER-PIXEL-FLAT"]
    lines=[f"analyze {pd.Timestamp.utcnow().isoformat()}",
      f"groups done {len(S)}; measurable {int(S.measurable.sum())}; reproducible {len(rep)}: {' , '.join(rep.grp) if len(rep) else 'none'}",
      "SINGLE NIGHT: primary split is pointing early[0,5] vs late[11,16]; cross-night reproducibility NOT TESTED",
      f"median A_pix {np.nanmedian(mm.A_pix_1e3) if len(mm) else np.nan:.3f}e-3; median noise floor {np.nanmedian(mm.noise_rms_1e3) if len(mm) else np.nan:.3f}e-3; median excess {np.nanmedian(mm.excess_rms_1e3) if len(mm) else np.nan:.3f}e-3",
      f"median r_point {np.nanmedian(mm.r_point) if len(mm) else np.nan:.3f}; median r_rand {np.nanmedian(mm.r_rand) if len(mm) else np.nan:.3f}; median r_repeat(descriptive) {np.nanmedian(mm.r_repeat) if len(mm) else np.nan:.3f}; median r_point_raw {np.nanmedian(mm.r_point_raw) if len(mm) else np.nan:.3f}",
      f"median robust sigma {np.nanmedian(mm.robust_sigma_1e3) if len(mm) else np.nan:.3f}e-3; median sig_frame {np.nanmedian(mm.sig_frame) if len(mm) else np.nan:.3f}",
      f"gate counts (measurable): amp {int(mm.gate_amp.sum())}/{len(mm)} point {int(mm.gate_point.sum())} rand {int(mm.gate_rand.sum())} bright {int(mm.gate_bright.sum())}",
      f"all-group descriptive (NOT the gated subset): median A_pix {np.nanmedian(S.A_pix_1e3):.3f}e-3 median noise {np.nanmedian(S.noise_rms_1e3):.3f}e-3 median excess {np.nanmedian(S.excess_rms_1e3):.3f}e-3 median r_point {np.nanmedian(S.r_point):.3f} median r_rand {np.nanmedian(S.r_rand):.3f} median r_repeat {np.nanmedian(S.r_repeat):.3f} valid_frac range {np.nanmin(S.valid_frac):.3f}-{np.nanmax(S.valid_frac):.3f}",
      f"block-grid pilot F062 wfi01: A8 {A8p:.5f}e-3 (published 14.75915e-3), r_split {rp:.6f} (published 0.659358), cross-valid bins {nbin}/64; identity {'PASS' if pilot_ok else 'FAIL'}",
      "per-group verdicts (sorted by A_pix desc, top 20):"]
    for r in S[S["measurable"]].sort_values("A_pix_1e3",ascending=False).head(20).itertuples():
        lines.append(f" {r.grp} A={r.A_pix_1e3:.3f} noise={r.noise_rms_1e3:.3f} excess={r.excess_rms_1e3:.3f} r_point={r.r_point:.3f} sh95={r.r_shuffle_p95:.3f} r_rand={r.r_rand:.3f} r_rep={r.r_repeat:.3f} r_br={r.r_point_bright:.3f} r_xd={r.r_xdet:.3f} r_rot={r.r_rot:.3f} verdict={r.verdict} class={r.classification}")
    for r in S.sort_values("grp").itertuples():
        lines.append(f"ALL {r.grp} meas={r.measurable} A={r.A_pix_1e3:.3f} noise={r.noise_rms_1e3:.3f} r_point={r.r_point:.3f} r_rand={r.r_rand:.3f} r_rep={r.r_repeat:.3f} verdict={r.verdict}")
    open(f"{W}/controls_summary.txt","w").write("\n".join(lines)+"\n")
    print("\n".join(lines[:12]))
    if not pilot_ok:
        print("WARNING block-grid identity pilot FAIL",flush=True)

if __name__=="__main__":
    main()
