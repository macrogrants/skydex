"""Expected number of T dwarfs per field from a published local space density and an exponential disc, and the surveyed area.
 * area: Monte-Carlo over the detector footprints: fraction of random points with >= 1 exposure in each of F087, F106, F129,
   F158, F184 and >= 2 exposures in total in F106+F129+F158 (4 arcsec from detector edges, as in stage A/B).
 * local density by type: counts within 20 pc (parallax) in The UltracoolSheet v2.0, per unit volume; and the same rescaled so
   that L0-Y2 sums to the published (1.83 +0.16/-0.15)e-2 pc^-3 of Best et al. 2024 (arXiv:2401.09535, abstract).
 * vertical scale height of T dwarfs: 175 (+149/-56) pc, Aganze et al. 2022 (arXiv:2204.07621, abstract); radial scale
   length 2.6 kpc ASSUMED (not fetched; it changes the numbers by under 20% at these distances); Sun at z = 0.
 * absolute magnitudes M_F129 by type: synth/absmag_by_type.csv (from Sanghi et al. 2024).
 * completeness: a step at a limiting F129 magnitude (table for several limits) or, with --comp <csv>, the measured
   completeness(type, F129) from the injection test.
usage: 40_expected.py [--comp completeness.csv] [--new-area]   Output: work/ucd/expected/{area.csv, density.csv, expected.csv, expected.txt}"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import re
from pixlib import in_quad
from astropy.coordinates import SkyCoord
import astropy.units as u
O = W + "/expected"; os.makedirs(O, exist_ok=True)
comp = None
if "--comp" in sys.argv: comp = pd.read_csv(sys.argv[sys.argv.index("--comp") + 1])
Fd = pd.read_csv(W + "/fields.csv"); rng = np.random.default_rng(7)
out = []

# ---------------- local densities ----------------
U = pd.read_csv(W + "/ext/UltracoolSheet_Main.csv", low_memory=False)
U["plx"] = pd.to_numeric(U.plx_formula, errors="coerce"); U["spt"] = pd.to_numeric(U.sptnum_formula, errors="coerce")
V20 = 4 / 3 * np.pi * 20.0 ** 3
near = U[(U.plx >= 50.0) & np.isfinite(U.spt)]
dens = []
for t in range(10, 33):
    n = int(((near.spt >= t) & (near.spt < t + 1)).sum())
    dens.append(dict(sptn=t, spt=("L%d" % (t - 10)) if t < 20 else ("T%d" % (t - 20)) if t < 30 else ("Y%d" % (t - 30)), n20=n, rho_ucs=n / V20))
Dn = pd.DataFrame(dens)
tot = Dn.rho_ucs.sum(); Dn["rho_scaled"] = Dn.rho_ucs * 1.83e-2 / tot
Dn.to_csv(O + "/density.csv", index=False)
out.append("UltracoolSheet v2.0: %d objects with parallax >= 50 mas and a numeric type; L0-Y2 within 20 pc: %d -> %.2e pc^-3 (Best et al. 2024, corrected for incompleteness: 1.83e-2);"
           % (len(near), Dn.n20.sum(), tot))
out.append("  T4-T8 within 20 pc: %d -> %.2e pc^-3 (direct), %.2e (rescaled to the Best et al. total)" % (Dn[(Dn.sptn >= 24) & (Dn.sptn <= 28)].n20.sum(), Dn[(Dn.sptn >= 24) & (Dn.sptn <= 28)].rho_ucs.sum(), Dn[(Dn.sptn >= 24) & (Dn.sptn <= 28)].rho_scaled.sum()))
AB = pd.read_csv(W + "/synth/absmag_by_type.csv").set_index("sptn")

# ---------------- area per field ----------------
areas = []
REUSE = os.path.exists(O + "/area.csv") and "--new-area" not in sys.argv and set(pd.read_csv(O + "/area.csv").field) >= set(f for f in Fd.field if os.path.exists(W + "/%s/footprints.csv" % f))
for _, f in (Fd.iloc[:0] if REUSE else Fd).iterrows():
    fpf = W + "/%s/footprints.csv" % f.field
    if not os.path.exists(fpf): continue
    FP = pd.read_csv(fpf); polys = [np.array(re.findall(r"-?\d+\.\d+", s), float).reshape(-1, 2) for s in FP.s_region]
    allp = np.vstack(polys); ra0, ra1 = allp[:, 0].min(), allp[:, 0].max(); d0, d1 = allp[:, 1].min(), allp[:, 1].max()
    N = 40000; dec = np.degrees(np.arcsin(rng.uniform(np.sin(np.radians(d0)), np.sin(np.radians(d1)), N))); ra = rng.uniform(ra0, ra1, N)
    box = (ra1 - ra0) * (np.degrees(np.sin(np.radians(d1)) - np.sin(np.radians(d0))))
    cnt = {fl: np.zeros(N, int) for fl in set(FP.filt)}
    for k, p in enumerate(polys): cnt[FP.filt.values[k]] += in_quad(p, ra, dec, margin_arcsec=4.0)
    g = lambda fl: cnt.get(fl, np.zeros(N, int))
    ok = (g("f087") >= 1) & (g("f106") >= 1) & (g("f129") >= 1) & (g("f158") >= 1) & (g("f184") >= 1) & (g("f106") + g("f129") + g("f158") >= 2)
    anyc = sum(cnt.values()) >= 1
    gc = SkyCoord(f.ra * u.deg, f.dec * u.deg).galactic
    areas.append(dict(field=f.field, area_any_deg2=round(box * anyc.mean(), 4), area_search_deg2=round(box * ok.mean(), 4), l=round(gc.l.deg, 2), b=round(gc.b.deg, 2),
                      med_nexp_f129=float(np.median(g("f129")[ok])) if ok.any() else 0, med_nexp_f087=float(np.median(g("f087")[ok])) if ok.any() else 0, med_nexp_f184=float(np.median(g("f184")[ok])) if ok.any() else 0))
if REUSE: A = pd.read_csv(O + "/area.csv")          # the Monte-Carlo areas are reused unless --new-area is given
else: A = pd.DataFrame(areas); A.to_csv(O + "/area.csv", index=False)
out.append("searchable area (all of F087, F106, F129, F158, F184 observed): " + ", ".join("%s %.3f" % (a, b) for a, b in zip(A.field, A.area_search_deg2)) + "; total %.3f deg^2" % A.area_search_deg2.sum())


# ---------------- expected counts ----------------
def expected(area_deg2, l, b, mlim_or_comp, H, rho_col, types=range(24, 29), L=2600.0):
    om = area_deg2 * (np.pi / 180) ** 2; d = np.arange(5.0, 4000.0, 5.0); n = 0.0; per = {}
    lr, br = np.radians(l), np.radians(b)
    z = d * np.sin(br); dR = -d * np.cos(br) * np.cos(lr)           # change in galactocentric radius (first order)
    prof = np.exp(-np.abs(z) / H) * np.exp(-dR / L)
    for t in types:
        if t not in AB.index or not np.isfinite(AB.loc[t, "M_F129"]): continue
        m = AB.loc[t, "M_F129"] + 5 * np.log10(d / 10.0)
        if callable(mlim_or_comp): c = mlim_or_comp(t, m)
        else: c = (m <= mlim_or_comp).astype(float)
        rho = float(Dn.loc[Dn.sptn == t, rho_col].iloc[0])
        per[t] = float((rho * om * d ** 2 * prof * c).sum() * 5.0); n += per[t]
    return n, per


rows = []
for _, a in A.iterrows():
    for mlim in (24.5, 25.0, 25.5, 26.0):
        for H in (119.0, 175.0, 324.0):
            for col in ("rho_ucs", "rho_scaled"):
                n, per = expected(a.area_search_deg2, a.l, a.b, mlim, H, col)
                rows.append(dict(field=a.field, mlim_f129=mlim, H_pc=H, density=col, n_T4_T8=round(n, 2), **{"T%d" % (t - 20): round(v, 2) for t, v in per.items()}))
X = pd.DataFrame(rows); X.to_csv(O + "/expected.csv", index=False)
piv = X[(X.density == "rho_scaled")].pivot_table(index="field", columns=["mlim_f129", "H_pc"], values="n_T4_T8")
out.append("expected T4-T8 per field (density rescaled to Best et al. 2024), columns = (F129 limit, scale height):\n" + piv.round(1).to_string())
tot = X.groupby(["density", "mlim_f129", "H_pc"]).n_T4_T8.sum().unstack("H_pc").round(1)
out.append("all fields together:\n" + tot.to_string())
if comp is not None:
    # completeness table: columns field (or 'all'), sptn, m_lo, m_hi, comp
    def cfun_for(fieldname):
        cc = comp[comp.field == fieldname] if (comp.field == fieldname).any() else comp[comp.field == "all"]
        def cf(t, m):
            q = cc[cc.sptn == t] if (cc.sptn == t).any() else cc[cc.sptn == cc.sptn.iloc[(cc.sptn - t).abs().argmin()]]
            mid = 0.5 * (q.m_lo.values + q.m_hi.values)
            return np.where(m < mid.min(), q.comp.values[np.argmin(mid)], np.interp(m, mid, q.comp.values, right=0.0))
        return cf
    r2 = []
    for _, a in A.iterrows():
        if not ((comp.field == a.field).any() or (comp.field == "all").any()): continue          # no injection test for this field
        for H in (119.0, 175.0, 324.0):
            for col in ("rho_ucs", "rho_scaled"):
                n, per = expected(a.area_search_deg2, a.l, a.b, cfun_for(a.field), H, col)
                r2.append(dict(field=a.field, H_pc=H, density=col, n_T4_T8=round(n, 2), **{"T%d" % (t - 20): round(v, 2) for t, v in per.items()}))
    X2 = pd.DataFrame(r2); X2.to_csv(O + "/expected_with_completeness.csv", index=False)
    # the same by apparent magnitude (0.5 mag bins) and by distance, for comparison with the candidates
    r3 = []; d = np.arange(5.0, 4000.0, 5.0)
    for _, a in A.iterrows():
        if not ((comp.field == a.field).any() or (comp.field == "all").any()): continue
        cf = cfun_for(a.field); om = a.area_search_deg2 * (np.pi / 180) ** 2; lr, br = np.radians(a.l), np.radians(a.b)
        for H in (119.0, 175.0, 324.0):
            prof = np.exp(-np.abs(d * np.sin(br)) / H) * np.exp(d * np.cos(br) * np.cos(lr) / 2600.0)
            for t in range(24, 29):
                m = AB.loc[t, "M_F129"] + 5 * np.log10(d / 10.0); w = float(Dn.loc[Dn.sptn == t, "rho_scaled"].iloc[0]) * om * d ** 2 * prof * cf(t, m) * 5.0
                for lo in np.arange(19.0, 27.0, 0.5):
                    k = (m >= lo) & (m < lo + 0.5); r3.append(dict(field=a.field, H_pc=H, sptn=t, m_lo=lo, n_scaled=float(w[k].sum()), mean_d_pc=float((w[k] * d[k]).sum() / w[k].sum()) if w[k].sum() > 0 else np.nan))
    X3 = pd.DataFrame(r3); X3["n_direct"] = X3.n_scaled * Dn[(Dn.sptn >= 24) & (Dn.sptn <= 28)].rho_ucs.sum() / Dn[(Dn.sptn >= 24) & (Dn.sptn <= 28)].rho_scaled.sum()
    X3.to_csv(O + "/expected_by_mag.csv", index=False)
    out.append("expected T4-T8 by F129 magnitude, all fields with an injection test (rescaled density), columns = scale height:\n" + X3.groupby(["m_lo", "H_pc"]).n_scaled.sum().unstack("H_pc").round(2).to_string())
    out.append("with the measured completeness:\n" + X2.pivot_table(index="field", columns=["density", "H_pc"], values="n_T4_T8").round(2).to_string())
    out.append("fields with a measured completeness: %s; their searchable area %.3f deg^2" % (", ".join(sorted(set(X2.field))), A[A.field.isin(X2.field)].area_search_deg2.sum()))
    out.append("total with measured completeness:\n" + X2.groupby(["density", "H_pc"]).n_T4_T8.sum().round(2).to_string())
open(O + "/expected.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))
