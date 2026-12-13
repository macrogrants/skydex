import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings, json
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
SEED = 20261213
EDGES = np.array([30.,60.,120.,240.,480.,960.]); NB = 5
CAP = 8000
R = "work/muse_paalign/results"
def common_gal(S):
    return (S.mag.values>=20.0)&(S.mag.values<24.0)&(S.snrk.values>=10)&(S.n_det.values>=2)&(S.nn_med.values>=1.0)&(S.eabs_c.values<0.9)&np.isfinite(S.pa_corr.values)
def masks(S):
    cg = common_gal(S)
    gal = cg & (S.ext_mean.values>=0.5)&(S.semi_med.values>=0.20)&(S.ell_med.values>=0.20)
    star = (S.mag.values>=17.5)&(S.mag.values<21.5)&(S.snrk.values>=10)&(S.n_det.values>=2)&(S.nn_med.values>=1.0)&(S.eabs_c.values<0.9)&(S.ext_mean.values<=0.2)&(S.semi_med.values<0.25)&np.isfinite(S.pa_raw.values)
    return dict(common_gal=cg, gal_primary=gal, gal_e01=cg&(S.ext_mean.values>=0.5)&(S.semi_med.values>=0.20)&(S.ell_med.values>=0.10),
                gal_e03=cg&(S.ext_mean.values>=0.5)&(S.semi_med.values>=0.20)&(S.ell_med.values>=0.30),
                gal_ndet3=gal&(S.n_det.values>=3), star=star)
def subsample(df, cap=CAP, seed=SEED):
    d = df.sort_values(["ra","dec"]).reset_index(drop=True)
    if len(d)<=cap: return d, True
    rng = np.random.default_rng(seed)
    idx = np.sort(rng.permutation(len(d))[:cap])
    return d.iloc[idx].reset_index(drop=True), False
def tangent(df):
    ra0 = float(np.median(df.ra.values)); dec0 = float(np.median(df.dec.values))
    x = (df.ra.values-ra0)*np.cos(np.deg2rad(dec0))*3600.0
    y = (df.dec.values-dec0)*3600.0
    return x,y
def cells_xy(x,y):
    cx = np.clip(((x-x.min())/((x.max()-x.min()) or 1.0)*4).astype(int),0,3)
    cy = np.clip(((y-y.min())/((y.max()-y.min()) or 1.0)*4).astype(int),0,3)
    cid = cy*4+cx
    occ = [c for c in np.unique(cid) if int((cid==c).sum())>=10]
    remap = {c:i for i,c in enumerate(sorted(occ))}
    out = np.full(len(x),-1,int)
    for c,i in remap.items(): out[cid==c]=i
    return out, len(remap)
def pair_prep(df):
    x,y = tangent(df); cell,nc = cells_xy(x,y)
    tree = cKDTree(np.column_stack([x,y]))
    pr = tree.query_pairs(960.0, output_type="ndarray")
    if len(pr)==0: pr = np.zeros((0,2),int)
    i = pr[:,0].astype(np.int64); j = pr[:,1].astype(np.int64)
    dx = x[j]-x[i]; dy = y[j]-y[i]; r = np.hypot(dx,dy)
    keep = r>=30.0
    i,j,r = i[keep],j[keep],r[keep]
    b = np.clip(np.searchsorted(EDGES,r,side="right")-1,0,NB-1).astype(np.int32)
    return dict(i=i,j=j,bin=b,ci=cell[i],cj=cell[j],cell=cell,ncell=nc,n=len(df))
def bin_means(b, vals, mask=None):
    if mask is not None:
        b = b[mask]; vals = {k:v[mask] for k,v in vals.items()}
    cnt = np.bincount(b, minlength=NB).astype(float)
    out = {}
    for k,v in vals.items():
        s = np.bincount(b, weights=v, minlength=NB)
        out[k] = np.where(cnt>0, s/np.maximum(cnt,1), np.nan)
    return out, cnt
