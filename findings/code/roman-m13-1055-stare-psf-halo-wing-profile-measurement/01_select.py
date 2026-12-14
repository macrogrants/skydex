import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Frozen selection (RULES) from own L4 slim files. No pixels yet.
# Primary/faint gates identical to muse_psfhalo; adds cluster-radial stratum
# (ra_psf/dec_psf vs M13 centre 250.4234, +36.4615) to every target row.
import numpy as np, pandas as pd
OUT="work/muse_m13halo"
RA0, DEC0 = 250.4234, 36.4615
def sep_arcmin(ra, dec):
    return float(np.hypot((ra - RA0) * np.cos(np.radians(DEC0)), dec - DEC0) * 60.0)
def stratum(r):
    return "core_r<5" if r < 5.0 else ("mid_5-10" if r < 10.0 else "outer_>=10")
def main():
    exps = pd.read_csv(f"{OUT}/exposures_candidate.csv", dtype={"prog": str, "exp": str})
    bright = []; faint = []; brightB = []; faintB = []; brightC = []
    for _, e in exps.iterrows():
        for det in range(1, 19):
            f = f"{OUT}/cat_slim/{e.exp}_wfi{det:02d}_{e.filt.lower()}.parquet"
            try: t = pd.read_parquet(f)
            except Exception as ex:
                print("MISSING", f, ex); continue
            t = t.copy(); t["cat_idx"] = np.arange(len(t))
            flux = t.psf_flux.values.astype(float)
            mag = 31.4 - 2.5 * np.log10(np.where(flux > 0, flux, np.nan))
            snr = flux / np.where(t.psf_flux_err.values.astype(float) > 0, t.psf_flux_err.values, np.nan)
            t["mag"] = mag; t["snr"] = snr
            base = (snr > 20) & (~t.is_extended.fillna(False).values.astype(bool)) & (t.nn_distance.values.astype(float) > 3.0) & \
                   (t.x_psf.values >= 1020) & (t.x_psf.values <= 3068) & (t.y_psf.values >= 1020) & (t.y_psf.values <= 3068) & \
                   np.isfinite(t.ra_psf.values) & np.isfinite(t.dec_psf.values)
            ext = t.is_extended.fillna(False).values.astype(bool)
            nnv = t.nn_distance.values.astype(float)
            rc_all = np.array([sep_arcmin(float(ra), float(dc)) if np.isfinite(ra) and np.isfinite(dc) else np.nan
                               for ra, dc in zip(t.ra_psf.values, t.dec_psf.values)])
            finite_marg = (t.x_psf.values >= 1020) & (t.x_psf.values <= 3068) & (t.y_psf.values >= 1020) & (t.y_psf.values <= 3068) & \
                          np.isfinite(t.ra_psf.values) & np.isfinite(t.dec_psf.values) & (snr > 20)
            tiers = [
                ("bright", base, 16.0, 18.5, 5, bright),
                ("faint", base, 20.5, 22.0, 1, faint),
                # Tier B (Amendment A1): is_extended==True complement, all else primary
                ("brightB", finite_marg & ext & (nnv > 3.0), 16.0, 18.5, 5, brightB),
                ("faintB", finite_marg & ext & (nnv > 3.0), 20.5, 22.0, 1, faintB),
                # Tier C (Amendment A1): core only, 2 < nn <= 3 arcsec, is_extended any
                ("brightC", finite_marg & (nnv > 2.0) & (nnv <= 3.0) & (rc_all < 5.0), 16.0, 18.5, 5, brightC),
            ]
            for lab, bmask, mlo, mhi, take, lst in tiers:
                m = bmask & (mag >= mlo) & (mag < mhi)
                sub = t[m].sort_values(["x_psf", "y_psf"]).head(take)
                for rank, (_, r) in enumerate(sub.iterrows()):
                    rc = sep_arcmin(float(r.ra_psf), float(r.dec_psf))
                    sid = f"1055_{e.exp}_wfi{det:02d}_{lab[0]}{rank}_{lab}"
                    lst.append(dict(star_id=sid, kind=lab, prog="1055", filt=e.filt, visit=e.visit, exp=e.exp, det=det, test_rank=rank,
                                    cat_idx=int(r.cat_idx), x=float(r.x_psf), y=float(r.y_psf), ra=float(r.ra_psf), dec=float(r.dec_psf),
                                    r_clust_arcmin=rc, radial_stratum=stratum(rc),
                                    mag=float(r.mag), psf_flux=float(r.psf_flux), nn=float(r.nn_distance)))
    pd.DataFrame(bright).to_csv(f"{OUT}/targets_bright_candidates.csv", index=False)
    pd.DataFrame(faint).to_csv(f"{OUT}/targets_faint.csv", index=False)
    pd.DataFrame(brightB).to_csv(f"{OUT}/targets_brightB_candidates.csv", index=False)
    pd.DataFrame(faintB).to_csv(f"{OUT}/targets_faintB.csv", index=False)
    pd.DataFrame(brightC).to_csv(f"{OUT}/targets_brightC_candidates.csv", index=False)
    print("bright candidates (test list, <=5/expdet):", len(bright))
    print("faint:", len(faint))
    print("brightB:", len(brightB), "faintB:", len(faintB), "brightC (core nn2-3):", len(brightC))
    b = pd.DataFrame(bright)
    if len(b):
        print(b.groupby(["filt", "visit"]).size())
        print(b.groupby(["radial_stratum"]).size())
        print(b.groupby(["filt", "visit", "radial_stratum"]).size())
if __name__ == "__main__": main()
