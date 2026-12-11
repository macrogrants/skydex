#!/usr/bin/env python
"""Step 11: individual checks of the highlighted objects (each has its own downloaded pixel strip).

For every star in work/lmcvar/pix/highlight_strips.json:
  * full-band periodogram of the pixel aperture light curve (r = 1.5 px), computed with no knowledge of the catalogue
    period: best in-band frequency and Z; rank of Z among the 300 quiet stars of nearest magnitude in the strip;
  * total-amplitude map of the 15x15 stamp at the catalogue frequency (phase-free): peak S/N and offset of the peak from
    the star's predicted position;  ring test (07b);
  * date-A and catalogue numbers.
Output: work/lmcvar/sel/highlights.csv, work/lmcvar/fig/highlight_<id>.png
"""
import os, sys, json, importlib
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V
pv = importlib.import_module("07_pixverify")
PIX = pv.PIX; S1 = pv.S1; SEL = os.path.join(V.W, "sel"); FIG = os.path.join(V.W, "fig"); os.makedirs(FIG, exist_ok=True); H = 7
INK = "#1f2328"; MUTE = "#6b7280"; BLUE = "#257de0"; ORANGE = "#f47230"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTE, "xtick.color": MUTE, "ytick.color": MUTE, "figure.dpi": 130, "savefig.bbox": "tight"})