def jk_sigma(b, ci, cj, vals):
    cells = sorted(set(ci.tolist())|set(cj.tolist()))
    trials = {k:[] for k in vals}
    full,_ = bin_means(b, vals)
    for c in cells:
        m = (ci!=c)&(cj!=c)
        bm,_ = bin_means(b, vals, m)
        for k in vals: trials[k].append(bm[k])
    sig = {}
    for k in vals:
        T = np.array(trials[k]); M = len(T)
        if M<2: sig[k] = np.full(NB,np.nan)
        else:
            mean = np.nanmean(T,axis=0)
            var = ((M-1)/M)*np.nansum((T-mean)**2,axis=0)
            sig[k] = np.sqrt(var)
    return full, sig, trials
def pair_AB(P, pa_deg):
    pa = np.asarray(pa_deg,dtype=float)
    d = np.deg2rad(pa[P["i"]] - pa[P["j"]])
    vals = dict(A=np.cos(2*d), B=np.sin(2*d))
    full, sig, trials = jk_sigma(P["bin"], P["ci"], P["cj"], vals)
    cnt = np.bincount(P["bin"], minlength=NB).astype(float)
    return full, sig, cnt, trials
def wmean_60_480(vals, errs):
    v = np.asarray(vals)[1:4]; e = np.asarray(errs)[1:4]
    ok = np.isfinite(v)&np.isfinite(e)&(e>0)
    if ok.sum()==0: return np.nan,np.nan
    w = 1.0/e[ok]**2
    return float(np.sum(w*v[ok])/np.sum(w)), float(np.sqrt(1.0/np.sum(w)))
def pool_bins(field_rows):
    # field_rows: list of dict bin->(val,err,npairs); inverse-variance pool per bin, pair-weighted fallback check stored separately
    out_v = np.full(NB,np.nan); out_e = np.full(NB,np.nan); out_n = np.zeros(NB)
    for b in range(NB):
        vs = np.array([r[b][0] for r in field_rows],float); es = np.array([r[b][1] for r in field_rows],float); ns = np.array([r[b][2] for r in field_rows],float)
        out_n[b] = ns.sum()
        ok = np.isfinite(vs)&np.isfinite(es)&(es>0)
        if ok.sum():
            w = 1.0/es[ok]**2
            out_v[b] = float(np.sum(w*vs[ok])/np.sum(w)); out_e[b] = float(np.sqrt(1.0/np.sum(w)))
    return out_v,out_e,out_n
def boot_cs(dpa_deg, nboot=200, seed=SEED):
    d = np.deg2rad(np.asarray(dpa_deg,dtype=float))
    c = np.cos(2*d); s = np.sin(2*d)
    C = float(np.mean(c)); S = float(np.mean(s))
    rng = np.random.default_rng(seed); n = len(c)
    if n<2: return C,S,np.nan,np.nan
    cs = np.empty(nboot); ss = np.empty(nboot)
    for k in range(nboot):
        idx = rng.integers(0,n,n)
        cs[k] = np.mean(c[idx]); ss[k] = np.mean(s[idx])
    return C,S,float(np.std(cs,ddof=1)),float(np.std(ss,ddof=1))
frames = {}
for prog in ["1049","1062","1084"]:
    frames[prog] = pd.read_parquet(f"{R}/sources_{prog}.parquet")
    frames[prog]["prog"] = str(prog)
counts = []
for prog,S in frames.items():
    mm = masks(S)
    counts.append(dict(prog=prog, n_cells=int(len(S)), **{k:int(v.sum()) for k,v in mm.items()}))
