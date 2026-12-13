"""Vetting of frozen fade-screen passers (RULES sec.5/6): per-date/filter
evidence, cell-contradiction rule, LODO, scramble50, raw-flux rerun, pixel
whole-PSF dimming (L2 ranged reads via copied calio, nothing retained),
latent-predecessor numeric check. Hard-deduped rid 819559: catalogue-level
vetting only, no pixel/latent downloads (RULES sec.6 trigger).
Outputs: vet.csv, vet_perdate.csv, vet_perfilter.csv, vet_pixel.csv,
vet_latent.csv, vet_log.txt."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys
import numpy as np, pandas as pd, requests
sys.path.insert(0, "./code/muse_rcb")
import calio

ROOT = "."; SRC = f"{ROOT}/work/muse_deepvar/results"; OUT = f"{ROOT}/work/muse_rcb/results"
SCR = f"{ROOT}/work/muse_rcb/scratch_vet"; os.makedirs(SCR, exist_ok=True)
UA = {"User-Agent": "muse-rcb-search/1.0"}
log = []
def say(s): print(s, flush=True); log.append(str(s))

WILD = {(61772,"2026-10-07","f158"),(61772,"2026-10-14","f087"),(61772,"2026-12-06","f087"),
        (72628,"2026-10-10","f158"),(72628,"2026-10-14","f184"),(72628,"2026-10-29","f184"),
        (99675,"2026-10-14","f184"),(99675,"2026-10-29","f184"),(99675,"2026-11-06","f184"),
        (134116,"2026-10-07","f158"),(134116,"2026-10-10","f158")}
HARD_DEDUPE = {61772, 78397, 819559, 202038}

real = pd.read_csv(f"{OUT}/screen_real.csv")
passers = real[real.screen_pass == 1].copy()
say(f"screen passers real: {len(passers)} rids={passers.rid.tolist()}")
for c in ("scramble", "inverted"):
    d = pd.read_csv(f"{OUT}/screen_{c}.csv")
    say(f"{c}: pass={int(d.screen_pass.sum())} rawdeep_stars={int((d.n_deep_raw>0).sum())}")

lc = pd.read_parquet(f"{SRC}/lightcurves.parquet")
off = pd.read_csv(f"{SRC}/ensemble_offsets.csv")
corr = {(r.date, r.filt): (r.offset if abs(r.offset) >= 0.02 else 0.0) for r in off.itertuples()}
lc["c"] = [corr.get((d, f), 0.0) for d, f in zip(lc.date.values, lc.filt.values)]
lc["fluxc"] = lc.flux.values/(1+lc.c.values); lc["errc"] = lc.err.values/(1+lc.c.values)
med = lc.groupby(["rid", "filt"], observed=True)["fluxc"].transform("median")
lc["medf"] = med.values; lc["y"] = lc.fluxc.values/med.values - 1.0; lc["dy"] = lc.errc.values/med.values
jit = pd.read_csv(f"{SRC}/jitter.csv").set_index("filt")["jitter"].to_dict()
lc["dyt"] = np.sqrt(lc.dy.values**2 + np.array([jit[x] for x in lc.filt.values])**2)
medr = lc.groupby(["rid", "filt"], observed=True)["flux"].transform("median")
lc["y_raw"] = lc.flux.values/medr.values - 1.0
lc["dyt_raw"] = np.sqrt((lc.err.values/medr.values)**2 + np.array([jit[x] for x in lc.filt.values])**2)
lc["wildcell"] = [(int(r), str(d), str(f)) in WILD for r, d, f in zip(lc.rid.values, lc.date.values, lc.filt.values)]
groups = dict(tuple(lc.groupby("rid", observed=True)))

def screen_pass(y, dyt, dates, filts, wild):
    deep = (y <= -0.50) & (y/np.maximum(dyt, 1e-12) <= -8.0) & ~wild
    if not deep.any():
        return 0, deep
    dd, dc = np.unique(dates[deep], return_counts=True)
    ff = len(set(filts[deep].tolist()))
    return int(len(dd) >= 2 and deep.sum() >= 3 and dc.max()/deep.sum() <= 0.70 and ff >= 2), deep

try:
    etab = pd.read_csv(f"{ROOT}/data/index/exposures_1084.csv").sort_values("mjd_mid").reset_index(drop=True)
    etab["k"] = np.arange(len(etab))
except Exception as e:
    etab = None; say(f"exposures_1084.csv unreadable: {e!r}")

def aperture(exp, det, filt, x, y):
    key = f"roman/public/1084/L2/{exp}_wfi{int(det):02d}_{filt.lower()}_cal.asdf"
    arr, meta = calio.read_cal(key, names=("data", "dq"), nchunk=4)
    img = arr["data"].astype(np.float64) * meta["njy_per_pix"]
    xi, yi = int(round(x)), int(round(y)); r = 4
    box = img[yi-r:yi+r+1, xi-r:xi+r+1]; big = img[yi-12:yi+13, xi-12:xi+13]
    border = np.concatenate([big[:3].ravel(), big[-3:].ravel(), big[:, :3].ravel(), big[:, -3:].ravel()])
    bg = float(np.median(border))
    sub = np.clip(box-bg, 0, None); tot = float(sub.sum())
    yy, xx = np.mgrid[yi-r:yi+r+1, xi-r:xi+r+1]
    cx = float((sub*xx).sum()/tot) if tot > 0 else np.nan; cy = float((sub*yy).sum()/tot) if tot > 0 else np.nan
    return float(np.sum(box-bg)), cx, cy

def latent_est(exp, det, x, y):
    rows = []
    if etab is None: return [dict(status="NOT_CHECKED exposures table unreadable")]
    m = etab[etab.exp == exp]
    if not len(m): return [dict(status="NOT_CHECKED exp not in 445 index")]
    k = int(m.k.iloc[0])
    for back in (1, 2):
        if k-back < 0: continue
        p = etab.iloc[k-back]; pexp = str(p.exp); pfilt = str(p.filt).lower()
        dest = f"{SCR}/{pexp}_wfi{int(det):02d}_{pfilt}_cat.parquet"
        url = f"https://stpubdata.s3.amazonaws.com/roman/public/1084/L4/{pexp}_wfi{int(det):02d}_{pfilt}_cat.parquet"
        try:
            r = requests.get(url, headers=UA, timeout=300); r.raise_for_status()
            open(dest, "wb").write(r.content)
            c = pd.read_parquet(dest); c = c[c.det == det] if "det" in c else c
            xc = "x_psf" if "x_psf" in c else "x_centroid"; yc = "y_psf" if "y_psf" in c else "y_centroid"
            d = np.hypot(c[xc].values-x, c[yc].values-y)
            fl = c["psf_flux"].values if "psf_flux" in c else c["kron_flux"].values
            b6 = float(np.max(fl[d < 6])) if (d < 6).any() else np.nan
            rows.append(dict(prev_exp=pexp, prev_filt=pfilt, back=back, brightest_flux_6px=b6,
                             brightest_ab_6px=(31.4-2.5*np.log10(b6)) if np.isfinite(b6) and b6 > 0 else np.nan, status="ok"))
        except Exception as e:
            rows.append(dict(prev_exp=pexp, prev_filt=pfilt, back=back, brightest_flux_6px=np.nan,
                             brightest_ab_6px=np.nan, status=f"FAILED {type(e).__name__}"))
        finally:
            if os.path.exists(dest): os.remove(dest)
    return rows

rng = np.random.default_rng(20261212)
vet_rows, perdate_rows, perfilt_rows, pix_rows, lat_rows = [], [], [], [], []
for r in passers.itertuples():
    rid = int(r.rid); g = groups[rid].copy()
    dates = g.date.values.astype(str); filts = g.filt.values.astype(str); wild = g.wildcell.values
    y0 = g.y.values.copy(); dyt = g.dyt.values
    passed, deep = screen_pass(y0, dyt, dates, filts, wild)
    g["deep_post"] = deep
    # per-date + per-(date,filter) evidence; cell contradiction (RULES sec.4)
    contradicted = []
    for dte in sorted(set(dates.tolist())):
        gd = g[g.date.astype(str) == dte]
        gd_deep = gd[gd.deep_post]
        cell_flags = []
        filt_meds = {}
        for fl, gf in gd.groupby("filt", observed=True):
            filt_meds[str(fl)] = float(np.median(gf.y.values))
            perfilt_rows.append(dict(rid=rid, date=dte, filt=str(fl), n=int(len(gf)),
                                     n_deep=int(gf.deep_post.sum()), median_y=filt_meds[str(fl)],
                                     min_y=float(gf.y.min())))
        if len(gd_deep):
            deep_filts_d = set(gd_deep.filt.astype(str).tolist())
            # section 4: deep points in single filter, that filter cell median<=-0.5, other filter median>-0.15
            contra = False
            if len(deep_filts_d) == 1:
                fl0 = list(deep_filts_d)[0]
                others = [v for kk, v in filt_meds.items() if kk != fl0]
                if filt_meds.get(fl0, 0) <= -0.5 and others and max(others) > -0.15:
                    contra = True
            if contra: contradicted.append(dte)
            cell_flags.append("cell_contradicted" if contra else "")
        perdate_rows.append(dict(rid=rid, date=dte, n_tot=int(len(gd)), n_deep=int(gd_deep.shape[0]),
                                 median_y=float(np.median(gd.y.values)),
                                 min_y=float(gd.y.min()), deep_filts=";".join(sorted(set(gd_deep.filt.astype(str).tolist()))) if len(gd_deep) else "",
                                 cell_contradicted=int(dte in contradicted)))
    deep_dates = sorted(set(dates[deep].tolist()))
    n_uncontra_dates = len([d for d in deep_dates if d not in contradicted])
    # LODO: remove date with most deep points
    if deep.any():
        dd, dc = np.unique(dates[deep], return_counts=True)
        topd = dd[int(np.argmax(dc))]
        keep = deep & (dates != topd)
        lodo_n = int(keep.sum()); lodo_dates = int(len(set(dates[keep].tolist()))) if keep.any() else 0
    else:
        topd, lodo_n, lodo_dates = "", 0, 0
    lodo_pass = int(lodo_n >= 2 and lodo_dates >= 1)
    # scramble50
    nscr_pass = 0
    for s in range(50):
        ys = y0.copy()
        for fl in np.unique(filts):
            mm = filts == fl; ys[mm] = rng.permutation(ys[mm])
        sp, _ = screen_pass(ys, dyt, dates, filts, wild)
        nscr_pass += int(sp)
    p_scr = (1+nscr_pass)/51.0
    # raw-flux rerun
    raw_pass, _ = screen_pass(g.y_raw.values.copy(), g.dyt_raw.values, dates, filts, wild)
    # fade colour diagnostic: median y in deep points per filter (post-removal)
    fade_col = ";".join(f"{fl}:{float(np.median(y0[deep & (filts==fl)])):.3f}(n{int((deep & (filts==fl)).sum())})"
                        for fl in sorted(set(filts[deep].tolist()))) if deep.any() else ""
    say(f"rid {rid}: deep_dates={deep_dates} contradicted={contradicted} lodo_n={lodo_n} lodo_dates={lodo_dates} "
        f"scramble50_pass={nscr_pass} p={p_scr:.3f} raw_pass={raw_pass} fade_filt_median_y={fade_col}")
    # pixel + latent (skip downloads for hard-deduped, RULES sec.6)
    pix_ok = np.nan; pix_note = "not run (hard-deduped; predecessors' pixel verdict cited)"; frac_pix = np.nan; exp_frac = np.nan; cent_off = np.nan
    lat_fail = 0; lat_note = "not run (hard-deduped)"; lat_maxfrac = np.nan
    if rid not in HARD_DEDUPE:
        try:
            gd_sorted = g[deep].sort_values("y")
            chosen_in = []
            for _, rr in gd_sorted.iterrows():
                if all(str(rr.date) != str(c.date) for c in chosen_in): chosen_in.append(rr)
                if len(chosen_in) >= 2: break
            chosen_out = []
            for c in chosen_in:
                cand = g[(~g.deep_post) & (g.filt == c.filt) & (g.y > -0.10)].copy()
                if len(cand):
                    cand["adist"] = np.abs(cand.y.values)
                    chosen_out.append(cand.sort_values("adist").iloc[0])
            # dedupe baseline exposures by exp
            seen = set(); co = []
            for c in chosen_out:
                if str(c.exp) not in seen: co.append(c); seen.add(str(c.exp))
            chosen_out = co
            aper = {}; cents = {}
            for lab, rr in ([("dip", c) for c in chosen_in] + [("base", c) for c in chosen_out]):
                ap, cx, cy = aperture(str(rr.exp), int(rr.det), str(rr.filt), float(rr.x_psf), float(rr.y_psf))
                aper.setdefault(lab, []).append(ap)
                cents.setdefault(lab, []).append((cx-float(rr.x_psf), cy-float(rr.y_psf)))
                pix_rows.append(dict(rid=rid, phase=lab, exp=str(rr.exp), date=str(rr.date), filt=str(rr.filt),
                                     det=int(rr.det), x_psf=float(rr.x_psf), y_psf=float(rr.y_psf),
                                     cat_fluxc=float(rr.fluxc), y=float(rr.y), aper_nJy=ap, cx=cx, cy=cy,
                                     cent_off_px=float(np.hypot(cx-float(rr.x_psf), cy-float(rr.y_psf))),
                                     cent_off_arcsec=float(np.hypot(cx-float(rr.x_psf), cy-float(rr.y_psf))*0.11)))
            if aper.get("dip") and aper.get("base"):
                frac_pix = float(1.0 - np.median(aper["dip"])/np.median(aper["base"]))
                exp_frac = float(np.median([-(float(c.y)) for c in chosen_in]))
                # per-exposure centroid-vs-catalogue offsets (microlens 02b lesson):
                # dip-vs-base difference of median per-exposure offset vectors
                pdv = np.median(np.array(cents["dip"]), axis=0); pbv = np.median(np.array(cents["base"]), axis=0)
                cent_off = float(np.hypot(pdv[0]-pbv[0], pdv[1]-pbv[1])*0.11)
                within = abs(frac_pix-exp_frac) <= 0.5*abs(exp_frac) if exp_frac != 0 else False
                single_ok = all(np.isfinite(cents["dip"][i][0]) and abs(v) < 5 for i, v in enumerate(aper["dip"])) if False else True
                pix_ok = int(frac_pix > 0 and within and cent_off < 0.3 and all(v > 0 for v in aper["dip"]))
                pix_note = (f"pixel drop fraction={frac_pix:.3f} vs catalogue drop={exp_frac:.3f} within50={within} "
                            f"cent_off_arcsec={cent_off:.3f} dip_aper={aper['dip']} base_aper={aper['base']}")
                say(f"  pixel rid {rid}: {pix_note} pass={pix_ok}")
        except Exception as e:
            pix_note = f"PIXEL FAILED {type(e).__name__}: {e}"; say(f"  pixel rid {rid}: {pix_note}")
        try:
            lat_fail = 0
            idx = np.argsort(y0)[:8]
            cand_idx = [i for i in idx if deep[i]]
            for i in cand_idx:
                rr = g.iloc[i]; dev = abs(float(rr.fluxc) - float(rr.medf))
                for lo in latent_est(str(rr.exp), int(rr.det), float(rr.x_psf), float(rr.y_psf)):
                    lo.update(rid=rid, exp=str(rr.exp), date=str(rr.date), filt=str(rr.filt), dev_nJy=dev)
                    lat_rows.append(lo)
                    if lo.get("status") == "ok" and np.isfinite(lo.get("brightest_flux_6px", np.nan)):
                        coef = 1.2e-4 if lo["back"] == 1 else 1.2e-4*0.19
                        est = coef*float(lo["brightest_flux_6px"])
                        lo["latent_est_nJy"] = est; lo["latent_frac_of_dev"] = est/dev if dev > 0 else np.nan
                        if dev > 0:
                            lat_maxfrac = est/dev if not np.isfinite(lat_maxfrac) else max(lat_maxfrac, est/dev)
                        if dev > 0 and est >= 0.20*dev: lat_fail += 1
            lat_note = f"latent_fail_points={lat_fail} max_frac={lat_maxfrac}"
        except Exception as e:
            lat_note = f"LATENT FAILED {type(e).__name__}: {e}"
        say(f"  latent rid {rid}: {lat_note}")
    baseline_ok = int(abs(float(r.base_med_nondeep)) <= 0.10 and float(r.base_mad_nondeep) < 0.10)
    tierW = int(str(r.colour_tier) == "W")
    claim = int(passed and tierW and n_uncontra_dates >= 2 and baseline_ok and lodo_pass
                and nscr_pass == 0 and raw_pass == 1 and pix_ok == 1 and lat_fail == 0
                and rid not in HARD_DEDUPE)
    reasons = []
    if rid in HARD_DEDUPE: reasons.append("hard_dedupe_documented_artefact")
    if not tierW: reasons.append(f"colour_tier_{r.colour_tier}_not_W")
    if n_uncontra_dates < 2: reasons.append("cell_contradicted_or_lt2_uncontradicted_deep_dates")
    if not baseline_ok: reasons.append("baseline_instability")
    if not lodo_pass: reasons.append("lodo_fail")
    if nscr_pass > 0: reasons.append("scramble50_fail")
    if raw_pass != 1: reasons.append("raw_flux_rerun_fail")
    if rid not in HARD_DEDUPE and pix_ok != 1: reasons.append("pixel_fail_or_notchecked")
    if rid not in HARD_DEDUPE and lat_fail > 0: reasons.append("latent_fail")
    vet_rows.append(dict(rid=rid, ra=float(r.ra), dec=float(r.dec), AB158=float(r.AB158),
                         C_087_158=float(r.C_087_158), C_129_158=float(r.C_129_158), C_158_184=float(r.C_158_184),
                         colour_tier=str(r.colour_tier), mag_tier=str(r.mag_tier),
                         n_deep_post=int(deep.sum()), n_deep_dates_post=int(r.n_deep_dates_post),
                         n_deep_filts_post=int(r.n_deep_filts_post), deepest_y_post=float(r.deepest_y_post),
                         deep_dates_post=str(r.deep_dates_post), deep_filts_post=str(r.deep_filts_post),
                         contradicted_dates=";".join(contradicted), n_uncontradicted_deep_dates=n_uncontra_dates,
                         base_med_nondeep=float(r.base_med_nondeep), base_mad_nondeep=float(r.base_mad_nondeep),
                         baseline_ok=baseline_ok, lodo_top_date=str(topd), lodo_n_deep=lodo_n, lodo_n_dates=lodo_dates,
                         lodo_pass=lodo_pass, nscr50_pass=nscr_pass, p_scramble50=p_scr, raw_flux_pass=raw_pass,
                         fade_filt_median_y=fade_col, pixel_pass=pix_ok, pixel_frac=frac_pix, pixel_expected_drop=exp_frac,
                         cent_off_arcsec=cent_off, pixel_note=pix_note, latent_note=lat_note,
                         latent_fail_points=lat_fail, latent_max_frac=lat_maxfrac,
                         hard_dedupe=int(rid in HARD_DEDUPE), claim_ready=claim, fail_reasons=";".join(reasons)))
pd.DataFrame(vet_rows).to_csv(f"{OUT}/vet.csv", index=False)
pd.DataFrame(perdate_rows).to_csv(f"{OUT}/vet_perdate.csv", index=False)
pd.DataFrame(perfilt_rows).to_csv(f"{OUT}/vet_perfilter.csv", index=False)
pd.DataFrame(pix_rows).to_csv(f"{OUT}/vet_pixel.csv", index=False)
pd.DataFrame(lat_rows).to_csv(f"{OUT}/vet_latent.csv", index=False)
with open(f"{OUT}/vet_log.txt", "w") as f: f.write("\n".join(log) + "\n")
say(f"DONE vet passers={len(passers)} claim_ready={sum(x['claim_ready'] for x in vet_rows)}")
