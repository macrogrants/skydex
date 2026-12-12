"""Field C step 10: third-epoch test T2 with UKIRT UHS DR3 J positions (rules A11). UHS sources are tied locally to Gaia
stars moved to each source's own UHS epoch (40 nearest within 5'), matched to first-epoch objects within 1.0" of the PS1
position, and the UHS-to-Roman motion is compared with the PS1-to-Roman motion.
usage: 47_kepler_uhs.py      out: work/pm/kepler1087/uhs_match.parquet (per object), uhs_noise.csv, uhs.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import glob
from scipy.spatial import cKDTree
OUT = W + "/" + os.environ.get("PM_FIELD", "kepler1087"); AS = np.radians(1 / 3600.)
def xyz(ra, dec):
    a, d = np.radians(ra), np.radians(dec); return np.c_[np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)]
L = []; say = lambda s: (L.append(s), print(s, flush=True))
fs = sorted(glob.glob(OUT + "/uhs/cell_*.parquet")); U = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
U = U[((U.priOrSec == 0) | (U.priOrSec == U.frameSetID)) & (U.jAperMag3 > 0) & (U.epoch > 2005)].drop_duplicates("sourceID").reset_index(drop=True)
say("UHS DR3: %d cells read, %d primary J sources; epochs %.2f to %.2f (median %.2f); J (Vega, 2\" aperture) 5-95%%: %.1f-%.1f" %
    (len(fs), len(U), U.epoch.min(), U.epoch.max(), U.epoch.median(), U.jAperMag3.quantile(0.05), U.jAperMag3.quantile(0.95)))
G = pd.read_parquet(OUT + "/gaia_all.parquet"); ux = xyz(U.ra.values, U.dec.values); ut = cKDTree(ux)
# UHS minus Gaia-at-UHS-epoch for Gaia stars with motions
g = G[G.haspm].reset_index(drop=True); d, j = ut.query(xyz(g.ra.values, g.dec.values), distance_upper_bound=1.5 * AS); ok = np.isfinite(d); g = g[ok].reset_index(drop=True); j = j[ok]
dt = U.epoch.values[j] - 2016.0; cd = np.cos(np.radians(g.dec.values))
dE = (U.ra.values[j] - g.ra.values) * cd * 3.6e6 - g.pmra.values * dt; dN = (U.dec.values[j] - g.dec.values) * 3.6e6 - g.pmdec.values * dt
t = g.tie.values & (np.hypot(dE, dN) < 500) & (U.jAperMag3Err.values[j] < 0.1)
say("UHS minus Gaia-at-epoch, tie stars: n %d, median (%.1f, %.1f) mas, robust scatter (%.1f, %.1f) mas" % (t.sum(), np.median(dE[t]), np.median(dN[t]), mad_sigma(dE[t]), mad_sigma(dN[t])))
tt = cKDTree(ux[j[t]]); tE, tN = dE[t], dN[t]; self_i = np.full(len(U), -1); self_i[j[t]] = np.arange(t.sum())
def local_tie(q):          # q: indices into U
    d, k = tt.query(ux[q], k=41, distance_upper_bound=300 * AS); ok = np.isfinite(d); k = np.where(ok, k, 0); ok &= (k != self_i[q][:, None]); out = []
    for comp in (tE, tN):
        v = np.where(ok, comp[k], np.nan); med = np.nanmedian(v, 1); sd = 1.4826 * np.nanmedian(np.abs(v - med[:, None]), 1); use = ok & (np.abs(v - med[:, None]) < 3 * np.maximum(sd, 5.0)[:, None])
        out.append(np.nansum(np.where(use, v, 0), 1) / np.maximum(use.sum(1), 1))
    return out[0], out[1], ok.sum(1)
O = pd.read_parquet(OUT + "/sel_all.parquet")
d, k = ut.query(xyz(O.raMean.values, O.decMean.values), k=2, distance_upper_bound=2.0 * AS); has = d[:, 0] < 1.0 * AS; lone = ~(d[:, 1] < 2.0 * AS)
O = O[has].reset_index(drop=True); q = k[has, 0]; O["u_lone"] = lone[has]
oE, oN, on = np.zeros(len(O)), np.zeros(len(O)), np.zeros(len(O), int)
for i in range(0, len(O), 200000): oE[i:i + 200000], oN[i:i + 200000], on[i:i + 200000] = local_tie(q[i:i + 200000])
O["u_ep"] = U.epoch.values[q]; O["J"] = U.jAperMag3.values[q]; O["eJ"] = U.jAperMag3Err.values[q]; O["u_class"] = U.mergedClass.values[q]; O["u_tie_n"] = on; O["u_bits"] = U.jppErrBits.values[q]
dtu = O.tR.values - O.u_ep.values
O["urE"] = ((O.rra.values - U.ra.values[q]) * np.cos(np.radians(O.rdec.values)) * 3.6e6 + oE) / dtu; O["urN"] = ((O.rdec.values - U.dec.values[q]) * 3.6e6 + oN) / dtu
# noise of the UHS-to-Roman motion from clean Gaia stars, in bins of the J magnitude error
EB = np.array([0, .01, .02, .03, .05, .07, .1, .15, .2, .3, .6]); O["jb"] = np.clip(np.digitize(O.eJ.values, EB) - 1, 0, len(EB) - 2)
ctl = O.clean & (O.gclass == 2) & (O.g_epmra < 0.5) & (O.g_epmdec < 0.5) & (O.u_tie_n >= 15) & O.u_lone; T = []
for b in range(len(EB) - 1):
    c = ctl & (O.jb == b); T.append(dict(eJ_lo=EB[b], eJ_hi=EB[b + 1], n=int(c.sum()), s=0.5 * (mad_sigma((O.urE - O.g_pmra)[c]) + mad_sigma((O.urN - O.g_pmdec)[c])) if c.sum() >= 50 else np.nan,
                                         x=float(np.median((O.eJ / dtu)[O.jb == b])) if (O.jb == b).any() else np.nan, J=float(O.J[O.jb == b].median()) if (O.jb == b).any() else np.nan))
T = pd.DataFrame(T); okb = T.n >= 200; A = np.c_[np.ones(okb.sum()), T.x[okb] ** 2]; co = np.maximum(np.linalg.lstsq(A, T.s[okb] ** 2, rcond=None)[0], 0)
T["model"] = np.sqrt(co[0] + co[1] * T.x ** 2); T["sigma"] = np.where(okb, T.s, np.fmax(T.model, T.s.fillna(0))); T.to_csv(OUT + "/uhs_noise.csv", index=False); say(T.round(3).to_string(index=False))
O["ur_sig"] = T.sigma.values[O.jb.values]; u = np.c_[O.pmE / O.mu, O.pmN / O.mu]; al = O.urE * u[:, 0] + O.urN * u[:, 1]; sw = -O.urE * u[:, 1] + O.urN * u[:, 0]
O["t2_ratio"] = al / O.mu; O["t2_side"] = sw; O["t2_avail"] = (O.u_tie_n >= 15) & O.u_lone
O["t2"] = O.t2_avail & (O.t2_ratio >= 0.6) & (O.t2_ratio <= 1.4) & (np.abs(sw) < np.maximum(3 * O.ur_sig, 0.3 * O.mu)) & (np.hypot(O.urE, O.urN) >= 3 * O.ur_sig)
tgt = O.gclass.isin([0, 1]); gm = O.gclass == 2; sel = O.sel
say("objects with a UHS J source within 1.0\" of the PS1 position: %d; T2 usable (15+ tie stars, no second UHS source within 2\"): %d" % (len(O), O.t2_avail.sum()))
m = gm & sel & O.t2_avail; say("T2 CONTROL, Gaia movers selected by the two-epoch cut: %d with UHS; pass %d (%.3f); by motion 20-30 / 30-45 / 45-70: %s" %
                               (m.sum(), (m & O.t2).sum(), (m & O.t2).mean() / max(m.mean(), 1e-9), " / ".join("%.3f" % O.t2[m & (O.mu >= a) & (O.mu < b)].mean() for a, b in ((20, 30), (30, 45), (45, 70)))))
ag = m & (np.hypot(O.pmE - O.g_pmra, O.pmN - O.g_pmdec) < np.maximum(5, 0.2 * O.mu))
pe = m & (O.g_epmra < 0.5) & (O.g_epmdec < 0.5); big = np.hypot(O.pmE - O.g_pmra, O.pmN - O.g_pmdec) > np.maximum(5, 0.3 * O.mu)
say("   restricted to Gaia motion errors < 0.5 mas/yr: %d; two-epoch motion off by more than max(5 mas/yr, 30%%): %d, of which T2 passes %d (false confirmations; %.2e of the T2 passes)" %
    (pe.sum(), (pe & big).sum(), (pe & big & O.t2).sum(), (pe & big & O.t2).sum() / max((pe & O.t2).sum(), 1)))
say("   of these, two-epoch motion agreeing with Gaia (within max(5 mas/yr, 20%%)): %d, T2 pass %d (%.3f); disagreeing with Gaia: %d, T2 pass %d (false confirmations)" %
    (ag.sum(), (ag & O.t2).sum(), (ag & O.t2).sum() / max(ag.sum(), 1), (m & ~ag).sum(), (m & ~ag & O.t2).sum()))
# static stars: how often would a false 20 mas/yr motion in a random direction be confirmed by UHS
st = ctl & (np.hypot(O.g_pmra, O.g_pmdec) < 3); rng = np.random.default_rng(5); th = rng.uniform(0, 2 * np.pi, len(O)); al0 = O.urE * np.sin(th) + O.urN * np.cos(th); sw0 = -O.urE * np.cos(th) + O.urN * np.sin(th)
for mu0 in (20.0, 30.0, 45.0):
    f = (al0 / mu0 >= 0.6) & (al0 / mu0 <= 1.4) & (np.abs(sw0) < np.maximum(3 * O.ur_sig, 0.3 * mu0)) & (np.hypot(O.urE, O.urN) >= 3 * O.ur_sig)
    say("T2 CONTROL, static Gaia stars (Gaia motion < 3 mas/yr) given a false motion of %d mas/yr in a random direction: %d of %d pass (%.2e); with J error > 0.1: %d of %d" %
        (mu0, (f & st).sum(), st.sum(), (f & st).sum() / max(st.sum(), 1), (f & st & (O.eJ > 0.1)).sum(), (st & (O.eJ > 0.1)).sum()))
sv = sel & tgt; say("TARGET SURVIVORS with UHS: %d; T2 usable %d; pass %d; fail %d" % (sv.sum(), (sv & O.t2_avail).sum(), (sv & O.t2).sum(), (sv & O.t2_avail & ~O.t2).sum()))
for a, b in ((20, 25), (25, 30), (30, 40), (40, 50), (50, 70)): say("   %d-%d mas/yr: usable %d, pass %d" % (a, b, (sv & O.t2_avail & (O.mu >= a) & (O.mu < b)).sum(), (sv & O.t2 & (O.mu >= a) & (O.mu < b)).sum()))
O[["idx", "objID", "u_ep", "J", "eJ", "u_class", "u_bits", "u_tie_n", "u_lone", "urE", "urN", "ur_sig", "t2_ratio", "t2_side", "t2_avail", "t2"]].to_parquet(OUT + "/uhs_match.parquet")
open(OUT + "/uhs.txt", "w").write("\n".join(L) + "\n")