pd.DataFrame(counts).to_csv(f"{R}/sample_counts.csv", index=False)
print(pd.DataFrame(counts).to_string(index=False), flush=True)
# PA distribution + vs PSF
dist_rows = []; psf_rows_out = []
pooled_gal = []; pooled_star = []
for prog,S in frames.items():
    mm = masks(S)
    for label, mask, pakey in [("galaxy","gal_primary","pa_corr"),("galaxy_raw","gal_primary","pa_raw"),("star","star","pa_raw"),("star_e05","star","pa_raw")]:
        d = S[mm[mask]]
        if label=="star_e05": d = d[d.ell_med.values>=0.05]
        if len(d)==0: continue
        z = np.exp(2j*np.deg2rad(d[pakey].values.astype(float)))
        R2 = float(np.abs(np.mean(z))); ang = float((0.5*np.degrees(np.angle(np.mean(z))))%180.0)
        dist_rows.append(dict(prog=prog, sample=label, n=int(len(d)), R2=R2, pa_mean_deg=ang))
    for label, mask in [("galaxy_primary","gal_primary"),("star","star")]:
        d = S[mm[mask]]
        if len(d)==0: continue
        if label=="galaxy_primary":
            pooled_gal.append(d)
            for pakey in ["pa_raw","pa_corr"]:
                C,Sv,Ce,Se = boot_cs(d[pakey].values - d.pa_psf_local.values)
                psf_rows_out.append(dict(prog=prog, sample=label, pa=pakey, n=int(len(d)), C=C, C_sig=Ce, S=Sv, S_sig=Se, C_rot90=-C))
            psf_rows_out.append(dict(prog=prog, sample=label, pa="detmean_raw", n=int(len(d)), C=float(np.mean(d.c2_psf_det.values)), C_sig=np.nan, S=float(np.mean(d.s2_psf_det.values)), S_sig=np.nan, C_rot90=float(-np.mean(d.c2_psf_det.values))))
        else:
            pooled_star.append(d)
            C,Sv,Ce,Se = boot_cs(d.pa_raw.values - d.pa_psf_local.values)
            psf_rows_out.append(dict(prog=prog, sample=label, pa="pa_raw", n=int(len(d)), C=C, C_sig=Ce, S=Sv, S_sig=Se, C_rot90=-C))
pd.DataFrame(dist_rows).to_csv(f"{R}/pa_distribution.csv", index=False)
pd.DataFrame(psf_rows_out).to_csv(f"{R}/psf_compare.csv", index=False)
print(pd.DataFrame(dist_rows).to_string(index=False), flush=True)
print(pd.DataFrame(psf_rows_out).to_string(index=False), flush=True)
# Pairwise primary + raw + star + sensitivities
pair_rows = []; summary_rows = []
field_bins = {}   # (kind,prog) -> list per bin (A,err,n) for corr primary etc
preps = {}; subs = {}
def run_kind(kind, get_df, pa_key):
    fb = {}
    for prog,S in frames.items():
        d = get_df(S)
        sub, allflag = subsample(d)
        P = pair_prep(sub)
        if kind=="primary_corr" and pa_key=="pa_corr":
            preps[prog] = P; subs[prog] = sub
        full, sig, cnt, trials = pair_AB(P, sub[pa_key].values)
        fb[prog] = [(float(full["A"][b]), float(sig["A"][b]), float(cnt[b])) for b in range(NB)]
        for b in range(NB):
            pair_rows.append(dict(kind=kind, prog=prog, bin=b, rlo=float(EDGES[b]), rhi=float(EDGES[b+1]), theta_mid=float(np.sqrt(EDGES[b]*EDGES[b+1])), npairs=float(cnt[b]), A=float(full["A"][b]), A_jk=float(sig["A"][b]), B=float(full["B"][b]), B_jk=float(sig["B"][b])))
        wm, we = wmean_60_480(full["A"], sig["A"])
        summary_rows.append(dict(kind=kind, prog=prog, n_sub=int(len(sub)), subsample_all=bool(allflag), wmean_A_60_480=wm, wmean_err=we))
        print(kind, prog, "n", len(sub), "pairs", int(cnt.sum()), "wmean", wm, we, flush=True)
    pv, pe, pn = pool_bins(fb.values())
    for b in range(NB):
        pair_rows.append(dict(kind=kind, prog="pooled", bin=b, rlo=float(EDGES[b]), rhi=float(EDGES[b+1]), theta_mid=float(np.sqrt(EDGES[b]*EDGES[b+1])), npairs=float(pn[b]), A=float(pv[b]), A_jk=float(pe[b]), B=np.nan, B_jk=np.nan))
    wm, we = wmean_60_480(pv, pe)
    summary_rows.append(dict(kind=kind, prog="pooled", n_sub=int(sum(len(subs.get(p,[])) for p in [])) if False else -1, subsample_all=False, wmean_A_60_480=wm, wmean_err=we))
    field_bins[kind] = fb
    return fb, (pv,pe,pn)
