#!/usr/bin/env python
"""Step 12: final tables.
  candidates_final.csv   every periodic star (PR / PS lists) with measurements, pixel-level checks,
                         catalogue matches and a status:
                           "in a variable catalogue"      a published variable within the match radius
                           "not in catalogues queried"    none of the catalogues queried has a variable there
                         and a vetting level:
                           3 = replicated on both dates AND confirmed by independent pixel-level difference photometry
                               (S/N >= 6 at the same frequency) AND the variable flux is centred on the star (< 0.7 pix)
                           2 = replicated on both dates without pixel confirmation or without localisation,
                               or single date with pixel confirmation
                           1 = single date, catalogue photometry only
                           0 = single-pixel source (detector artefact suspected) or the same signal as a brighter neighbour
                         (amended 2026-12-12 after the pixel results: the first version called a star "off" when the
                          brightest pixel of the variable-flux image anywhere in the 25-pixel cutout was not at the centre,
                          which failed known isolated variables; the localisation now uses the centroid only, date 1 first)
  new_variable_candidates.csv   the subset "not in catalogues queried" with vetting level >= 2
"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import *
RES = os.path.join(WORK, "results"); VET = os.path.join(WORK, "vet")
cat = pd.read_csv(os.path.join(RES, "periodic_catalogue.csv"))
# pixel-level summaries (any label), keyed by det/date/sid
pix = []
for f in sorted(os.listdir(VET)) if os.path.isdir(VET) else []:
    if f.startswith("per_summary_") and f.endswith(".csv") and "test" not in f:
        d = pd.read_csv(os.path.join(VET, f))
        if "error" in d: d = d[d.error.isna()] if d.error.notna().any() else d
        pix.append(d)
pix = pd.concat(pix, ignore_index=True).drop_duplicates(["det", "date", "sid"], keep="last") if pix else pd.DataFrame(columns=["det", "date", "sid"])
for d in (0, 1):
    cols = ["pix_snr", "pix_amp_nJy", "pix_freq", "e_pix_freq", "amp_ratio_pix_cat", "var_offset_pix", "var_peakfrac", "star_peakfrac", "on_star", "pixel_confirms", "nb_best_sep", "nb_best_snr"]
    cols = [c for c in cols if c in pix.columns]
    p = pix[pix.date == d][["det", "sid"] + cols].rename(columns={"det": f"det_d{d}", "sid": f"sid_d{d}", **{c: f"{c}_d{d}" for c in cols}})
    if f"det_d{d}" in cat.columns and len(p): cat = cat.merge(p, on=[f"det_d{d}", f"sid_d{d}"], how="left")
xm = os.path.join(RES, "xmatch_periodic.csv")
if os.path.exists(xm):
    x = pd.read_csv(xm)
    keep = [c for c in x.columns if c not in ("ra", "dec")]
    cat = cat.merge(x[keep], on="name", how="left")
    cat["status"] = np.where(cat.in_a_variable_catalogue == True, "in a variable catalogue", "not in catalogues queried")
else:
    cat["status"] = np.where(cat.known_1arcsec.fillna("") != "", "in a variable catalogue", "not in catalogues queried (1 arcsec star-table match only)")
# ---- nearest catalogued variable (Clement, VSX, Gaia DR3 variables): separates "is the catalogued variable" from "next to one"
kn = pd.read_csv(os.path.join(RES, "known_recovery.csv")); kn = kn[kn.src.isin(["Clement", "VSX", "GaiaDR3"]) & ~kn.type.astype(str).isin(["CST"])]
_cd = np.cos(np.radians(36.46)); ks, kn_name = [], []
for r in cat.itertuples():
    dd = np.hypot((kn.ra.values - r.ra) * _cd, kn.dec.values - r.dec) * 3600.0; j = int(np.argmin(dd))
    ks.append(float(dd[j])); kn_name.append(f"{kn.iloc[j]['src']}:{kn.iloc[j]['name']} ({kn.iloc[j]['type']}, P={kn.iloc[j]['period_d']})")
cat["nearest_known_arcsec"] = ks; cat["nearest_known"] = kn_name
cat["status"] = np.where(cat.nearest_known_arcsec <= 0.6, "catalogued variable",
                 np.where(cat.nearest_known_arcsec <= 3.0, "within 3 arcsec of a catalogued variable",
                          np.where(cat.status.str.startswith("in a variable"), "in a variable catalogue", "not in catalogues queried")))
# ---- groups: stars within 3 arcsec that carry the same frequency (or its double/half) are one signal; the member with the
#      largest variable flux (pixel amplitude if measured, else catalogue amplitude x flux) is the "primary" of the group
cd = np.cos(np.radians(36.46)); cat["flux_amp"] = cat.ptp_mmag * 10 ** (-0.4 * (cat.mag_f146 - 20.0))
cat["group_primary"] = cat.name
for i, r in cat.iterrows():
    sep = np.hypot((cat.ra - r.ra) * cd, cat.dec - r.dec) * 3600.0
    fr = cat.f / r.f
    same = (sep < 3.0) & ((np.abs(fr - 1) < 0.04) | (np.abs(fr - 2) < 0.08) | (np.abs(fr - 0.5) < 0.02))
    g = cat[same]
    cat.loc[i, "group_primary"] = g.sort_values("flux_amp", ascending=False).name.iloc[0]
cat["is_group_primary"] = cat.group_primary == cat.name
# ---- single-pixel sources (hot / unstable pixels look like stars on the staring date): peak pixel fraction of the
#      direct image or of the variable-flux image above 0.6 (stars: 0.1-0.3)
pk = np.nanmax(np.c_[[cat.get(f"{c}_d{d}", pd.Series(np.nan, index=cat.index)).astype(float).values for c in ("star_peakfrac", "var_peakfrac") for d in (0, 1)]].T, axis=1) if len(cat) else []
cat["max_peakfrac"] = pk
cat["single_pixel"] = cat.max_peakfrac > 0.6
cat["n_dates_measured"] = cat[[c for c in ("det_d0", "det_d1") if c in cat.columns]].notna().sum(axis=1)
def localisation(r):
    """Centroid of the variable flux versus the star, on a date where the pixel photometry confirms the signal.
    Date 1 (staring) is preferred: on date 0 (dithered) the variable-flux images show registration dipoles."""
    for d in (1, 0):
        if r.get(f"pixel_confirms_d{d}") == True and np.isfinite(r.get(f"var_offset_pix_d{d}", np.nan)):
            off = float(r[f"var_offset_pix_d{d}"])
            return (f"on star (date {d}, {off:.2f} pix)" if off < 0.7 else f"offset {off:.2f} pix (date {d})")
    return "not testable (pixel S/N < 6 or saturated pixels)"
cat["localisation"] = cat.apply(localisation, axis=1)
def level(r):
    conf = any(r.get(f"pixel_confirms_d{d}") == True for d in (0, 1))
    rep = "PR" in str(r["lists"])
    if r["single_pixel"] or not r["is_group_primary"]: return 0
    if rep and conf: return 3 if r["localisation"].startswith("on star") else 2
    if rep or conf: return 2
    return 1
cat["vetting_level"] = cat.apply(level, axis=1)
def why0(r):
    if r["vetting_level"] != 0: return ""
    if r["single_pixel"]: return "single-pixel source (detector artefact suspected)"
    return "same signal as brighter neighbour " + r["group_primary"]
cat["level0_reason"] = cat.apply(why0, axis=1)
cat.to_csv(os.path.join(RES, "candidates_final.csv"), index=False)
new = cat[cat.status.str.startswith("not in") & (cat.vetting_level >= 2)]
new.to_csv(os.path.join(RES, "new_variable_candidates.csv"), index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
print("periodic stars:", len(cat)); print(cat.groupby(["status", "lists", "vetting_level"]).size().to_string())
show = [c for c in ["name", "ra", "dec", "mag_f146", "r_arcmin", "P_min", "e_P_min", "ptp_mmag", "shape_class", "pm_member", "lists", "vetting_level", "pix_snr_d0", "pix_snr_d1", "var_offset_pix_d0", "var_offset_pix_d1"] if c in new.columns]
print("\nnot in catalogues queried, vetting level >= 2:"); print(new[show].round(5).to_string())
print("\nlevel 0:"); print(cat[cat.vetting_level == 0][["name", "lists", "mag_f146", "P_min", "status", "level0_reason"]].to_string())
