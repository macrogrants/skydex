"""Blind recovery of catalogued objects: SIMBAD brown dwarfs, white dwarfs, low-mass stars and proper-motion stars in the
COSMOS field against the default and wide channels. Output work/pm/cosmos/simbad_recovery.csv / .txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmcore import *
O = W + "/cosmos"
q = ("SELECT main_id, otype, ra, dec, pmra, pmdec, pm_bibcode, sp_type, nbref FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), BOX('ICRS', 150.25, 2.27, 1.3, 1.3)) = 1 "
     "AND (otype IN ('BD*','BD?','WD*','WD?','LM*','LM?','PM*','HV*') OR sp_type LIKE 'L%' OR sp_type LIKE 'T%' OR sp_type LIKE 'D%' OR sp_type LIKE 'M%')")
S = tap_sync("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", q, ctx="simbad_field")
S.to_csv(O + "/simbad_field.csv", index=False)
T = pd.read_parquet(O + "/pm_all.parquet"); P = pd.read_csv(O + "/verify_wide.csv"); RO = pd.read_parquet(O + "/roman_orphans.parquet")
M = pd.read_parquet(O + "/roman_master.parquet"); ra0, dec0 = M.ra0[0], M.dec0[0]; Mr = M[M.nexp >= 2]
# SIMBAD positions are near J2000 (or Gaia 2016); search with a radius that allows for the motion to 2026.9
sx, sy = tan_project(S.ra, S.dec, ra0, dec0)
pm = np.hypot(S.pmra.fillna(0), S.pmdec.fillna(0))
rows = []
tT = cKDTree(np.c_[T.rx, T.ry]); tP = cKDTree(np.c_[tan_project(P.ra, P.dec, ra0, dec0)].T) if False else None
px, py = tan_project(P.ra, P.dec, ra0, dec0); mx, my = Mr.xi.values, Mr.eta.values; tM = cKDTree(np.c_[mx, my])
for k in range(len(S)):
    # predicted 2026.9 position for both possible catalogue epochs (2000 and 2016)
    best = None
    for ep in (2000.0, 2016.0):
        x = sx[k] + np.nan_to_num(S.pmra[k]) * (2026.9 - ep) / 1e3; y = sy[k] + np.nan_to_num(S.pmdec[k]) * (2026.9 - ep) / 1e3
        d, i = tM.query([x, y])
        if best is None or d < best[0]: best = (d, i, x, y)
    d, i, x, y = best
    rec = dict(main_id=S.main_id[k], otype=S.otype[k], sp=S.sp_type[k], ra=S.ra[k], dec=S.dec[k], s_pmra=S.pmra[k], s_pmdec=S.pmdec[k], roman_sep=d, in_roman=d < 1.5)
    if d < 1.5:
        rid = Mr.rid.values[i]
        t = T[T.rid == rid]; w = P[P.rid == rid]
        rec["rmag_f158"] = Mr.mag_f158.values[i]
        if len(t):
            t = t.iloc[0]; cl = bool(t.star and t.pointlike and t.used and not t.notie and not t.E and not (t.R1 or t.R2a or t.R3 or t.R4 or t.R6 or t.R7))
            rec.update(chan="default", F814W=t.mag, pmx=t.pmx, pmy=t.pmy, S=t.S, clean=cl, why="" if cl else ",".join([n for n in ["R1", "R2a", "R3", "R4", "R6", "R7", "notie", "E"] if t[n]] + ([] if t.star else ["not ACS star class"]) + ([] if t.pointlike else ["not Roman point-like"]) + ([] if t.used else ["rule 1"])))
        elif len(w):
            w = w.iloc[0]; rec.update(chan="wide", F814W=w.F814W, pmx=w.pmx, pmy=w.pmy, clean=bool(w.on_track), why="")
        else:
            o = RO[RO.rid == rid]
            rec.update(chan="none", why="Roman orphan without unique ACS star-class partner" if len(o) else "no ACS match within 1\" and not an eligible orphan (not point-like, rule 1, R4 or neighbour)")
    rows.append(rec)
R = pd.DataFrame(rows); R.to_csv(O + "/simbad_recovery.csv", index=False)
out = ["SIMBAD objects of types BD*, WD*, WD?, LM*, PM* or with M/L/T/D spectral types in the box: %d; with a Roman object within 1.5\" of the predicted position: %d" % (len(R), R.in_roman.sum())]
for nm, m in [("brown dwarfs (BD*)", R.otype == "BD*"), ("white dwarfs (WD*, WD?)", R.otype.isin(["WD*", "WD?"])), ("low-mass stars (LM*)", R.otype == "LM*"), ("proper-motion stars (PM*)", R.otype == "PM*"), ("PM* or any with SIMBAD pm > 40 mas/yr", np.hypot(R.s_pmra.fillna(0), R.s_pmdec.fillna(0)) > 40)]:
    a = m & R.in_roman
    meas = a & R.chan.isin(["default", "wide"]); cl = meas & (R.clean == True)
    out.append("%s: %d in SIMBAD, %d in the Roman catalogue, %d with a motion measured here (default %d, wide %d), %d clean" % (nm, m.sum(), a.sum(), meas.sum(), (a & (R.chan == "default")).sum(), (a & (R.chan == "wide")).sum(), cl.sum()))
    g = cl & np.isfinite(R.s_pmra) & (R.F814W >= 16.5)
    if g.sum() >= 3:
        out.append("     clean with SIMBAD motion and F814W >= 16.5: %d; median |difference| %.1f mas/yr; within 5 mas/yr: %d" % (g.sum(), np.median(np.hypot(R.pmx - R.s_pmra, R.pmy - R.s_pmdec)[g]), (np.hypot(R.pmx - R.s_pmra, R.pmy - R.s_pmdec)[g] < 5).sum()))
open(O + "/simbad_recovery.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))
pd.set_option("display.width", 250)
print(R[R.otype.isin(["BD*", "WD*", "WD?", "LM*"])][["main_id", "otype", "sp", "s_pmra", "s_pmdec", "in_roman", "chan", "F814W", "pmx", "pmy", "S", "clean", "why"]].round(1).to_string())
