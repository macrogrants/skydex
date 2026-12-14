import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Step-zero INVENTORY ONLY (no L2 pixel profiles): frozen-plan exposures +
# L4 catalogue counts by magnitude, isolation and cluster-radial stratum.
# Exposure plan (to be frozen in RULES.md after this counts-only pass, as in
# muse_psfhalo): F146 stare (dither NONE) every 180th exposure per visit;
# other filters: first OK exposure on/after 2026-11-04 (visit 02 roll).
import csv, json, urllib.request, io
import numpy as np, pandas as pd
import pyarrow as pq
import pyarrow.parquet
BASE="https://stpubdata.s3.amazonaws.com/roman/public"
OUT="work/muse_m13halo"
RA0, DEC0 = 250.4234, 36.4615   # M13 centre (exposure target_ra/dec of visit 01)
def visit_of(start):
    d = start[:10]
    if d == "2026-10-02": return "visit01"
    if d in ("2026-11-04", "2026-11-05"): return "visit02"
    return "other"
def plan():
    rows = [r for r in csv.DictReader(open("data/index/exposures_1055.csv")) if r["quality"] == "OK"]
    out = []
    for vis in ("visit01", "visit02"):
        r = sorted([x for x in rows if x["filt"] == "F146" and x["dither"] == "NONE" and visit_of(x["start"]) == vis],
                   key=lambda z: z["start"])
        for i, x in enumerate(r):
            if i % 180 == 0:
                out.append(dict(prog="1055", filt="F146", exp=x["exp"], start=x["start"], visit=vis, kind="primary"))
    for filt in ("F062", "F087", "F106", "F129", "F158", "F184", "F213"):
        r = sorted([x for x in rows if x["filt"] == filt and x["start"] >= "2026-11-04"], key=lambda z: z["start"])
        if r:
            x = r[0]
            out.append(dict(prog="1055", filt=filt, exp=x["exp"], start=x["start"], visit=visit_of(x["start"]), kind="secondary"))
    return out
COLS = ["x_psf", "y_psf", "ra_psf", "dec_psf", "psf_flux", "psf_flux_err", "nn_distance", "is_extended", "sharpness"]
def fetch(exp, filt, det):
    fl = filt.lower(); slim = f"{OUT}/cat_slim/{exp}_wfi{det:02d}_{fl}.parquet"
    if os.path.exists(slim): return pq.parquet.read_table(slim).to_pandas()
    os.makedirs(os.path.dirname(slim), exist_ok=True)
    key = f"{BASE}/1055/L4/{exp}_wfi{det:02d}_{fl}_cat.parquet"
    req = urllib.request.Request(key, headers={"User-Agent": "muse-m13halo-census/1.0"})
    with urllib.request.urlopen(req, timeout=180) as resp: data = resp.read()
    t = pq.parquet.read_table(io.BytesIO(data), columns=COLS).to_pandas()
    pq.parquet.write_table(pq.table({c: t[c].tolist() for c in COLS}), slim)
    return t
def sep_arcmin(ra, dec):
    dra = (np.asarray(ra, float) - RA0) * np.cos(np.radians(DEC0))
    ddec = np.asarray(dec, float) - DEC0
    return np.hypot(dra, ddec) * 60.0
def stratum(r_arcmin):
    r = np.asarray(r_arcmin, float)
    return np.where(r < 5.0, "core_r<5", np.where(r < 10.0, "mid_5-10", "outer_>=10"))
def main():
    P = plan(); rows = []
    with open(f"{OUT}/exposures_candidate.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["prog", "filt", "exp", "start", "visit", "kind"]); w.writeheader()
        for x in P: w.writerow(x)
    cnts = {}
    for x in P:
        for det in range(1, 19):
            try: t = fetch(x["exp"], x["filt"], det)
            except Exception as e:
                print("FAIL", x["exp"], x["filt"], det, repr(e)[:120], flush=True); cnts[f"FAIL_{x['exp']}_wfi{det:02d}"] = 1; continue
            flux = t["psf_flux"].values.astype(float)
            mag = 31.4 - 2.5 * np.log10(np.where(flux > 0, flux, np.nan))
            snr = flux / np.where(t["psf_flux_err"].values.astype(float) > 0, t["psf_flux_err"].values, np.nan)
            nn = t["nn_distance"].values.astype(float)
            ext = t["is_extended"].fillna(False).values.astype(bool)
            X = t["x_psf"].values.astype(float); Y = t["y_psf"].values.astype(float)
            r_cl = sep_arcmin(t["ra_psf"].values, t["dec_psf"].values)
            st = stratum(r_cl)
            base = (snr > 20) & (~ext) & np.isfinite(X) & np.isfinite(Y) & np.isfinite(r_cl)
            for lab, mlo, mhi in (("bright16_18.5", 16.0, 18.5), ("faint20.5_22", 20.5, 22.0)):
                m0 = base & (mag >= mlo) & (mag < mhi)
                for marglab, marg in (("m1020", (X >= 1020) & (X <= 3068) & (Y >= 1020) & (Y <= 3068)),
                                      ("m600", (X >= 600) & (X <= 3488) & (Y >= 600) & (Y <= 3488))):
                    for nnlab, nnm in (("nn3", nn > 3.0), ("nn15", nn > 1.5), ("nnany", np.isfinite(nn))):
                        mm = m0 & marg & nnm
                        for s in ("core_r<5", "mid_5-10", "outer_>=10"):
                            k = f"{x['filt']}_{x['visit']}_{lab}_{marglab}_{nnlab}_{s}"
                            cnts[k] = cnts.get(k, 0) + int((mm & (st == s)).sum())
                        k = f"{x['filt']}_{x['visit']}_{lab}_{marglab}_{nnlab}_all"
                        cnts[k] = cnts.get(k, 0) + int(mm.sum())
            print(x["filt"], x["visit"], x["exp"][-12:], det, "rows", len(t), flush=True)
    json.dump(cnts, open(f"{OUT}/stepzero_counts.json", "w"), indent=1, sort_keys=True)
    for filt in sorted(set(x["filt"] for x in P)):
        for vis in ("visit01", "visit02"):
            for lab in ("bright16_18.5", "faint20.5_22"):
                tot = cnts.get(f"{filt}_{vis}_{lab}_m1020_nn3_all", 0)
                parts = [cnts.get(f"{filt}_{vis}_{lab}_m1020_nn3_{s}", 0) for s in ("core_r<5", "mid_5-10", "outer_>=10")]
                precut = cnts.get(f"{filt}_{vis}_{lab}_m1020_nnany_core_r<5", 0)
                print(f"{filt} {vis} {lab} m1020 nn>3: total={tot} core/mid/outer={parts} core_nnany={precut}")
    print("exposures", len(P))
if __name__ == "__main__": main()
