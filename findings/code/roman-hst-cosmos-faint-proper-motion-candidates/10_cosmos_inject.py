"""Injection test (rule 8), COSMOS. Real stars of the clean default-channel sample get their ACS position displaced by a
known extra motion (log-uniform 1-360 mas/yr, random direction) inside the real ACS catalogue; the default channel
(matching, tie, R1-R3, significance) and the wide channel (amended rule A7) are rerun.
Recovered = the pipeline pairs the Roman object with its own (moved) ACS source, the object passes the rejection rules,
S >= 5 (default channel) and the measured motion is within 3 sigma or 5% of real + injected.
R4, R6, R7 depend only on Roman data and are taken from the real run (a real fast mover would also move between the Roman
epochs, by up to 0.04"; that is not simulated).
Output work/pm/cosmos/injection.csv, injection_efficiency.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmcore import *
O = W + "/cosmos"
rng = np.random.default_rng(20261211)
M = pd.read_parquet(O + "/roman_master.parquet"); F0 = pd.read_parquet(O + "/first_acs.parquet")
T0 = pd.read_parquet(O + "/pm_all.parquet"); N = pd.read_csv(O + "/noise_model.csv")
LOC = pd.read_csv(O + "/stellar_locus.csv"); LC = LOC.f062_f158.values; LV = LOC.f814_f158.values
G = pd.read_csv(W + "/ext/gaia_cosmos.csv")
ra0, dec0 = M.ra0[0], M.dec0[0]
clean0 = T0.star & T0.pointlike & T0.used & ~T0.notie & ~T0.E & ~T0.R1 & ~T0.R2a & ~T0.R3 & ~T0.R4 & ~T0.R6 & ~T0.R7
pool = T0[clean0 & (T0.pm < 20)].copy()          # slow real stars, so the injected motion dominates
print("pool", len(pool))
NB, NPER = 3, 1500
res = []
for b in range(NB):
    pick = pool.sample(NPER, random_state=100 + b)
    mu = 10 ** rng.uniform(0, np.log10(360), NPER); th = rng.uniform(0, 2 * np.pi, NPER)
    F = F0.copy()
    idx = pd.Index(F.fid.values).get_indexer(pick.fid.values)
    ddx = -mu * np.sin(th) * pick.base_yr.values / 1e3; ddy = -mu * np.cos(th) * pick.base_yr.values / 1e3     # ACS position moved BACK along the motion
    F.loc[F.index[idx], "ra"] = F.ra.values[idx] + ddx / 3600 / np.cos(np.radians(F.dec.values[idx]))
    F.loc[F.index[idx], "dec"] = F.dec.values[idx] + ddy / 3600
    T, Mr, off = measure(M, F, ra0, dec0, verbose=False)
    # Roman-side quantities from the real run
    r0 = T0.set_index("rid")
    for c in ["rom_sig", "R4", "R6", "R7", "pointlike", "r_edge_med", "r_mag_f158", "r_mag_f062"]:
        T[c] = r0[c].reindex(T.rid.values).values
    T = significance(T, N)
    T["R1"] = (T.f_nn < R_BLEND) | (T.r_nn < R_BLEND) | (T.f_nn_at_r < R_BLEND) | (T.r_nn_at_f < R_BLEND) | T.flagbad
    T["R3"] = (T.r_edge_med < EDGE_PX) | T.edgebad
    cl = T.star & (T.pointlike == True) & T.used & np.isfinite(T.ddx) & ~T.R1 & (T.mag >= 16.5) & ~T.R3 & ~(T.R4 == True) & ~(T.R6 == True) & ~(T.R7 == True)
    Td = T.set_index("fid"); clmap = dict(zip(T.fid.values, cl.values))
    # ---- wide channel on this catalogue ----
    used = roman_used(Mr); pl = ((Mr.ext <= 0.5) & (Mr.sharp >= 0.5) & (Mr.sharp <= 1.1)).values
    fx, fy = tan_project(F.ra.values, F.dec.values, ra0, dec0); fx += off[0]; fy += off[1]
    ft = cKDTree(np.c_[fx, fy]); rt = cKDTree(np.c_[Mr.xi.values, Mr.eta.values])
    d1, _ = ft.query(np.c_[Mr.xi.values, Mr.eta.values])
    ro = np.where(used & pl & (d1 > R_DEF))[0]
    cnt = ft.query_ball_point(np.c_[Mr.xi.values, Mr.eta.values][ro], 20.0, return_length=True); ro = ro[cnt >= 10]
    dtg = decyear(np.nanmedian(Mr.mjd)) - 2016.0
    gra = G.ra + np.nan_to_num(G.pmra) * dtg / 3.6e6 / np.cos(np.radians(G.dec)); gdec = G.dec + np.nan_to_num(G.pmdec) * dtg / 3.6e6
    gx, gy = tan_project(gra, gdec, ra0, dec0)
    r4 = gaia_veto(Mr.xi.values[ro], Mr.eta.values[ro], gx, gy, G.phot_g_mean_mag.values)
    dd, _ = rt.query(np.c_[Mr.xi.values[ro], Mr.eta.values[ro]], k=2)
    ro = ro[~r4 & (dd[:, 1] >= R_BLEND)]
    d2, _ = rt.query(np.c_[fx, fy]); ao = np.where((d2 > R_DEF) & F.star.values)[0]
    at = cKDTree(np.c_[fx[ao], fy[ao]]); rot = cKDTree(np.c_[Mr.xi.values[ro], Mr.eta.values[ro]])
    wide = {}
    for k, l in enumerate(at.query_ball_point(np.c_[Mr.xi.values[ro], Mr.eta.values[ro]], R_WIDE)):
        if len(l) != 1: continue
        j = l[0]
        if len(rot.query_ball_point([fx[ao[j]], fy[ao[j]]], R_WIDE)) != 1: continue
        sep = np.hypot(fx[ao[j]] - Mr.xi.values[ro[k]], fy[ao[j]] - Mr.eta.values[ro[k]])
        if sep < R_DEF: continue
        m1 = F.mag.values[ao[j]]; h = Mr.mag_f158.values[ro[k]]; r = Mr.mag_f062.values[ro[k]]
        if np.isfinite(h) and np.isfinite(r):
            pred = h + np.interp(r - h, LC, LV) + max(r - h - LC[-1], 0) * (LV[-1] - LV[-2]) / (LC[-1] - LC[-2]); okc = abs(m1 - pred) <= 0.5
        elif np.isfinite(h): okc = 0.3 <= m1 - h <= 6
        else: okc = -1 <= r - m1 <= 1.5
        if okc: wide[F.fid.values[ao[j]]] = (Mr.rid.values[ro[k]], sep)
    for q, (_, p) in enumerate(pick.iterrows()):
        want = (p.pmx + mu[q] * np.sin(th[q]), p.pmy + mu[q] * np.cos(th[q]))
        rec = dict(batch=b, fid=p.fid, rid=p.rid, mag=p.mag, rmag=p.rmag, mu_inj=mu[q], pm_true=np.hypot(*want), chan="none", matched=False, clean=False, S=np.nan, pm_meas=np.nan, ok=False)
        if p.fid in Td.index:
            t = Td.loc[p.fid]
            if t.rid == p.rid:
                rec.update(chan="default", matched=True, clean=bool(clmap[p.fid]), S=t.S, pm_meas=t.pm)
                err = np.hypot(t.pmx - want[0], t.pmy - want[1])
                rec["ok"] = bool(rec["clean"] and t.S >= S_MIN and err <= max(3 * np.sqrt(2) * t.pm_err, 0.05 * rec["pm_true"]))
        if not rec["matched"] and p.fid in wide and wide[p.fid][0] == p.rid:
            pmw = 1e3 * wide[p.fid][1] / p.base_yr
            rec.update(chan="wide", matched=True, clean=True, pm_meas=pmw, ok=bool(abs(pmw - rec["pm_true"]) <= 0.05 * rec["pm_true"] + 3))
        res.append(rec)
    print("batch", b, "done", flush=True)
R = pd.DataFrame(res); R.to_csv(O + "/injection.csv", index=False)
lines = ["Injection: %d synthetic motions on real stars (F814W %.1f-%.1f). Efficiency = paired with own ACS source, clean, S>=5 (default) and motion recovered." % (len(R), R.mag.min(), R.mag.max()),
         "motion bin (mas/yr) | all mags: n, matched, recovered | F814W<22 | 22-24 | 24-26"]
mb = [1, 2, 3, 5, 8, 15, 30, 44, 60, 100, 180, 360]
for lo, hi in zip(mb[:-1], mb[1:]):
    m = (R.pm_true >= lo) & (R.pm_true < hi)
    s = "%5.0f-%-5.0f | n %4d matched %.2f recovered %.2f (default %.2f, wide %.2f)" % (lo, hi, m.sum(), R.matched[m].mean(), R.ok[m].mean(), (R.ok & (R.chan == "default"))[m].mean(), (R.ok & (R.chan == "wide"))[m].mean())
    for a, b_ in [(0, 22), (22, 24), (24, 27)]:
        mm = m & (R.mag >= a) & (R.mag < b_)
        s += " | %4d %.2f" % (mm.sum(), R.ok[mm].mean() if mm.sum() else np.nan)
    lines.append(s)
lines.append("The pool is the clean sample (already past R1-R7), so these efficiencies are conditional on the 65%% of matched stars that pass the rejection rules in the real run; multiply by 0.65 for the end-to-end figure.")
open(O + "/injection_efficiency.txt", "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