if __name__ == "__main__":
    plan = json.load(open(os.path.join(PIX, "highlight_strips.json")))
    M = pd.read_parquet(os.path.join(SEL, "catalogue_periodic.parquet")); lc = np.load(os.path.join(SEL, "cand_lc.npz"))
    vf = pd.read_csv(os.path.join(PIX, "verify_final.csv")) if os.path.exists(os.path.join(PIX, "verify_final.csv")) else None
    rows = []
    for det, k, name in plan:
        fn = os.path.join(PIX, f"{det}_c{k}.npz")
        if not os.path.exists(fn): print("missing strip for", name); continue
        c = M[M.name == name].iloc[0]; sid = int(c.sid)
        z = dict(np.load(fn)); inf = pd.read_csv(os.path.join(V.LC, f"{det}_d1_exposures.csv")).iloc[z["use"]].reset_index(drop=True)
        t = inf.mjd_mid.values - inf.mjd_mid.values[0]
        st = pd.read_parquet(os.path.join(S1, f"{det}_d1_stars.parquet")).set_index("sid").loc[z["sid"]].reset_index()
        r, nu, good, quiet, cmexp = pv.strip_lc(z, st, inf)
        pos = {s: i for i, s in enumerate(z["sid"])}; tpos = {s: i for i, s in enumerate(z["tsid"])}; i = pos[sid]
        G = V.GLS(t, good, nu)
        pool = np.where(quiet & (np.isfinite(r).mean(1) > 0.8))[0]; near = pool[np.argsort(np.abs(st.mag.values[pool] - st.mag.values[i]))[:300]]
        b = G.best(r[np.r_[i, near]])
        Zp, fp = b["Z"][0], b["f"][0]; rank = int((b["Z"][1:] >= Zp).sum())
        p_all = G.power(r[[i]])[0]; Zspec = (b["nval"][0] - G.npar) / 2.0 * p_all / np.maximum(1 - p_all, 1e-9)
        # phase-free amplitude map at the catalogue frequency
        S = z["stamps"][tpos[sid]].astype("f8") - z["sky"][i][:, None, None]; S = S / (1 + cmexp)[:, None, None]
        mean_img = np.nanmean(S, axis=0)
        S = S[good].reshape(good.sum(), -1); S = np.where(np.isfinite(S), S, 0); S = nu.Q @ S
        ph = 2 * np.pi * c.f_ref * t[good]; B = nu.Q @ np.c_[np.cos(ph), np.sin(ph)]
        coef, *_ = np.linalg.lstsq(B, S, rcond=None); res = S - B @ coef; noise = res.std(0) / np.sqrt((B ** 2).sum() / 2)
        A = np.hypot(coef[0], coef[1]).reshape(15, 15); SN = A / noise.reshape(15, 15)
        jy, jx = np.unravel_index(np.argmax(SN), SN.shape)
        offx = float(np.nanmean(z["off"][tpos[sid], :, 0])); offy = float(np.nanmean(z["off"][tpos[sid], :, 1]))
        w = A[max(jy - 2, 0):jy + 3, max(jx - 2, 0):jx + 3]; yy, xx = np.mgrid[max(jy - 2, 0):jy + 3, max(jx - 2, 0):jx + 3][:, :w.shape[0], :w.shape[1]]
        cx = (w * xx).sum() / w.sum(); cy = (w * yy).sum() / w.sum(); dpk = float(np.hypot(cx - (H + offx), cy - (H + offy)))
        v = vf[(vf.det == det) & (vf.sid == sid)].iloc[0] if vf is not None and ((vf.det == det) & (vf.sid == sid)).any() else None
        rows.append(dict(name=name, det=det, sid=sid, ra=c.ra, dec=c.dec, f146=c.mag, col=c.col, cls=c.cls, P_cat_h=24 / c.f_ref, eP_h=24 * c.sig_P_d, amp_pp=c.p2p, Z_cat=c.Z,
                         dateA="C" if c.A_conf else ("N" if c.A_meas else "-"), A_Z=c.A_Z, P_pix_h=24 / fp, Z_pix_fullband=Zp, n_quiet_with_larger_Z=rank, n_quiet=len(near),
                         same_period=bool(abs(fp - c.f_ref) <= 1 / G.T), map_peak_sn=float(SN.max()), map_peak_offset_px=dpk,
                         var_ok=bool(v.var_ok) if v is not None else None, pval=v.pval if v is not None else np.nan, rho_minus_rho0=(v.rho - v.rho0) if v is not None else np.nan,
                         loc_final=v.loc_final if v is not None else ""))
        # figure
        fig, axs = plt.subplots(1, 5, figsize=(17, 3.3), gridspec_kw=dict(width_ratios=[1.25, 1.25, 1.5, 1, 1]))
        m_ = np.load(os.path.join(S1, f"{det}_d1_meta.npz")); tc = m_["t"][m_["good"]]; yc = lc[f"{det}_{sid}"].astype("f8"); P = c.P_d
        for ax, tt, y, col_, lab in ((axs[0], tc, yc, BLUE, "catalogue PSF photometry"), (axs[1], t[good], r[i][good], ORANGE, "my pixel aperture photometry")):
            ph_ = (tt / P) % 1
            for q in (0, 1): ax.scatter(ph_ + q, y, s=3, color=col_, alpha=0.4, lw=0, rasterized=True)
            bb = np.floor(ph_ * 16).astype(int); mb = np.array([np.nanmedian(y[bb == q]) for q in range(16)])
            ax.plot(np.r_[(np.arange(16) + .5) / 16, 1 + (np.arange(16) + .5) / 16], np.r_[mb, mb], "-", color=INK, lw=1.1)
            lim = np.nanpercentile(np.abs(y), 99) * 1.3; ax.set_ylim(-lim, lim); ax.set_xlim(0, 2); ax.set_xlabel(f"phase (P = {P * 24:.4f} h)"); ax.set_title(lab, loc="left", fontsize=9, color=INK)
        axs[0].set_ylabel("flux / mean - 1")
        ax = axs[2]; ax.plot(G.f[G.band], Zspec[G.band], color=ORANGE, lw=0.6); ax.axvline(c.f, color=INK, lw=0.6, ls=":")
        ax.set_xscale("log"); ax.set_xlabel("frequency (cycles/day); dotted = catalogue frequency"); ax.set_ylabel("Z"); ax.set_title("periodogram of the pixel photometry", loc="left", fontsize=9, color=INK)
        ax = axs[3]; ax.imshow(mean_img, origin="lower", cmap="Greys", vmin=np.nanpercentile(mean_img, 5), vmax=np.nanpercentile(mean_img, 99.5)); ax.plot(H + offx, H + offy, "+", color=BLUE, ms=12, mew=1.2)
        ax.set_title("mean image (15 px = 1.65 arcsec)", loc="left", fontsize=9, color=INK); ax.set_xticks([]); ax.set_yticks([])
        ax = axs[4]; im = ax.imshow(SN, origin="lower", cmap="Blues", vmin=0, vmax=max(6, SN.max())); ax.plot(H + offx, H + offy, "+", color=ORANGE, ms=12, mew=1.2)
        ax.set_title(f"amplitude S/N at the period (max {SN.max():.0f})", loc="left", fontsize=9, color=INK); ax.set_xticks([]); ax.set_yticks([]); fig.colorbar(im, ax=ax, fraction=0.046)
        fig.suptitle(f"{name}   RA {c.ra:.6f}  Dec {c.dec:.6f}   F146 {c.mag:.2f}   class {c.cls}", x=0.01, ha="left", fontsize=10, color=INK, y=1.03)
        fig.savefig(os.path.join(FIG, "highlight_" + name.split()[1] + ".png")); plt.close(fig)
        print(name, "done", flush=True)
    R = pd.DataFrame(rows); R.to_csv(os.path.join(SEL, "highlights.csv"), index=False)
    pd.set_option("display.width", 280); pd.set_option("display.max_columns", 40); print(R.round(4).T.to_string())
