"""pfac1084 only: approximate colour of the change from filters that were not observed on the same dates (change [10] of the rules file,
made after the pfac1084 results had been seen; the frozen rule B needs a colour from one pair of dates, which this field cannot give).
F087 change: 2026-10-14 -> 2026-12-06 (epochs 5 -> 11).  F129 change: 2026-10-07 -> 2026-12-01 (epochs 3 -> 10; 1 -> 10 or 8 -> 10 if 3 is missing).
Two colours are written: 'raw' (the two changes as measured) and 'shifted' (the F129 change moved to the F087 end date with the F129 slope between
2026-11-06 and 2026-12-01, which makes the colour redder for a source that keeps rising or keeps fading; not possible without the 11-06 epoch).
Fluxes are 0.3-arcsec aperture differences divided by the encircled energy of the empirical PSF, errors from the noise model.
usage: 19_pfac_colour.py     Output: work/tde/pfac1084/pfac_colour.csv"""
import tdelib as L, bblib as B
from tdelib import np, pd
f = "pfac1084"; D = L.field_dir(f); R = pd.read_parquet(D + "/rows.parquet"); R = R[R.kind == "real"]; EE = pd.read_csv(D + "/epsf_check.csv").set_index("filt").ee03
C = pd.read_csv(D + "/cand.csv"); oids = sorted(C[(C.kind == "real") & C.tier.isin([1, 2])].oid.unique()); EP = pd.read_csv(D + "/epochs.csv").set_index("epoch").mjd
thr = B.colour_ab(8000.0, "f087", "f129"); out = []
def pair(o, fl, a, b):
    r = R[(R.oid == o) & (R.filt == fl) & (R.ea == a) & (R.eb == b)]
    return (float(r.D03.iloc[0]) / EE[fl], float(r.sD.iloc[0]) / EE[fl]) if len(r) else (np.nan, np.nan)
for o in oids:
    Db, eb = pair(o, "f087", 5, 11); d = dict(oid=o, D_f087=Db, eD_f087=eb, thr=thr)
    for a in (3, 1, 8):
        Dr, er = pair(o, "f129", a, 10)
        if np.isfinite(Dr): break
    d.update(f129_pair="%d-10" % a if np.isfinite(Dr) else "", D_f129=Dr, eD_f129=er)
    D8, e8 = pair(o, "f129", 8, 10); slope = D8 / (EP[10] - EP[8]) if np.isfinite(D8) else np.nan; d.update(D_f129_8_10=D8, eD_f129_8_10=e8, f129_slope_nJy_per_day=slope)
    Drs = Dr + slope * (EP[11] - EP[10]) if np.isfinite(slope) and np.isfinite(Dr) else np.nan; d["D_f129_shifted"] = Drs
    for nm, x in (("raw", Dr), ("shifted", Drs)):
        s = np.sign(Db) if np.isfinite(Db) else np.nan
        if np.isfinite(Db) and np.isfinite(x) and abs(Db) > 3 * eb:
            if x * s > 2 * er: c = -2.5 * np.log10(abs(Db) / (x * s)); ce = 1.0857 * np.hypot(eb / abs(Db), er / abs(x)); k = "measured"
            else: c = -2.5 * np.log10(abs(Db) / max(x * s + 2 * er, 1e-9)); ce = np.nan; k = "bluer than"
            d.update({"colour_" + nm: c, "colour_err_" + nm: ce, "colour_kind_" + nm: k, "blue_" + nm: bool(c - (2 * ce if k == "measured" else 0) <= thr)})
        else: d.update({"colour_" + nm: np.nan, "colour_err_" + nm: np.nan, "colour_kind_" + nm: "not available", "blue_" + nm: None})
    out.append(d)
O = pd.DataFrame(out); O.to_csv(D + "/pfac_colour.csv", index=False); pd.set_option("display.width", 300); pd.set_option("display.max_columns", 40)
print("threshold F087-F129 <= %.2f (8000 K)" % thr); print(O.round(2).to_string(index=False))
