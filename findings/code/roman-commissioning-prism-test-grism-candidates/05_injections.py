import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, numpy as np, pandas as pd
# Injection recovery from prism stacks (RULES P4b): ctrl stacks carry inj spectra at INJ offsets/fluxes
# (47b copy, wavelengths 1100..1850). Measured: injected spectrum (inj - blank offset spectrum) S/N at the
# injected wavelength, using the same stack sigma. Report recovery at SN>=5 vs injected flux and wavelength.
rows = []
CTRL = set(pd.read_csv("work/muse_prism/objects_controls.csv").cid)
for f in sorted(glob.glob("work/muse_prism/spec/stack/PRISM_*.npz")):
    cid = f.split("PRISM_")[1][:-4]
    if cid not in CTRL: continue
    z = np.load(f, allow_pickle=False)
    if "inj" not in z.files or "inj_flux" not in z.files: continue
    lam = z["lam"]; sg = z["sigma"]
    # inj array in stack: shape (n_inj_offsets, nlam) already blank-subtracted in 49 copy (inj - blank at offset)
    injwav = [1100.0, 1250.0, 1400.0, 1550.0, 1700.0, 1850.0]
    # 49_stack grism() stacks inj as-is per exposure then subtracts blank offset spectrum; the wavelength
    # dimension is the full grid and injections were added at specific grid rows per exposure (lam varies per
    # exposure, regrid aligns). Recovery measured as max S/N within +-25 nm of each injection wavelength is
    # NOT separable per wavelength from the stacked inj array alone (all wavelengths injected simultaneously
    # at different offsets). We therefore report per (offset,flux): max S/N of the inj spectrum in windows
    # around each injection wavelength, and whether >=5.
    for k, fl in enumerate(z["inj_flux"]):
        spec = z["inj"][k]
        with np.errstate(all="ignore"):
            sn = np.where(sg > 0, spec / sg, np.nan)
        for li in injwav:
            kk = (np.abs(lam - li) <= 25) & np.isfinite(sn)
            if kk.sum() < 5: continue
            rows.append(dict(cid=cid, inj_flux_1e17=float(fl * 1e17), inj_off=float(z["inj_off"][k]), lam_inj=li,
                             inj_max_sn=float(np.nanmax(sn[kk])), inj_flux_meas_1e17=float(spec[kk][np.nanargmax(sn[kk])] * 1e17)))
R = pd.DataFrame(rows); R.to_csv("work/muse_prism/injection_recovery.csv", index=False)
if len(R):
    R["rec5"] = R.inj_max_sn >= 5
    print(R.groupby(["inj_flux_1e17", "lam_inj"]).rec5.agg(["mean", "count"]).to_string())
    print("overall by flux:"); print(R.groupby("inj_flux_1e17").rec5.mean().to_string())
else:
    print("no injection stacks found")
