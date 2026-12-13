import os, sys, io
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import numpy as np, pandas as pd, requests
import pyarrow.parquet as pq

OUT = "work/muse_tdenuc"; TMP = f"{OUT}/tmp_lat"; os.makedirs(TMP, exist_ok=True)
B = "https://stpubdata.s3.amazonaws.com/"; UA = {"User-Agent": "python-requests"}
V = pd.read_csv(f"{OUT}/vet.csv") if os.path.exists(f"{OUT}/vet.csv") else pd.DataFrame()
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print(s, flush=True)

def get_cat(prog, exp, det, filt):
    key = f"{B}roman/public/{prog}/L4/{exp}_wfi{det:02d}_{filt}_cat.parquet"
    r = requests.get(key, headers=UA, timeout=300); r.raise_for_status()
    return pq.read_table(io.BytesIO(r.content)).to_pandas()

def ab(flux):
    return 31.4 - 2.5 * np.log10(max(float(flux), 1e-3)) if np.isfinite(flux) else np.nan

rows = []
targets = V[V.claim_ready_pre_latent == True] if len(V) and "claim_ready_pre_latent" in V else pd.DataFrame()
log("latent triggered for", len(targets), "objects")
for r in targets.itertuples():
    prog = str(r.prog); ra, dec = float(r.ra), float(r.dec)
    E = pd.read_csv(f"data/index/exposures_{prog}.csv").sort_values("start").reset_index(drop=True)
    E["date"] = pd.to_datetime(E.start).dt.date.astype(str)
    filt = str(r.best_filt).upper(); bdate = str(r.best_date)
    # catalogue excess nJy (aper02, normalised date units): bright - weighted mean of others
    DP = pd.read_parquet(f"{OUT}/datepoints.parquet")
    g = DP[(DP.prog.astype(str) == prog) & (DP.tid == int(r.tid)) & (DP.filt == str(r.best_filt))]
    gb = g[g.date.astype(str) == bdate]; go = g[g.date.astype(str) != bdate]
    if not len(gb) or not len(go):
        rows.append(dict(prog=prog, tid=int(r.tid), exp="", status="NOT CHECKED no datepoints")); continue
    w = 1 / go.e02n.to_numpy(float)**2; base = float(np.sum(w * go.f02n) / np.sum(w))
    excess = float(gb.f02n.iloc[0] - base)
    bexp = E[(E.filt == filt) & (E.date == bdate)]
    log(prog, int(r.tid), "bright-date exposures", len(bexp), "excess nJy", round(excess, 1))
    measured = 0; worst = 0.0
    for er in bexp.itertuples():
        detpix = None
        for det in range(1, 19):
            try: c = get_cat(prog, er.exp, det, filt.lower())
            except Exception: continue
            if "ra_psf" not in c: continue
            sep = np.hypot((c.ra_psf - ra) * np.cos(np.radians(dec)) * 3600, (c.dec_psf - dec) * 3600)
            j = int(np.argmin(sep.to_numpy(float)))
            if sep.iloc[j] < 0.5:
                detpix = (det, float(c.x_psf.iloc[j]), float(c.y_psf.iloc[j])); break
        if detpix is None:
            rows.append(dict(prog=prog, tid=int(r.tid), exp=er.exp, det=np.nan, status="source not found in bright exp L4")); continue
        det, x, y = detpix
        k = int(E.index[E.exp == er.exp][0])
        est = 0.0; det_notes = []
        for back in (1, 2):
            if k - back < 0: continue
            p = E.iloc[k - back]
            try: c = get_cat(prog, p.exp, det, str(p.filt).lower())
            except Exception as e:
                det_notes.append(f"back{back}:FAIL {repr(e)[:80]}"); continue
            xc = "x_psf" if "x_psf" in c else "x_centroid"; yc = "y_psf" if "y_psf" in c else "y_centroid"
            fl = c["kron_flux"] if "kron_flux" in c else c["psf_flux"]
            d = np.hypot(c[xc] - x, c[yc] - y)
            near = fl[d < 6.0]
            fmax = float(near.max()) if len(near) else 0.0
            coef = 1.2e-4 if back == 1 else 1.2e-4 * 0.19
            est += coef * fmax
            det_notes.append(f"back{back} {p.exp} {p.filt} brightest6 AB={ab(fmax):.2f} F={fmax:.1f}")
        frac_of_excess = est / excess if excess > 0 else np.inf
        measured += 1; worst = max(worst, frac_of_excess)
        rows.append(dict(prog=prog, tid=int(r.tid), exp=er.exp, det=det, x=round(x, 1), y=round(y, 1),
                         excess_nJy=round(excess, 1), est_latent_nJy=round(est, 3),
                         est_frac=round(frac_of_excess, 4), status="ok", notes="; ".join(det_notes)))
    verdict = "PASS-negligible" if measured and worst < 0.20 else ("FAIL" if measured else "NOT CHECKED")
    log("LATENT", prog, int(r.tid), verdict, "measured exposures", measured, "worst est frac", round(worst, 4))
    rows.append(dict(prog=prog, tid=int(r.tid), exp="", det=np.nan, status=f"VERDICT {verdict} measured={measured} worst={worst:.4f}"))

L = pd.DataFrame(rows); L.to_csv(f"{OUT}/latent.csv", index=False)
open(f"{OUT}/04_log.txt", "w").write("\n".join(LOG) + "\n")
print("DONE04", len(L))
