import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Pixel vet (frozen): 5 brightest novelty candidates by Roman mag_f158.
# Criteria adapted from muse_gaiadr41043xp/08_pixel measure(): PASS = centroid
# offset <=0.30arcsec AND growth within 0.60-1.30x same-exposure star growth.
# Neighbour/wedge recorded, not fatal (frozen). L2 image deleted after use.
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, pathlib, requests
sys.path.insert(0, "code/muse_gaiadr41043spec")
from gate import gate
gate("05_pixel")
OUT = pathlib.Path("work/muse_gaiadr41043spec")
M = pd.read_csv(OUT / "matched.csv", dtype={"source_id": str}, low_memory=False)
P = M[M.novelty_pass == True].sort_values("roman_mag_f158").head(5).reset_index(drop=True)
P.to_csv(OUT / "pixel_set.csv", index=False)
print("pixel set (novelty top5) n=%d" % len(P), flush=True)
PX = 0.11
def measure(arr, x, y):
    xi, yi = int(round(x)), int(round(y)); R = 45
    if yi - R < 0 or xi - R < 0 or yi + R >= arr.shape[0] or xi + R >= arr.shape[1]:
        return dict(growth=np.nan, centroid_off_arcsec=np.inf, f04=np.nan)
    sub = arr[yi - R:yi + R + 1, xi - R:xi + R + 1].astype("f8")
    yy, xx = np.mgrid[0:sub.shape[0], 0:sub.shape[1]]; r = np.hypot(xx - R, yy - R) * PX
    sk = np.nanmedian(sub[(r > 1.4) & (r < 2.2)]); s = sub - sk
    def ap(rr): return float(np.nansum(s[r <= rr]))
    f02, f04 = ap(0.2), ap(0.4)
    m = (r <= 0.3) & (s > 0)
    off = float(np.hypot(float(np.nansum(xx[m] * s[m]) / np.nansum(s[m])) - R, float(np.nansum(yy[m] * s[m]) / np.nansum(s[m])) - R) * PX) if m.sum() > 3 and np.nansum(s[m]) > 0 else np.inf
    return dict(growth=(f04 / f02 if f02 else np.nan), centroid_off_arcsec=off, f04=f04)

def wedge_toward(arr, x, y, xb, yb):
    xi, yi = int(round(x)), int(round(y)); R = 20
    if yi - R < 0 or xi - R < 0 or yi + R >= arr.shape[0] or xi + R >= arr.shape[1]:
        return np.nan, np.nan
    sub = arr[yi - R:yi + R + 1, xi - R:xi + R + 1].astype("f8")
    yy, xx = np.mgrid[0:sub.shape[0], 0:sub.shape[1]]; dx, dy = xx - R, yy - R
    r = np.hypot(dx, dy); ang = np.arctan2(dy, dx); ta = np.arctan2(yb - y, xb - x)
    def wedge(a0):
        d = np.abs((ang - a0 + np.pi) % (2 * np.pi) - np.pi); m = (r >= 3) & (r <= 15) & (d < 0.35)
        return float(np.nanmean(sub[m])) if m.any() else np.nan
    return wedge(ta), wedge(ta + np.pi)

