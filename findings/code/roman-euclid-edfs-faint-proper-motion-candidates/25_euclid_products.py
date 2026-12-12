"""Field B (Euclid Q1 2024.68 to Roman program 1062 2026.76): Gaia control fit, sensitivity, and the table of objects that
pass the third-epoch test. usage: 25_euclid_products.py <name>  Output: work/pm/<name>/candidates.csv, summary.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
name = sys.argv[1]; O = W + "/" + name
T = pd.read_parquet(O + "/pm_all.parquet"); R = pd.read_csv(O + "/third_epoch.csv"); N = pd.read_csv(O + "/noise_model.csv")
out = []
base = decyear(T.r_mjd.median()) - decyear(T.mjd.median())
out.append("baseline %.3f yr (Euclid %.3f, Roman mean %.3f); Roman exposures 96 (6 filters x 8 x 2 epochs)" % (base, decyear(T.mjd.median()), decyear(T.r_mjd.median())))
out.append("galaxy displacement scatter per axis (mas) by m1: " + ", ".join("%.2f: %.1f" % (a, 1e3 * b) for a, b in zip(N.mag, N.s1d)) + "  -> divide by %.2f yr" % base)
g = T[T.clean_star & np.isfinite(T.g_pmra) & (T.g_ruwe < 1.4)]
for ax, a, b in [("RA", "pmx", "g_pmra"), ("Dec", "pmy", "g_pmdec")]:
    x = g[b].values; y = g[a].values; k = np.ones(len(g), bool)
    for _ in range(3):
        p = np.polyfit(x[k], y[k], 1); r = y - np.polyval(p, x); s = mad_sigma(r[k]); k = np.abs(r) < 4 * s
    A = np.c_[x[k], np.ones(k.sum())]; cov = np.linalg.inv(A.T @ A) * s ** 2
    out.append("Gaia control %s: %d clean stars (G %.1f-%.1f): slope %.4f +- %.4f, offset %+.2f +- %.2f mas/yr, residual scatter %.2f mas/yr, |residual| > 5 scatter: %d" % (
        ax, len(g), g.g_phot_g_mean_mag.min(), g.g_phot_g_mean_mag.max(), p[0], np.sqrt(cov[0, 0]), p[1], np.sqrt(cov[1, 1]), s, (np.abs(r) > 5 * s).sum()))
cs = T[T.clean_star]
out.append("clean stars %d; S >= 5: %d (Gaia motion %d, none %d); median 5-sigma threshold (mas/yr) by m1: " % (len(cs), (cs.S >= 5).sum(), ((cs.S >= 5) & np.isfinite(cs.g_pmra)).sum(), ((cs.S >= 5) & ~np.isfinite(cs.g_pmra)).sum())
           + ", ".join("%d: %.0f" % (m, 5 * np.median((cs.pm / cs.S)[(cs.mag >= m) & (cs.mag < m + 1) & (cs.S > 0)])) for m in range(18, 25) if ((cs.mag >= m) & (cs.mag < m + 1)).sum() > 10))
out.append(open(O + "/third_epoch.txt").read().strip())
c = R[(R.grp == "star, no Gaia motion")].copy()
c["rz"] = c.ls_r - c.ls_z; c["H"] = c.m1 + 5 * np.log10(c.pm / 1e3) + 5
blue = c.c1_158 < 0.5
Mr = np.interp(c.rz, [0.9, 1.5, 2.0, 2.4, 2.8, 3.2], [8.5, 10.2, 11.6, 12.8, 14.2, 15.5])      # approximate solar-metallicity M_r against r-z (+-1 mag)
c["d_pc"] = np.where(blue, 10 ** ((c.m1 - 14.0 + 5) / 5), 10 ** ((c.ls_r - Mr + 5) / 5)); c["vtan"] = 4.74 * c.pm / 1e3 * c.d_pc
c["class"] = np.where(blue, "white-dwarf candidate", "M dwarf")
c["dist_note"] = np.where(blue, "M(VIS) = 14.0 assumed (0.6 Msun white dwarf near 6000-7000 K); +-1 mag", "solar-metallicity M_r from r-z (DR10), +-1 mag; nearer and slower if metal-poor")
c["status"] = np.where(c.on_track, "passes third epoch", np.where(c.ls != "ok", "no third epoch", "fails third epoch"))
from astropy.coordinates import SkyCoord; import astropy.units as u
sc = SkyCoord(c.ra.values * u.deg, c.dec.values * u.deg)
c["name"] = ["J" + a.ra.to_string(unit=u.hour, sep="", precision=2, pad=True) + a.dec.to_string(sep="", precision=1, alwayssign=True, pad=True) for a in sc]
c["pm_err"] = c.pm / c.S / np.sqrt(2) * 1.0
cols = ["name", "class", "status", "ra", "dec", "e_ra", "e_dec", "m1", "f158", "c1_158", "pmx", "pmy", "pm", "S", "ls_epoch", "ls_pm_x", "ls_pm_y", "ls_r", "ls_z", "ls_type", "expected", "dpred", "dstat", "H", "d_pc", "vtan", "dist_note", "fid"]
c[cols].round(6).to_csv(O + "/candidates.csv", index=False)
open(O + "/summary.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))
pd.set_option("display.width", 250)
print(c[["name", "class", "status", "m1", "f158", "pmx", "pmy", "pm", "S", "ls_pm_x", "ls_pm_y", "rz", "H", "d_pc", "vtan"]].round(1).to_string())
