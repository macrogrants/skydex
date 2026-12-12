import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
"""Pixel verification (RULES.md sections 4 and 6) of every real-filter passer.
Uses retained binned tile (search exposure) plus a re-downloaded independent
second-exposure coadd for the same sky cell, binned identically in memory.
Outputs per-candidate ring/sector statistics and cutout PNGs.
Usage: 06_verify.py   (sequential, one worker; load-gated per download)"""
import csv, math, os, re, sys, time
import numpy as np
sys.path.insert(0, "code")
from s3util import get

BIN_AS = 1.0990587311217596

def ring_stats(data, valid, cy, cx, R):
    yy, xx = np.mgrid[0:data.shape[0], 0:data.shape[1]]
    r = np.hypot(xx-cx, yy-cy) * BIN_AS
    ang = (np.arctan2(yy-cy, xx-cx) + np.pi) / (2*np.pi) * 12
    w = max(3.0, 0.30*R)
    ring = valid & (r >= R-w/2) & (r <= R+w/2)
    inner = valid & (r < 0.7*R)
    outer = valid & (r >= 1.35*R) & (r <= 1.85*R)
    def mn(m): return float(np.nanmean(data[m])) if m.sum() > 5 else float("nan")
    sec_ring, sec_bg, complete = [], [], 0
    for s in range(12):
        sm = (ang >= s) & (ang < s+1)
        rm_, bm_ = mn(ring & sm), mn(outer & sm)
        sec_ring.append(rm_); sec_bg.append(bm_)
        if np.isfinite(rm_) and np.isfinite(bm_) and rm_ > bm_:
            complete += 1
    ring_mean, inner_mean, outer_mean = mn(ring), mn(inner), mn(outer)
    sec_scatter = float(np.nanstd(sec_ring)) if np.isfinite(sec_ring).sum() > 2 else float("nan")
    sig_ring = sec_scatter / math.sqrt(12) if np.isfinite(sec_scatter) else float("nan")
    return dict(ring=ring_mean, inner=inner_mean, outer=outer_mean,
                excess_over_outer=ring_mean-outer_mean, excess_over_inner=ring_mean-inner_mean,
                sector_scatter=sec_scatter, sigma_ring=sig_ring,
                sig_outer=(ring_mean-outer_mean)/sig_ring if sig_ring and sig_ring>0 else float("nan"),
                sig_inner=(ring_mean-inner_mean)/sig_ring if sig_ring and sig_ring>0 else float("nan"),
                completeness=complete)

def bin_full(data, err):
    valid = np.isfinite(data) & np.isfinite(err)
    bright = valid & (data > 50.0)
    d0 = np.where(valid, data, 0.0)
    sh = (250, 20, 250, 20)
    cnt = valid.reshape(sh).sum(axis=(1,3)); bsum = d0.reshape(sh).sum(axis=(1,3))
    brt = bright.reshape(sh).sum(axis=(1,3))
    with np.errstate(invalid="ignore", divide="ignore"):
        bmean = np.where(cnt > 0, bsum/np.maximum(cnt,1), np.nan).astype(np.float64)
    bvalid = (cnt >= 180) & (brt <= 80)
    from scipy import ndimage
    bvalid = ~ndimage.binary_dilation(~bvalid, iterations=2)
    med = np.nanmedian(np.where(bvalid, bmean, np.nan))
    return np.clip(np.where(bvalid, bmean-med, 0.0), -1, 20), bvalid

def second_token(cell, search_visit):
    """Another visit-group token containing this cell (deterministic: the
    token nearest after the search token in sorted order, else before)."""
    toks = []
    for line in open("data/index/keys.tsv"):
        if f"_{cell}_f146_coadd.asdf" in line and "/1018/L3/" in line:
            m = re.search(r"_(v\d+)_", line)
            if m: toks.append((m.group(1), line.split()[0]))
    toks = sorted(set(toks))
    others = [t for t in toks if t[0] != search_visit]
    if not others:
        return None
    after = [t for t in others if t[0] > search_visit]
    return (after[0] if after else others[-1])

def loadgate():
    return float(open("/proc/loadavg").read().split()[0])

