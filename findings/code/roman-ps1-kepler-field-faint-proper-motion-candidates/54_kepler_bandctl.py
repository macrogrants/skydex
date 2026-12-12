"""Field C: the band test (49) on the published list and on three control samples (rules A11, A11c (3)):
(a) Gaia movers selected by the two-epoch cut whose motion agrees with Gaia (should pass), (b) the false movers of the static
Gaia sample (PS1 mean-position errors; should fail), (c) target survivors rejected by T1 or T2 (should mostly fail).
usage: 54_kepler_bandctl.py [n_per_control=300]     out: work/pm/kepler1087/band_survivors_band.csv, band_ctl_*_band.csv, band_controls.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import subprocess
OUT = W + "/" + os.environ.get("PM_FIELD", "kepler1087"); N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
O = pd.read_parquet(OUT + "/sel_all.parquet", columns=["idx", "sel", "clean", "gclass", "g_pmra", "g_pmdec", "g_epmra", "pmE", "pmN", "mu", "n_good", "t1"])
if os.path.exists(OUT + "/uhs_match.parquet"): O = O.merge(pd.read_parquet(OUT + "/uhs_match.parquet")[["idx", "t2_avail", "t2"]], on="idx", how="left")
O["t2_avail"] = O.t2_avail.fillna(False).astype(bool); O["t2"] = O.t2.fillna(False).astype(bool)
C = pd.read_csv(OUT + "/products/kepler_candidates.csv"); gm = O.sel & (O.gclass == 2) & (O.n_good >= 2) & (O.g_epmra < 0.5); gmu = np.hypot(O.g_pmra, O.g_pmdec)
L = {"survivors": C[C.channel == "slow"][["idx"]] if "channel" in C else C[["idx"]], "ctl_gaia_movers": O[gm & (np.hypot(O.pmE - O.g_pmra, O.pmN - O.g_pmdec) < np.maximum(5, 0.2 * O.mu)) & (O.mu >= 40)][["idx"]],
     "ctl_gaia_false": O[gm & (gmu < 3)][["idx"]], "ctl_rejected": O[O.sel & O.gclass.isin([0, 1]) & (O.n_good >= 2) & (((O.gclass == 1) & ~O.t1) | (O.t2_avail & ~O.t2)) & (O.mu >= 40)][["idx"]]}
txt = ["band test (PS1 stack positions per band against the adopted motion), %s UTC" % time.strftime("%Y-%m-%d %H:%M", time.gmtime())]
for k, d in L.items():
    if k != "survivors" and len(d) > N: d = d.sample(N, random_state=11)
    f = "%s/band_%s_list.csv" % (OUT, k); d.to_csv(f, index=False)
    r = subprocess.run([sys.executable, os.path.dirname(os.path.abspath(__file__)) + "/49_kepler_band.py", f, "%s/band_%s" % (OUT, k), "4"], capture_output=True, text=True); os.remove(f)
    B = pd.read_csv("%s/band_%s_band.csv" % (OUT, k)); t = B[B.nband > 0]
    txt.append("%-16s: %d objects, %d with a usable stack band, pass %d, fail %d (fail fraction %.3f); %s" % (k, len(B), len(t), (~t.band_fail).sum(), t.band_fail.sum(), t.band_fail.mean() if len(t) else np.nan, r.stdout.strip().split("\n")[-1] if r.stdout.strip() else r.stderr[-200:]))
    if os.path.exists("%s/band_%s_stack.csv" % (OUT, k)) and k != "survivors": os.remove("%s/band_%s_stack.csv" % (OUT, k))
open(OUT + "/band_controls.txt", "w").write("\n".join(txt) + "\n"); print("\n".join(txt))
