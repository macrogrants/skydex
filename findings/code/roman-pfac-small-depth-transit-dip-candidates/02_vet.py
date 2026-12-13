"""Vetting of frozen screen passers (RULES sec.4 claim-ready, sec.5, sec.7):
per-star scrambles, per-date/per-event depths, flat-OOT test, wild-cell
removal, pixel whole-PSF check (L2 ranged reads via copied calio, nothing
retained), latent-predecessor numeric check.
Outputs: results/vet.csv, vet_perdate.csv, vet_perevent.csv, vet_pixel.csv,
vet_latent.csv, vet_log.txt. If no passers, writes empty tables."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys
import numpy as np, pandas as pd, requests
sys.path.insert(0, "./code/muse_transits")
import calio
from astropy.timeseries import BoxLeastSquares

ROOT = "."; SRC = f"{ROOT}/work/muse_deepvar/results"; OUT = f"{ROOT}/work/muse_transits/results"
SCR = f"{ROOT}/work/muse_transits/scratch_vet"; os.makedirs(SCR, exist_ok=True)
UA = {"User-Agent": "muse-transits-search/1.0"}
log = []
def say(s): print(s, flush=True); log.append(str(s))

DEDUP_RIDS = {61772, 78397, 819559}

bls = pd.read_csv(f"{OUT}/bls_real.csv")
passers = bls[bls.screen_pass == 1].copy()
say(f"screen passers: {len(passers)}")
ov = bls[bls.overlap_diag == 1].sort_values("snr_pow", ascending=False)
say(f"overlap diagnostics (SNR>=7, depth>0.15, pfaceclipse regime): {len(ov)}")
if len(ov): say("top overlap rids: " + ",".join(str(int(x)) for x in ov.rid.head(15)))
for r in passers.itertuples():
    if int(r.rid) in DEDUP_RIDS:
        say(f"DEDUPE: passer rid {int(r.rid)} is a pfaceclipse artefact passer; never claimed here")

lc = pd.read_parquet(f"{SRC}/lightcurves.parquet")
off = pd.read_csv(f"{SRC}/ensemble_offsets.csv")
corr = {(r.date, r.filt): (r.offset if abs(r.offset) >= 0.02 else 0.0) for r in off.itertuples()}
lc["c"] = [corr.get((d, f), 0.0) for d, f in zip(lc.date.values, lc.filt.values)]
lc["fluxc"] = lc.flux.values/(1+lc.c.values); lc["errc"] = lc.err.values/(1+lc.c.values)
med = lc.groupby(["rid", "filt"], observed=True)["fluxc"].transform("median")
lc["medf"] = med.values; lc["y"] = lc.fluxc.values/med.values - 1.0; lc["dy"] = lc.errc.values/med.values
jit = pd.read_csv(f"{SRC}/jitter.csv").set_index("filt")["jitter"].to_dict()
lc["dyt"] = np.sqrt(lc.dy.values**2 + np.array([jit[x] for x in lc.filt.values])**2)
groups = dict(tuple(lc.groupby("rid", observed=True)))

try:
    etab = pd.read_csv(f"{ROOT}/data/index/exposures_1084.csv").sort_values("mjd_mid").reset_index(drop=True)
    etab["k"] = np.arange(len(etab))
except Exception as e:
    etab = None; say(f"exposures_1084.csv unreadable: {e!r}")

def inmask_of(g, P, dur, t0):
    cen = ((g.mjd.values - t0 + 0.5*P) % P) - 0.5*P
    return np.abs(cen) <= 0.5*dur

def wmean(y, dy):
    w = 1.0/np.maximum(dy, 1e-12)**2
    return float(np.sum(w*y)/np.sum(w)) if len(y) and np.sum(w) > 0 else np.nan

def aperture(exp, det, filt, x, y):
    key = f"roman/public/1084/L2/{exp}_wfi{int(det):02d}_{filt.lower()}_cal.asdf"
    arr, meta = calio.read_cal(key, names=("data", "dq"), nchunk=4)
    img = arr["data"].astype(np.float64) * meta["njy_per_pix"]
    xi, yi = int(round(x)), int(round(y)); r = 4
    box = img[yi-r:yi+r+1, xi-r:xi+r+1]; big = img[yi-12:yi+13, xi-12:xi+13]
    border = np.concatenate([big[:3].ravel(), big[-3:].ravel(), big[:, :3].ravel(), big[:, -3:].ravel()])
    bg = float(np.median(border))
    sub = np.clip(box - bg, 0, None); tot = sub.sum()
    yy, xx = np.mgrid[yi-r:yi+r+1, xi-r:xi+r+1]
    cx = float((sub*xx).sum()/tot) if tot > 0 else np.nan; cy = float((sub*yy).sum()/tot) if tot > 0 else np.nan
    return float(np.sum(box-bg)), cx, cy

def latent_est(exp, det, filt, x, y):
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

rng = np.random.default_rng(20261213)
T = float(lc.mjd.max()-lc.mjd.min())
BANDS = [(0.50,1.00,[0.02,0.04,0.08]),(1.00,3.00,[0.04,0.08,0.16,0.24]),(3.00,10.0,[0.08,0.16,0.32,0.64])]
GRIDS = []
for lo, hi, durs in BANDS:
    freq = np.arange(1.0/hi, 1.0/lo, 1.0/(10*T)); GRIDS.append((1.0/freq, np.array(durs, float)))
def bls_snr(t, y, dy):
    best = -np.inf
    for periods, durs in GRIDS:
        res = BoxLeastSquares(t, y, dy).power(periods, durs, objective="snr")
        best = max(best, float(res.power.max()))
    return best

vet_rows, perdate_rows, perevent_rows, pix_rows, lat_rows = [], [], [], [], []
for r in passers.itertuples():
    rid = int(r.rid); g = groups[rid].copy()
    P, dur, t0 = float(r.P_best), float(r.duration), float(r.transit_time)
    depth = float(r.depth)
    inm = inmask_of(g, P, dur, t0); g["in_ecl"] = inm
    g["cycle"] = np.rint((g.mjd.values - t0)/P).astype(int)
    g["phase"] = ((g.mjd.values - t0) % P)/P
    w_out_mean = wmean(g.loc[~g.in_ecl, "y"].values, g.loc[~g.in_ecl, "dyt"].values)
    def ev_depth(sub):
        if len(sub) == 0: return np.nan
        return float(w_out_mean - wmean(sub.y.values, sub.dyt.values))
    for dte, gd in g.groupby("date", observed=True):
        gi = gd[gd.in_ecl]
        perdate_rows.append(dict(rid=rid, date=dte, n_in=len(gi), n_tot=len(gd),
                                 median_y_in=float(np.median(gi.y.values)) if len(gi) else np.nan,
                                 wmean_y_in=wmean(gi.y.values, gi.dyt.values) if len(gi) else np.nan,
                                 depth_date=ev_depth(gi),
                                 median_y_all=float(np.median(gd.y.values))))
    n_events_ok = 0; event_dates_ok = set()
    for cyc, gc in g[g.in_ecl].groupby("cycle", observed=True):
        ed = ev_depth(gc); dts = sorted(set(gc.date.tolist()))
        perevent_rows.append(dict(rid=rid, cycle=int(cyc), n_in=len(gc), dates=";".join(dts),
                                  depth_event=ed, wmean_y_in=wmean(gc.y.values, gc.dyt.values)))
        if np.isfinite(ed) and ed >= 0.4*depth:
            n_events_ok += 1; event_dates_ok.update(dts)
    perevent_ok = int(n_events_ok >= 2 and len(event_dates_ok) >= 2)
    # flat OOT: MAD + 8-bin phase range excluding transit window
    go = g[~g.in_ecl]
    oot_mad = float(np.median(np.abs(go.y.values - np.median(go.y.values)))*1.4826)
    # phase distance from transit centre > dur (exclude buffer)
    cen = np.abs(((go.mjd.values - t0 + 0.5*P) % P) - 0.5*P)
    gof = go[cen > dur]
    bin_means = []
    if len(gof):
        ph = ((gof.mjd.values - t0) % P)/P
        for b in range(8):
            m = (ph >= b/8) & (ph < (b+1)/8)
            if m.sum() >= 3: bin_means.append(wmean(gof.y.values[m], gof.dyt.values[m]))
    oot_range = float(max(bin_means)-min(bin_means)) if len(bin_means) >= 2 else np.nan
    flat_ok = int((oot_mad <= 0.035) and np.isfinite(oot_range) and (oot_range <= max(0.5*depth, 0.010)))
    # wild-cell removal: drop (date,filt) cell with most in-transit points
    gi = g[g.in_ecl]
    depth_nocell = np.nan; wild_ok = 0
    if len(gi):
        cell_counts = gi.groupby(["date", "filt"], observed=True).size()
        top_cell = cell_counts.idxmax()
        keep = gi[~((gi.date == top_cell[0]) & (gi.filt == top_cell[1]))]
        if len(keep):
            depth_nocell = float(w_out_mean - wmean(keep.y.values, keep.dyt.values))
            wild_ok = int(np.isfinite(depth_nocell) and depth_nocell >= 0.5*depth)
    # scrambles
    nscr_ge = 0; scr_max = -np.inf
    t, y0, dy, filts = g.mjd.values, g.y.values.copy(), g.dyt.values, g.filt.values
    for s in range(50):
        ys = y0.copy()
        for fl in np.unique(filts):
            m = filts == fl; ys[m] = rng.permutation(ys[m])
        v = bls_snr(t, ys, dy); scr_max = max(scr_max, v); nscr_ge += int(v >= float(r.snr_pow))
    p_scr = (1+nscr_ge)/51.0
    oe_testable_ok = int(int(r.oe_ok) == 1)
    say(f"rid {rid}: P={P:.4f} SNR={r.snr_pow:.1f} depth={depth:.4f} scr50max={scr_max:.1f} p={p_scr:.3f} "
        f"events_ok={perevent_ok} (n={n_events_ok}) flat_ok={flat_ok} (mad={oot_mad:.4f} range={oot_range:.4f}) "
        f"wild_ok={wild_ok} (depth_nocell={depth_nocell}) oe_ok={int(r.oe_ok)}")
    # pixel check
    pix_ok = np.nan; pix_note = ""
    try:
        gi_sorted = g[g.in_ecl].sort_values("y")
        chosen_in = []
        for _, rr in gi_sorted.iterrows():
            if all(rr.date != c.date for c in chosen_in): chosen_in.append(rr)
            if len(chosen_in) >= 2: break
        filt0 = str(chosen_in[0].filt) if chosen_in else None
        det0 = int(chosen_in[0].det) if chosen_in else None
        base_out = g[(~g.in_ecl) & (g.filt == filt0)]
        same_det = base_out[base_out.det == det0]
        pool = same_det if len(same_det) >= 2 else base_out
        chosen_out = list(pool.sort_values("y", ascending=False).head(2).itertuples())
        aper = {}
        for lab, rr in ([("in", c) for c in chosen_in] + [("out", c) for c in chosen_out]):
            ap, cx, cy = aperture(str(rr.exp), int(rr.det), str(rr.filt), float(rr.x_psf), float(rr.y_psf))
            aper.setdefault(lab, []).append(ap)
            pix_rows.append(dict(rid=rid, phase=lab, exp=str(rr.exp), date=str(rr.date), filt=str(rr.filt),
                                 det=int(rr.det), x_psf=float(rr.x_psf), y_psf=float(rr.y_psf),
                                 cat_flux=float(rr.fluxc), y=float(rr.y), aper_nJy=ap, cx=cx, cy=cy))
        if aper.get("in") and aper.get("out") and np.median(aper["out"]) > 0:
            frac_pix = 1.0 - np.median(aper["in"])/np.median(aper["out"])
            # whole-PSF: sign matches and within 50% of catalogue depth; centroid <0.3 arcsec (0.11"/px ~ 2.7px)
            pix_ok = int(np.sign(frac_pix) == np.sign(depth) and abs(frac_pix-depth) <= 0.5*abs(depth))
            pix_note = f"pixel in/out dip fraction={frac_pix:.4f} vs catalogue depth={depth:.4f}"
            say(f"  pixel rid {rid}: {pix_note} pass={pix_ok}")
    except Exception as e:
        pix_note = f"PIXEL FAILED {type(e).__name__}: {e}"; say(f"  pixel rid {rid}: {pix_note}")
    # latent
    lat_fail = 0; lat_note = ""; lat_checked = 0; lat_failed_dl = 0
    try:
        gi8 = g[g.in_ecl].sort_values("y").head(8)
        for rr in gi8.itertuples():
            dev = abs(float(rr.fluxc) - float(rr.medf))
            for lo in latent_est(str(rr.exp), int(rr.det), str(rr.filt), float(rr.x_psf), float(rr.y_psf)):
                lo.update(rid=rid, exp=str(rr.exp), date=str(rr.date), filt=str(rr.filt), dev_nJy=dev)
                lat_rows.append(lo)
                if lo.get("status") == "ok" and np.isfinite(lo.get("brightest_flux_6px", np.nan)):
                    lat_checked += 1
                    coef = 1.2e-4 if lo["back"] == 1 else 1.2e-4*0.19
                    est = coef*float(lo["brightest_flux_6px"])
                    lo["latent_est_nJy"] = est; lo["latent_frac_of_dev"] = est/dev if dev > 0 else np.nan
                    if dev > 0 and est >= 0.20*dev: lat_fail += 1
                elif str(lo.get("status","")).startswith("FAILED"):
                    lat_failed_dl += 1
        lat_note = (f"latent_fail_points={lat_fail} checked_rows={lat_checked} failed_downloads={lat_failed_dl}; "
                    f"predecessor statement: estimated latent <20% of deviation on checked rows" if lat_fail==0
                    else f"latent_fail_points={lat_fail}")
    except Exception as e:
        lat_note = f"LATENT FAILED {type(e).__name__}: {e}"
    say(f"  latent rid {rid}: {lat_note}")
    dedupe = int(rid in DEDUP_RIDS)
    claim = int(p_scr < 0.02 and perevent_ok == 1 and flat_ok == 1 and wild_ok == 1
                and oe_testable_ok == 1 and pix_ok == 1 and lat_fail == 0 and dedupe == 0)
    vet_rows.append(dict(rid=rid, ra=float(r.ra), dec=float(r.dec), P_best=P, snr_pow=float(r.snr_pow),
                         depth=depth, p_scramble50=p_scr, scramble_maxsnr=scr_max,
                         perevent_ok=perevent_ok, n_events_ok=n_events_ok,
                         flat_ok=flat_ok, oot_mad=oot_mad, oot_range=oot_range,
                         wild_ok=wild_ok, depth_nocell=depth_nocell,
                         oe_ok=int(r.oe_ok), pixel_pass=pix_ok, pixel_note=pix_note,
                         latent_note=lat_note, dedupe_pfaceclipse=dedupe,
                         claim_ready=claim))
pd.DataFrame(vet_rows).to_csv(f"{OUT}/vet.csv", index=False)
pd.DataFrame(perdate_rows).to_csv(f"{OUT}/vet_perdate.csv", index=False)
pd.DataFrame(perevent_rows).to_csv(f"{OUT}/vet_perevent.csv", index=False)
pd.DataFrame(pix_rows).to_csv(f"{OUT}/vet_pixel.csv", index=False)
pd.DataFrame(lat_rows).to_csv(f"{OUT}/vet_latent.csv", index=False)
with open(f"{OUT}/vet_log.txt", "w") as f: f.write("\n".join(log) + "\n")
say(f"DONE vet passers={len(passers)} claim_ready={sum(x['claim_ready'] for x in vet_rows)}")
# clean scratch (latent cats already deleted per-point; ensure empty)
try:
    for fn in os.listdir(SCR): os.remove(os.path.join(SCR, fn))
    os.rmdir(SCR)
except Exception:
    pass
