"""Final COSMOS candidate table after amendment A9: joins the candidate list with the Hubble Source Catalog epoch test and
marks each object verified / unverified. Output work/pm/cosmos/products/cosmos_candidates_final.csv, final_counts.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
PR = W + "/cosmos/products"
K = pd.read_csv(PR + "/cosmos_candidates.csv"); H = pd.read_csv(PR + "/hsc_check.csv")
H = H[["name", "status", "n_indep", "indep_t", "indep_filters", "hst_pmra", "hst_pmdec", "hst_dt"]].rename(columns={"status": "hsc_status", "n_indep": "hsc_n_indep", "indep_t": "hsc_epochs", "indep_filters": "hsc_filters"})
K = K.merge(H, on="name", how="left")
K["v_c20"] = K.c20_test == "on track"
K["hst_dpm"] = np.hypot(K.hst_pmra - K.pmra, K.hst_pmdec - K.pmdec)
K["v_hsc"] = K.hst_dpm < 4.0
K["verified"] = K.v_c20 | K.v_hsc
K["status"] = np.where(~K.verified, "unverified", np.where(K.known, "known object", "candidate"))
K.round(6).to_csv(PR + "/cosmos_candidates_final.csv", index=False)
t = []
for c, g in K.groupby("cls"):
    t.append("%-45s total %2d | verified %2d (COSMOS2020 %2d, HST second epoch %2d, both %2d) | verified and not known %2d | unverified %2d" % (c, len(g), g.verified.sum(), g.v_c20.sum(), g.v_hsc.sum(), (g.v_c20 & g.v_hsc).sum(), (g.status == "candidate").sum(), (~g.verified).sum()))
j = K[np.isfinite(K.hst_pmra)]
t.append("HST-only motion (COSMOS ACS epoch to a later HST epoch, Hubble Source Catalog positions) minus long-baseline motion, %d objects: median (%.2f, %.2f) mas/yr, robust scatter (%.2f, %.2f), largest %.1f" % (
    len(j), (j.hst_pmra - j.pmra).median(), (j.hst_pmdec - j.pmdec).median(), mad_sigma(j.hst_pmra - j.pmra), mad_sigma(j.hst_pmdec - j.pmdec), j.hst_dpm.max()))
c = K[K.status == "candidate"]
t.append("candidates (verified, not known): %d ; F814W %.1f-%.1f ; motion %.1f-%.1f mas/yr" % (len(c), c.F814W.min(), c.F814W.max(), c.pm.min(), c.pm.max()))
open(PR + "/final_counts.txt", "w").write("\n".join(t) + "\n"); print("\n".join(t))
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
print(c[["cls", "channel", "name", "ra", "dec", "pmra", "pmdec", "pm", "pm_err", "F814W", "F158", "g_i", "d_pc", "vtan", "v_c20", "v_hsc", "hst_pmra", "hst_pmdec"]].round(2).to_string())
