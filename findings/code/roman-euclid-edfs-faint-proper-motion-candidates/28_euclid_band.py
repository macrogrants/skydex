"""Field B band test: the first epoch is Euclid VIS (0.55-0.90 um) and the default Roman position is the mean over six
filters. The matching, galaxy tie and motions are redone with Roman positions from one filter group only:
F062, F087, F062+F087 (inside the VIS band) and F129+F158+F184. For each variant: agreement with Gaia, the change of
motion for clean stars against colour, and the motions of the ten third-epoch survivors.
usage: 28_euclid_band.py <name>   Output: work/pm/<name>/band_test.csv, band_candidates.csv, band_test.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from euclid_first import *
import pmcore
name = sys.argv[1]; O = W + "/" + name; pmcore.REF_MAG = (20.0, 24.0)
F = first_catalogue(name); M = pd.read_parquet(O + "/roman_master.parquet"); ra0, dec0 = M.ra0[0], M.dec0[0]
T0 = pd.read_parquet(O + "/pm_all.parquet"); C = pd.read_csv(O + "/candidates.csv"); C = C[C.status == "passes third epoch"]
base = T0[["rid", "fid", "pmx", "pmy", "mag", "c1_158", "clean_star", "clean_gal", "g_pmra", "g_pmdec", "g_ruwe", "S"]].drop_duplicates("rid").set_index("rid")
out = []; res = base.copy(); cand = C[["name", "fid", "pmx", "pmy", "pm"]].copy()
for lab, fl in [("f062", ["f062"]), ("f087", ["f087"]), ("f062+f087", ["f062", "f087"]), ("f129+f158+f184", ["f129", "f158", "f184"])]:
    n = sum(np.nan_to_num(M["n_" + f].values) for f in fl)
    x = sum(np.nan_to_num(M["xi_" + f].values * M["n_" + f].values) for f in fl) / np.where(n > 0, n, np.nan)
    y = sum(np.nan_to_num(M["eta_" + f].values * M["n_" + f].values) for f in fl) / np.where(n > 0, n, np.nan)
    Mv = M.copy(); Mv["xi"] = x; Mv["eta"] = y; Mv = Mv[np.isfinite(Mv.xi) & np.isfinite(Mv.eta)].reset_index(drop=True)
    T, Mr, off = measure(Mv, F, ra0, dec0, verbose=False)
    t = T.drop_duplicates("rid").set_index("rid")
    res["pmx_" + lab] = t.pmx.reindex(res.index).values; res["pmy_" + lab] = t.pmy.reindex(res.index).values
    same = (t.fid.reindex(res.index).values == res.fid.values)
    res.loc[~same, ["pmx_" + lab, "pmy_" + lab]] = np.nan
    dx = res["pmx_" + lab] - res.pmx; dy = res["pmy_" + lab] - res.pmy
    cs = res.clean_star & np.isfinite(dx); g = cs & np.isfinite(res.g_pmra) & (res.g_ruwe < 1.4)
    out.append("VARIANT %s: field offset (%.1f, %.1f) mas; clean stars remeasured %d of %d" % (lab, 1e3 * off[0], 1e3 * off[1], cs.sum(), res.clean_star.sum()))
    out.append("   motion(variant) - motion(default), clean stars: median (%.2f, %.2f) mas/yr, robust scatter (%.2f, %.2f)" % (dx[cs].median(), dy[cs].median(), mad_sigma(dx[cs]), mad_sigma(dy[cs])))
    for lo, hi in [(-1, 0.5), (0.5, 1.0), (1.0, 1.5), (1.5, 2.0), (2.0, 2.5), (2.5, 4.0)]:
        k = cs & (res.c1_158 >= lo) & (res.c1_158 < hi)
        if k.sum() >= 8: out.append("      VIS-F158 %4.1f to %3.1f: n %4d median (%+.2f, %+.2f) scatter (%.2f, %.2f)" % (lo, hi, k.sum(), dx[k].median(), dy[k].median(), mad_sigma(dx[k]), mad_sigma(dy[k])))
    out.append("   Gaia control with this variant: n %d, motion - Gaia median (%+.2f, %+.2f), robust scatter (%.2f, %.2f) [default: (%.2f, %.2f)]" % (
        g.sum(), (res["pmx_" + lab] - res.g_pmra)[g].median(), (res["pmy_" + lab] - res.g_pmdec)[g].median(), mad_sigma((res["pmx_" + lab] - res.g_pmra)[g]), mad_sigma((res["pmy_" + lab] - res.g_pmdec)[g]),
        mad_sigma((res.pmx - res.g_pmra)[g]), mad_sigma((res.pmy - res.g_pmdec)[g])))
    gg = res.clean_gal & np.isfinite(dx)
    out.append("   compact reference galaxies (for contrast): variant - default scatter (%.2f, %.2f) mas/yr, n %d" % (mad_sigma(dx[gg]), mad_sigma(dy[gg]), gg.sum()))
    tf = T.drop_duplicates("fid").set_index("fid")
    cand["pmx_" + lab] = tf.pmx.reindex(cand.fid.values).values; cand["pmy_" + lab] = tf.pmy.reindex(cand.fid.values).values
res.to_csv(O + "/band_test.csv"); cand.round(2).to_csv(O + "/band_candidates.csv", index=False)
out.append("TEN SURVIVORS: motion (east, north) mas/yr, default and per variant")
pd.set_option("display.width", 250); out.append(cand.drop(columns="fid").round(1).to_string())
v = ["f062", "f087", "f062+f087", "f129+f158+f184"]
ch = np.array([np.hypot(cand["pmx_" + a] - cand.pmx, cand["pmy_" + a] - cand.pmy) for a in v])
out.append("largest change of any survivor in any variant: %.1f mas/yr; median change %.1f; change as a fraction of the motion: max %.2f" % (np.nanmax(ch), np.nanmedian(ch), np.nanmax(ch / cand.pm.values)))
open(O + "/band_test.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))
