"""Field B injection: synthetic motions are given to clean, non-moving stars (S < 3 in the real run) by moving their Euclid
catalogue position back along a random direction, and the whole default-channel matching is rerun (mutual nearest
neighbour within 1 arcsec, neighbour rule R1, local tie, significance with the real noise table). Roman-only quantities
(point-like, R3, R4, R6, position error) are taken from the real run. The third-epoch test is not simulated; its pass
rate for real movers (Gaia stars) is quoted separately.
usage: 26_euclid_inject.py <name> [npass=8]   Output: work/pm/<name>/injection.csv, injection_efficiency.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from euclid_first import *
import pmcore
name = sys.argv[1]; NP = int(sys.argv[2]) if len(sys.argv) > 2 else 8
O = W + "/" + name; pmcore.REF_MAG = (20.0, 24.0)
F0 = first_catalogue(name); M = pd.read_parquet(O + "/roman_master.parquet"); ra0, dec0 = M.ra0[0], M.dec0[0]
T0 = pd.read_parquet(O + "/pm_all.parquet"); N = pd.read_csv(O + "/noise_model.csv"); SAT = float(open(O + "/satlim.txt").read())
st = T0[T0.clean_star & (T0.S < 3)]; print("static clean stars used for injection:", len(st), "of", T0.clean_star.sum(), "clean stars", flush=True)
fidx = pd.Series(np.arange(len(F0)), index=F0.fid.values); rng = np.random.default_rng(20261211); rows = []
r0 = T0.drop_duplicates("rid").set_index("rid")
for p in range(NP):
    F = F0.copy()
    pm = 10 ** rng.uniform(np.log10(5), np.log10(700), len(st)); th = rng.uniform(0, 2 * np.pi, len(st))
    ix = pm * np.sin(th); iy = pm * np.cos(th)                                  # injected motion (east, north), mas/yr
    idx = fidx.reindex(st.fid.values).values; cd = np.cos(np.radians(F.dec.values[idx]))
    F.loc[F.index[idx], "ra"] = F.ra.values[idx] - ix * st.base_yr.values / 3.6e6 / cd          # earlier position = present - motion x baseline
    F.loc[F.index[idx], "dec"] = F.dec.values[idx] - iy * st.base_yr.values / 3.6e6
    T, Mr, off = measure(M, F, ra0, dec0, verbose=False)
    for c in ["rom_sig", "R4", "R6", "pointlike", "r_edge_med"]: T[c] = r0[c].reindex(T.rid.values).values
    T = significance(T, N)
    T["R1"] = (T.f_nn < R_BLEND) | (T.r_nn < R_BLEND) | (T.f_nn_at_r < R_BLEND) | (T.r_nn_at_f < R_BLEND) | T.flagbad
    T["clean"] = T.star & (T.pointlike == True) & T.used & np.isfinite(T.ddx) & ~T.R1 & (T.mag >= SAT) & ~(T.r_edge_med < EDGE_PX) & ~(T.R4 == True) & ~(T.R6 == True)
    Td = T.drop_duplicates("fid").set_index("fid")
    for k, (f, rid) in enumerate(zip(st.fid.values, st.rid.values)):
        row = dict(ipass=p, fid=f, mag=st.mag.values[k], f158=st.r_mag_f158.values[k], inj=pm[k], ix=ix[k], iy=iy[k], matched=False, clean=False, S=np.nan, rx=np.nan, ry=np.nan, r1=False)
        if f in Td.index and Td.at[f, "rid"] == rid:
            t = Td.loc[f]; row.update(matched=True, clean=bool(t.clean), S=t.S, rx=t.pmx - st.pmx.values[k], ry=t.pmy - st.pmy.values[k], r1=bool(t.R1))
        rows.append(row)
    print("pass", p, "done", flush=True)
R = pd.DataFrame(rows)
R["rec"] = R.matched & R.clean & (R.S >= 5) & (np.hypot(R.rx - R.ix, R.ry - R.iy) < np.maximum(0.3 * R.inj, 15.0))
R.to_csv(O + "/injection.csv", index=False)
out = ["Field B injection: %d synthetic motions on %d static clean stars (%d passes); recovered = same pair matched, all cleaning rules passed, S >= 5, motion within max(30%%, 15 mas/yr) of the injected one" % (len(R), len(st), NP),
       "fractions are conditional on a star being in the clean sample (%d of %d matched star-class point-like objects = %.2f); the third-epoch test is not included" % (T0.clean_star.sum(), (T0.star & T0.pointlike).sum(), T0.clean_star.sum() / (T0.star & T0.pointlike).sum())]
pb = [5, 10, 20, 30, 40, 50, 60, 80, 120, 200, 300, 400, 480, 700]; mb = [(17, 20), (20, 21.5), (21.5, 23), (23, 25)]
out.append("%-14s %6s %8s %8s " % ("motion mas/yr", "n", "matched", "all") + " ".join("m1 %s-%s" % b for b in mb))
for lo, hi in zip(pb[:-1], pb[1:]):
    m = (R.inj >= lo) & (R.inj < hi)
    out.append("%5d-%-8d %6d %8.2f %8.2f " % (lo, hi, m.sum(), R.matched[m].mean(), R.rec[m].mean()) + " ".join("%10.2f" % R.rec[m & (R.mag >= a) & (R.mag < b)].mean() if (m & (R.mag >= a) & (R.mag < b)).sum() >= 10 else "%10s" % "-" for a, b in mb))
m = R.inj < 15; out.append("false significance at injected motions below 15 mas/yr: S >= 5 for %d of %d clean matched" % ((R.S[m & R.clean] >= 5).sum(), (m & R.clean).sum()))
m = (R.inj >= 80) & (R.inj < 400); out.append("losses at 80-400 mas/yr: not matched %.3f, neighbour rule R1 %.3f" % (1 - R.matched[m].mean(), (R.matched & R.r1)[m].mean()))
open(O + "/injection_efficiency.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))
