#!/usr/bin/env python
"""Step 12: final catalogue files, positions file and summary tables.

work/lmcvar/catalogue/
  periodic_<class>.csv        periodic variables, one file per class (delta Sct split by date-A status to stay < 500 KB)
  eclipse_events.csv          date-B dip (eclipse-like event) stars without a period
  positions.csv               ra, dec, class code, F146 for a sky map (periodic + events)
  rejected_periodic.csv       copies of neighbours and aperture/PSF-inconsistent stars (not in the catalogue)
  slow_variables.csv          stars whose strongest periodicity is slower than 8.5 h (not in the catalogue)
  dips_dateA_only_unvetted.csv
  summary_*.csv               counts, purity and completeness tables
Columns of periodic_*.csv:
  id        RLMCV dd-ssssss (detector, reference-star id of the date-B light-curve set)
  ra, dec   ICRS degrees (Roman reference catalogue)
  f146      mean F146 AB magnitude;  col = F062 - F158 (AB, program 1006), empty if not measured
  P_h, eP_h period and formal 1-sigma error in hours (EW/EA: orbital period 2/f; others 1/f)
  amp       peak-to-peak amplitude of the 4-harmonic fit, fraction of the mean flux
  cls       DSCT, RRL, EW, EA, ROT/ELL, UNCL;  note = sub-label
  Z         periodogram statistic on date B (threshold 19.0)
  dA        date-A test: C confirmed, N measured and not confirmed, - not measurable (off the date-A footprint / invalid)
  pix       pixel-level test where the star lies in a downloaded strip: C variability reproduced and centred on the star,
            O reproduced but centred elsewhere, N not reproduced, empty = not in the pixel sample
  fl        b in the earlier by-catch list; m second independent period; s frequency in a comb bin of the sub-dither
            (kept below 38 c/d); a alternate cycles differ (period may be twice the listed one)
  known     catalogue counterpart(s); empty = in none of OGLE-IV/III, Gaia DR3 variables, VSX, EROS-2, MACHO, VMC, SIMBAD
  near      catalogues with a variable of a different star within the match radius
"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V

SEL = os.path.join(V.W, "sel"); PIX = os.path.join(V.W, "pix"); OUT = os.path.join(V.W, "catalogue"); os.makedirs(OUT, exist_ok=True)
PRI = ["OGLE4", "OGLE3", "GaiaDR3var", "VSX", "EROS2", "MACHO", "VMC", "SIMBAD"]

if __name__ == "__main__":
    M = pd.read_parquet(os.path.join(SEL, "catalogue_periodic.parquet")); X = pd.read_parquet(os.path.join(SEL, "xmatch_stars.parquet"))
    M = M.merge(X, on=["det", "sid"], how="left")
    def known(r):
        out = []
        for c in PRI:
            if r["x_" + c]: out.append(r["x_" + c].split(";")[0] if c != "MACHO" else "MACHO " + r["x_" + c].split(";")[0])
        return out[0] + (f" +{len(out) - 1}" if len(out) > 1 else "") if out else ""
    M["known"] = M.apply(known, axis=1)
    # pixel flags
    pf = os.path.join(PIX, "verify_final.csv"); M["pix"] = ""
    if os.path.exists(pf):
        R = pd.read_csv(pf); R = R[~R.kind.isin(["quiet", "skydex"])]
        R["pix"] = np.where(~R.var_ok, "N", np.where(R.loc_final == "on_target", "C", np.where(R.loc_final == "off_target", "O", "V")))
        M = M.drop(columns="pix").merge(R[["det", "sid", "pix"]].drop_duplicates(["det", "sid"]), on=["det", "sid"], how="left"); M["pix"] = M.pix.fillna("")
    M["dA"] = np.where(M.A_conf, "C", np.where(M.A_meas, "N", "-"))
    M["fl"] = np.where(M.in_bycatch, "b", "") + np.where(M.multi, "m", "") + np.where(M.spikebin, "s", "") + np.where(M.alt2P, "a", "")
    C = pd.DataFrame(dict(id=M.name, ra=M.ra.round(6), dec=M.dec.round(6), f146=M.mag.round(2), col=M.col.round(2),
                          P_h=(M.P_d * 24).map(lambda v: f"{v:.5f}"), eP_h=(M.P_err_d * 24).map(lambda v: f"{v:.5f}"), amp=M.p2p.round(4),
                          cls=M.cls, note=M.note, Z=M.Z.round(1), dA=M.dA, pix=M.pix, fl=M.fl, known=M.known, near=M.near.fillna("")))
    C = C.sort_values(["cls", "ra"]).reset_index(drop=True)
    sizes = {}
    for cls, g in C.groupby("cls"):
        tag = cls.replace("/", "_").lower()
        parts = [(tag, g)] if cls != "DSCT" else [("dsct_dateA_confirmed", g[g.dA == "C"]), ("dsct_dateA_not_confirmed", g[g.dA == "N"]), ("dsct_dateA_not_measurable", g[g.dA == "-"])]
        for t, gg in parts:
            fn = os.path.join(OUT, f"periodic_{t}.csv"); gg.to_csv(fn, index=False); sizes[os.path.basename(fn)] = (len(gg), os.path.getsize(fn))
    # eclipse events
    D = pd.read_parquet(os.path.join(SEL, "catalogue_dips.parquet")); XD = pd.read_parquet(os.path.join(SEL, "xmatch_dips.parquet"))
    D["known"] = [x.split(";")[0] if x else "" for x in XD.xmatch.values]
    D["pix"] = ""
    vd = os.path.join(PIX, "verify_dips.csv")
    if os.path.exists(vd):
        R = pd.read_csv(vd); R["pix"] = np.where(~R.dip_ok, "N", np.where(R.on_target, "C", "O"))
        D = D.drop(columns="pix").merge(R[["det", "sid", "pix"]].rename(columns={"det": "B_det", "sid": "B_sid"}).drop_duplicates(["B_det", "B_sid"]), on=["B_det", "B_sid"], how="left"); D["pix"] = D.pix.fillna("")
    E = pd.DataFrame(dict(id=D.name, ra=D.ra.round(6), dec=D.dec.round(6), f146=D.mag.round(2), col=D.col.round(2), t_mid_mjd=D.t_mid.round(4), depth=D.depth.round(3),
                          dur_h=D.dur_h.round(2), n_events=D.n_events, S=D.S.round(1), dipA=np.where(D.both_dates, "Y", ""), pix=D.pix, known=D.known)).sort_values("ra")
    fn = os.path.join(OUT, "eclipse_events.csv"); E.to_csv(fn, index=False); sizes["eclipse_events.csv"] = (len(E), os.path.getsize(fn))
    # positions for a sky map
    code = {"DSCT": "D", "RRL": "R", "EW": "W", "EA": "A", "ROT/ELL": "O", "UNCL": "U"}
    P = pd.concat([pd.DataFrame(dict(ra=C.ra.round(5), dec=C.dec.round(5), cls=C.cls.map(code), f146=C.f146.round(1))),
                   pd.DataFrame(dict(ra=E.ra.round(5), dec=E.dec.round(5), cls="E", f146=E.f146.round(1)))])
    P["f146"] = P.f146.astype(float).map(lambda v: f"{v:.1f}")
    fn = os.path.join(OUT, "positions.csv"); P.to_csv(fn, index=False); sizes["positions.csv"] = (len(P), os.path.getsize(fn))
    # supplementary lists
    for src, dst, cols in (("rejected_periodic.parquet", "rejected_periodic.csv", None), ("slow_variables.parquet", "slow_variables.csv", ["det", "sid", "ra", "dec", "mag", "Z", "amp"]),
                           ("dips_dateA_only_unvetted.parquet", "dips_dateA_only_unvetted.csv", ["name", "ra", "dec", "mag", "t_mid", "depth", "dur_h", "S"])):
        t = pd.read_parquet(os.path.join(SEL, src)); t = t[cols] if cols else t
        for c in t.columns:
            if t[c].dtype.kind == "f": t[c] = t[c].round(6 if c in ("ra", "dec") else 4)
        fn = os.path.join(OUT, dst); t.to_csv(fn, index=False); sizes[dst] = (len(t), os.path.getsize(fn))
    # summary: counts by class
    M["new"] = M.known == ""
    S = M.groupby("cls").agg(n=("cls", "size"), not_in_catalogues=("new", "sum"), in_bycatch=("in_bycatch", "sum"), dateA_measured=("A_meas", "sum"), dateA_confirmed=("A_conf", "sum"),
                             med_f146=("mag", "median"), med_P_h=("Ph", "median"), med_amp=("p2p", "median")).round(3)
    S.loc["ALL"] = [len(M), M.new.sum(), M.in_bycatch.sum(), M.A_meas.sum(), M.A_conf.sum(), M.mag.median(), M.Ph.median(), M.p2p.median()]
    S["dateA_conf_frac"] = (S.dateA_confirmed / S.dateA_measured).round(3)
    S.to_csv(os.path.join(OUT, "summary_classes.csv"))
    pd.set_option("display.width", 250)
    print(S.to_string())
    print(f"eclipse-event stars: {len(E)}; not in catalogues: {int((E.known == '').sum())}; with a date-A dip: {int((E.dipA == 'Y').sum())}")
    # fraction of catalogue stars already known, by magnitude
    kb = M.groupby(pd.cut(M.mag, [16, 19, 20, 20.5, 21, 21.5, 22, 22.5, 24])).agg(n=("new", "size"), known=("new", lambda x: int((~x).sum())))
    kb["known_frac"] = (kb.known / kb.n).round(3); kb.to_csv(os.path.join(OUT, "summary_known_by_mag.csv")); print(kb.to_string())
    k2 = M.assign(mb=pd.cut(M.mag, [16, 20, 21, 21.5, 22, 24]), ab=pd.cut(M.p2p, [0, 0.02, 0.05, 0.1, 1])).groupby(["mb", "ab"], observed=False).new.agg(n="size", known=lambda x: int((~x).sum()))
    k2["known_frac"] = (k2.known / k2.n).round(3); k2.to_csv(os.path.join(OUT, "summary_known_by_mag_amp.csv")); print(k2.to_string())
    for f in ("cutflow.csv", "dips_cutflow.csv", "dateA_summary.csv", "xmatch_catalogs.csv", "eff_sin_mag_amp.csv", "eff_sin_period_amp.csv", "eff_sin_snr.csv", "eff_ecl_mag_depth.csv",
              "eff_ecl_period_depth.csv", "spikes.csv"):
        if os.path.exists(os.path.join(SEL, f)): pd.read_csv(os.path.join(SEL, f)).to_csv(os.path.join(OUT, "summary_" + f), index=False)
    print("files (rows, bytes):"); [print(f"  {k:42s} {v[0]:7d} {v[1]:9d}") for k, v in sizes.items()]