run_kind("primary_corr", lambda S: S[masks(S)["gal_primary"]], "pa_corr")
run_kind("primary_raw", lambda S: S[masks(S)["gal_primary"]], "pa_raw")
run_kind("star_raw", lambda S: S[masks(S)["star"]], "pa_raw")
run_kind("gal_ndet3", lambda S: S[masks(S)["gal_ndet3"]], "pa_corr")
# detector halves (only pooled summary needed; per-field rows stored with kind detlo/dethi)
for kind, lohi in [("det_lo","lo"),("det_hi","hi")]:
    def get_half(S, lohi=lohi):
        d = S[masks(S)["gal_primary"]]
        dm = d.det_mode.values if "det_mode" in d else d.det_med.values
        return d[(dm<=9) if lohi=="lo" else (dm>9)]
    run_kind(kind, get_half, "pa_corr")
pd.DataFrame(pair_rows).to_csv(f"{R}/pair_profiles.csv", index=False)
pd.DataFrame(summary_rows).to_csv(f"{R}/summary_stats.csv", index=False)
print(pd.DataFrame(summary_rows).to_string(index=False), flush=True)
# Shuffles + planted + rotation arithmetic on primary_corr preps
rng = np.random.default_rng(SEED)
NTRIAL = 100
shuffle_rows = []
trial_by_field = {}
for prog in ["1049","1062","1084"]:
    P = preps[prog]; sub = subs[prog]; pa = sub.pa_corr.values.astype(float)
    trials = []
    for t in range(NTRIAL):
        pap = rng.permutation(pa)
        d = np.deg2rad(pap[P["i"]] - pap[P["j"]])
        bm, cnt = bin_means(P["bin"], dict(A=np.cos(2*d)))
        trials.append(bm["A"])
    T = np.array(trials); trial_by_field[prog] = (T, np.bincount(P["bin"],minlength=NB).astype(float))
    for b in range(NB):
        shuffle_rows.append(dict(scope=prog, bin=b, trial_mean=float(np.mean(T[:,b])), trial_std=float(np.std(T[:,b],ddof=1)), npairs=float(trial_by_field[prog][1][b])))
    # rotation arithmetic: one-sided +90 flips A; B unchanged sign? cos2(d-90)=-cos2d, sin2(d-90)=-sin2d
    full0,_,_,_ = pair_AB(P, pa)
    fullR,_,_,_ = pair_AB(P, (pa[:P["n"]] + np.where(np.arange(P["n"])==0, 90.0, 0.0)) if False else pa)
    # exact one-sided: recompute directly
    d0 = np.deg2rad(pa[P["i"]]-pa[P["j"]])
    bm0,_ = bin_means(P["bin"], dict(A=np.cos(2*d0)))
    bmR,_ = bin_means(P["bin"], dict(A=np.cos(2*(d0-np.pi/2))))
    print(prog, "rot90 max|A_rot+A|", float(np.nanmax(np.abs(bmR["A"]+bm0["A"]))), flush=True)
# pooled shuffle trials pair-weighted
Tpool = np.zeros((NTRIAL,NB)); Npool = np.zeros(NB)
for prog,(T,cnt) in trial_by_field.items():
    Tpool += T*cnt; Npool += cnt
Tpool = Tpool/np.maximum(Npool,1)
maxratio = 0.0
for b in range(NB):
    m = float(np.mean(Tpool[:,b])); s = float(np.std(Tpool[:,b],ddof=1))
    shuffle_rows.append(dict(scope="pooled", bin=b, trial_mean=m, trial_std=s, npairs=float(Npool[b])))
    if s>0: maxratio = max(maxratio, abs(m)/s)
pd.DataFrame(shuffle_rows).to_csv(f"{R}/shuffle_summary.csv", index=False)
print("shuffle pooled maxratio", maxratio, flush=True)
# Planted
plant_rows = []
for pi,prog in enumerate(["1049","1062","1084"]):
    P = preps[prog]; sub = subs[prog]; n = P["n"]
    r2 = np.random.default_rng(SEED+1000+pi)
    aligned = r2.random(n) < 0.20
    pa_syn = r2.random(n)*180.0
    pa_syn[aligned] = 37.0
    full, sig, cnt, _ = pair_AB(P, pa_syn)
    expct, _ = bin_means(P["bin"], dict(A=(aligned[P["i"]] & aligned[P["j"]]).astype(float)))
    for b in range(NB):
        plant_rows.append(dict(prog=prog, bin=b, rlo=float(EDGES[b]), rhi=float(EDGES[b+1]), npairs=float(cnt[b]), recovered=float(full["A"][b]), recovered_jk=float(sig["A"][b]), expected=float(expct["A"][b])))
