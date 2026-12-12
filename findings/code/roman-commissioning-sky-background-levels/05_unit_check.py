import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, io, requests, numpy as np, pandas as pd, pyarrow.parquet as pq
sys.path.insert(0, "code/muse_490")
import l3io

_s = requests.Session(); _s.headers["User-Agent"] = "python-requests"
fr = pd.read_csv("work/muse_skybg/frames.csv", dtype={"exp": str})
TESTS = [(1062, "r0106201001001005001_0001", "wfi01", "F158"),
         (1049, "r0104901001001001001_0001", "wfi02", "F062"),
         (1084, "r0108402002001001001_0001", "wfi03", "F158"),
         (1018, "r0101801004001001001_0001", "wfi01", "F146")]
rows = []
for prog, exp, det, filt in TESTS:
    fl = filt.lower()
    key = f"roman/public/{prog}/L2/{exp}_{det}_{fl}_cal.asdf"
    hdr = l3io.header(key); meta = l3io.meta_bits(hdr[0])
    data = l3io.read_array(key, "data", hdr=hdr)
    row = fr[(fr["prog"]==prog) & (fr["exp"]==exp) & (fr["det"]==det)].iloc[0]
    sky = float(row["med_cal"]); conv = float(meta["conversion_megajanskys"]); pa = float(meta["pixel_area"])
    cat = pq.read_table(io.BytesIO(_s.get(f"https://stpubdata.s3.amazonaws.com/roman/public/{prog}/L4/{exp}_{det}_{fl}_cat.parquet", timeout=300).content))
    def c(n):
        return cat.column(n).to_numpy().astype(float)
    x, y, pf, nnd = c("x_psf"), c("y_psf"), c("psf_flux"), c("nn_distance")
    sel = np.where((pf > 20000) & (pf < 500000) & (nnd > 4) & np.isfinite(x) & np.isfinite(y))[0][:60]
    rad = 0.8 / 0.1092; rr = []
    for i in sel:
        xi, yi = int(round(x[i])), int(round(y[i]))
        x0, x1 = max(0, int(xi-rad-2)), min(4088, int(xi+rad+3))
        y0, y1 = max(0, int(yi-rad-2)), min(4088, int(yi+rad+3))
        yy, xx = np.mgrid[y0:y1, x0:x1]
        m = (xx-x[i])**2 + (yy-y[i])**2 <= rad**2
        s = np.nansum(data[y0:y1, x0:x1][m] - sky)
        rr.append(s * conv * pa * 1e15 / pf[i])
    rows.append(dict(prog=prog, filt=filt, exp=exp, det=det, n_sources=len(sel),
                     conversion_megajanskys=conv, median_ratio_pixconv_over_psf=float(np.median(rr)) if rr else np.nan))
    print(rows[-1], flush=True)
    del data
out = pd.DataFrame(rows)
out.to_csv("work/muse_skybg/unit_check.csv", index=False)
print("total sources", int(out["n_sources"].sum()), "median of medians", float(out["median_ratio_pixconv_over_psf"].median()))
