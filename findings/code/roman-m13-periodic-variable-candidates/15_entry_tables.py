#!/usr/bin/env python
"""Step 15: tables for the Skydex draft of the M13 periodic-variable candidates.

Applies the counting rules of the draft:
  (a) replicated on both dates (PR list) or confirmed by pixel-level photometry on the star,
  (b) not a single-pixel source and not a copy of a brighter neighbour's signal,
  (c) no variable within 3 arcsec in any catalogue that could be queried,
  (d) not already a row (eclipse or period) of the published tables of the Skydex entries
      roman-m13-hot-jupiter-occurrence-limit and roman-j164117-363601-transit-like-eclipses.
Tiers:  A = both dates + pixel-confirmed + variable flux centred on the star
        B = one date only, pixel-confirmed on the star
        C = both dates in the catalogue photometry, not localisable (pixel S/N < 6, saturated pixels, or centroid offset)
Per object: per-date semi-amplitude, eclipse depths per date (fold at the orbital period), nearest neighbour, blend risk.
Outputs (skydex/m13var/): objects.csv, independent_recoveries.csv, excluded.csv, counts.txt
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import perlib
from common import WORK
RES = os.path.join(WORK, "results"); SEARCH = os.path.join(WORK, "search")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "skydex", "m13var"); os.makedirs(OUT, exist_ok=True)
PUB = os.path.join(ROOT, "skydex_repo", "findings", "code")
PUBT = [("roman-m13-hot-jupiter-occurrence-limit", "m13_survivors_single.csv"), ("roman-m13-hot-jupiter-occurrence-limit", "m13_survivors_periodic.csv"),
        ("roman-j164117-363601-transit-like-eclipses", "survivors_characterised.csv")]
CD = np.cos(np.radians(36.46))

def sep(ra1, dec1, ra2, dec2): return np.hypot((np.asarray(ra2) - ra1) * CD, np.asarray(dec2) - dec1) * 3600.0

def published(ra, dec):
    out = []
    for ent, tab in PUBT:
        d = pd.read_csv(os.path.join(PUB, ent, tab)); s = sep(ra, dec, d.ra.values, d.dec.values)
        for j in np.where(s < 1.0)[0]:
            r = d.iloc[j]; per = f", period {r.period_h:.4f} h" if r.period_h > 0 else ""
            out.append(f"{ent}/{tab}: {r.det}_d{int(r.date)}_{int(r.sid)} (depth {100 * r.depth:.1f} %{per})")
    return "; ".join(sorted(set(out)))

_ST = {}
def stars(det, date):
    k = (det, int(date))
    if k not in _ST: _ST[k] = pd.read_parquet(os.path.join(SEARCH, f"{det}_d{int(date)}_stars.parquet"), columns=["sid", "ra", "dec", "mag"])
    return _ST[k]

def neighbour(det, date, sid):
    s = stars(det, date); me = s[s.sid == sid].iloc[0]; d = sep(me.ra, me.dec, s.ra.values, s.dec.values); d[s.sid.values == sid] = 1e9
    j = int(np.argmin(d)); w = d < 1.0
    nb1 = (float(s.mag.values[w].min()) - float(me.mag)) if w.any() else np.nan            # brightest neighbour within 1 arcsec, delta mag
    return float(d[j]), float(s.mag.values[j] - me.mag), int(w.sum()), nb1

def blend(nn, dm, n1, dmb):
    if nn < 0.5 or (n1 > 0 and dmb < 0.0): return "high"
    if n1 > 0 and not (dmb >= 2.0): return "moderate"       # includes neighbours without a catalogued magnitude
    return "low"

def depths(det, date, sid, p_orb_d):
    """Fold at the orbital period; depth of the deepest minimum and of the minimum half a period away (30 phase bins, medians)."""
    L = perlib.load_lc(det, date, sid)
    if L is None: return np.nan, np.nan
    t, y, e = L; g = np.isfinite(y); t, y = t[g], y[g]
    ph = ((t - t[0]) / p_orb_d) % 1.0; nb = 30; b = np.minimum((ph * nb).astype(int), nb - 1)
    med = np.array([np.median(y[b == k]) if (b == k).sum() >= 4 else np.nan for k in range(nb)])
    if np.isfinite(med).sum() < 20: return np.nan, np.nan
    top = np.nanpercentile(med, 85); k1 = int(np.nanargmin(med)); d1 = top - med[k1]
    idx = [(k1 + nb // 2 + o) % nb for o in (-3, -2, -1, 0, 1, 2, 3)]; d2 = top - np.nanmin(med[idx])
    return float(d1), float(d2)

def shape(r):
    s = str(r.shape_class)
    if r.name in ("M13-R235681", "M13-R257646"): return "detached eclipsing (one eclipse per date; period not measured)"
    if s.startswith("dip"): return "detached eclipsing"
    if s.startswith("double-wave"):
        return "contact or ellipsoidal binary (continuous double wave with unequal minima)" if r.R21 < 0.35 else "eclipsing, detached or semi-detached (flat or curved maximum with two unequal eclipses)"
    if s.startswith("sinusoidal, P<2.5"):
        bs = (r.mag_f146 < 18.6) and (r.pm_member == "member")
        return "SX Phe-like (short-period sinusoid; cluster member in the blue-straggler magnitude range)" if bs else "short-period sinusoid, P < 2.5 h (too faint or too far out for an M13 SX Phe star; nature open)"
    if s.startswith("asymmetric"): return "pulsator-like (fast rise)"
    return "other: sinusoidal, 2.5 h or longer (ellipsoidal or contact binary at twice the period, or rotation)"

cat = pd.read_csv(os.path.join(RES, "candidates_final.csv"))
rows = []
for r in cat.itertuples():
    o = dict(name=r.name, ra=r.ra, dec=r.dec, f146=r.mag_f146, r_arcmin=r.r_arcmin, lists=r.lists, vetting_level=r.vetting_level, status=r.status,
             P_min=r.P_min, e_P_min=r.e_P_min, two_p=bool(r.two_p), period_note=r.period_note if isinstance(r.period_note, str) else "",
             alias_spacing_cpd=r.joint_alias_spacing, next_alias_dchi2=r.joint_next_alias_dchi2, P_joint_min=1440.0 / r.f_joint if np.isfinite(r.f_joint) else np.nan,
             ptp_mmag=r.ptp_mmag, pm_member=r.pm_member, pm_chi=r.pm_chi, gaia_source_id=str(int(r.gaia_source_id)) if r.gaia_source_id > 0 else "", gaia_G=r.gaia_G, gaia_bp_rp=r.gaia_bp_rp,
             f062_minus_f158=r.m_f062 - r.m_f158, localisation=r.localisation, single_pixel=bool(r.single_pixel), group_primary=r.group_primary,
             nearest_known_arcsec=r.nearest_known_arcsec, nearest_known=r.nearest_known, skydex_published_rows=published(r.ra, r.dec))
    odd_even = (r.name == "M13-R390552")
    porb = r.P_min * (2 if (o["two_p"] or odd_even) else 1); o["P_orbital_or_pulsation_min"] = porb; o["e_P_orbital_or_pulsation_min"] = r.e_P_min * (2 if (o["two_p"] or odd_even) else 1)
    o["shape"] = shape(r)
    nns = []
    for d in (0, 1):
        det = getattr(r, f"det_d{d}"); sid = getattr(r, f"sid_d{d}")
        if not isinstance(det, str): continue
        sid = int(sid); a = getattr(r, f"amp_d{d}"); ea = getattr(r, f"e_amp_d{d}")
        o[f"det_d{d}"] = det; o[f"sid_d{d}"] = sid; o[f"semiamp_pct_d{d}"] = 100 * a; o[f"e_semiamp_pct_d{d}"] = 100 * ea
        o[f"pix_snr_d{d}"] = getattr(r, f"pix_snr_d{d}", np.nan); o[f"pix_offset_px_d{d}"] = getattr(r, f"var_offset_pix_d{d}", np.nan)
        d1, d2 = depths(det, d, sid, porb / 1440.0); o[f"depth1_pct_d{d}"] = 100 * d1; o[f"depth2_pct_d{d}"] = 100 * d2
        nn, dm, n1, dmb = neighbour(det, d, sid); nns.append((nn, dm, n1, dmb))
        o[f"nn_arcsec_d{d}"] = nn; o[f"nn_dmag_d{d}"] = dm; o[f"n_within_1as_d{d}"] = n1
    o["blend_risk"] = sorted([blend(*x) for x in nns], key=["low", "moderate", "high"].index)[-1]
    conf = any(getattr(r, f"pixel_confirms_d{d}", False) == True for d in (0, 1)); rep = "PR" in r.lists
    onstar = str(r.localisation).startswith("on star")
    o["both_dates"] = rep; o["pixel_confirmed"] = conf; o["localised_on_star"] = onstar
    rows.append(o)
T = pd.DataFrame(rows)
a_ok = T.both_dates | (T.pixel_confirmed & T.localised_on_star)
b_ok = ~T.single_pixel & (T.group_primary == T.name)
c_ok = T.status == "not in catalogues queried"
d_ok = T.skydex_published_rows == ""
T["tier"] = np.where(T.both_dates & T.pixel_confirmed & T.localised_on_star, "A", np.where(~T.both_dates & T.pixel_confirmed & T.localised_on_star, "B", np.where(T.both_dates, "C", "-")))
T["period_measured"] = ~(T.period_note.str.startswith("one eclipse") | T.period_note.str.startswith("period comparable"))
slow = ~T.period_measured & ~T.period_note.str.startswith("one eclipse")
T.loc[slow, "shape"] = np.where(T.loc[slow, "ptp_mmag"] > 200, "eclipsing (deep minima); period not determined", "other: variation on a time scale comparable to the 17 h series; period and class not determined")
for d in (0, 1):                                   # a dilution correction that diverges (faint blend component) is not a measurement
    bad = T[f"semiamp_pct_d{d}"] > 60
    T.loc[bad, f"semiamp_pct_d{d}"] = np.nan; T.loc[bad, "period_note"] = T.loc[bad, "period_note"] + f"; date-{d} catalogue amplitude not usable (dilution correction diverges)"
head = T[a_ok & b_ok & c_ok & d_ok].sort_values(["tier", "f146"]).reset_index(drop=True)
rec = T[a_ok & b_ok & ~d_ok].sort_values("f146").reset_index(drop=True)
exc = T[~(a_ok & b_ok & c_ok & d_ok) & ~(a_ok & b_ok & ~d_ok)].copy()
exc["why"] = np.where(exc.single_pixel, "single-pixel source (detector artefact suspected)", np.where(exc.group_primary != exc.name, "same signal as brighter neighbour " + exc.group_primary,
               np.where(exc.status == "catalogued variable", "catalogued variable: " + exc.nearest_known, np.where(exc.status != "not in catalogues queried", "within 3 arcsec of " + exc.nearest_known,
               "one date only and not confirmed at pixel level on the star"))))
head.to_csv(os.path.join(OUT, "objects.csv"), index=False); rec.to_csv(os.path.join(OUT, "independent_recoveries.csv"), index=False)
exc[["name", "ra", "dec", "f146", "lists", "P_min", "status", "why"]].to_csv(os.path.join(OUT, "excluded.csv"), index=False)
txt = [f"periodic-list stars: {len(T)}", f"headline (rules a-d): {len(head)}", f"  by tier: {head.tier.value_counts().sort_index().to_dict()}",
       f"  with a measured period: {int(head.period_measured.sum())}; by tier {head[head.period_measured].tier.value_counts().sort_index().to_dict()}",
       f"  by shape: {head['shape'].value_counts().to_dict()}", f"  blend risk: {head.blend_risk.value_counts().to_dict()}", f"  PM membership: {head.pm_member.value_counts().to_dict()}",
       f"independent recoveries of rows already in the published Skydex tables: {len(rec)}: {', '.join(rec.name)}", f"excluded: {len(exc)}: {exc.why.str[:40].value_counts().to_dict()}"]
open(os.path.join(OUT, "counts.txt"), "w").write("\n".join(txt) + "\n"); print("\n".join(txt))
pd.set_option("display.width", 260); pd.set_option("display.max_rows", 100)
print(head[["name", "tier", "f146", "P_orbital_or_pulsation_min", "e_P_orbital_or_pulsation_min", "period_measured", "semiamp_pct_d0", "semiamp_pct_d1", "depth1_pct_d0", "depth2_pct_d0", "depth1_pct_d1", "depth2_pct_d1", "nn_arcsec_d1", "nn_dmag_d1", "blend_risk", "next_alias_dchi2"]].round(2).to_string())
print(head[["name", "shape"]].assign(shape=head["shape"].str[:50]).to_string())
