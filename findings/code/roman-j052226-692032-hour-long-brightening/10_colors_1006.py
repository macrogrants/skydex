#!/usr/bin/env python
"""Colours and extra epochs for the candidates from Roman program 1006 (the same LMC region
imaged in eight WFI filters on 2026-11-09/10, i.e. NOT simultaneous with the events).

This cannot test achromaticity of an event.  It answers two narrower questions:
  * where does the candidate star sit in colour relative to the stars around it of the same
    F146 magnitude (LMC main sequence / giant branch vs a red foreground dwarf)?
  * was the star at its baseline brightness in F146 on a third date?
Per-exposure L4 catalogues are read with HTTP range requests (footer first, then 6 columns).

  * did the star vary in any band during the ~40 program-1006 epochs (sparse light curves, zero point
    from comparison stars within 40 arcsec; scatter ranked against comparison stars of similar magnitude)?
Outputs: work/lmc/ext/p1006_footprints.csv (cached), results/cand_colors_1006.csv (per candidate
and filter), results/cand_colors_summary.csv, results/cand_1006_variability.csv,
results/cand_1006_lightcurves.csv, work/lmc/vet/cmd_{det}_d{date}_{sid}.png
"""
import os, sys, re, argparse
import numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(__file__))
from common import *

RES = os.path.join(WORK, "results"); SEARCH = os.path.join(WORK, "search"); VET = os.path.join(WORK, "vet")
FILTS = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]
FP = os.path.join(WORK, "ext", "p1006_footprints.csv")
R_COMP = 40.0        # arcsec, comparison-star radius


def cat_keys():
    rows = []
    for line in open(os.path.join(INDEX, "keys.tsv")):
        if "public/1006/L4/r010060100" in line and "_cat.parquet" in line:
            k, _, sz = line.rstrip("\n").split("\t")
            m = re.search(r"r01006(\d{8})(\d{3})(\d{3})_\d{4}_wfi(\d\d)_(f\d+)_cat", k)
            rows.append(dict(vis=m.group(1), act=m.group(2), idx=m.group(3), det=m.group(4), filt=m.group(5), key=k, size=int(sz)))
    return pd.DataFrame(rows)


def footer(key, size):
    import pyarrow.parquet as pq
    tail = http_range(key, suffix=min(140000, size))
    flen = int.from_bytes(tail[-8:-4], "little")
    if flen + 8 > len(tail): tail = http_range(key, suffix=flen + 8)
    f = SparseFile(key, size); f.add(size - len(tail), tail)
    md = pq.ParquetFile(f).schema_arrow.metadata or {}
    g = lambda k: md.get(k.encode(), b"").decode(errors="replace")
    return g("roman.meta.wcsinfo.s_region"), g("roman.meta.exposure.start_time")


def footprints(K, nthreads=4):
    if os.path.exists(FP): return pd.read_csv(FP, dtype=dict(vis=str, act=str, idx=str, det=str))
    g = K[K.filt == "f146"].reset_index(drop=True)
    def one(i):
        try: return footer(g.key[i], int(g["size"][i]))
        except Exception as e: return ("", "")
    with ThreadPoolExecutor(nthreads) as ex: out = list(ex.map(one, range(len(g))))
    g["s_region"] = [o[0] for o in out]; g["start_time"] = [o[1] for o in out]
    g[["vis", "act", "idx", "det", "s_region", "start_time"]].to_csv(FP, index=False)
    return g


def poly(s):
    v = [float(x) for x in re.findall(r"[-+]?\d+\.\d+", s)]
    return np.array(v).reshape(-1, 2) if len(v) >= 6 else None


def inside_margin(P, ra, dec):
    """Signed distance (arcsec, >0 inside) of a point to a convex footprint polygon."""
    c = np.cos(np.radians(dec)); xy = np.c_[(P[:, 0] - ra) * c, P[:, 1] - dec] * 3600
    n = len(xy); d = []
    for i in range(n):
        a, b = xy[i], xy[(i + 1) % n]; e = b - a
        d.append((e[0] * (-a[1]) - e[1] * (-a[0])) / np.hypot(*e))
    d = np.array(d)
    return float(d.min()) if (d > 0).all() else (float((-d).min()) if (d < 0).all() else -1.0)


