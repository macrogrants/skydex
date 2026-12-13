import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, warnings, json
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
OUT = "work/muse_paalign"
def pa_of(e1,e2):
    return (90.0 - 0.5*np.degrees(np.arctan2(e2,e1))) % 180.0
def wrap180(a):
    return (np.asarray(a)+90.0) % 180.0 - 90.0
def circ_std_pa_deg(dpa_deg):
    z = np.exp(2j*np.deg2rad(np.asarray(dpa_deg)))
    R = np.abs(np.mean(z)) if len(z) else np.nan
    if not np.isfinite(R) or R<=0: return np.nan
    return float(np.degrees(np.sqrt(-2*np.log(min(R,1.0))))/2.0)
psf_all = []
src_frames = []
noise_rows = []
split_rows = []
counts_lines = []
for prog in ["1049","1062","1084"]:
    files = sorted(glob.glob(f"{OUT}/slim/{prog}/*.parquet"))
    print(prog, "slim files", len(files), flush=True)
    parts = []
    for f in files:
        d = pd.read_parquet(f)
        if len(d)==0: continue
        phi = np.deg2rad(90.0 - d.orientation_sky.values.astype(float))
        ev = d.ellipticity.values.astype(float)*np.exp(2j*phi)
        d["e1u"] = ev.real; d["e2u"] = ev.imag
        flux = d.psf_flux.values.astype(float); ferr = d.psf_flux_err.values.astype(float)
        with np.errstate(all="ignore"):
            snrpsf = flux/np.where(ferr>0, ferr, np.nan)
        d["snrpsf"] = snrpsf
        m = (~d.is_extended.fillna(False).values.astype(bool)) & (d.magpsf.values>=17.5) & (d.magpsf.values<=21.5) & (snrpsf>30) & (d.nn_distance.values>1.0) & (d.x_psf.values>=20) & (d.x_psf.values<=4060) & (d.y_psf.values>=20) & (d.y_psf.values<=4060) & np.isfinite(ev.real)
        if int(m.sum())>=20:
            p1,p2 = float(np.median(ev.real[m])), float(np.median(ev.imag[m]))
        else:
            p1,p2 = 0.0,0.0
        exp = str(d.exp.iloc[0]); det = int(d.det.iloc[0])
        psf_all.append(dict(prog=prog, exp=exp, det=det, n_psf=int(m.sum()), psf_e1=p1, psf_e2=p2, psf_abs=float(np.hypot(p1,p2)), psf_pa=float(pa_of(np.array([p1]),np.array([p2]))[0])))
        d["e1c"] = d.e1u.values - p1; d["e2c"] = d.e2u.values - p2
        d["pa_raw_det"] = pa_of(d.e1u.values, d.e2u.values)
        d["pa_corr_det"] = pa_of(d.e1c.values, d.e2c.values)
        pa_psf = float(pa_of(np.array([p1]),np.array([p2]))[0])
        dd = np.deg2rad(d.pa_raw_det.values - pa_psf)
        d["c2_psf_det"] = np.cos(2*dd); d["s2_psf_det"] = np.sin(2*dd)
        d["psf_c2"] = float(np.cos(2*np.deg2rad(pa_psf))); d["psf_s2"] = float(np.sin(2*np.deg2rad(pa_psf)))
        with np.errstate(all="ignore"):
            d["snrk"] = d.kron_flux.values.astype(float)/np.where(d.kron_flux_err.values.astype(float)>0, d.kron_flux_err.values.astype(float), np.nan)
            d["magk"] = 31.4 - 2.5*np.log10(np.where(d.kron_flux.values.astype(float)>0, d.kron_flux.values.astype(float), np.nan))
        d["extf"] = d.is_extended.fillna(False).astype(float).values
        d["gx"] = np.round(d.ra.values*7200).astype(np.int64)
        d["gy"] = np.round(d.dec.values*7200).astype(np.int64)
        parts.append(d[["gx","gy","ra","dec","exp","det","e1u","e2u","e1c","e2c","ellipticity","semimajor","nn_distance","snrk","magk","extf","c2_psf_det","s2_psf_det","psf_c2","psf_s2","pa_corr_det"]])
    D = pd.concat(parts, ignore_index=True); del parts
    print(prog, "detections", len(D), flush=True)
    agg = dict(ra=("ra","median"), dec=("dec","median"), n_det=("ra","size"), n_exp=("exp","nunique"),
               kron_flux_mag=("magk","median"), snrk=("snrk","median"), ext_mean=("extf","mean"),
               semi_med=("semimajor","median"), nn_med=("nn_distance","median"), ell_med=("ellipticity","median"),
               e1u=("e1u","median"), e2u=("e2u","median"), e1c=("e1c","median"), e2c=("e2c","median"),
               det_med=("det","median"), c2_psf_det=("c2_psf_det","mean"), s2_psf_det=("s2_psf_det","mean"),
               psf_c2m=("psf_c2","mean"), psf_s2m=("psf_s2","mean"))
    G = D.groupby(["gx","gy"]).agg(**agg).reset_index()
    # modal detector via counts
    cnt = D.groupby(["gx","gy","det"]).size().reset_index(name="c")
    idx = cnt.groupby(["gx","gy"])["c"].idxmax()
    mode = cnt.loc[idx, ["gx","gy","det"]].rename(columns={"det":"det_mode"})
    G = G.merge(mode, on=["gx","gy"], how="left")
    G["prog"] = prog
    G["mag"] = G.kron_flux_mag.values
    G["pa_raw"] = pa_of(G.e1u.values, G.e2u.values)
    G["pa_corr"] = pa_of(G.e1c.values, G.e2c.values)
    G["eabs_c"] = np.hypot(G.e1c.values, G.e2c.values)
    G["eabs_u"] = np.hypot(G.e1u.values, G.e2u.values)
    G["pa_psf_local"] = (0.5*np.degrees(np.arctan2(G.psf_s2m.values, G.psf_c2m.values))) % 180.0
    cols = ["prog","gx","gy","ra","dec","n_det","n_exp","mag","snrk","ext_mean","semi_med","nn_med","ell_med","e1u","e2u","e1c","e2c","det_med","det_mode","pa_raw","pa_corr","pa_psf_local","c2_psf_det","s2_psf_det","eabs_c","eabs_u"]
    G = G[cols]
    G.to_parquet(f"{OUT}/results/sources_{prog}.parquet", index=False)
    src_frames.append(G)
    # PA noise: merge consolidated PA_corr back to detections
    key = G.set_index(["gx","gy"])
    D["pa_src"] = key["pa_corr"].reindex(list(zip(D.gx.values, D.gy.values))).values
    D["ell_src"] = key["ell_med"].reindex(list(zip(D.gx.values, D.gy.values))).values
    D["mag_src"] = key["mag"].reindex(list(zip(D.gx.values, D.gy.values))).values
    D["ext_src"] = key["ext_mean"].reindex(list(zip(D.gx.values, D.gy.values))).values
    D["semi_src"] = key["semi_med"].reindex(list(zip(D.gx.values, D.gy.values))).values
    D["dpa_det"] = wrap180(D.pa_corr_det.values - D.pa_src.values)
    gal_like = D[(D.ext_src.values>=0.5) & (D.semi_src.values>=0.20) & (D.mag_src.values>=20.0) & (D.mag_src.values<24.0)]
    ebins = [(0.1,0.2),(0.2,0.3),(0.3,0.5),(0.5,0.9)]
    for lo,hi in ebins:
        s = gal_like[(gal_like.ell_src.values>=lo) & (gal_like.ell_src.values<hi)]
        if len(s):
            noise_rows.append(dict(prog=prog, ell_lo=lo, ell_hi=hi, n_det_rows=int(len(s)),
                median_abs_dpa_deg=float(np.median(np.abs(s.dpa_det.values))), circ_std_pa_deg=circ_std_pa_deg(s.dpa_det.values)))
    # split-half by within-cell detection order parity
    D["parity"] = D.groupby(["gx","gy"]).cumcount() % 2
    nd = D.groupby(["gx","gy"]).size().rename("ncell")
    D = D.join(nd, on=["gx","gy"])
    Dh = D[D.ncell.values>=2].groupby(["gx","gy","parity"]).agg(e1h=("e1c","median"), e2h=("e2c","median")).reset_index()
    piv = Dh.pivot_table(index=["gx","gy"], columns="parity", values=["e1h","e2h"])
    ok = piv.dropna()
    if len(ok):
        pa0 = pa_of(ok[("e1h",0)].values, ok[("e2h",0)].values)
        pa1 = pa_of(ok[("e1h",1)].values, ok[("e2h",1)].values)
        dpa = wrap180(pa0-pa1)
        ell_s = key["ell_med"].reindex(ok.index).values
        mag_s = key["mag"].reindex(ok.index).values
        ext_s = key["ext_mean"].reindex(ok.index).values
        semi_s = key["semi_med"].reindex(ok.index).values
        keep = (ext_s>=0.5)&(semi_s>=0.20)&(mag_s>=20.0)&(mag_s<24.0)
        for lo,hi in ebins:
            mm = keep & (ell_s>=lo) & (ell_s<hi)
            if int(mm.sum())>0:
                split_rows.append(dict(prog=prog, ell_lo=lo, ell_hi=hi, n_sources=int(mm.sum()),
                    median_abs_dpa_split_deg=float(np.median(np.abs(dpa[mm]))), circ_std_pa_deg=circ_std_pa_deg(dpa[mm])))
    # sample flow counts
    common = (G.mag.values>=20.0)&(G.mag.values<24.0)&(G.snrk.values>=10)&(G.n_det.values>=2)&(G.nn_med.values>=1.0)&(G.eabs_c.values<0.9)&np.isfinite(G.pa_corr.values)
    gal = common & (G.ext_mean.values>=0.5)&(G.semi_med.values>=0.20)&(G.ell_med.values>=0.20)
    star = common & (G.ext_mean.values<=0.2)&(G.semi_med.values<0.25)&(G.mag.values>=17.5)&(G.mag.values<21.5)
    counts_lines.append(f"{prog}: cells={len(G)} common={int(common.sum())} galaxy_primary(e>=0.2)={int(gal.sum())} star={int(star.sum())}")
    print(counts_lines[-1], flush=True)
    del D, G
