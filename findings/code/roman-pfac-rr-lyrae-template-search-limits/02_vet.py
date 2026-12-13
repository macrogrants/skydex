"""Vetting of RR-template screen passers (RULES sec.5/6).
Catalogue-level vetting for every screen_pass / pass_nocolour star.
Scramble100 + L2 pixel + latent ONLY for stars passing all catalogue-level
items (RULES sec.5.9: pixel spot-checks needed only then).
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys
import numpy as np, pandas as pd, requests
sys.path.insert(0, "./code/muse_rrpfsc"); import calio

ROOT = "."; SRC = f"{ROOT}/work/muse_deepvar/results"; OUT = f"{ROOT}/work/muse_rrpfsc/results"
SCR = f"{ROOT}/work/muse_rrpfsc/scratch_vet"; os.makedirs(SCR, exist_ok=True)
UA = {"User-Agent": "rrpfsc-search/1.0"}
log = []
def say(s): print(s, flush=True); log.append(str(s))

real = pd.read_csv(f"{OUT}/screen_real.csv")
say(f"real n={len(real)} screen_pass={int(real.screen_pass.sum())} pass_nocolour={int(real.pass_nocolour.sum())}")
for c in ("scramble", "inverted"):
    try:
        d = pd.read_csv(f"{OUT}/screen_{c}.csv")
        say(f"{c}: pass={int(d.screen_pass.sum())} nocolour={int(d.pass_nocolour.sum())} "
            f"max_a={d.a.max():.3f} max_snr_any_ab={d.ab_any_snr.max():.1f} max_snr_any_c={d.c_any_snr.max():.1f}")
    except Exception as e:
        say(f"{c} unreadable {e!r}")
diag = real[real.snr.notna()]
say(f"real with screen template (a>=class cut): {len(diag)}; "
    f"ab a>=0.12 snr>=12: {int(((real.ab_a>=0.12)&(real.ab_snr>=12)).sum())}; "
    f"c a>=0.08 snr>=12: {int(((real.c_a>=0.08)&(real.c_snr>=12)).sum())}")
ls = pd.read_csv(f"{SRC}/ls_all.csv").set_index("rid")
ls_rr = ls[(ls.P_best >= 0.2) & (ls.P_best <= 1.0)]
say(f"deepvar sine screen in P0.2-1.0d: {int(ls_rr.screen_pass.sum())} pass of {len(ls_rr)}; "
    f"amp>=0.15: {int((ls_rr.amp>=0.15).sum())}")

lc = pd.read_parquet(f"{SRC}/lightcurves.parquet")
off = pd.read_csv(f"{SRC}/ensemble_offsets.csv")
corr = {(r.date, r.filt): (r.offset if abs(r.offset) >= 0.02 else 0.0) for r in off.itertuples()}
lc["c"] = [corr.get((d, f), 0.0) for d, f in zip(lc.date.values, lc.filt.values)]
lc["fluxc"] = lc.flux.values/(1+lc.c.values); lc["errc"] = lc.err.values/(1+lc.c.values)
med = lc.groupby(["rid", "filt"], observed=True)["fluxc"].transform("median"); lc["medf"] = med.values
lc["y"] = lc.fluxc.values/med.values - 1.0; lc["dy"] = lc.errc.values/med.values
jit = pd.read_csv(f"{SRC}/jitter.csv").set_index("filt")["jitter"].to_dict()
lc["dyt"] = np.sqrt(lc.dy.values**2 + np.array([jit[x] for x in lc.filt.values])**2)
groups = dict(tuple(lc.groupby("rid", observed=True)))
TMIN = float(lc.mjd.min()); TMAX = float(lc.mjd.max()); TSPAN = TMAX-TMIN; TREF = TMIN

_u = np.linspace(0, 1, 10000, endpoint=False)
_s = np.sin(2*np.pi*_u) + 0.20*np.sin(4*np.pi*_u - 0.7)
C_MEAN = float(_s.mean()); C_HALF = float((_s.max()-_s.min())/2)
def template_h(u, kind):
    if kind == "ab":
        return np.where(u < 0.18, -1.0 + (2.0/0.18)*u, 1.0 - (2.0/0.82)*(u-0.18))
    if kind == "c":
        return (np.sin(2*np.pi*u) + 0.20*np.sin(4*np.pi*u - 0.7) - C_MEAN)/C_HALF
    raise ValueError(kind)
TAB = {k: template_h((np.arange(2048)+0.5)/2048.0, k) for k in ("ab", "c")}
TMAXPHASE = {}
for k in ("ab", "c"):
    _uu = np.linspace(0, 1, 10000, endpoint=False)
    TMAXPHASE[k] = float(_uu[int(np.argmax(template_h(_uu, k)))])
say(f"template max phases: {TMAXPHASE}")

def fit_fixed(t, y, dy, h, mask=None):
    if mask is None: mask = np.ones(len(t), bool)
    w = 1.0/np.maximum(dy[mask], 1e-12)**2; hh = h[mask]; yy = y[mask]
    S0 = w.sum(); S1 = float(w@hh); S2 = float(w@(hh*hh)); Sy = float(w@yy); Shy = float(w@(hh*yy))
    det = S0*S2 - S1*S1
    if det <= 0 or S0 <= 0: return np.nan, np.nan, np.nan
    a = (S0*Shy - S1*Sy)/det; c = (Sy - a*S1)/S0
    return float(a), float(c), float(a/np.sqrt(S0/det))

# --- scramble100 full search (copied grid from 01_rr.py) ---
DF = 1.0/(10*TSPAN)
FREQ = {"ab": np.arange(1/1.0, 1/0.35 + 0.5*DF, DF), "c": np.arange(1/0.55, 1/0.20 + 0.5*DF, DF)}
AMIN = {"ab": 0.12, "c": 0.08}; SHIFTS = np.arange(20)/20.0
def best_screen_snr(t, y, dy, kind):
    w = 1.0/np.maximum(dy, 1e-12)**2; wy = w*y; S0 = float(w.sum()); Sy = float(wy.sum())
    tt = t - TREF; best = -np.inf
    freq = FREQ[kind]
    for i0 in range(0, len(freq), 128):
        fb = freq[i0:i0+128]
        phi0 = (tt[None, :]*fb[:, None]) % 1.0
        for sh in SHIFTS:
            h = TAB[kind][(((phi0+sh)*2048).astype(np.int32)) % 2048]
            S1 = h@w; S2 = np.einsum('ij,ij,j->i', h, h, w); Shy = h@wy
            det = S0*S2 - S1*S1; ok = det > 0
            if not ok.any(): continue
            with np.errstate(divide='ignore', invalid='ignore'):
                a = np.where(ok, (S0*Shy-S1*Sy)/np.where(ok, det, 1.0), -np.inf)
                snr = a/np.sqrt(np.where(ok, S0/np.where(ok, det, 1.0), np.inf))
            m = ok & (a >= AMIN[kind])
            if m.any(): best = max(best, float(np.max(np.where(m, snr, -np.inf))))
    return best

def aperture(exp, det, filt, x, y):
    key = f"roman/public/1084/L2/{exp}_wfi{int(det):02d}_{filt.lower()}_cal.asdf"
    arr, meta = calio.read_cal(key, names=("data", "dq"), nchunk=4)
    img = arr["data"].astype(np.float64)*meta["njy_per_pix"]
    xi, yi = int(round(x)), int(round(y)); r = 4
    box = img[yi-r:yi+r+1, xi-r:xi+r+1]; big = img[yi-12:yi+13, xi-12:xi+13]
    border = np.concatenate([big[:3].ravel(), big[-3:].ravel(), big[:, :3].ravel(), big[:, -3:].ravel()])
    bg = float(np.median(border))
    sub = np.clip(box-bg, 0, None); tot = float(sub.sum())
    yy, xx = np.mgrid[yi-r:yi+r+1, xi-r:xi+r+1]
    cx = float((sub*xx).sum()/tot) if tot > 0 else np.nan; cy = float((sub*yy).sum()/tot) if tot > 0 else np.nan
    return float(np.sum(box-bg)), cx, cy

try:
    etab = pd.read_csv(f"{ROOT}/data/index/exposures_1084.csv").sort_values("mjd_mid").reset_index(drop=True)
    etab["k"] = np.arange(len(etab))
except Exception as e:
    etab = None; say(f"exposures_1084 unreadable {e!r}")
def latent_est(exp, det, x, y):
    rows = []
    if etab is None: return [dict(status="NOT_CHECKED exposures unreadable")]
    m = etab[etab.exp == exp]
    if not len(m): return [dict(status="NOT_CHECKED exp not in 445 index")]
    k = int(m.k.iloc[0])
    for back in (1, 2):
        if k-back < 0: continue
        p = etab.iloc[k-back]; pexp = str(p.exp); pfilt = str(p.filt).lower()
        dest = f"{SCR}/{pexp}_wfi{int(det):02d}_{pfilt}_cat.parquet"
        url = f"https://stpubdata.s3.amazonaws.com/roman/public/1084/L4/{pexp}_wfi{int(det):02d}_{pfilt}_cat.parquet"
        try:
            r = requests.get(url, headers=UA, timeout=300); r.raise_for_status(); open(dest, "wb").write(r.content)
            c = pd.read_parquet(dest); c = c[c.det == det] if "det" in c else c
            xc = "x_psf" if "x_psf" in c else "x_centroid"; yc = "y_psf" if "y_psf" in c else "y_centroid"
            d = np.hypot(c[xc].values-x, c[yc].values-y)
            fl = c["psf_flux"].values if "psf_flux" in c else c["kron_flux"].values
            b6 = float(np.max(fl[d < 6])) if (d < 6).any() else np.nan
            rows.append(dict(prev_exp=pexp, prev_filt=pfilt, back=back, brightest_flux_6px=b6, status="ok"))
        except Exception as e:
            rows.append(dict(prev_exp=pexp, prev_filt=pfilt, back=back, brightest_flux_6px=np.nan, status=f"FAILED {type(e).__name__}"))
        finally:
            if os.path.exists(dest): os.remove(dest)
    return rows

KNOWN_BAD = {18560, 29749, 61772, 67268, 72628, 84162, 99675, 126949, 134116, 819559, 924680, 78397, 202038}
targets = real[(real.screen_pass == 1) | (real.pass_nocolour == 1)].copy()
say(f"vet targets (screen or nocolour pass): {len(targets)}")
rng = np.random.default_rng(20261212)
vet_rows, pix_rows, lat_rows = [], [], []
for r in targets.itertuples():
    rid = int(r.rid); g = groups[rid]
    t = g.mjd.values; y = g.y.values; dy = g.dyt.values; dates = g.date.values; filts = g.filt.values
    kind = str(r.kind); P = float(r.P); a_pool = float(r.a); shift = float(r.shift)
    phi = ((t-TREF)/P + shift) % 1.0; h = template_h(phi, kind)
    # binned shape
    bin_id = np.minimum((phi*10).astype(int), 9)
    bm_y, bm_h, bm_n, bm_id = [], [], [], []
    for b in range(10):
        m = bin_id == b
        if m.sum() >= 3:
            bm_y.append(float(np.median(y[m]))); bm_h.append(float(np.mean(h[m]))); bm_n.append(int(m.sum())); bm_id.append(b)
    if len(bm_y) >= 4 and np.std(bm_h) > 0:
        corr_bin = float(np.corrcoef(bm_y, bm_h)[0, 1])
        obs_max_b = bm_id[int(np.argmax(bm_y))]; obs_max_phase = (obs_max_b+0.5)/10.0
        dph_max = abs(((obs_max_phase - TMAXPHASE[kind] + 0.5) % 1.0) - 0.5)
    else:
        corr_bin = np.nan; dph_max = np.nan; obs_max_b = -1
    # per-filter
    filt_good = 0; filt_detail = []
    for f in np.unique(filts):
        m = filts == f
        if m.sum() >= 12:
            af, cf, _ = fit_fixed(t, y, dy, h, m)
            filt_detail.append(f"{f}:{af:.3f}(n{int(m.sum())})")
            if np.isfinite(af) and af > 0 and a_pool > 0 and 0.3 <= af/a_pool <= 3.0: filt_good += 1
    # split half by date parity
    udates = sorted(np.unique(dates).tolist())
    parity = {d: i % 2 for i, d in enumerate(udates)}
    par = np.array([parity[d] for d in dates])
    a0, _, _ = fit_fixed(t, y, dy, h, par == 0); a1, _, _ = fit_fixed(t, y, dy, h, par == 1)
    split_ok = int(np.isfinite(a0) and np.isfinite(a1) and a0 >= 0.5*a_pool and a1 >= 0.5*a_pool)
    # leave-one-date-out
    loo_min_ratio = np.inf
    for d in udates:
        aa, _, _ = fit_fixed(t, y, dy, h, dates != d)
        if np.isfinite(aa) and a_pool > 0: loo_min_ratio = min(loo_min_ratio, aa/a_pool)
    # drop most deviant cell
    w = 1.0/np.maximum(dy, 1e-12)**2
    _, c_pool, _ = fit_fixed(t, y, dy, h)
    contrib = w*h*(y-c_pool)
    cells = {}
    for i in range(len(t)):
        key = (dates[i], filts[i]); cells[key] = cells.get(key, 0.0) + float(contrib[i])
    worst_cell = max(cells, key=lambda kk: abs(cells[kk]))
    m_drop = ~np.array([(dates[i], filts[i]) == worst_cell for i in range(len(t))])
    a_drop, _, _ = fit_fixed(t, y, dy, h, m_drop)
    drop_ratio = a_drop/a_pool if a_pool > 0 else np.nan
    # aperture consistency
    aper_ratio = g.aper02.values/np.where(g.flux.values != 0, g.flux.values, np.nan)
    mb = h > 0.5; mf = h < -0.5
    aper_ok = 0; aper_detail = ""
    if mb.sum() >= 3 and mf.sum() >= 3:
        rb = np.nanmedian(aper_ratio[mb]); rf = np.nanmedian(aper_ratio[mf])
        aper_detail = f"pooled bright/faint={rb/rf:.3f}"
        aper_ok = int(np.isfinite(rb/rf) and 0.75 <= rb/rf <= 1.25)
    # deepvar sine comparison
    if rid in ls.index:
        dl = ls.loc[rid]; dv_P = float(dl.P_best); dv_pow = float(dl.power); dv_amp = float(dl.amp); dv_pass = int(dl.screen_pass)
    else:
        dv_P = dv_pow = dv_amp = np.nan; dv_pass = -1
    known_bad = int(rid in KNOWN_BAD)
    reasons = []
    if not int(r.colour_pass): reasons.append("colour_fail")
    if not (np.isfinite(corr_bin) and corr_bin >= 0.70): reasons.append("binned_shape_fail")
    if not (np.isfinite(dph_max) and dph_max <= 0.35): reasons.append("max_phase_fail")
    if filt_good < 2: reasons.append("perfilter_fail")
    if not split_ok: reasons.append("split_half_fail")
    if not (np.isfinite(loo_min_ratio) and loo_min_ratio >= 0.70): reasons.append("loo_date_fail")
    if not (np.isfinite(drop_ratio) and drop_ratio >= 0.60 and a_drop >= 0.8*AMIN[kind]): reasons.append("drop_cell_fail")
    if not aper_ok: reasons.append("aper_fail")
    if known_bad: reasons.append("known_bad_documented")
    cat_ok = int(len(reasons) == 0 and int(r.screen_pass) == 1)
    say(f"rid {rid} kind={kind} P={P:.5f} a={a_pool:.3f} snr={float(r.snr):.1f} colour={int(r.colour_pass)} "
        f"corr_bin={corr_bin:.2f} dph_max={dph_max:.2f} filt_good={filt_good}[{';'.join(filt_detail)}] split=({a0:.3f},{a1:.3f}) "
        f"loo_min={loo_min_ratio:.2f} dropcell={a_drop:.3f}({drop_ratio:.2f}, cell {worst_cell}) aper={aper_detail} ok={aper_ok} "
        f"deepvar_sine P={dv_P:.4f} pow={dv_pow:.3f} amp={dv_amp:.3f} pass={dv_pass} known_bad={known_bad} cat_ok={cat_ok} reasons={';'.join(reasons)}")
    # scramble100 + pixel + latent only if catalogue vet passes
    p_scr = np.nan; scr_max = np.nan; nscr_ge = -1; pix_ok = np.nan; pix_note = "not_triggered"; lat_note = "not_triggered"; lat_fail = -1; cent_off = np.nan; frac_pix = np.nan; exp_frac = np.nan
    if cat_ok:
        nscr_ge = 0; scr_max = -np.inf
        for s in range(100):
            ys = y.copy()
            for fl in np.unique(filts):
                mm = filts == fl; ys[mm] = rng.permutation(ys[mm])
            v = best_screen_snr(t, ys, dy, kind); scr_max = max(scr_max, v); nscr_ge += int(v >= float(r.snr))
        p_scr = (1+nscr_ge)/101.0
        say(f"  scramble100 rid {rid}: max={scr_max:.1f} nge={nscr_ge} p={p_scr:.4f}")
        if nscr_ge > 0: reasons.append("scramble100_fail")
        try:
            gg = g.copy(); gg["h"] = h
            gp = gg[gg.h > 0.7].sort_values("y", ascending=False); chosen = []
            for _, rr in gp.iterrows():
                if any(rr.date == c.date for c in chosen): continue
                chosen.append(rr)
                if len(chosen) >= 2: break
            filt0 = str(chosen[0].filt)
            gm = gg[(gg.h < -0.7) & (gg.filt == filt0)].sort_values("y")
            chosen_min = list(gm.head(2).itertuples())
            aper = {}; cents = {}
            for lab, rr in ([("peak", c) for c in chosen] + [("min", c) for c in chosen_min]):
                ap, cx, cy = aperture(str(rr.exp), int(rr.det), str(rr.filt), float(rr.x_psf), float(rr.y_psf))
                aper.setdefault(lab, []).append(ap); cents.setdefault(lab, []).append((cx, cy))
                pix_rows.append(dict(rid=rid, phase=lab, exp=str(rr.exp), date=str(rr.date), filt=str(rr.filt), det=int(rr.det),
                                     mjd=float(rr.mjd), h=float(rr.h), y=float(rr.y), aper_nJy=ap, cx=cx, cy=cy))
            if aper.get("peak") and aper.get("min"):
                frac_pix = float(np.median(aper["peak"])/np.median(aper["min"]) - 1.0)
                # catalogue expected: (c+a*h_peak)/(c+a*h_min) - 1 using chosen medians
                hp = np.median([float(c.h) for c in chosen]); hm = np.median([float(c.h) for c in chosen_min])
                exp_frac = float((c_pool + a_pool*hp)/(c_pool + a_pool*hm) - 1.0)
                pc = np.median(np.array(cents["peak"]), axis=0); mc = np.median(np.array(cents["min"]), axis=0)
                cent_off = float(np.hypot(pc[0]-mc[0], pc[1]-mc[1])*0.11)
                within = abs(frac_pix-exp_frac) <= 0.5*abs(exp_frac) if exp_frac != 0 else False
                pix_ok = int((frac_pix > 0) and within and cent_off < 0.3 and all(v > 0 for v in aper["peak"]))
                pix_note = f"pixel frac={frac_pix:.3f} expected={exp_frac:.3f} within50={within} cent_off={cent_off:.3f} peak={aper['peak']} min={aper['min']}"
                say(f"  pixel rid {rid}: {pix_note} pass={pix_ok}")
                if pix_ok != 1: reasons.append("pixel_fail")
        except Exception as e:
            pix_note = f"PIXEL FAILED {type(e).__name__}: {e}"; reasons.append("pixel_failed")
            say(f"  pixel rid {rid}: {pix_note}")
        try:
            lat_fail = 0; lat_maxfrac = np.nan
            idx = np.argsort(-np.abs(y - c_pool))[:8]
            for i in idx:
                rr = g.iloc[i]; dev = abs(float(rr.fluxc) - float(rr.medf))
                for lo in latent_est(str(rr.exp), int(rr.det), float(rr.x_psf), float(rr.y_psf)):
                    lo.update(rid=rid, exp=str(rr.exp), date=str(rr.date), filt=str(rr.filt), mjd=float(rr.mjd), y=float(y[i]), dev_nJy=dev)
                    lat_rows.append(lo)
                    if lo.get("status") == "ok" and np.isfinite(lo.get("brightest_flux_6px", np.nan)):
                        coef = 1.2e-4 if lo["back"] == 1 else 1.2e-4*0.19
                        est = coef*float(lo["brightest_flux_6px"]); lo["latent_est_nJy"] = est
                        lo["latent_frac_of_dev"] = est/dev if dev > 0 else np.nan
                        if dev > 0:
                            lat_maxfrac = est/dev if not np.isfinite(lat_maxfrac) else max(lat_maxfrac, est/dev)
                            if est >= 0.20*dev: lat_fail += 1
            lat_note = f"latent_fail_points={lat_fail} max_frac={lat_maxfrac}"
            if lat_fail > 0: reasons.append("latent_fail")
        except Exception as e:
            lat_note = f"LATENT FAILED {type(e).__name__}: {e}"; reasons.append("latent_failed")
        say(f"  latent rid {rid}: {lat_note}")
    claim = int(cat_ok and nscr_ge == 0 and pix_ok == 1 and lat_fail == 0 and not known_bad)
    vet_rows.append(dict(rid=rid, ra=float(r.ra), dec=float(r.dec), kind=kind, P=P, a=a_pool, snr=float(r.snr),
                         colour_pass=int(r.colour_pass), screen_pass=int(r.screen_pass), pass_nocolour=int(r.pass_nocolour),
                         c087_158=float(r.c087_158), c129_158=float(r.c129_158), c158_184=float(r.c158_184),
                         corr_bin=corr_bin, dph_max=dph_max, obs_max_bin=obs_max_b, filt_good=filt_good,
                         filt_detail=";".join(filt_detail), split_a0=a0, split_a1=a1, split_ok=split_ok,
                         loo_min_ratio=float(loo_min_ratio), dropcell_a=float(a_drop), dropcell_ratio=float(drop_ratio),
                         worst_cell=f"{worst_cell[0]}/{worst_cell[1]}", aper_ok=aper_ok, aper_detail=aper_detail,
                         deepvar_P=dv_P, deepvar_power=dv_pow, deepvar_amp=dv_amp, deepvar_screen_pass=dv_pass,
                         known_bad=known_bad, cat_ok=cat_ok, p_scramble100=p_scr, scramble100_maxsnr=float(scr_max) if np.isfinite(scr_max) else np.nan,
                         nscr_ge=nscr_ge, pixel_pass=pix_ok, pixel_frac=frac_pix, pixel_expected=exp_frac, cent_off_arcsec=cent_off,
                         pixel_note=pix_note, latent_note=lat_note, latent_fail_points=lat_fail,
                         claim_ready=claim, fail_reasons=";".join(reasons)))
pd.DataFrame(vet_rows).to_csv(f"{OUT}/vet.csv", index=False)
pd.DataFrame(pix_rows).to_csv(f"{OUT}/vet_pixel.csv", index=False)
pd.DataFrame(lat_rows).to_csv(f"{OUT}/vet_latent.csv", index=False)
with open(f"{OUT}/vet_log.txt", "w") as f: f.write("\n".join(log)+"\n")
say(f"DONE vet targets={len(vet_rows)} claim_ready={sum(x['claim_ready'] for x in vet_rows)}")
