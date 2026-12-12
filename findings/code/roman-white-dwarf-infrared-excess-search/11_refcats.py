"""Reference photometry for the field-star calibration (rules C1, P4, amendments A6, A7): 2MASS point sources (IRSA TAP), Gaia DR3 (ESA TAP) and,
south of Dec +2, the VISTA Hemisphere Survey (ESO TAP) around every non-crowded catalogue that was fetched.
usage: 11_refcats.py tmass|gaia|vhs     (one service per process, one query at a time)      11_refcats.py merge
Cones: a first set on a 0.4-degree grid (radius 0.40 deg, already on disk from the first run); every catalogue centre not within 0.31 deg of one
of those is covered by cones on a 1-degree grid (radius 0.80 deg). Program 1087 (Kepler-field tile) is not covered (amendment A8), apart from a sample fetched before that decision.
Queries are logged; failures are recorded and listed. -> work/wd/ext/ref/*.csv, work/wd/ext/{tmass,gaia_field,vhs}.parquet, ref_cones.csv"""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
from wdq import tap, GAIA_TAP
import pandas as pd, glob, time, re
IRSA = "https://irsa.ipac.caltech.edu/TAP/sync"; ESO = "https://archive.eso.org/tap_cat/sync"; MODE = sys.argv[1]
CROWDED = {1006, 1008, 1018, 1019, 1028, 1029, 1032, 1041, 1047, 1053, 1054, 1055, 1059, 1060}
os.makedirs(W + "/ext/ref", exist_ok=True)
if MODE != "merge":
    m = pd.concat([pd.read_parquet(f, columns=["key", "prog", "status", "s_region"]) for f in glob.glob(W + "/phot/shard*.meta.parquet")], ignore_index=True); m = m[(m.status == "OK") & ~m.prog.isin(CROWDED)].drop_duplicates("key").sort_values("key")
    def cen(s):
        v = np.array(s.replace("POLYGON ICRS", "").split(), float).reshape(-1, 2); return v[:, 0].mean(), v[:, 1].mean()
    c = np.array([cen(s) for s in m.s_region]); c = c[m.prog.values != 1087]      # program 1087 is excluded from the search (amendment A8); the cones fetched for a sample of it before that decision stay on disk
    old = sorted({tuple(map(float, re.findall(r"_(\d+\.\d+)_([+-]\d+\.\d+)\.csv", f)[0])) for f in glob.glob(W + "/ext/ref/gaia_*.csv")} | {tuple(map(float, re.findall(r"_(\d+\.\d+)_([+-]\d+\.\d+)\.csv", f)[0])) for f in glob.glob(W + "/ext/ref/tmass_*.csv")})
    old04 = [o for o in old if abs(((o[1] + 90) / 0.4) % 1 - 0.5) < 0.01 and not abs(((o[1] + 90) / 1.0) % 1 - 0.5) < 0.001]; cov = np.zeros(len(c), bool)
    for a, b in old04: cov |= sep_arcsec(c[:, 0], c[:, 1], a, b) < 0.31 * 3600
    r_ = c[~cov]; jd = np.floor(r_[:, 1] + 90).astype(int); dcen = jd + 0.5 - 90; st = 1.0 / np.cos(np.radians(dcen)); ja = np.floor(r_[:, 0] / st).astype(int)
    cones = [(a, b, 0.40) for a, b in old04] + [((a + 0.5) / np.cos(np.radians(d + 0.5 - 90)), d + 0.5 - 90, 0.80) for d, a in sorted(set(zip(jd, ja)))]
    print("catalogue centres", len(c), "cones", len(cones), "(0.4-deg grid: %d)" % len(old04), flush=True); pd.DataFrame(cones, columns=["ra", "dec", "radius_deg"]).to_csv(W + "/ext/ref_cones.csv", index_label="cone"); fail = []
    for i, (a, b, r) in enumerate(cones):
        dest = W + "/ext/ref/%s_%09.4f_%+08.4f.csv" % (MODE, a, b)
        if os.path.exists(dest) or (MODE == "vhs" and b - r > 2): continue
        if MODE == "tmass": url, q = IRSA, "SELECT ra, dec, j_m, j_msigcom, h_m, h_msigcom, k_m, k_msigcom, ph_qual, cc_flg, gal_contam FROM fp_psc WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.4f)) = 1" % (a, b, r)
        elif MODE == "gaia": url, q = GAIA_TAP, ("SELECT source_id, ra, dec, pmra, pmdec, parallax, parallax_error, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, ruwe, phot_bp_rp_excess_factor, non_single_star, phot_variable_flag "
                                                "FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.4f)) AND phot_g_mean_mag < 20.7" % (a, b, r))
        else: url, q = ESO, ("SELECT SOURCEID, RA2000, DEC2000, YAPERMAG3, YAPERMAG3ERR, JAPERMAG3, JAPERMAG3ERR, HAPERMAG3, HAPERMAG3ERR, KSAPERMAG3, KSAPERMAG3ERR, MERGEDCLASS, JPPERRBITS, HPPERRBITS, KSPPERRBITS "
                             "FROM safcat.VHS_CAT_V3 WHERE CONTAINS(POINT('ICRS', RA2000, DEC2000), CIRCLE('ICRS', %.6f, %.6f, %.4f)) = 1" % (a, b, r))
        d, s = tap(url, q, tag="%s cone %.4f %+.4f r=%.2f" % (MODE, a, b, r), timeout=280)
        if d is None: fail.append((MODE, i, s)); print("FAILED", MODE, i, s, flush=True); continue
        d.to_csv(dest, index=False); time.sleep(0.3)
        if i % 20 == 0: print(i, flush=True)
    print("done", MODE, "failed queries:", len(fail), fail[:10], flush=True)
else:
    for name, out, key in (("tmass", "tmass", ["ra", "dec"]), ("gaia", "gaia_field", ["source_id"]), ("vhs", "vhs", ["SOURCEID"])):
        fs = sorted(glob.glob(W + "/ext/ref/%s_*.csv" % name))
        if not fs: continue
        d = pd.concat([pd.read_csv(f) for f in fs], ignore_index=True).drop(columns=["cone"], errors="ignore").drop_duplicates(subset=key); d.to_parquet(W + "/ext/%s.parquet" % out); print(name, "cone files", len(fs), "rows", len(d))
    cn = pd.read_csv(W + "/ext/ref_cones.csv"); miss = [(n, round(r.ra, 4), round(r.dec, 4)) for r in cn.itertuples() for n in ("tmass", "gaia") if not os.path.exists(W + "/ext/ref/%s_%09.4f_%+08.4f.csv" % (n, r.ra, r.dec))]; print("cones without a tmass or gaia file:", len(miss), miss[:10])