def main():
    rows = list(csv.DictReader(open("work/muse_snr/candidates_real.csv")))
    # dedup same centre across radii: keep highest z per (cell, near centre)
    rows.sort(key=lambda r: -float(r["z"]))
    kept = []
    for r in rows:
        dup = False
        for k in kept:
            if k["cell"] == r["cell"] and math.hypot((float(r["bin_x"])-float(k["bin_x"])),
                (float(r["bin_y"])-float(k["bin_y"]))*1.0) * BIN_AS < max(float(r["radius_as"]), float(k["radius_as"])):
                dup = True; break
        if not dup:
            kept.append(r)
    print(f"{len(rows)} passers -> {len(kept)} deduped")
    out_rows = []
    os.makedirs("work/muse_snr/cutouts", exist_ok=True)
    import asdf
    for i, r in enumerate(kept):
        cell, R = r["cell"], float(r["radius_as"])
        cx, cy = int(r["bin_x"]), int(r["bin_y"])
        d = np.load(f"work/muse_snr/tiles/{cell}.npz", allow_pickle=True)
        raw = np.array(d["data"], dtype=np.float64); valid = np.array(d["valid"], dtype=bool)
        med = np.nanmedian(np.where(valid, raw, np.nan))
        data1 = np.clip(np.where(valid, raw-med, 0.0), -1, 20)
        st1 = ring_stats(data1, valid, cy, cx, R)
        # radial profile peak check on retained tile (search exposure)
        prof = []
        for rr in (0.5*R, 0.75*R, R, 1.3*R, 1.7*R):
            prof.append(ring_stats(data1, valid, cy, cx, rr)["ring"])
        pk = int(np.nanargmax(prof)); radii_prof = [0.5,0.75,1.0,1.3,1.7]
        # mask-survival: dilate invalid mask by a further 5 bins (5.5 arcsec)
        from scipy import ndimage as _ndi
        valid_d = ~_ndi.binary_dilation(~valid, iterations=5)
        st1d = ring_stats(data1, valid_d, cy, cx, R)
        survive = (st1d["excess_over_outer"] >= 0.7*st1["excess_over_outer"]) if np.isfinite(st1d["excess_over_outer"]) else False
        # second independent exposure of same cell: downloaded only if the
        # retained-tile tests pass (every passer gets the retained tests;
        # full-resolution second-exposure test follows for survivors)
        st2_txt = "not downloaded (retained-tile tests failed)"; sig2 = float("nan")
        tok = second_token(cell, str(d["visit"]))
        retained_pass = (st1["completeness"] >= 9 and st1["sig_outer"] >= 3 and st1["sig_inner"] >= 3
                         and 0.5 <= radii_prof[pk] <= 1.5 and survive)
        if tok is not None and retained_pass:
            while loadgate() >= 26.0:
                time.sleep(15)
            dest = "work/muse_snr/dl/verify.asdf"
            try:
                get(tok[1], dest)
                with asdf.open(dest) as af:
                    m = af["roman"]
                    fdata = np.array(m.data, dtype=np.float64); ferr = np.array(m.err, dtype=np.float64)
                data2, valid2 = bin_full(fdata, ferr)
                st2 = ring_stats(data2, valid2, cy, cx, R)
                st2_txt = f"{tok[0]} excess={st2['excess_over_outer']:.4f} sig={st2['sig_outer']:.1f} compl={st2['completeness']}"
                sig2 = st2["sig_outer"]
                # cutout PNG (search exposure, binned box)
                make_png(data1, valid, cy, cx, R, cx, cy,
                         f"work/muse_snr/cutouts/{cell}_r{int(R)}_x{cx}y{cy}.png", st1)
            except Exception as e:
                st2_txt = f"second-token FAIL {e!r}"
            finally:
                if os.path.exists(dest): os.remove(dest)
        passes = (retained_pass and np.isfinite(sig2) and sig2 >= 2.5)
        out_rows.append(dict(cell=cell, ra=r["ra"], dec=r["dec"], radius_as=R, z=r["z"], S=r["S"],
                             ring=st1["ring"], inner=st1["inner"], outer=st1["outer"],
                             sig_outer=st1["sig_outer"], sig_inner=st1["sig_inner"],
                             completeness=st1["completeness"], prof_peak_factor=radii_prof[pk],
                             mask_survive=int(bool(survive)), excess_dilated=st1d["excess_over_outer"],
                             second=sig2, second_detail=st2_txt, pixel_pass=int(bool(passes))))
        print(i, cell, R, "PASS" if passes else "fail", st2_txt, flush=True)
    with open("work/muse_snr/verification.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0]) if out_rows else ["cell"]); w.writeheader(); w.writerows(out_rows)
    print("wrote verification.csv", len(out_rows))

def make_png(data, valid, cy, cx, R, bx, by, path, st):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    half = int(np.ceil(2.2*R/BIN_AS))
    y0, y1 = max(0, cy-half), min(data.shape[0], cy+half)
    x0, x1 = max(0, cx-half), min(data.shape[1], cx+half)
    sub = np.where(valid[y0:y1, x0:x1], data[y0:y1, x0:x1], np.nan)
    fig, ax = plt.subplots(figsize=(5,5))
    vmax = np.nanpercentile(sub, 99.5)
    ax.imshow(np.clip(sub, -0.05, max(vmax,0.1)), cmap="inferno", origin="lower",
              extent=[x0*BIN_AS, x1*BIN_AS, y0*BIN_AS, y1*BIN_AS])
    th = np.linspace(0, 2*np.pi, 200)
    ax.plot((cx)*BIN_AS + R*np.cos(th), (cy)*BIN_AS + R*np.sin(th), "c-", lw=1)
    ax.plot((cx)*BIN_AS, (cy)*BIN_AS, "c+")
    ax.set_title(f"{path.split('/')[-1]} R={R:g}as compl={st['completeness']}/12")
    fig.tight_layout(); fig.savefig(path, dpi=100); plt.close(fig)

if __name__ == "__main__":
    main()
