#!/usr/bin/env python
"""Step 20: assets of the Skydex draft of the M13 short-brightening null result (skydex/m13null/):
plot series (efficiency against Einstein time on each date), the near-miss table with the reason each fails, the compact lists
of what was NOT examined (two-date flux changes, one-date sources, unchecked dips) and the vetting sheet of the strongest near-miss."""
import os, re, sys, json, numpy as np, pandas as pd
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import WORK
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "skydex", "m13null"); RES = os.path.join(WORK, "results"); VET = os.path.join(WORK, "vet"); os.makedirs(OUT, exist_ok=True)
L = pd.read_csv(os.path.join(RES, "lens_scale.csv"))
ser = [dict(label=lab, color=c, style="line+points", points=[[round(float(a), 4), round(float(b), 4)] for a, b in zip(L.tE_mid_h, L[k])])
       for lab, c, k in (("2026-10-02, 180,221 stars, 17.5 h (dithered)", "#257de0", "eff_date0"), ("2026-11-04/05, 163,871 stars, 16.7 h (staring)", "#f47230", "eff_date1"))]
json.dump(ser, open(os.path.join(OUT, "plot_series.json"), "w"), indent=1)
v = pd.read_csv(os.path.join(VET, "vet_summary_event.csv")); f = pd.read_csv(os.path.join(VET, "vet_summary_flare.csv")); f = f[f.sid != 5755]      # the flare candidate has its own entry
why = {("wfi14", 1, 16873): ("time-reversed flare control and event list (S about 48)", "catalogue deblending artefact: PSF flux jumps of +45 percent while the pixel aperture and the difference image show no change; a neighbour lies 0.44 arcsec away"),
       ("wfi01", 1, 2904): ("event list", "single-pixel source: 91 percent of the changing flux and 89 percent of the source's own flux are in one pixel, sharper than any star; unstable pixel on the staring date"),
       ("wfi09", 1, 1917): ("flare list (step-like rise)", "single-pixel source: 89 percent of the changing flux in one pixel"),
       ("wfi01", 0, 4627): ("time-reversed flare control", "real at pixel level (458 +- 40 nJy) but sharper than the PSF and not symmetric: fails the cuts on a resolved run of points (E4) and on in-event fit quality (E7); shift-and-stack gives S/N 11 with a flux ratio of 0.22; unresolved"),
       ("wfi05", 1, 59): ("flare list", "one-exposure event (5 points in the window, jump flag set in all of them): cosmic-ray-like"),
       ("wfi02", 0, 41816): ("event list (pre-cut)", "a bump of 5 percent lasting two to three exposures on a crowded star of the dithered date (difference flux 1081 +- 145 nJy, 0.63 pix from the star, neighbour at 0.41 arcsec): too few points for a resolved event (fails E4); the difference image shows the same registration dipoles inside and outside the event; the moving-object test did not clear it (stack S/N 26, flux ratio 0.40, at the same velocity that is also best for an unrelated star, which points to an artefact of the test in crowded dithered images); unresolved")}
rows = []
for T in (v, f):
    for r in T.itertuples():
        k = (r.det, int(r.date), int(r.sid))
        if k not in why: continue
        rows.append(dict(det=r.det, date=int(r.date), sid=int(r.sid), ra=round(r.ra, 6), dec=round(r.dec, 6), f146=round(r.mag, 2), r_arcmin=round(r.r_arcmin, 2), mjd_centre=round(r.mjd_centre, 5),
                         dF_catalogue_psf_nJy=round(r.dF_psf_nJy, 1), e_dF_catalogue=round(r.e_dF_psf, 1), dF_pixel_aperture_nJy=round(r.dF_pixap_nJy, 1), e_dF_pixel=round(r.e_dF_pixap, 1),
                         dF_difference_image_nJy=round(r.dF_diff_nJy, 1), e_dF_difference=round(r.e_dF_diff, 1), peak_pixel_fraction_of_change=round(r.diff_peakfrac, 3), peak_pixel_fraction_of_star=round(r.star_peakfrac, 3),
                         nearest_neighbour_arcsec=r.nn_arcsec, mover_stack_snr=getattr(r, "mover_best_snr", np.nan), mover_flux_ratio=getattr(r, "mover_flux_ratio", np.nan), found_in=why[k][0], why_not_an_event=why[k][1]))
pd.DataFrame(rows).to_csv(os.path.join(OUT, "near_misses.csv"), index=False); print("near misses", len(rows))
sl = pd.read_csv(os.path.join(RES, "var_SL.csv"), low_memory=False)
keep = [c for c in ("gid", "det", "date", "sid", "det_other", "sid_other", "ra", "dec", "mag", "mag_other", "dm_corr", "dm_nsig", "r_arcmin", "nn", "pm_member", "qual_other") if c in sl.columns]
sl[keep].round(5).to_csv(os.path.join(OUT, "leftover_two_date_changes.csv"), index=False); print("SL", len(sl), keep)
one = pd.read_csv(os.path.join(RES, "var_ONE.csv")); one.round(5).to_csv(os.path.join(OUT, "leftover_one_date_sources.csv"), index=False); print("ONE", len(one))
d = pd.read_csv(os.path.join(RES, "bycatch_dips_final.csv")); d = d[d.pixel_level == "not checked at pixel level"]
d[["name", "det", "date", "sid", "ra", "dec", "mag", "r_arcmin", "depth_frac", "t0_h", "fwhm_h", "pm_member", "skydex_within_1arcsec", "pixel_level"]].round(5).to_csv(os.path.join(OUT, "leftover_unchecked_dips.csv"), index=False); print("unchecked dips", len(d))
im = Image.open(os.path.join(VET, "vet_event_wfi14_d1_16873.png")).convert("RGB")
for q in (90, 82, 72, 60):
    im.save(os.path.join(OUT, "near_miss_wfi14_16873.webp"), "WEBP", quality=q)
    if os.path.getsize(os.path.join(OUT, "near_miss_wfi14_16873.webp")) < 148000: break
print(im.size, os.path.getsize(os.path.join(OUT, "near_miss_wfi14_16873.webp")) // 1024, "KB q", q)
