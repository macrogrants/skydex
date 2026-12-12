"""Pixel verification of grouped above-threshold peaks (RULES sections 4,7 + amendment grouping).
usage: 05_pixel.py <prog> <all|colour>
Groups candidate peaks (centre within 2 arcmin chained + angle within 20 deg), takes highest-S
peak per group, downloads only needed L3 f158 coadd cells via range requests (l3io), renders
per-cell panels with members marked, writes diagnostics csv + PNG montage per group, deletes nothing
(range fetch keeps no local copy). Outputs: work/muse_streams/pixel/<prog>_<sample>_groups.csv,
work/muse_streams/pixel/figs/<prog>_<sample>_g<k>.png"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, warnings, numpy as np, pandas as pd, matplotlib
warnings.simplefilter("ignore"); matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, "code/muse_streams"); sys.path.insert(0, "code/highz")
import l3io, cellwcs

prog, sample = sys.argv[1], sys.argv[2]
os.makedirs("work/muse_streams/pixel/figs", exist_ok=True)
peaks = pd.read_csv("work/muse_streams/search/%s_%s_peaks.csv" % (prog, sample))
memb = pd.read_csv("work/muse_streams/search/%s_%s_members.csv" % (prog, sample))
samp = pd.read_parquet("work/muse_streams/samples/%s_%s.parquet" % (prog, "all" if sample == "all" else "colourpool"))
if sample == "colour":
    samp = samp[(samp.colour >= samp.ca_lo) & (samp.colour <= samp.ca_hi)].reset_index(drop=True)
cand = peaks[peaks.is_candidate].sort_values("S", ascending=False).reset_index(drop=True)
# grouping: chained by centre distance <2 arcmin and angle diff <20 deg (amendment 2026-12-12)
groups = []  # list of peak_id lists
used = set()
for i, r in cand.iterrows():
    if r.peak_id in used: continue
    grp = [int(r.peak_id)]; used.add(int(r.peak_id))
    changed = True
    members_peaks = [r]
    while changed:
        changed = False
        for _, q in cand.iterrows():
            if int(q.peak_id) in used: continue
            for m0 in members_peaks:
                dth = abs((q.theta - m0.theta + 90) % 180 - 90)
                if np.hypot(q.cx - m0.cx, q.cy - m0.cy) < 2.0 and dth < 20:
                    grp.append(int(q.peak_id)); used.add(int(q.peak_id)); members_peaks.append(q); changed = True; break
    groups.append(grp)
print(prog, sample, "candidate peaks", len(cand), "groups", len(groups), flush=True)
# meta for coadd keys (f158 preferred)
meta = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob("work/highz/cat/%s/meta_*.csv" % prog)], ignore_index=True).drop_duplicates(["cell", "visit", "filt"])
meta158 = meta[meta.filt.str.lower() == "f158"]
key_by_cell = {}
for cell, g in meta158.groupby("cell"):
    k = g.key.iloc[0].replace("/L4/", "/L3/").replace("_cat.parquet", "_coadd.asdf")
    key_by_cell[cell] = k
samp_by_id = samp.set_index("id")
rows = []
for gi, grp in enumerate(groups):
    # grp[0] is highest S by construction (cand sorted desc, first ungrouped)
    rep = cand[cand.peak_id == grp[0]].iloc[0]
    mem = memb[memb.peak_id == int(rep.peak_id)]
    ms = samp_by_id.loc[mem.sid]
    # along-track uniformity
    t = np.radians(rep.theta); u = ms.x.to_numpy() * np.cos(t) + ms.y.to_numpy() * np.sin(t)
    uu = np.sort(u - (rep.uc - rep.L / 2))
    nb = max(1, int(rep.L)); bins = np.histogram(uu, bins=nb, range=(0, rep.L))[0]
    midfrac = float(bins[nb // 3: nb - nb // 3].sum() / max(len(uu), 1)) if nb >= 3 else np.nan
    gaps = np.diff(uu); maxgap = float(gaps.max()) if len(gaps) else np.nan
    cells = sorted(ms.cell.unique())
    # cell pixel constancy per cell with >=5 members
    pixnote = []
    for c in cells:
        sub = ms[ms.cell == c]
        if len(sub) >= 5:
            pixnote.append("%s:n%d xpix_std=%.1f ypix_std=%.1f xrange=%.0f yrange=%.0f" % (
                c, len(sub), sub.x_pix.std(), sub.y_pix.std(), sub.x_pix.max() - sub.x_pix.min(), sub.y_pix.max() - sub.y_pix.min()))
    frac_multi = float(((ms.ndet_total >= 2) | (ms.nfilt_det >= 2)).mean()) if len(ms) else np.nan
    rows.append(dict(group=gi, rep_peak=int(rep.peak_id), n_peaks=len(grp), S=rep.S, N=int(rep.N), mu=rep.mu, L=rep.L, W=rep.W,
                     theta=rep.theta, ra=rep.ra, dec=rep.dec, ncells=len(cells), cells=";".join(cells),
                     midfrac=midfrac, maxgap_arcmin=maxgap, along_bins=",".join(map(str, bins)),
                     frac_multi_det=frac_multi, bright_mag=float(ms.m_ref.min()) if len(ms) else np.nan,
                     med_mag=float(ms.m_ref.median()) if len(ms) else np.nan, pixnote=" | ".join(pixnote)))
    # panels per cell: top-3 groups only (RULES amendment 2026-12-12); diagnostics above are for all groups
    if gi >= 3: continue
    figpath = "work/muse_streams/pixel/figs/%s_%s_g%d.png" % (prog, sample, gi)
    if os.path.exists(figpath):
        print("exists", figpath, flush=True); continue
    panels = []
    for c in cells[:4]:
        if c not in key_by_cell: continue
        sub = ms[ms.cell == c]
        try:
            img = l3io.read_array(key_by_cell[c], "data")
        except Exception as e:
            print("fetchfail", prog, c, e, flush=True); continue
        px, py = cellwcs.sky2pix(prog, c, sub.ra.to_numpy(), sub.dec.to_numpy())
        pad = 250
        x0 = max(0, int(px.min() - pad)); x1 = min(img.shape[1], int(px.max() + pad) + 1)
        y0 = max(0, int(py.min() - pad)); y1 = min(img.shape[0], int(py.max() + pad) + 1)
        if x1 <= x0 or y1 <= y0: continue
        cut = img[y0:y1, x0:x1].astype("f8")
        med = np.nanmedian(cut); mad = np.nanmedian(np.abs(cut - med)) * 1.4826
        p99 = np.nanpercentile(cut, 99); scale = max(3 * mad, (p99 - med) / 3, 1e-30)
        disp = np.arcsinh(np.clip((cut - med) / scale, -2, 10))
        # downsample to <=1100 px wide for display/inspection speed
        fac = max(1, int(np.ceil(disp.shape[1] / 1100)))
        if fac > 1:
            h2, w2 = disp.shape[0] // fac * fac, disp.shape[1] // fac * fac
            disp = disp[:h2, :w2].reshape(h2 // fac, fac, w2 // fac, fac).mean(axis=(1, 3))
            panels.append((c, disp, (px - x0) / fac, (py - y0) / fac, sub))
        else:
            panels.append((c, disp, px - x0, py - y0, sub))
        del img, cut
    if panels:
        n = len(panels); ncol = min(3, n); nrow = int(np.ceil(n / ncol))
        fig, axs = plt.subplots(nrow, ncol, figsize=(4.2 * ncol, 4.2 * nrow))
        axs = np.atleast_1d(axs).ravel()
        for ax, (c, disp, px, py, sub) in zip(axs, panels):
            ax.imshow(disp, origin="lower", cmap="gray_r", vmin=-1, vmax=3)
            ax.scatter(px, py, s=70, facecolors="none", edgecolors="red", lw=1.2)
            ax.set_title("%s n=%d" % (c, len(sub)), fontsize=8); ax.set_xticks([]); ax.set_yticks([])
        for ax in axs[len(panels):]: ax.axis("off")
        fig.suptitle("%s %s g%d peak%d S=%.1f N=%d mu=%.1f L=%g W=%g th=%g ra=%.4f dec=%.4f midfrac=%.2f maxgap=%.1f multi=%.2f" % (
            prog, sample, gi, int(rep.peak_id), rep.S, rep.N, rep.mu, rep.L, rep.W, rep.theta, rep.ra, rep.dec, midfrac, maxgap, frac_multi), fontsize=9)
        fig.tight_layout(); fig.savefig(figpath, dpi=90); plt.close(fig)
        print("rendered", figpath, flush=True)
    else:
        print("nopanels", prog, sample, gi, flush=True)
pd.DataFrame(rows).to_csv("work/muse_streams/pixel/%s_%s_groups.csv" % (prog, sample), index=False)
print("done", prog, sample, "groups", len(groups), flush=True)