def tangent(ra, dec, ra0, dec0):
    return np.c_[(np.asarray(ra) - ra0) * np.cos(np.radians(dec0)) * 3600, (np.asarray(dec) - dec0) * 3600]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--list", default=os.path.join(RES, "vet_list_cand.csv"))
    ap.add_argument("--nexp", type=int, default=100, help="max pointings per candidate (each pointing = one exposure in each of 8 filters)")
    ap.add_argument("--threads", type=int, default=4)
    a = ap.parse_args()
    K = cat_keys(); F = footprints(K)
    print("program 1006 per-exposure catalogues:", len(K), "; F146 footprints:", len(F), "; unreadable footers:", int((F.s_region.fillna("") == "").sum()))
    ev = pd.read_csv(a.list); rows = []; summ = []; lcrows = []; lcpts = []
    for _, e in ev.iterrows():
        tag = f"{e.det}_d{int(e.date)}_{int(e.sid)}"
        st = pd.read_parquet(os.path.join(SEARCH, f"{e.det}_d{int(e.date)}_stars.parquet"))
        xy = tangent(st.ra.values, st.dec.values, e.ra, e.dec); near = np.hypot(xy[:, 0], xy[:, 1]) < R_COMP
        comp = st[near & st.qual.values].reset_index(drop=True); cxy = xy[near & st.qual.values]
        ic = int(np.where(comp.sid.values == e.sid)[0][0])
        tree = cKDTree(cxy)
        cover = []
        for i, r in F.iterrows():
            P = poly(str(r.s_region))
            if P is None: continue
            m = inside_margin(P, e.ra, e.dec)
            if m > R_COMP: cover.append((m, r.vis, r.idx, r.det, r.start_time))
        cover.sort(reverse=True)
        print(f"{tag}: {len(cover)} program-1006 pointings contain the star with > {R_COMP:.0f} arcsec margin")
        flux = {f: [] for f in FILTS}; times = {f: [] for f in FILTS}; tinfo = []
        jobs = []
        for m, vis, idx, det, tstart in cover[:a.nexp]:
            for f in FILTS:
                k = K[(K.vis == vis) & (K.idx == idx) & (K.det == det) & (K.filt == f)]
                if len(k): jobs.append((f, k.key.iloc[0], int(k["size"].iloc[0]), tstart))

        def one(job):
            f, key, size, tstart = job
            try:
                c, meta, nb = read_remote_parquet_columns(key, size, ["ra", "dec", "psf_flux"])
            except Exception as ex:
                print("  read failed", key, type(ex).__name__); return None
            sxy = tangent(c["ra"], c["dec"], e.ra, e.dec); s = np.hypot(sxy[:, 0], sxy[:, 1]) < R_COMP + 2
            sxy = sxy[s]; fl = np.asarray(c["psf_flux"], float)[s]
            d, j = tree.query(sxy, distance_upper_bound=0.2); okm = np.isfinite(d)
            off = np.median(sxy[okm] - cxy[j[okm]], axis=0) if okm.sum() > 20 else np.zeros(2)
            d, j = tree.query(sxy - off, distance_upper_bound=0.08); okm = np.isfinite(d)
            v = np.full(len(comp), np.nan); v[j[okm]] = fl[okm]
            return f, meta.get("roman.meta.exposure.start_time", tstart), v
        with ThreadPoolExecutor(a.threads) as ex_:
            for o in ex_.map(one, jobs):
                if o is None: continue
                flux[o[0]].append(o[2]); times[o[0]].append(o[1])
                if o[0] == "f146": tinfo.append((o[1], o[2]))
        # sparse multi-band light curves from program 1006: per-exposure zero point from the comparison stars,
        # robust scatter of the candidate ranked against comparison stars of similar F146 magnitude
        simm = np.abs(comp.mag.values - e.mag) < 0.5; simm[ic] = False
        for f in FILTS:
            if len(flux[f]) < 5: continue
            A = np.array(flux[f]); A[A <= 0] = np.nan; Mg = 31.4 - 2.5 * np.log10(A)
            D = Mg - np.nanmedian(Mg, axis=0)[None, :]
            D = D - np.nanmedian(D[:, simm], axis=1)[:, None]
            nok = np.isfinite(D).sum(0)
            rms = np.where(nok >= 5, 1.4826 * np.nanmedian(np.abs(D - np.nanmedian(D, axis=0)), axis=0), np.nan)
            mx = np.where(nok >= 5, np.nanmax(np.abs(D), axis=0), np.nan)
            cc = rms[simm & np.isfinite(rms)]; cm_ = mx[simm & np.isfinite(mx)]
            lcrows.append(dict(det=e.det, date="AB"[int(e.date)], sid=int(e.sid), filt=f, n_epochs=int(nok[ic]), t_first=min(times[f]), t_last=max(times[f]),
                               robust_rms_mag=float(rms[ic]), comp_rms_median=float(np.median(cc)) if len(cc) else np.nan,
                               rms_percentile=float(100 * np.mean(cc < rms[ic])) if len(cc) and np.isfinite(rms[ic]) else np.nan,
                               max_abs_dev_mag=float(mx[ic]), max_dev_percentile=float(100 * np.mean(cm_ < mx[ic])) if len(cm_) and np.isfinite(mx[ic]) else np.nan,
                               brightest_dev_mag=float(np.nanmin(D[:, ic])) if nok[ic] else np.nan))
            for tt, dd in zip(times[f], D[:, ic]): lcpts.append(dict(det=e.det, date="AB"[int(e.date)], sid=int(e.sid), filt=f, start_time=tt, dmag=float(dd)))
        mag = {}
        for f in FILTS:
            if not flux[f]: continue
            A = np.array(flux[f]); A[A <= 0] = np.nan
            mag[f] = 31.4 - 2.5 * np.log10(np.nanmedian(A, axis=0))
            n_ok = int(np.isfinite(A[:, ic]).sum())
            sc = float(np.nanstd(31.4 - 2.5 * np.log10(A[:, ic]))) if n_ok > 1 else np.nan
            rows.append(dict(det=e.det, date="AB"[int(e.date)], sid=int(e.sid), filt=f, n_exposures=len(A), n_detected=n_ok, ab_mag=float(mag[f][ic]), epoch_scatter_mag=sc))
        s_ = dict(det=e.det, date="AB"[int(e.date)], sid=int(e.sid), F146_1018=float(e.mag), n_comparison=len(comp))
        sim = np.abs(comp.mag.values - e.mag) < 0.5; sim[ic] = False
        for b, r_ in (("f062", "f146"), ("f087", "f158"), ("f106", "f184"), ("f146", "f213")):
            if b in mag and r_ in mag:
                col = mag[b] - mag[r_]; cc = col[sim & np.isfinite(col)]
                s_[f"{b}-{r_}"] = float(col[ic]); s_[f"{b}-{r_}_comp_median"] = float(np.median(cc)) if len(cc) else np.nan
                s_[f"{b}-{r_}_comp_p16"] = float(np.percentile(cc, 16)) if len(cc) else np.nan; s_[f"{b}-{r_}_comp_p84"] = float(np.percentile(cc, 84)) if len(cc) else np.nan
                s_[f"{b}-{r_}_percentile"] = float(100 * np.mean(cc < col[ic])) if len(cc) and np.isfinite(col[ic]) else np.nan
                s_["n_similar_mag"] = int(len(cc))
        # third-date brightness in F146 relative to the 1018 baseline, calibrated on the comparison stars
        for ts, v in sorted(tinfo, key=lambda x: x[0])[:0]:
            dm = 31.4 - 2.5 * np.log10(np.where(v > 0, v, np.nan)) - comp.mag.values
            zp = np.nanmedian(dm[sim]); sca = 1.4826 * np.nanmedian(np.abs(dm[sim] - zp))
            s_.setdefault("f146_1006_epochs", []).append(f"{ts}: dmag={dm[ic] - zp:+.3f} (comparison scatter {sca:.3f})")
        if "f146_1006_epochs" in s_: s_["f146_1006_epochs"] = " | ".join(s_["f146_1006_epochs"])
        summ.append(s_)
        try:
            import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
            if "f146" in mag:
                fig, axs = plt.subplots(1, 2, figsize=(9, 4.2), sharey=True)
                for ax, (b, r_) in zip(axs, (("f062", "f158"), ("f106", "f184"))):
                    if b not in mag or r_ not in mag: continue
                    col = mag[b] - mag[r_]
                    ax.plot(col, mag["f146"], ".", ms=3, color="#9a9a9a", label=f"stars within {R_COMP:.0f} arcsec")
                    if np.isfinite(col[ic]):
                        ax.plot([col[ic]], [mag["f146"][ic]], "o", ms=9, mfc="none", mec="#f47230", mew=2, label="candidate star")
                    else:
                        miss = [x.upper() for x in (b, r_) if not np.isfinite(mag[x][ic])]
                        ax.text(0.03, 0.04, "candidate not detected in " + ", ".join(miss), transform=ax.transAxes, fontsize=8, color="#f47230")
                    xhi = max(3.5, col[ic] + 0.5) if np.isfinite(col[ic]) else 3.5
                    xlo = min(-1.5, col[ic] - 0.5) if np.isfinite(col[ic]) else -1.5
                    ax.set_xlim(xlo, xhi); ax.set_xlabel(f"{b.upper()} - {r_.upper()} (AB mag)"); ax.grid(alpha=0.25); ax.legend(fontsize=7, loc="upper right")
                axs[0].invert_yaxis(); axs[0].set_ylabel("F146 (AB mag)")
                fig.suptitle(f"{tag}: program 1006 photometry (2026-11-09/10)", fontsize=9)
                fig.savefig(os.path.join(VET, f"cmd_{tag}.png"), dpi=80, bbox_inches="tight"); plt.close(fig)
        except Exception as ex:
            print("plot failed", ex)
    pd.DataFrame(rows).to_csv(os.path.join(RES, "cand_colors_1006.csv"), index=False)
    S = pd.DataFrame(summ); S.to_csv(os.path.join(RES, "cand_colors_summary.csv"), index=False)
    LC = pd.DataFrame(lcrows); LC.to_csv(os.path.join(RES, "cand_1006_variability.csv"), index=False)
    pd.DataFrame(lcpts).to_csv(os.path.join(RES, "cand_1006_lightcurves.csv"), index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 200)
    print(pd.DataFrame(rows).round(3).to_string()); print(S.round(3).T.to_string()); print(LC.round(3).to_string())
