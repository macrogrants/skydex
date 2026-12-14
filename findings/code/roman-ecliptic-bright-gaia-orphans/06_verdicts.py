import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd

OUT = "work/muse_eclipticorphan"
log = open(f"{OUT}/verdicts_log.txt", "w")
def logmsg(s):
    print(s, flush=True); log.write(str(s) + "\n"); log.flush()

F = pd.read_csv(f"{OUT}/finalists.csv")
P = pd.read_csv(f"{OUT}/pixel_results.csv") if os.path.exists(f"{OUT}/pixel_results.csv") else pd.DataFrame()
D = pd.read_csv(f"{OUT}/disposition.csv") if os.path.exists(f"{OUT}/disposition.csv") else pd.DataFrame()
V = pd.read_csv(f"{OUT}/pixel_visual.csv") if os.path.exists(f"{OUT}/pixel_visual.csv") else pd.DataFrame()
logmsg(f"finalists={len(F)} pixels={len(P)} disp={len(D)} visual={len(V)}")

pmap = {(str(r.field), int(r.rid)): r for _, r in P.iterrows()} if len(P) else {}
dmap = {(str(r.field), int(r.rid)): r for _, r in D.iterrows()} if len(D) else {}
vmap = {}
if len(V):
    for _, r in V.iterrows():
        vmap[(str(r.field), int(r.rid))] = str(r.visual)

rows = []
for _, r in F.iterrows():
    field = str(r.field); rid = int(r.rid)
    pr = pmap.get((field, rid)); dr = dmap.get((field, rid))
    pixel_auto = str(pr.pixel) if pr is not None else "not checked: no pixel row"
    visual = vmap.get((field, rid), "")
    latent = str(pr.latent) if pr is not None else "not checked"
    simbad = str(dr.simbad_verdict) if dr is not None else "NOT CHECKED (no disposition row)"
    sim_sep = float(dr.simbad_sep) if dr is not None and pd.notna(dr.simbad_sep) else np.nan
    sky_sep = float(dr.skydex_sep) if dr is not None and pd.notna(dr.skydex_sep) else np.nan
    ned = str(dr.ned_verdict) if dr is not None else "NOT CHECKED"
    # effective pixel: visual adjudication overrides automated when present (documented)
    if visual.startswith("PASS"):
        pix_eff = "PASS"
    elif visual.startswith("FAIL"):
        pix_eff = "FAIL"
    elif visual.startswith("UNCLEAR"):
        pix_eff = "UNCLEAR"
    elif pixel_auto.startswith("PASS"):
        pix_eff = "PASS"
    elif pixel_auto.startswith("FAIL"):
        pix_eff = "FAIL"
    else:
        pix_eff = "NOTCHECKED"
    latent_suspect = latent.startswith("LATENT-SUSPECT")
    if pix_eff == "FAIL":
        verdict = "PIXEL-FAIL"
    elif pix_eff == "UNCLEAR":
        verdict = "PIXEL-UNCLEAR"
    elif pix_eff == "NOTCHECKED":
        verdict = "candidate-not-claimed (pixel not checked)"
    elif latent_suspect:
        verdict = "LATENT-SUSPECT"
    elif np.isfinite(sim_sep) and sim_sep <= 2.0:
        verdict = f"KNOWN-SIMBAD {dr.simbad_name}"
    elif np.isfinite(sky_sep) and sky_sep <= 5.0:
        verdict = "KNOWN-SKYDEX"
    elif "NOT CHECKED" in ned:
        verdict = "UNKNOWN-NED-NOT-CHECKED"
    else:
        verdict = "UNKNOWN-PIXEL-PASS"
    rows.append(dict(field=field, prog=int(r.prog), rid=rid, ra=float(r.ra), dec=float(r.dec),
                     best_ab=float(r.best_ab), best_filt=str(r.best_filt), stratum=str(r.stratum),
                     ndet=int(r.ndet), nn_arcsec=float(r.nn_arcsec),
                     d_dr4_prop=float(r.d_dr4_prop), d_dr3_prop=float(r.d_dr3_prop),
                     nearest_dr4_g=float(r.nearest_dr4_g) if pd.notna(r.nearest_dr4_g) else np.nan,
                     nearest_dr4_id=int(r.nearest_dr4_id) if pd.notna(r.nearest_dr4_id) else np.nan,
                     pixel_auto=pixel_auto, pixel_visual=visual, pixel_eff=pix_eff,
                     centroid_off_arcsec=float(pr.centroid_off_arcsec) if pr is not None and pd.notna(pr.centroid_off_arcsec) else np.nan,
                     latent=latent, simbad=simbad, simbad_sep=sim_sep,
                     skydex_sep=sky_sep, ned=ned, verdict=verdict))
U = pd.DataFrame(rows)
U.to_csv(f"{OUT}/verdicts_finalists.csv", index=False)
logmsg(f"verdict counts: {U.verdict.value_counts().to_dict()}")
unk = U[U.verdict.str.startswith("UNKNOWN")].copy()
unk.to_csv(f"{OUT}/unknown_objects.csv", index=False)
logmsg(f"UNKNOWN rows={len(unk)}")
print(U[["field","rid","best_ab","pixel_auto","pixel_visual","pixel_eff","latent","simbad_sep","skydex_sep","verdict"]].to_string())
print("VERDICTS DONE")
