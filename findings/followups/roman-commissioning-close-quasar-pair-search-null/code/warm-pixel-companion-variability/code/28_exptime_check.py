"""Check made AFTER seeing the variability result (note of 2026-12-12T09:45Z in RULES_followup): are the F146 changes of
F35_00240 and F35_00819 between the 600 s exposures (program 1028, 2026-11-28/29) and the 66 s exposures (program 1042)
seen also in unrelated point sources? For one 600 s and one 66 s exposure on which each object was fitted, the public L4
catalogues are matched (0.15 arcsec) and the flux ratio 600 s / 66 s of point sources with S/N >= 50 in both and no flags is
compared with the object's own. Also the rule-F4 statistic recomputed with the 66 s dates only.
usage: 28_exptime_check.py   -> work/qsopair/sel/open_cases/exptime_check.csv, exptime_check.txt"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json
import numpy as np, pandas as pd
ROOT = "the project root"; os.chdir(ROOT); sys.path.insert(0, ROOT + "/code")
import s3util
W = ROOT + "/work/qsopair"; OUT = W + "/sel/open_cases"; D = W + "/exptime_check"; os.makedirs(D, exist_ok=True)
CASES = {"F35_00240": ("1028/L4/r0102819027001001001_0001_wfi01_f146_cat.parquet", "1042/L4/r0104206003001003002_0001_wfi02_f146_cat.parquet"),
         "F35_00819": ("1028/L4/r0102819027001001001_0001_wfi14_f146_cat.parquet", "1042/L4/r0104204002001003001_0001_wfi14_f146_cat.parquet")}
PRE = "roman/public/"
lines = []; rows = []
def say(s):
    print(s); lines.append(s)
def load(k):
    fn = D + "/" + os.path.basename(k)
    if not os.path.exists(fn): s3util.get(PRE + k, fn)
    t = pd.read_parquet(fn)
    return t
for oid, (k600, k66) in CASES.items():
    pos = json.load(open(W + "/cand/var_%s/pos.json" % oid))
    A = load(k600); B = load(k66)
    if oid == "F35_00240": say("columns: " + ", ".join(A.columns[:60]))
    def prep(t):
        t = t[np.isfinite(t.ra_psf) & np.isfinite(t.dec_psf) & (t.psf_flux > 0)].copy()
        t["sn"] = t.psf_flux / t.psf_flux_err if "psf_flux_err" in t else np.nan
        return t
    A = prep(A); B = prep(B)
    from astropy.coordinates import SkyCoord; import astropy.units as u
    ca = SkyCoord(A.ra_psf.values * u.deg, A.dec_psf.values * u.deg); cb = SkyCoord(B.ra_psf.values * u.deg, B.dec_psf.values * u.deg)
    i, d, _ = ca.match_to_catalog_sky(cb); m = d.arcsec < 0.15
    M = pd.DataFrame({"fa": A.psf_flux.values[m], "fb": B.psf_flux.values[i[m]], "sna": A.sn.values[m], "snb": B.sn.values[i[m]],
                      "fla": A.psf_flags.values[m] if "psf_flags" in A else 0, "flb": B.psf_flags.values[i[m]] if "psf_flags" in B else 0,
                      "ext": (A.is_extended.values[m] | B.is_extended.values[i[m]]) if "is_extended" in A else False,
                      "ra": A.ra_psf.values[m], "dec": A.dec_psf.values[m]})
    if "aper04_flux" in A: M["aa"] = A.aper04_flux.values[m]; M["ab"] = B.aper04_flux.values[i[m]]
    M["r"] = M.fa / M.fb
    sel = (M.sna >= 50) & (M.snb >= 50) & (M.fla == 0) & (M.flb == 0) & (~M.ext.astype(bool))
    S = M[sel]
    po = SkyCoord(pos["ra1"] * u.deg, pos["dec1"] * u.deg); dp = SkyCoord(M.ra.values * u.deg, M.dec.values * u.deg).separation(po).arcsec
    j = int(np.argmin(dp)) if len(dp) else -1
    r = dict(oid=oid, exp600=os.path.basename(k600), exp66=os.path.basename(k66), n_matched=int(m.sum()), n_ref=int(len(S)),
             ref_ratio_median=float(S.r.median()), ref_ratio_mad=float(1.4826 * (S.r - S.r.median()).abs().median()),
             obj_sep_arcsec=float(dp[j]), obj_ratio=float(M.r.iloc[j]), obj_sn600=float(M.sna.iloc[j]), obj_sn66=float(M.snb.iloc[j]))
    if "aa" in M:
        Sa = S[(S.aa > 0) & (S.ab > 0)]; r["ref_aper04_ratio_median"] = float((Sa.aa / Sa.ab).median()); r["obj_aper04_ratio"] = float(M.aa.iloc[j] / M.ab.iloc[j])
    # bright references only (S/N >= 200 at 66 s), like the objects
    Sb = S[S.snb >= 200]; r["n_ref_bright"] = int(len(Sb)); r["ref_bright_ratio_median"] = float(Sb.r.median()) if len(Sb) else np.nan
    rows.append(r); say(json.dumps(r))
# rule-F4 statistic with the 66 s dates only
SYS = json.load(open(W + "/sys.json"))
for oid in CASES:
    P = pd.read_csv(W + "/cand/var_%s/phot.csv" % oid); g = P[P.ok & P.f1.notna() & (P.nbad_core == 0) & (P.filt == "F146")]
    for lab, h in (("66 s only", g[g.exptime < 100]), ("600 s only", g[g.exptime > 100])):
        s = SYS.get("F146", SYS["default"]); Dd = []
        for date, x in h.groupby("date"):
            if len(x) < 2: continue
            d = dict(date=date)
            for k in ("1", "2"):
                f = x["f" + k].mean(); e = max(np.sqrt((x["e" + k] ** 2).sum()) / len(x), x["f" + k].std() / np.sqrt(len(x)))
                d["f" + k] = f; d["e" + k] = float(np.hypot(e, s * abs(f)))
            Dd.append(d)
        Dd = pd.DataFrame(Dd)
        if len(Dd) < 2: say("%s %s: fewer than two dates" % (oid, lab)); continue
        out = []
        for k in ("1", "2"):
            hi = Dd.loc[Dd["f" + k].idxmax()]; lo = Dd.loc[Dd["f" + k].idxmin()]
            sig = (hi["f" + k] - lo["f" + k]) / np.hypot(hi["e" + k], lo["e" + k]); dm = 2.5 * np.log10(hi["f" + k] / lo["f" + k])
            out.append("comp%s dmag %.3f sigma %.2f variable %s" % (k, dm, sig, bool(sig >= 5 and dm >= 0.10)))
        say("%s F146 %s (%d dates): %s" % (oid, lab, len(Dd), "; ".join(out)))
pd.DataFrame(rows).to_csv(OUT + "/exptime_check.csv", index=False); open(OUT + "/exptime_check.txt", "w").write("\n".join(lines) + "\n")