PSF = pd.DataFrame(psf_all)
PSF.to_csv(f"{OUT}/results/psf_vectors.csv", index=False)
rows = []
for (prog,det), g in PSF.groupby(["prog","det"]):
    z = np.exp(2j*np.deg2rad(g.psf_pa.values))
    pa_med = float((0.5*np.degrees(np.angle(np.mean(z)))) % 180.0)
    dpa = wrap180(g.psf_pa.values - pa_med)
    rows.append(dict(prog=str(prog), det=int(det), n_expdet=int(len(g)), psf_abs_med=float(np.median(g.psf_abs.values)), psf_pa_med_deg=pa_med, psf_pa_circ_std_deg=circ_std_pa_deg(dpa), psf_e1_med=float(np.median(g.psf_e1.values)), psf_e2_med=float(np.median(g.psf_e2.values))))
pd.DataFrame(rows).to_csv(f"{OUT}/results/psf_pa_by_det.csv", index=False)
pd.DataFrame(noise_rows).to_csv(f"{OUT}/results/pa_noise_repeat.csv", index=False)
pd.DataFrame(split_rows).to_csv(f"{OUT}/results/pa_noise_splithalf.csv", index=False)
open(f"{OUT}/results/counts.txt","w").write("\n".join(counts_lines)+"\n")
print("\n".join(counts_lines))
print("psf expdet rows", len(PSF), "median abs", float(PSF.psf_abs.median()))
print(pd.DataFrame(noise_rows).to_string(index=False))
print(pd.DataFrame(split_rows).to_string(index=False))
