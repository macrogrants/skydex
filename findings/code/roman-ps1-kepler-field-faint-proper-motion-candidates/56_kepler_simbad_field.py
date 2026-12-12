"""Field C: SIMBAD objects of the classes this search aims at (white dwarfs, brown dwarfs, low-mass stars, and stars with a
catalogued motion of 60 mas/yr or more) inside the field, and what the search did with each of them (run after the selection is frozen).
One box query per 2 deg of declination to the SIMBAD mirror at Harvard (TAP, table basic).
usage: 56_kepler_simbad_field.py     out: work/pm/kepler1087/simbad_field.csv, simbad_field.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
from scipy.spatial import cKDTree
OUT = W + "/" + os.environ.get("PM_FIELD", "kepler1087"); SIMBAD = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"; AS = np.radians(1 / 3600.)
def xyz(ra, dec):
    a, d = np.radians(ra), np.radians(dec); return np.c_[np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)]
C = pd.read_csv(W + "/kepler1087/cones.csv"); r0, r1, d0, d1 = C.ra.min() - 1.0, C.ra.max() + 1.0, C.dec.min() - 0.6, C.dec.max() + 0.6; parts = []; fail = 0
for a in np.arange(np.floor(d0), d1, 2.0):
    q = ("SELECT main_id, ra, dec, otype, pmra, pmdec, pm_bibcode, coo_bibcode FROM basic WHERE dec BETWEEN %.2f AND %.2f AND ra BETWEEN %.2f AND %.2f AND "
         "(otype IN ('WD*','WD?','BD*','BD?','LM*','LM?') OR (pmra*pmra + pmdec*pmdec >= 3600))" % (a, a + 2.0, r0, r1))
    try: parts.append(tap_sync(SIMBAD, q, "simbad field box", tries=2, timeout=120))
    except Exception as ex: fail += 1; print("box failed", a, str(ex)[:80])
S = pd.concat(parts, ignore_index=True).drop_duplicates("main_id"); S["pm"] = np.hypot(S.pmra.astype(float), S.pmdec.astype(float))
# every first-epoch object with a Roman counterpart (obj), its cleaning flags (flags_all) and, where kept, its selection row (sel_all)
O = pd.read_parquet(OUT + "/obj.parquet", columns=["idx", "raMean", "decMean", "gclass", "pmE", "pmN", "mag", "G", "gMeanPSFMag", "iMeanPSFMag"])
O = O.merge(pd.read_parquet(OUT + "/flags_all.parquet", columns=["idx", "dmag", "base", "compact", "rep_ok", "magwin", "clean", "n_good"]), on="idx", how="left")
O = O.merge(pd.read_parquet(OUT + "/sel_all.parquet", columns=["idx", "sel", "S", "mu"]), on="idx", how="left"); O["sel"] = O.sel.fillna(False).astype(bool)
for c in ("base", "compact", "rep_ok", "magwin", "clean"): O[c] = O[c].fillna(False).astype(bool)
O["mu"] = np.hypot(O.pmE, O.pmN)
t = cKDTree(xyz(O.raMean.values, O.decMean.values)); ep = 2012.1
# SIMBAD positions are for 2000.0 where a motion is given (ICRS, Gaia-based ones are propagated to 2000): move to the PS1 epoch before matching
ra = S.ra.values + np.nan_to_num(S.pmra.values.astype(float)) * (ep - 2000.0) / 3.6e6 / np.cos(np.radians(S.dec.values)); dec = S.dec.values + np.nan_to_num(S.pmdec.values.astype(float)) * (ep - 2000.0) / 3.6e6
d, j = t.query(xyz(ra, dec)); d = d / AS; ok = d < 1.5
for c in ("idx", "gclass", "clean", "base", "compact", "rep_ok", "magwin", "dmag", "sel", "n_good", "pmE", "pmN", "mu", "S", "mag", "G"): S[c] = np.where(ok, O[c].values[j].astype(float), np.nan)
S["g_i"] = np.where(ok & (O.gMeanPSFMag.values[j] > 0) & (O.iMeanPSFMag.values[j] > 0), O.gMeanPSFMag.values[j] - O.iMeanPSFMag.values[j], np.nan)
S["sep_ps1"] = np.where(ok, d, np.nan); S["in_table"] = ok
conf = pd.read_csv(OUT + "/products/kepler_confirmed_all.csv"); lst = pd.read_csv(OUT + "/products/kepler_candidates.csv")
S["confirmed"] = S.idx.isin(conf.idx); S["listed"] = S.idx.isin(lst.idx)
S.round({"pm": 2, "pmE": 2, "pmN": 2, "mu": 2, "S": 1, "mag": 2, "G": 2, "sep_ps1": 2, "dmag": 2, "g_i": 2}).to_csv(OUT + "/simbad_field.csv", index=False)
txt = ["SIMBAD field query (Harvard mirror, %s UTC): %d box queries, %d failed; %d objects (white dwarf, brown dwarf, low-mass star classes, or catalogued motion >= 60 mas/yr)" % (time.strftime("%Y-%m-%d %H:%M", time.gmtime()), len(parts) + fail, fail, len(S)),
       "by class: %s" % S.otype.value_counts().head(12).to_dict(),
       "with a first-epoch object having a Roman counterpart within 1.0\": %d; of these Gaia with motion %d, Gaia two-parameter %d, no Gaia source %d" % (ok.sum(), (S.gclass == 2).sum(), (S.gclass == 1).sum(), (S.gclass == 0).sum())]
wdm = ok & S.otype.isin(["WD*", "WD?"]) & (S.gclass == 2); o4 = wdm & (S.base == 1) & (S.compact == 1) & (S.rep_ok == 1) & (S.mag >= 16)
txt.append("COST OF THE CLEANING RULES ON KNOWN WHITE DWARFS (SIMBAD WD* and WD?, Gaia with motion, with a Roman counterpart): %d; passing every rule but the magnitude window %d; of these inside the window %d (%.2f); "
           "inside the window by g-i: %s" % (wdm.sum(), o4.sum(), (o4 & (S.magwin == 1)).sum(), (o4 & (S.magwin == 1)).sum() / max(o4.sum(), 1),
                                            "; ".join("%s: %d of %d" % (lab, (o4 & (S.magwin == 1) & (S.g_i >= a) & (S.g_i < b)).sum(), (o4 & (S.g_i >= a) & (S.g_i < b)).sum()) for a, b, lab in ((-3, -0.3, "< -0.3"), (-0.3, 0.0, "-0.3 to 0"), (0.0, 0.4, "0 to 0.4"), (0.4, 0.8, "0.4 to 0.8"), (0.8, 5, "> 0.8")))))
txt.append("   F146 minus the reddest Pan-STARRS1 band for those white dwarfs: median %.2f (5-95%% %.2f to %.2f); the window is -2.0 to +0.8" % (S.dmag[o4].median(), S.dmag[o4].quantile(0.05), S.dmag[o4].quantile(0.95)))
m = S[ok & (S.gclass == 2) & S.pm.between(20, 67) & (S.clean == 1)]
txt.append("SIMBAD objects with a catalogued motion of 20 to 67 mas/yr, clean, Gaia with motion (positive control): %d; selected by the two-epoch cut %d; motion within max(5 mas/yr, 20%%) of the SIMBAD value %d" %
           (len(m), (m.sel == 1).sum(), (np.hypot(m.pmE - m.pmra.astype(float), m.pmN - m.pmdec.astype(float)) < np.maximum(5, 0.2 * m.pm)).sum()))
tg = S[ok & S.gclass.isin([0, 1])]
txt.append("SIMBAD objects matched to a target-class object (no Gaia motion): %d; with a SIMBAD motion %d; selected %d; confirmed %d; in the published list %d" % (len(tg), tg.pm.notna().sum(), (tg.sel == 1).sum(), tg.confirmed.sum(), tg.listed.sum()))
for _, r in tg.sort_values("mu", ascending=False).head(40).iterrows():
    txt.append("   %-28s %-4s SIMBAD pm (%s, %s) %s | this search: F146 %.2f, (%.1f, %.1f) mas/yr, S %.1f, selected %s, confirmed %s, listed %s" % (r.main_id, r.otype, r.pmra, r.pmdec, r.pm_bibcode, r.mag, r.pmE, r.pmN, r.S, bool(r.sel), r.confirmed, r.listed))
open(OUT + "/simbad_field.txt", "w").write("\n".join(txt) + "\n"); print("\n".join(txt))
