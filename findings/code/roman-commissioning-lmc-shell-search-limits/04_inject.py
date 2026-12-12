import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
"""Ring injections into retained binned tiles (RULES.md section 3):
every 13th tile, R in {18,40} arcsec, peak amplitudes 0.02/0.05/0.10 nJy/pix,
Gaussian annulus radial sigma 0.15R, 20 trials per (tile,R,amp)."""
import csv, sys
import numpy as np
sys.path.insert(0, "code/muse_snr")
import importlib.util
spec = importlib.util.spec_from_file_location("s03", "code/muse_snr/03_search.py")
s03 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s03)

def inject(raw, valid, cy, cx, R, amp):
    yy, xx = np.mgrid[0:raw.shape[0], 0:raw.shape[1]]
    r = np.hypot(xx-cx, yy-cy) * s03.BIN_AS
    prof = amp * np.exp(-0.5*((r-R)/(0.15*R))**2)
    out = raw.copy()
    m = np.isfinite(out) & valid
    out = np.where(m, out + prof, out)
    return out

def main():
    files = sorted(os.listdir("work/muse_snr/tiles"))[::13]
    rng = np.random.default_rng(20261212)
    rows = []
    for fi, fn in enumerate(files):
        d = np.load(f"work/muse_snr/tiles/{fn}", allow_pickle=True)
        raw = np.array(d["data"], dtype=np.float64); valid = np.array(d["valid"], dtype=bool)
        wcs = s03.make_wcs(d); cell = str(d["cell"])
        for R in (18.0, 40.0):
            margin = int(np.ceil(2.0*R/s03.BIN_AS)) + 2
            for amp in (0.02, 0.05, 0.10):
                for t in range(20):
                    for _try in range(50):
                        cy = rng.integers(margin, 250-margin); cx = rng.integers(margin, 250-margin)
                        if valid[cy-margin//2:cy+margin//2, cx-margin//2:cx+margin//2].mean() > 0.9:
                            break
                    inj = inject(raw, valid, cy, cx, R, amp)
                    peaks = [p for p in s03.run_variant(inj, valid, "real", fi, wcs) if p["radius_as"] == R]
                    hit = any(np.hypot((p["bin_y"]-cy), (p["bin_x"]-cx))*s03.BIN_AS < 0.5*R for p in peaks)
                    rows.append(dict(cell=cell, R=R, amp=amp, trial=t, cy=int(cy), cx=int(cx), recovered=int(hit)))
        print(f"{cell} done", flush=True)
    with open("work/muse_snr/injections.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    import collections
    agg = collections.defaultdict(lambda: [0,0])
    for r in rows:
        k = (r["R"], r["amp"]); agg[k][0] += r["recovered"]; agg[k][1] += 1
    for k in sorted(agg):
        a,b = agg[k]; print(k, a, "/", b, f"{a/b:.2f}")

if __name__ == "__main__":
    main()