plant = pd.DataFrame(plant_rows)
plant.to_csv(f"{R}/planted_perfield.csv", index=False)
# pooled planted inverse-variance
prows = []
for b in range(NB):
    g = plant[plant.bin==b]
    w = 1.0/g.recovered_jk.values**2
    rec = float(np.sum(w*g.recovered.values)/np.sum(w)); rec_e = float(np.sqrt(1.0/np.sum(w)))
    ew = g.npairs.values/g.npairs.sum()
    expv = float(np.sum(ew*g.expected.values))
    prows.append(dict(prog="pooled", bin=b, rlo=float(EDGES[b]), rhi=float(EDGES[b+1]), npairs=float(g.npairs.sum()), recovered=rec, recovered_jk=rec_e, expected=expv))
plant_pool = pd.DataFrame(prows)
plant_pool.to_csv(f"{R}/planted_profiles.csv", index=False)
print(plant_pool.to_string(index=False), flush=True)
# B (sin) pooled weighted mean from primary_corr per field rows
PR = pd.read_csv(f"{R}/pair_profiles.csv")
def wmean_from_pr(kind, prog_list, col, ecol):
    vals = []; errs = []
    for pr in prog_list:
        g = PR[(PR.kind==kind)&(PR.prog==pr)].sort_values("bin")
        if col=="A":
            wm,we = wmean_60_480(g.A.values, g.A_jk.values)
        else:
            wm,we = wmean_60_480(g.B.values, g.B_jk.values)
        vals.append(wm); errs.append(we)
    v = np.array(vals); e = np.array(errs)
    ok = np.isfinite(v)&np.isfinite(e)&(e>0); w = 1/e[ok]**2
    return float(np.sum(w*v[ok])/np.sum(w)), float(np.sqrt(1/np.sum(w)))
# Gates
gates = []
# G1 from split-half tables (per field, thresholds as frozen)
SH = pd.read_csv(f"{R}/pa_noise_splithalf.csv")
g1_ok = True; g1d = []
for prog in ["1049","1062","1084"]:
    g = SH[SH.prog.astype(str)==prog]
    med = {}
    for _,r in g.iterrows(): med[(float(r.ell_lo),float(r.ell_hi))] = float(r.median_abs_dpa_split_deg)
    ok = med.get((0.3,0.5),np.inf)<25 and med.get((0.5,0.9),np.inf)<20 and med.get((0.2,0.3),np.inf)>med.get((0.3,0.5),np.inf)>med.get((0.5,0.9),np.inf)
    g1_ok = g1_ok and bool(ok)
    g1d.append(f"{prog} med|dPA| 0.2-0.3/0.3-0.5/0.5-0.9 = {med.get((0.2,0.3),np.nan):.2f}/{med.get((0.3,0.5),np.nan):.2f}/{med.get((0.5,0.9),np.nan):.2f} pass={bool(ok)}")
gates.append(dict(gate="G1", pass_=bool(g1_ok), detail="; ".join(g1d)))
poolA = PR[(PR.kind=="primary_corr")&(PR.prog=="pooled")].sort_values("bin")
wm,we = wmean_60_480(poolA.A.values, poolA.A_jk.values)
sigA = wm/we if we>0 else np.nan
bins_ok = bool(np.all(poolA.A.values[1:4]>0))
field_pos = 0; fdet = []
for prog in ["1049","1062","1084"]:
    g = PR[(PR.kind=="primary_corr")&(PR.prog==prog)].sort_values("bin")
    a,b = wmean_60_480(g.A.values, g.A_jk.values); fdet.append(f"{prog} {a:+.5f}+-{b:.5f}")
    field_pos += int(a>0)
