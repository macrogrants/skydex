"""Per-object inspection sheet (RULES section 9): Roman L2 cut-outs in every filter and exposure with forced aperture
photometry, archival image cut-outs (2MASS, VHS, UKIDSS GCS, Pan-STARRS, unWISE, IRAC where the HiPS exists), and the
multi-epoch catalogue photometry.
usage: 10_sheet.py <field> <candidates.csv> [id ...]      (csv columns: cid, ra, dec  [, label])
Outputs: work/irvar/sheets/<field>/<cid>.png, <cid>.json (all measurements), <cid>_roman.npz (pixel cut-outs)
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd, cmp, arch, l2cut, hips
from concurrent.futures import ThreadPoolExecutor
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

field = sys.argv[1]; C = pd.read_csv(sys.argv[2]); want = set(sys.argv[3:])
if want: C = C[C.cid.astype(str).isin(want)]
OUT = os.path.join(W, "sheets", field); os.makedirs(OUT, exist_ok=True)
SURV = {"orion": ["tmass", "gcs", "vision", "vhs"], "carina": ["tmass", "vcns", "vhs"], "p1019": ["tmass", "vvv", "vhs"], "p1053": ["tmass", "gps"]}[field]
ARCHIMG = {"orion": [("tmass", "J"), ("tmass", "H"), ("tmass", "K"), ("gcs", "J"), ("gcs", "H"), ("gcs", "K"), ("gcs", "K2"), ("vhs", "J"), ("vhs", "K"), ("ps1", "y"), ("unwise", "W1"), ("unwise", "W2"), ("irac", "1"), ("irac", "2")],
           "carina": [("tmass", "J"), ("tmass", "H"), ("tmass", "K"), ("vhs", "J"), ("vhs", "K"), ("decaps", "z"), ("decaps", "Y"), ("unwise", "W1"), ("unwise", "W2"), ("irac", "1"), ("irac", "2")],
           "p1019": [("tmass", "J"), ("tmass", "H"), ("tmass", "K"), ("vvv", "J"), ("vvv", "H"), ("vhs", "J"), ("vhs", "K"), ("decaps", "z"), ("decaps", "Y"), ("unwise", "W1"), ("unwise", "W2"), ("irac", "1"), ("irac", "2")],
           "p1053": [("tmass", "J"), ("tmass", "H"), ("tmass", "K"), ("ps1", "z"), ("ps1", "y"), ("unwise", "W1"), ("unwise", "W2"), ("irac", "1"), ("irac", "2")]}[field]
cats = {}
for s in SURV + ["allwise", "denis"]:
    try:
        cats[s] = arch.load(field, s) if s in arch.LOADERS else pd.read_parquet(os.path.join(W, "arch", field, s + ".parquet"))
    except Exception as e:
        cats[s] = None
FORD = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]
HALF = 45


def stretch(img):
    v = img[np.isfinite(img)]
    if len(v) == 0: return np.zeros_like(img), 0, 1
    lo = np.percentile(v, 20); hi = np.percentile(v, 99.7); s = max(hi - lo, 1e-6)
    return np.arcsinh(np.clip((img - lo) / s, -0.05, 5) * 8), np.arcsinh(-0.4), np.arcsinh(8)


def roman(r):
    cov = l2cut.covering(field, r.ra, r.dec)
    def get(c):
        try:
            cu = l2cut.fetch_cutout(c["key"], c["x"], c["y"], half=HALF)
        except Exception as e:
            return None
        x, y = c["x"] - cu["x0"], c["y"] - cu["y0"]; k = cu["mjy_sr_per_dn_s"] * cu["pixel_area_sr"] * 1e15
        out = dict(c); out["img"] = cu["data"] * k; out["dq"] = cu["dq"]; out["xc"] = x; out["yc"] = y
        for nm, rad, rin, rout in (("a04", 0.4, 1.0, 1.8), ("a10", 1.0, 1.6, 2.4), ("a20", 2.0, 2.6, 3.4)):
            fl, sky, rms, nbad = l2cut.aper_phot(cu["data"], x, y, rad / 0.11, rin / 0.11, rout / 0.11, cu["dq"])
            out[nm] = fl * k; out[nm + "_err"] = rms * k * np.sqrt(np.pi * (rad / 0.11) ** 2); out[nm + "_nbad"] = nbad
        st = cu["data"][int(y) - 3:int(y) + 4, int(x) - 3:int(x) + 4]
        out["peak"] = float(np.nanmax(st) * k) if st.size else np.nan
        out["nsat_core"] = int(((cu["dq"][int(y) - 3:int(y) + 4, int(x) - 3:int(x) + 4] & 2) > 0).sum())
        out["ndnu_core"] = int(((cu["dq"][int(y) - 3:int(y) + 4, int(x) - 3:int(x) + 4] & 1) > 0).sum())
        return out
    with ThreadPoolExecutor(8) as ex:
        res = [x for x in ex.map(get, cov) if x is not None]
    return res


def catrows(r):
    rows = []
    for s, A in cats.items():
        if A is None: continue
        if s in arch.LOADERS:
            d = sph_sep_arcsec(A.ra.values, A.dec.values, r.ra, r.dec); k = np.flatnonzero(d < 4.0)
            for i in k[np.argsort(d[k])]:
                row = dict(survey=s, id=str(A.id.values[i]), sep=round(float(d[i]), 2))
                for b in arch.BANDS[s]:
                    if "m_" + b in A and np.isfinite(A["m_" + b].values[i]):
                        row[b] = round(float(A["m_" + b].values[i]), 3); row["e" + b] = round(float(A["e_" + b].values[i]), 3) if np.isfinite(A["e_" + b].values[i]) else None
                        row["ok" + b] = bool(A["ok_" + b].values[i]); row["mjd" + b] = round(float(A["mjd_" + b].values[i]), 2) if np.isfinite(A["mjd_" + b].values[i]) else None
                if "m_K2" in A and np.isfinite(A["m_K2"].values[i]): row["K2"] = round(float(A["m_K2"].values[i]), 3)
                row["ext"] = bool(A.ext.values[i])
                rows.append(row)
        elif s == "allwise":
            ra_ = pd.to_numeric(A.RAJ2000, errors="coerce").values; de_ = pd.to_numeric(A.DEJ2000, errors="coerce").values
            d = sph_sep_arcsec(ra_, de_, r.ra, r.dec)
            for i in np.flatnonzero(d < 6.0):
                rows.append(dict(survey="allwise", id=str(A.AllWISE.values[i]), sep=round(float(d[i]), 2), **{c: (None if pd.isna(A[c].values[i]) else A[c].values[i].item() if hasattr(A[c].values[i], "item") else A[c].values[i]) for c in ("W1mag", "e_W1mag", "W2mag", "e_W2mag", "W3mag", "W4mag", "ccf", "ex", "var", "qph") if c in A}))
        elif s == "denis":
            ra_ = pd.to_numeric(A.RAJ2000, errors="coerce").values; de_ = pd.to_numeric(A.DEJ2000, errors="coerce").values
            d = sph_sep_arcsec(ra_, de_, r.ra, r.dec)
            for i in np.flatnonzero(d < 3.0):
                rows.append(dict(survey="denis", sep=round(float(d[i]), 2), **{c: (None if pd.isna(A[c].values[i]) else float(A[c].values[i])) for c in ("Imag", "e_Imag", "Jmag", "e_Jmag", "Kmag", "e_Kmag", "ObsJD") if c in A and not isinstance(A[c].values[i], str)}))
    return rows


for _, r in C.iterrows():
    cid = str(r.cid)
    if os.path.exists(os.path.join(OUT, cid + ".json")) and "redo" not in os.environ.get("IRVAR", ""):
        continue
    R = roman(r)
    meas = [{k: (float(v) if isinstance(v, (np.floating, float)) else v) for k, v in x.items() if k not in ("img", "dq")} for x in R]
    rows = catrows(r)
    fl = [f for f in FORD if any(x["filt"] == f for x in R)]
    imgs = []
    for sv, b in ARCHIMG:
        size = 40.0 if sv in ("vhs", "gcs", "vvv", "ps1", "decaps") else 80.0
        im = hips.cutout(sv, b, r.ra, r.dec, size)
        if im is not None: imgs.append(("%s %s" % (sv, b), im, size))
    ncol = max(len(fl), 6); nrow = 2 + int(np.ceil(len(imgs) / ncol))
    fig, ax = plt.subplots(nrow, ncol, figsize=(2.2 * ncol, 2.3 * nrow), squeeze=False)
    for a in ax.ravel(): a.axis("off")
    for k, f in enumerate(fl):
        xs = [x for x in R if x["filt"] == f]
        for row, half, x in ((0, HALF, xs[0]), (1, 14, xs[-1] if len(xs) > 1 else xs[0])):
            im = x["img"]; cy, cx = int(round(x["yc"])), int(round(x["xc"]))
            sub = im[max(0, cy - half):cy + half + 1, max(0, cx - half):cx + half + 1]
            st, lo, hi = stretch(sub)
            a = ax[row][k]; a.imshow(st, origin="lower", cmap="gray_r", vmin=lo, vmax=hi, interpolation="nearest")
            hx = min(half, cx); hy = min(half, cy)
            a.plot([hx + (x["xc"] - cx)], [hy + (x["yc"] - cy)], marker="+", color="red", ms=14, mew=0.6)
            if row == 0:
                for rad, col in ((1.0, "cyan"), (2.0, "orange")):
                    a.add_patch(plt.Circle((hx + (x["xc"] - cx), hy + (x["yc"] - cy)), rad / 0.11, fill=False, color=col, lw=0.5))
            mm = [ab(y_["a04"]) for y_ in xs if y_["a04"] > 0]
            a.set_title("%s %s\n%s" % (f.upper(), "10\" (detector x,y)" if row == 0 else "3\" zoom, last exp", ("a0.4 AB " + "/".join("%.2f" % m for m in mm)) if row == 0 else "nsat %d ndnu %d" % (x["nsat_core"], x["ndnu_core"])), fontsize=6)
    for k, (nm, im, size) in enumerate(imgs):
        a = ax[2 + k // ncol][k % ncol]; st, lo, hi = stretch(im)
        a.imshow(st, origin="lower", cmap="gray_r", vmin=lo, vmax=hi, interpolation="nearest")
        n = im.shape[0]; pix = size / n
        a.add_patch(plt.Circle(((n - 1) / 2, (n - 1) / 2), 2.0 / pix, fill=False, color="red", lw=0.5))
        a.set_title("%s  %d\" N up E left" % (nm, size), fontsize=6)
    fig.suptitle("%s  %s  RA %.6f Dec %.6f  %s" % (field, cid, r.ra, r.dec, str(r.get("label", ""))[:150]), fontsize=7)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, cid + ".png"), dpi=75); plt.close(fig)
    np.savez_compressed(os.path.join(OUT, cid + "_roman.npz"), **{"%s_%d" % (x["filt"], i): x["img"].astype("f4") for i, x in enumerate(R)})
    json.dump(dict(cid=cid, ra=float(r.ra), dec=float(r.dec), label=str(r.get("label", "")), roman=meas, catalogues=rows), open(os.path.join(OUT, cid + ".json"), "w"), indent=1, default=str)
    print("sheet", cid, "roman exposures", len(R), "archival images", len(imgs), flush=True)