CL = pd.read_parquet("work/muse_1043deepvar/clusters.parquet", columns=["sid", "exp", "filt", "det", "x_psf", "y_psf", "psf_flux", "snr"])
B = "https://stpubdata.s3.amazonaws.com/"
UA = {"User-Agent": "sky-gaiadr41043spec/1.0"}
rows = []; stamps = []
for _, cand in P.iterrows():
    gate("05 L2 fetch")
    rec = dict(source_id=str(cand.source_id), ra=float(cand.ra_prop), dec=float(cand.dec_prop),
               dr4_z=float(cand.dr4_z) if pd.notna(cand.dr4_z) else np.nan,
               roman_sid=int(cand.roman_sid), roman_mag_f158=float(cand.roman_mag_f158),
               pixel_status="PIXEL_NOT_CHECKED", pixel_pass=False)
    subc = CL[(CL.sid == cand.roman_sid) & (CL.filt == "f158") & (CL.x_psf > 100) & (CL.x_psf < 4000) & (CL.y_psf > 100) & (CL.y_psf < 4000)].sort_values("snr", ascending=False)
    if len(subc) == 0:
        rows.append(rec); pd.DataFrame(rows).to_csv(OUT / "pixel_verdicts.csv", index=False); continue
    d0 = subc.iloc[0]; exp = str(d0.exp); det = int(d0.det); x = float(d0.x_psf); y = float(d0.y_psf)
    key = f"roman/public/1043/L2/{exp}_wfi{det:02d}_f158_cal.asdf"
    dest = OUT / "tmp_img_cal.asdf"
    try:
        with requests.get(B + key, headers=UA, timeout=600, stream=True) as resp:
            resp.raise_for_status()
            with open(dest, "wb") as fh:
                for ch in resp.iter_content(1 << 20):
                    fh.write(ch)
        import asdf
        with asdf.open(dest) as af:
            node = af.tree.get("roman", af.tree)
            arr = np.asarray(node["data"] if "data" in node else node["cal"]).astype("f8")
        if arr.ndim == 3:
            arr = arr[0] if arr.shape[0] == 1 else np.nanmax(arr, axis=0)
    except Exception as e:
        print("L2 fetch fail", key, repr(e)[:160], flush=True)
        rec["note"] = "fetch failed"; rows.append(rec); pd.DataFrame(rows).to_csv(OUT / "pixel_verdicts.csv", index=False); continue
    finally:
        try:
            dest.unlink()
        except Exception:
            pass
    mm = measure(arr, x, y)
    same = CL[(CL.exp == exp) & (CL.det == det)].copy()
    same["dpx"] = np.hypot(same.x_psf - x, same.y_psf - y)
    gstar = np.nan
    candstar = same[(same.dpx > 200) & (same.dpx < 2000)].sort_values("psf_flux", ascending=False)
    for k in candstar.head(50).itertuples():
        gstar = measure(arr, float(k.x_psf), float(k.y_psf))["growth"]; break
    nb = same[(same.dpx <= 11) & (same.dpx > 4.5) & (same.psf_flux > abs(float(d0.psf_flux)) / 6.3)]
    wt = wo = np.nan
    if len(nb):
        k = nb.sort_values("psf_flux", ascending=False).iloc[0]
        wt, wo = wedge_toward(arr, x, y, float(k.x_psf), float(k.y_psf))
    p1 = bool(np.isfinite(gstar) and np.isfinite(mm["growth"]) and mm["centroid_off_arcsec"] <= 0.30 and (0.60 * gstar <= mm["growth"] <= 1.30 * gstar))
    xi, yi = int(round(x)), int(round(y)); R = 30
    stamps.append((cand, arr[max(yi - R, 0):yi + R + 1, max(xi - R, 0):xi + R + 1].copy(), p1))
    rec.update(pixel_status="MEASURED", exp=exp, det=det, growth=float(mm["growth"]) if np.isfinite(mm["growth"]) else np.nan,
               growth_star=float(gstar) if np.isfinite(gstar) else np.nan,
               centroid_off_arcsec=float(mm["centroid_off_arcsec"]) if np.isfinite(mm["centroid_off_arcsec"]) else np.nan,
               n_bright_neighbours=int(len(nb)), wedge_toward=float(wt) if np.isfinite(wt) else np.nan, wedge_opp=float(wo) if np.isfinite(wo) else np.nan,
               pixel_pass=p1)
    rows.append(rec); pd.DataFrame(rows).to_csv(OUT / "pixel_verdicts.csv", index=False)
    print(rec["source_id"], rec["pixel_pass"], f"g={mm['growth']:.2f}/{gstar:.2f} off={mm['centroid_off_arcsec']:.2f}", flush=True)

R = pd.DataFrame(rows)
R.to_csv(OUT / "pixel_verdicts.csv", index=False)
if stamps:
    import matplotlib
    matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, len(stamps), figsize=(3 * len(stamps), 3.0))
    axes = np.atleast_1d(axes)
    for ax, (cand, s, p1) in zip(axes, stamps):
        vv = np.nanpercentile(s, [1, 99.5])
        ax.imshow(s, vmin=vv[0], vmax=vv[1], cmap="viridis", origin="lower")
        ax.plot([s.shape[1] / 2], [s.shape[0] / 2], "r+", ms=10)
        ax.set_title(f"z={float(cand.dr4_z):.2f} m158={float(cand.roman_mag_f158):.1f}\n{'PASS' if p1 else 'FAIL'}", fontsize=8)
        ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); fig.savefig(OUT / "pixel_montage.png", dpi=100); plt.close(fig)
print("DONE05 pixel_pass=%d of %d" % (int(R.pixel_pass.sum()) if len(R) else 0, len(R)))