g2 = bool(sigA>=4 and bins_ok and field_pos>=2)
gates.append(dict(gate="G2", pass_=g2, detail="pooled A wmean %.5f +-%.5f (%.2f sigma), bins_ok %s; per-field %s" % (wm, we, sigA, bins_ok, "; ".join(fdet))))  # G2DETAILFIX
allgal = pd.concat(pooled_gal, ignore_index=True) if pooled_gal else pd.DataFrame()
C,Sv,Ce,Se = boot_cs(allgal.pa_corr.values - allgal.pa_psf_local.values)
g3 = bool(abs(C)<=max(3*Ce,0.01) and abs(Sv)<=max(3*Se,0.01))
gates.append(dict(gate="G3", pass_=g3, detail=f"pooled gal corr C {C:+.5f}+-{Ce:.5f} S {Sv:+.5f}+-{Se:.5f} boot; raw per-field in psf_compare"))
Bwm,Bwe = wmean_from_pr("primary_corr", ["1049","1062","1084"], "B", "B_jk")
g4 = bool(maxratio<3 and abs(Bwm/Bwe)<2)
gates.append(dict(gate="G4", pass_=g4, detail=f"shuffle pooled max|mean|/std {maxratio:.3f} (<3 frozen); B pooled {Bwm:+.5f}+-{Bwe:.5f} ({Bwm/Bwe:.2f} sigma)"))
pp = plant_pool.sort_values("bin")
g5 = bool(np.all(np.abs((pp.recovered-pp.expected).values[1:4]) <= 3*np.abs(pp.recovered_jk.values[1:4])))
g5max = float(np.max(np.abs((pp.recovered-pp.expected).values[1:4]/pp.recovered_jk.values[1:4])))
gates.append(dict(gate="G5", pass_=g5, detail=f"planted pooled max|rec-exp|/jk bins60-480 = {g5max:.3f}"))
def kind_wm(kind):
    g = PR[(PR.kind==kind)&(PR.prog=="pooled")].sort_values("bin")
    return wmean_60_480(g.A.values, g.A_jk.values)
nd_wm, nd_we = kind_wm("gal_ndet3")
lo_wm, lo_we = kind_wm("det_lo"); hi_wm, hi_we = kind_wm("det_hi")
g6 = bool(np.sign(nd_wm)==np.sign(wm) and lo_wm>-2*lo_we and hi_wm>-2*hi_we)
gates.append(dict(gate="G6", pass_=g6, detail=f"ndet3 {nd_wm:+.5f}+-{nd_we:.5f} (same sign {np.sign(nd_wm)==np.sign(wm)}); det_lo {lo_wm:+.5f}+-{lo_we:.5f}, det_hi {hi_wm:+.5f}+-{hi_we:.5f}"))
G = pd.DataFrame(gates)
G.to_csv(f"{R}/gate_results.csv", index=False)
detected = bool(G["pass_"].all())
open(f"{R}/verdict.txt","w").write("DETECTED\n" if detected else "BOUNDED_NULL\n")
print(G.to_string(index=False)); print("DETECTED", detected, flush=True)
lines = []
lines.append("verdict " + ("DETECTED" if detected else "BOUNDED_NULL"))
lines.append(f"pooled primary_corr A wmean 60-480 {wm:+.6f} +- {we:.6f} ({sigA:.2f} sigma diag-jk)")
lines.append(f"UL95 pooled wmean {wm+1.96*we:+.6f}")
for _,r in poolA.iterrows():
    lines.append(f"pooled bin {r.rlo:.0f}-{r.rhi:.0f} A {r.A:+.6f} +- {r.A_jk:.6f} npairs {r.npairs:.0f}")
lines.append(f"galaxy corr C pooled {C:+.6f} +- {Ce:.6f}; S {Sv:+.6f} +- {Se:.6f} (boot)")
lines.append(f"B pooled wmean {Bwm:+.6f} +- {Bwe:.6f}")
lines.append(f"shuffle pooled maxratio {maxratio:.3f}")
for _,r in G.iterrows():
    lines.append(f"{r.gate} {"PASS" if bool(r.pass_) else "FAIL"}: {r.detail}")
open(f"{R}/summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
