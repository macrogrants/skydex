"""Final candidate list for WFI02-05 after the adversarial review (findings-drafts/SKEPTIC_REVIEW_wfi02-05.md).
Rules (set after the review, disclosed):
  edge     : min distance to a detector edge over the night < 25 px (20 px + ~5 px dither throw) -> lower-confidence
  dropout  : two or more visit groups missing, or too few dither pairs for the dither test  -> lower-confidence
             (missing one group is ordinary: 25-33% of field stars do)
  pixel    : fails the pixel test at both radii (as 20618 on WFI01) -> removed; at one radius only (as 20392
             on WFI01) -> lower-confidence
  visual   : inspection of data/stamps_*/zoom_sheet.png; 16056 and 21273 (detector defects within 5 px), 16098 (WFI05: local background varies 19x over the night, extra
             diffuse light in the bright frame) and 19181 (WFI03: in a diffuse glow, local background 3x the field's) -> lower-confidence
  Gaia DR4 : 4659 (WFI02) is flagged VARIABLE in Gaia DR4 -> known, not claimed
  27743    : near the cut, fails an interleaved half and marginal pixel ratio              -> lower-confidence
  neighbour: stars whose neighbour test had no neighbour with >= 30 points ("not tested") get the L4 reference catalogue
             searched within 3": nearest source, its separation, flux ratio and flags are recorded. A source more than
             3x brighter within 2" while the neighbour test is untested -> lower-confidence.
Inputs: data/vet_*, pixcheck_*, split_half_1054.csv, lightcurves_*_sat. Output: data/final_wfi02-05.csv"""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "."); from roman_agent import data
V = pd.read_csv("data/vetted_all_1054_wfi01-05.csv", dtype={"det": str}); V["det"] = V.det.str.zfill(2)
S = pd.read_csv("data/split_half_1054.csv", dtype={"det": str}); S["det"] = S.det.str.zfill(2)
V = V.merge(S[["det", "star", "both"]].rename(columns={"both": "split_half_both"}), on=["det", "star"], how="left")
V = V[V.det != "01"].copy()
rows = []
for det in ("02", "03", "04", "05"):
    lc = pd.read_parquet(f"data/lightcurves_1054_wfi{det}_sat.parquet", columns=["exposure", "start", "star", "x_psf", "y_psf", "psf_flux"])
    e = lc.groupby("exposure").start.min().sort_values(); G = pd.Series(((e.diff().dt.total_seconds().fillna(0) > 600).cumsum()).values, index=e.index)
    ref_exp = e.index[0]
    cat = pd.read_parquet(data.fetch(f"roman/public/1054/L4/{ref_exp}_cat.parquet"),
                          columns=["ra", "dec", "psf_flux", "flags" if False else "image_flags", "psf_flags", "warning_flags"])
    for r in V[V.det == det].itertuples():
        g = lc[lc.star == r.star]
        edge = float(np.min([g.x_psf.min(), g.y_psf.min(), 4087 - g.x_psf.max(), 4087 - g.y_psf.max()]))
        missing = sorted(set(range(10)) - set(G.reindex(g.exposure).values))
        nb = {}
        if r.nb_corr_max == 0 or pd.isna(r.dither_r):
            d = np.hypot((cat.ra - r.ra) * np.cos(np.radians(r.dec)), cat.dec - r.dec) * 3600
            m = cat[(d > 0.15) & (d < 3)].assign(sep=d[(d > 0.15) & (d < 3)]).sort_values("sep")
            fl = g.psf_flux.median()
            nb = dict(l4_nb_within3=len(m), l4_nb_nearest_sep=round(float(m.sep.iloc[0]), 2) if len(m) else np.nan,
                      l4_nb_brightest_ratio=round(float(m.psf_flux.max() / fl), 2) if len(m) else np.nan,
                      l4_bright_within2=int(((m.sep < 2) & (m.psf_flux > 3 * fl)).sum()),
                      l4_nb_flagged=int(((m.psf_flags != 0) | (m.image_flags & 2 > 0)).sum()) if len(m) else 0)
        rows.append(dict(det=det, star=r.star, edge_px=round(edge, 1), missing_groups=",".join(map(str, missing)), **nb))
    data.ROOT.joinpath("cache").exists() and [p.unlink() for p in data.ROOT.joinpath("cache").rglob(f"*{ref_exp}_cat.parquet")]
F = V.merge(pd.DataFrame(rows), on=["det", "star"])
F["neighbour_test"] = np.where(F.nb_corr_max == 0, "not tested (no neighbour with >= 30 points)", "done")
F["dither_test"] = np.where(F.dither_r.isna(), "not tested (< 4 dither pairs)", "done")
reasons = []
for r in F.itertuples():
    why = []
    if r.status == "known (canary)": reasons.append("known"); continue
    if (r.det, r.star) == ("02", 4659): reasons.append("known: Gaia DR4 phot_variable_flag VARIABLE (scripts/gaia_dr4_check.py)"); continue
    half = 0.5 * (r.catalog_ratio - 1)
    fail2, fail3 = (r.pixel_ratio_r2 - 1) < half, (r.pixel_ratio_r3 - 1) < half
    if fail2 and fail3: reasons.append("removed: pixel test fails at both radii"); continue
    if fail2 or fail3: why.append(f"pixel test fails at r = {2 if fail2 else 3} px only")
    if r.edge_px < 25: why.append(f"edge {r.edge_px:.0f} px")
    if r.missing_groups.count(",") >= 1 or r.dither_test != "done": why.append(f"dropouts (missing groups {r.missing_groups or 'none'}; dither {r.dither_test})")
    if r.neighbour_test != "done" and getattr(r, "l4_bright_within2", 0) and r.l4_bright_within2 > 0: why.append("untested neighbour > 3x brighter within 2 arcsec")
    if r.star == 27743 and r.det == "02": why.append("near cut + split half + marginal pixel")
    if (r.det, r.star) == ("05", 16098): why.append("visual: varying local background")
    if (r.det, r.star) == ("03", 19181): why.append("visual: in diffuse glow")
    if (r.det, r.star) == ("05", 16056): why.append("visual: masked/saturated pixel block ~5 px away in both exposures")
    if (r.det, r.star) == ("05", 21273): why.append("visual: bright detector bar ~4 px away in both exposures")
    if isinstance(r.flags, str) and r.flags: why.append(r.flags)
    reasons.append(("lower-confidence: " + "; ".join(why)) if why else "strong")
F["final"] = reasons
F.to_csv("data/final_wfi02-05.csv", index=False)
print(F.final.str.split(":").str[0].value_counts().to_dict())
print(F[F.final != "strong"][["det", "star", "final"]].to_string(index=False))
print(F[F.neighbour_test != "done"][["det", "star", "final", "l4_nb_within3", "l4_nb_nearest_sep", "l4_nb_brightest_ratio", "l4_nb_flagged"]].to_string(index=False))
