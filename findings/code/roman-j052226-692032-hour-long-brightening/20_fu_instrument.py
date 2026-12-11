#!/usr/bin/env python
"""Follow-up step 20 (task 5): instrument checks for the in-event exposures of a follow-up target.

Rule (followup_rules.json T5): a per-exposure quantity is FLAGGED if its in-event mean differs from the
out-of-event mean by more than 3 standard errors AND lies outside the 5th-95th percentile range of running
means of the same length elsewhere in the night.  Neighbours within 5 arcsec, stars that occupy the target's
detector pixels on the other date, and every star of the detector brighter than F146 = 19 are FLAGGED if the
event profile (same time, same shape, free amplitude) is present with |S/N| >= 5.

Outputs (work/lmc/followup/): instr_{name}.json, instr_{name}_perexposure.csv, instr_{name}_neighbours.csv,
instr_{name}_detector.csv, instr_{name}.png
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
import sys, json, re, argparse, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(__file__))
from fu_pix import *
from common import *
from concurrent.futures import ThreadPoolExecutor

RES = os.path.join(WORK, "results")


def rsd(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return 1.4826 * np.median(np.abs(x - np.median(x))) if len(x) > 2 else np.nan


def header_fields(exp, det):
    """Guide-star / pointing fields from the first 120 kB of the L2 file (YAML header)."""
    try:
        y = http_range(f"roman/public/1018/L2/{exp}_{det}_f146_cal.asdf", 0, 120000).decode("utf8", "replace")
    except Exception as e:
        return dict(exp=exp, header="FAILED " + repr(e)[:80])
    out = dict(exp=exp, header="ok")
    m = re.search(r"\n  guide_star:(.*?)\n  [a-z_]+:", y, re.S) or re.search(r"guide_star: *\{(.*?)\}", y, re.S)
    if m:
        for k, v in re.findall(r"([a-z_0-9]+): *([^,\n\{\}]+)", m.group(1)): out["gs_" + k] = v.strip()
    for k in ("hga_move", "engineering_quality", "data_problem", "pointing_engineering_source", "truncated"):
        q = re.search(k + r": *([^,\n\}]+)", y); out[k] = q.group(1).strip() if q else None
    return out


def event_amp(R, t, t0, shape, win=3.0):
    """Amplitude and S/N of the event profile in each row of R (relative flux), free constant, window +-win hours."""
    g = np.abs(t - t0) <= win; s = shape[g] - shape[g].mean(); X = R[:, g]
    ok = np.isfinite(X); Xm = np.where(ok, X, 0.0); n = ok.sum(axis=1)
    mean = Xm.sum(axis=1) / np.maximum(n, 1); Xc = np.where(ok, X - mean[:, None], 0.0)
    den = (ok * s[None, :] ** 2).sum(axis=1); A = (Xc * s[None, :]).sum(axis=1) / np.maximum(den, 1e-12)
    res = np.where(ok, Xc - A[:, None] * s[None, :], np.nan); sg = 1.4826 * np.nanmedian(np.abs(res - np.nanmedian(res, axis=1)[:, None]), axis=1)
    sA = sg / np.sqrt(np.maximum(den, 1e-12)); bad = n < 0.7 * g.sum()
    A[bad] = np.nan
    return A, A / sA


if __name__ == "__main__":
    ap_ = argparse.ArgumentParser(); ap_.add_argument("--name", default="c46793"); a = ap_.parse_args(); name = a.name
    T = RULES["targets"][name]; Sr = Series(name, 1); c = pd.read_csv(os.path.join(RES, "vet_list_cand.csv")); e = c[(c.det == T["det"]) & (c.date == T["date"]) & (c.sid == T["sid"])].iloc[0]
    ti = np.arange(Sr.n, dtype=float); shape = pspl_excess(ti, e.i0, e.tE, e.u0) / (pspl_A(e.u0) - 1); t0 = float(np.interp(e.i0, ti, Sr.t)); fwhm = float(2 * e.hwhm * DT_H)
    inev = np.abs(Sr.t - t0) <= fwhm / 2; J = dict(name=name, det=Sr.det, t0_h=t0, fwhm_h=fwhm, n_in_event=int(inev.sum()))
    # ---------------- per-exposure quantities
    yy, xx = np.mgrid[0:Sr.S, 0:Sr.S]; P = pd.DataFrame(dict(exp=Sr.exp, t_h=Sr.t, mjd=Sr.mjd, in_event=inev, ok=Sr.ok))
    jf = np.full(Sr.n, np.nan); jf_wide = np.full(Sr.n, np.nan); sky = np.full(Sr.n, np.nan); anybad = np.zeros(Sr.n, bool)
    for i in range(Sr.n):
        rr = np.hypot(xx - Sr.tx[i], yy - Sr.ty[i]); core = rr <= 2.5
        jf[i] = ((Sr.dq[i][core] >> 2) & 1).mean(); jf_wide[i] = ((Sr.dq[i] >> 2) & 1).mean(); anybad[i] = ((Sr.dq[i][core] & BADDQ) > 0).any()
        sky[i] = np.nanmedian(Sr.data[i][(rr > 8)])
    X_det = Sr.tx + Sr.x0; Y_det = Sr.ty + Sr.y0; inf = Sr.inf
    P = P.assign(jump_frac_core=jf, jump_frac_cutout=jf_wide, bad_pixel_in_core=anybad, sky_dn_s=sky, cat_bkg=np.array(Sr.set["bkg"][Sr.row], "f8"), common_mode=Sr.cm, x_det=X_det, y_det=Y_det,
                 shift_x=inf.sx.values, shift_y=inf.sy.values, axx=inf.axx.values, ayy=inf.ayy.values, axy=inf.axy.values, image_flags=np.array(Sr.set["iflag"][Sr.row]), psf_flags=np.array(Sr.set["pflag"][Sr.row]))
    # pointing jitter proxy: deviation of the frame shift from the same dither step in the neighbouring cycles
    for k in ("shift_x", "shift_y"):
        v = P[k].values; d = np.full(Sr.n, np.nan); d[12:-12] = v[12:-12] - 0.5 * (v[:-24] + v[24:]); P[k + "_dev_vs_cycle"] = d
    # PSF width of the brightest usable star per exposure
    stamp = Sr.bright_stamp(exclude_xy=[(0, 0)])
    if stamp is not None:
        h = stamp["half"]; gy, gx = np.mgrid[-h:h + 1, -h:h + 1]; r2 = gx ** 2 + gy ** 2
        P["psf_core_fraction"] = [float(z[r2 <= 1].sum()) for z in stamp["stamps"]]; J["psf_star"] = dict(sid=stamp["sid"], mag=stamp["mag"])
    P.to_csv(os.path.join(FU, f"instr_{name}_perexposure.csv"), index=False)
    nin = int(inev.sum()); checks = {}
    for k in ("jump_frac_core", "jump_frac_cutout", "sky_dn_s", "cat_bkg", "common_mode", "shift_x_dev_vs_cycle", "shift_y_dev_vs_cycle", "axx", "ayy", "axy", "psf_core_fraction"):
        if k not in P: continue
        v = P[k].values.astype(float); g = P.ok.values & np.isfinite(v); vi = v[g & inev]; vo = v[g & ~inev]
        if len(vi) < 3: continue
        run = pd.Series(np.where(g & ~inev, v, np.nan)).rolling(nin, center=True, min_periods=nin // 2).mean().dropna().values
        se = np.hypot(np.std(vi, ddof=1) / np.sqrt(len(vi)), np.std(vo, ddof=1) / np.sqrt(len(vo))); z = (vi.mean() - vo.mean()) / se if se > 0 else 0.0
        p5, p95 = np.percentile(run, [5, 95]); checks[k] = dict(in_event_mean=float(vi.mean()), out_of_event_mean=float(vo.mean()), z=float(z), running_mean_p5=float(p5), running_mean_p95=float(p95),
                                                                flagged=bool(abs(z) > 3 and not (p5 <= vi.mean() <= p95)))
    J["per_exposure_checks"] = checks
    J["flags_in_event"] = dict(exposures_marked_bad_by_search=int((~P.ok & inev).sum()), bad_pixel_in_core=int((anybad & inev).sum()), image_flags_nonzero=int(((P.image_flags != 0) & inev).sum()), psf_flags_nonzero=int(((P.psf_flags != 0) & inev).sum()),
                               image_flags_nonzero_out=float((P.image_flags[~inev] != 0).mean()), psf_flags_nonzero_out=float((P.psf_flags[~inev] != 0).mean()))
    J["detector_position"] = dict(x_median=float(np.median(X_det)), y_median=float(np.median(Y_det)), x_range=[float(X_det.min()), float(X_det.max())], y_range=[float(Y_det.min()), float(Y_det.max())],
                                  distinct_integer_pixels_in_event=int(len(set(zip(np.round(X_det[inev]).astype(int), np.round(Y_det[inev]).astype(int))))),
                                  distinct_integer_pixels_all=int(len(set(zip(np.round(X_det).astype(int), np.round(Y_det).astype(int))))))
    v = pd.read_csv(os.path.join(WORK, "vet", "vet_summary_cand.csv")); v = v[(v.det == T["det"]) & (v.sid == T["sid"])]
    if len(v): J["dither_phase_uniformity_from_step_7"] = {k: (float(v[k].iloc[0]) if k in v else None) for k in ("phase_n", "phase_amp_min", "phase_amp_max", "phase_chi2")}
    # ---------------- headers (guide star, antenna moves) for in-event exposures and a matched out-of-event sample
    idx_in = np.where(inev)[0]; idx_out = np.where(~inev)[0]            # every exposure of the night
    with ThreadPoolExecutor(6) as ex: Hd = pd.DataFrame(list(ex.map(lambda i: header_fields(Sr.exp[i], Sr.det), list(idx_in) + list(idx_out))))
    Hd["in_event"] = [True] * len(idx_in) + [False] * len(idx_out); Hd.to_csv(os.path.join(FU, f"instr_{name}_headers.csv"), index=False)
    hsum = dict(n_headers_read=int((Hd.header == "ok").sum()), n_failed=int((Hd.header != "ok").sum()))
    for k in [c_ for c_ in Hd.columns if c_ not in ("exp", "header", "in_event")]:
        vi = Hd[Hd.in_event][k].astype(str).value_counts().to_dict(); vo = Hd[~Hd.in_event][k].astype(str).value_counts().to_dict()
        if len(vi) <= 3 and len(vo) <= 3: hsum[k] = dict(in_event=vi, out_of_event=vo)
        else: hsum[k] = dict(in_event_n_distinct=len(vi), out_of_event_n_distinct=len(vo), values_shared=bool(set(vi) & set(vo)))
    # guide star identity versus the event: number of exposures per guide star and the event amplitude from each subset
    if "gs_guide_star_id" in Hd:
        gid = pd.Series(Hd.gs_guide_star_id.values, index=np.r_[idx_in, idx_out]).sort_index().values
        Ft = np.array(Sr.set["psf"][Sr.row], "f8") / Sr.cm; rel = Ft / np.nanmedian(Ft[~inev]) - 1; gs = {}
        for g_ in pd.unique(gid):
            m = (gid == g_) & np.isfinite(rel) & Sr.ok & (np.abs(Sr.t - t0) < 3)
            den = (shape[m] ** 2).sum(); sg_ = rsd(rel[(gid == g_) & ~inev & Sr.ok])
            gs[str(g_)] = dict(n_exposures=int((gid == g_).sum()), n_in_event=int(((gid == g_) & inev).sum()), event_amplitude=float((shape[m] * rel[m]).sum() / den) if den > 0.5 else None,
                               event_amplitude_err=float(sg_ / np.sqrt(den)) if den > 0.5 and np.isfinite(sg_) else None)
        hsum["by_guide_star"] = gs
    J["headers"] = hsum
    # ---------------- neighbours within 5 arcsec, stars on the same pixels on date A, bright stars of the detector
    S1 = load_set(Sr.det, 1, names=("psf",)); ref = S1["ref"]; cm = Sr.cm; t = Sr.t
    def amps(rows, S, cm_, t_, t0_, shape_):
        Fm = np.array([np.array(S["psf"][r], "f8") for r in rows]) / cm_[None, :]; R = Fm / np.nanmedian(Fm, axis=1)[:, None] - 1
        return event_amp(R, t_, t0_, shape_)
    stp = pd.read_parquet(os.path.join(SEARCH, f"{Sr.det}_d1_stars.parquet")).set_index("sid")
    d = np.hypot(ref.x_psf.values - Sr.xref, ref.y_psf.values - Sr.yref) * PIX; near = np.where(d <= 5.0)[0]
    A, sn = amps(near, S1, cm, t, t0, shape)
    N = pd.DataFrame(dict(sid=ref.sid.values[near], sep_arcsec=d[near], mag=[float(stp.mag.get(s, np.nan)) for s in ref.sid.values[near]], event_amp=A, event_snr=sn)).sort_values("sep_arcsec")
    N["flagged"] = (N.event_snr.abs() >= 5) & (N.sep_arcsec > 0.05); N.to_csv(os.path.join(FU, f"instr_{name}_neighbours.csv"), index=False)
    J["neighbours_within_5_arcsec"] = dict(n=int(len(N) - 1), n_flagged=int(N.flagged.sum()), target_snr=float(N.event_snr.iloc[0]), max_abs_snr_other=float(N.event_snr.iloc[1:].abs().max()),
                                           flagged=N[N.flagged][["sid", "sep_arcsec", "mag", "event_amp", "event_snr"]].round(4).to_dict("records"),
                                           nearest=N.iloc[1:6][["sid", "sep_arcsec", "mag", "event_amp", "event_snr"]].round(4).to_dict("records"))
    # all stars of the detector: bright ones by the declared rule, plus the rank of the target among all
    rows_all = np.arange(len(ref)); As = []; Sn = []
    for k in range(0, len(rows_all), 4000):
        A_, s_ = amps(rows_all[k:k + 4000], S1, cm, t, t0, shape); As.append(A_); Sn.append(s_)
    As = np.concatenate(As); Sn = np.concatenate(Sn); mags = np.array([float(stp.mag.get(s, np.nan)) for s in ref.sid.values])
    Dd = pd.DataFrame(dict(sid=ref.sid.values, x=ref.x_psf.values, y=ref.y_psf.values, mag=mags, event_amp=As, event_snr=Sn, sep_arcsec=d)); Dd.to_parquet(os.path.join(FU, f"instr_{name}_detector.parquet"))
    br = Dd[(Dd.mag < 19) & np.isfinite(Dd.event_snr)]; fl = br[br.event_snr.abs() >= 5]
    q = Dd[np.isfinite(Dd.event_snr) & np.isfinite(Dd.mag)]
    J["detector_stars"] = dict(n_bright=int(len(br)), n_bright_flagged=int(len(fl)), bright_flagged_fraction=float(len(fl) / max(len(br), 1)), bright_median_amp=float(br.event_amp.median()), bright_snr_rsd=float(rsd(br.event_snr)),
                               bright_flagged_nearest_arcsec=float(fl.sep_arcsec.min()) if len(fl) else None, n_all=int(len(q)), n_all_snr_ge_target=int((q.event_snr >= float(N.event_snr.iloc[0])).sum()),
                               n_all_snr_ge_10_and_amp_ge_5pct=int(((q.event_snr >= 10) & (q.event_amp >= 0.05)).sum()), all_median_snr=float(q.event_snr.median()), all_snr_rsd=float(rsd(q.event_snr)),
                               note="a detector-wide artefact at the event time would give many stars with the event profile; the common-mode term removed by the search is checked separately (common_mode)")
    # stars that occupy the target's date-B detector pixels on date A
    try:
        S0 = load_set(Sr.det, 0, names=("psf",)); r0 = S0["ref"]; ep0 = pd.read_csv(os.path.join(SEARCH, f"{Sr.det}_d0_epochs.csv")); cm0 = 1 + ep0.cm.values
        dd = np.hypot(r0.x_psf.values - np.median(X_det), r0.y_psf.values - np.median(Y_det)); k0 = np.where(dd <= 8)[0]
        st0 = pd.read_parquet(os.path.join(SEARCH, f"{Sr.det}_d0_stars.parquet")).set_index("sid"); rows = []
        for r in k0:
            F = np.array(S0["psf"][r], "f8") / cm0; rel = F / np.nanmedian(F) - 1; sid = int(r0.sid.values[r])
            rows.append(dict(sid=sid, offset_pix=float(dd[r]), mag=float(st0.mag.get(sid, np.nan)), rsd=float(rsd(rel)), S_pos=float(st0.S_pos.get(sid, np.nan)), S_neg=float(st0.S_neg.get(sid, np.nan))))
        J["date_A_stars_on_the_same_pixels"] = rows
    except Exception as ex_:
        J["date_A_stars_on_the_same_pixels"] = "FAILED " + repr(ex_)[:100]
    # bright stars that could produce ghosts / persistence / spikes
    b = stp.reset_index(); b["sep"] = np.hypot(b.x - Sr.xref, b.y - Sr.yref) * PIX
    J["bright_stars_nearby"] = b[(b.mag < 16.5) & (b.sep < 60)].sort_values("sep")[["sid", "mag", "sep", "sat_frac"]].round(3).head(12).to_dict("records")
    J["brightest_within_10_arcsec"] = b[b.sep < 10].sort_values("mag")[["sid", "mag", "sep"]].round(3).head(3).to_dict("records")
    json.dump(J, open(os.path.join(FU, f"instr_{name}.json"), "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print(json.dumps(J, indent=None, default=lambda o: o.item() if hasattr(o, "item") else str(o))[:6000])
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    ks = [k for k in ("jump_frac_core", "sky_dn_s", "common_mode", "shift_x_dev_vs_cycle", "shift_y_dev_vs_cycle", "psf_core_fraction", "x_det", "y_det") if k in P]
    fig, axs = plt.subplots(len(ks), 1, figsize=(10, 1.6 * len(ks)), sharex=True)
    for ax, k in zip(axs, ks):
        ax.plot(P.t_h, P[k], ".", ms=2, color="0.3"); ax.axvspan(t0 - fwhm / 2, t0 + fwhm / 2, color="C1", alpha=0.3); ax.set_ylabel(k, fontsize=7)
    axs[-1].set_xlabel("hours since first exposure"); fig.suptitle(f"{name}: per-exposure instrument quantities, event window shaded"); fig.tight_layout(); fig.savefig(os.path.join(FU, f"instr_{name}.png"), dpi=110); plt.close(fig)
