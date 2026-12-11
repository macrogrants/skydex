#!/usr/bin/env python
"""Step 10: classification of the periodic survivors and assembly of the working catalogues.

Rules were fixed on 2026-12-11 after looking at where the OGLE-classified stars of the sample (193 delta Sct,
172 RRc, 74 eclipsing) fall in the feature space; they are a description, not a selection (CUTS.md).

  s2      = S/N of the second harmonic (A2 / its formal error)
  shape   = 'ecl'  if s2 >= 4 and |phi21 - pi| <= 0.6         (symmetric curve with sharp minima; OGLE ECL: 2.9-3.3)
            'saw'  if s2 >= 4 and 0.5 <= phi21 <= 2.4          (fast rise, slow decline; OGLE DSCT 0.8-1.7, RRc 1.1-2.1)
            'sin'  if s2 < 4                                   (no measurable harmonic)
            'other' otherwise
  strip   = -0.85 <= F062-F158 <= -0.10 and 19.0 <= F146 <= 22.6      (where the detected fraction is elevated;
            OGLE DSCT of the sample: colour -0.70..-0.14)
  HB      = 19.3 <= F146 <= 20.2 and -0.80 <= colour <= 0.20          (OGLE RRc of the sample)

  EW   contact / short-period eclipsing binary: shape 'ecl'                              P_orb = 2/f
  EA   detached-like: shape 'ecl' and the 2P model spends < 30% of the cycle below mid-level     P_orb = 2/f
  RRL  HB and P >= 4.8 h and peak-to-peak >= 5% and shape in (saw, sin, other)           P = 1/f
  DSCT strip and P < 6 h and shape in (saw, sin, other), not RRL                         P = 1/f
       (delta Sct / SX Phe; 'HADS' note if peak-to-peak >= 10% and shape 'saw')
  ROT/ELL  shape 'sin' or 'other', redder than the strip (colour > -0.10): rotational modulation or ellipsoidal /
       contact binary with equal minima (then P_orb = 2/f); period quoted as 1/f
  UNCL everything else (blueward of the strip, strip stars with P >= 6 h, no colour available)
Outputs: work/lmcvar/sel/catalogue_periodic.parquet, catalogue_dips.parquet
"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V

SEL = os.path.join(V.W, "sel"); DM = 18.48

if __name__ == "__main__":
    th = json.load(open(os.path.join(SEL, "thresholds.json")))
    C = pd.read_parquet(os.path.join(SEL, "cand_periodic.parquet")); F = pd.read_parquet(os.path.join(SEL, "features.parquet"))
    col = pd.read_parquet(os.path.join(V.W, "colors.parquet"))
    M = C.merge(F, on=["det", "sid"]).merge(col, on=["det", "sid"], how="left")
    # A6: copies and stars failing the aperture/PSF amplitude test go to the rejected list
    rej = M[M["copy"] | M.blend_flag].copy(); rej["reason"] = np.where(rej["copy"], "copy of a brighter neighbour (same frequency within 2 arcsec)", "aperture/PSF amplitude ratio outside [0.5, 1.6]")
    rej[["det", "sid", "ra", "dec", "mag", "f", "Z", "amp", "ap_ratio", "nb_sep", "nb_sid", "reason"]].to_parquet(os.path.join(SEL, "rejected_periodic.parquet"))
    print("rejected:", rej.reason.value_counts().to_dict())
    M = M[~M["copy"] & ~M.blend_flag].reset_index(drop=True)
    M["col"] = M.m_f062 - M.m_f158
    M["col2"] = M.m_f062 - M.m_f106
    M["Ph"] = 24 / M.f_ref
    M["s2"] = M.R21 * M.A1 / (M.sres * np.sqrt(2.0 / M.nval))
    dphi = np.abs(((M.phi21 - np.pi) + np.pi) % (2 * np.pi) - np.pi)
    M["shape"] = np.where(M.s2 < 4, "sin", np.where(dphi <= 0.6, "ecl", np.where((M.phi21 >= 0.5) & (M.phi21 <= 2.4), "saw", "other")))
    strip = (M.col >= -0.85) & (M.col <= -0.10) & (M.mag >= 19.0) & (M.mag <= 22.6)
    hb = (M.mag >= 19.3) & (M.mag <= 20.2) & (M.col >= -0.80) & (M.col <= 0.20)
    nocol = ~np.isfinite(M.col)
    cls = np.full(len(M), "UNCL", dtype=object)
    notecl = M["shape"] != "ecl"
    red = notecl & (M.col > -0.10)
    cls[red.values] = "ROT/ELL"
    d = notecl & strip & (M.Ph < 6); cls[d.values] = "DSCT"
    r = notecl & hb & (M.Ph >= 4.8) & (M.p2p >= 0.05); cls[r.values] = "RRL"
    # low-amplitude strip stars: phi21 is noisy (its distribution is nearly flat for peak-to-peak < 5%), so the 'ecl'
    # shape is accepted there only with peak-to-peak >= 5% or significantly unequal alternate minima (Fodd >= 10)
    weak = (M["shape"] == "ecl") & strip & (M.Ph < 6) & (M.p2p < 0.05) & (M.Fodd < 10)
    M.loc[weak, "shape"] = "ecl?"
    d2 = weak; cls[d2.values] = "DSCT"
    e = M["shape"] == "ecl"; cls[e.values] = "EW"
    cls[(e & (M.w50_2P < 0.30)).values] = "EA"
    M["cls"] = cls
    M["note"] = ""
    M.loc[(M.cls == "DSCT") & (M.p2p >= 0.10) & (M["shape"] == "saw"), "note"] = "HADS"
    M.loc[M["shape"] == "ecl?", "note"] = "symmetric, sharp minima"
    M.loc[(M.cls == "UNCL") & nocol, "note"] = "no colour"
    M.loc[(M.cls == "UNCL") & ~nocol & (M.col < -0.85), "note"] = "blue of strip"
    M.loc[(M.cls == "UNCL") & strip & (M.Ph >= 6), "note"] = "strip, P>=6h"
    M.loc[(M.cls == "UNCL") & ~nocol & (M.note == ""), "note"] = "outside strip magnitude range"
    # alternate cycles differ significantly although the curve at 1/f is not eclipse-shaped: the period may be 2/f
    alt = ~M.cls.isin(["EW", "EA", "DSCT", "RRL"]) & (M.Fodd >= 30) & (M.depth2 < 0.9 * M.depth1)
    M["alt2P"] = alt
    isbin = M.cls.isin(["EW", "EA"])
    M["P_d"] = np.where(isbin, 2 / M.f_ref, 1 / M.f_ref)
    M["P_err_d"] = np.where(isbin, 2, 1) * M.sig_P_d
    M["M146"] = M.mag - DM
    # second independent periodicity (multi-mode flag): second-highest in-band peak, not a harmonic / subharmonic
    T = th["T_B"]
    z2 = (M.nval - th["npar"]) / 2.0 * M.p2nd / np.maximum(1 - M.p - M.p2nd, 1e-6)
    rat = M.f2nd / M.f
    harm = (np.abs(rat - 2) < 0.05) | (np.abs(rat - 0.5) < 0.03) | (np.abs(rat - 3) < 0.08) | (np.abs(rat - 1.5) < 0.04) | (np.abs(rat - 1 / 3) < 0.02)
    M["multi"] = (z2 >= th["Z0"]) & ~harm; M["Z2"] = z2
    M["name"] = ["RLMCV " + d_[3:] + "-" + str(s_).zfill(6) for d_, s_ in zip(M.det, M.sid)]
    M.to_parquet(os.path.join(SEL, "catalogue_periodic.parquet"))
    pd.set_option("display.width", 250)
    print(f"periodic catalogue: {len(M)}"); print(M.cls.value_counts().to_string())
    print(M.groupby("cls")[["Ph", "mag", "col", "p2p", "A_meas", "A_conf", "in_bycatch", "multi", "spikebin"]].agg(
        {"Ph": "median", "mag": "median", "col": "median", "p2p": "median", "A_meas": "sum", "A_conf": "sum", "in_bycatch": "sum", "multi": "sum", "spikebin": "sum"}).round(3).to_string())
    print(M.groupby(["cls", "shape"]).size().unstack(fill_value=0).to_string())
    print(M[M.cls == "UNCL"].note.value_counts().to_string())

    # ---- dips: one row per star and date; merge dates by position
    D = pd.read_parquet(os.path.join(SEL, "cand_dips.parquet")); D = D[(D.kind == "dip") & D.pass_all].reset_index(drop=True)
    D = D.merge(col, on=["det", "sid"], how="left") if False else D
    # colours exist for date-B reference stars only; attach by position for both dates
    refB = pd.concat([pd.read_parquet(os.path.join(V.W, "s1", f"{x}_d1_stars.parquet"), columns=["det", "sid", "ra", "dec"]) for x in V.DETS], ignore_index=True)
    from scipy.spatial import cKDTree
    def unit(ra, dec):
        ra, dec = np.radians(ra), np.radians(dec); return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]
    t = cKDTree(unit(refB.ra.values, refB.dec.values)); dd, j = t.query(unit(D.ra.values, D.dec.values), distance_upper_bound=2 * np.sin(np.radians(0.3 / 3600) / 2)); ok = np.isfinite(dd)
    D["B_det"] = ""; D["B_sid"] = -1; D.loc[ok, "B_det"] = refB.det.values[j[ok]]; D.loc[ok, "B_sid"] = refB.sid.values[j[ok]]
    cc = col.rename(columns={"det": "B_det", "sid": "B_sid"})[["B_det", "B_sid", "m_f062", "m_f106", "m_f158"]]
    D = D.merge(cc, on=["B_det", "B_sid"], how="left"); D["col"] = D.m_f062 - D.m_f158
    key = D.B_det + "_" + D.B_sid.astype(str); key[D.B_sid < 0] = "A_" + D.det[D.B_sid < 0] + "_" + D.sid[D.B_sid < 0].astype(str)
    D["star"] = key
    nd = D.groupby("star").date.nunique(); D["both_dates"] = D.star.map(nd) == 2
    D["name"] = ["RLMCE " + (b[3:] if s >= 0 else "A" + d_[3:]) + "-" + str(s if s >= 0 else s0).zfill(6) for b, s, d_, s0 in zip(D.B_det, D.B_sid, D.det, D.sid)]
    D["dur_h"] = D.w_exp * (1.9665 / 60)
    # Date-A-only dips are not catalogued: the date-A pointing drifts steadily, so a bad pixel crossing a star gives
    # an isolated dip, and only 7 of the 178 OGLE eclipsing binaries with a date-A dip pass the rules against 220 of 547
    # on date B.  They are kept in a separate unvetted list; a date-A dip of a date-B dip star is a confirmation flag.
    D[(D.date == 0) & ~D.both_dates].to_parquet(os.path.join(SEL, "dips_dateA_only_unvetted.parquet"))
    nA = int(((D.date == 0) & ~D.both_dates).sum())
    D = D[D.date == 1].reset_index(drop=True)
    print(f"date-A-only dip rows moved to the unvetted list: {nA}")
    D.to_parquet(os.path.join(SEL, "catalogue_dips.parquet"))
    print(f"\ndip catalogue (date B): {len(D)} stars; with a dip on date A as well: {int(D.both_dates.sum())}")
    print("events per star-date:", D.n_events.value_counts().sort_index().to_dict())
    print(D[["mag", "depth", "dur_h", "S", "col"]].describe(percentiles=[.1, .5, .9]).round(3).T.to_string())
