"""Linear Rossby spin-down law on clusters that are not in the finding (M48, NGC 2281, new M67 periods), and an epoch-level bootstrap.

usage: python3 unseen_clusters.py --data-dir <folder downloaded by the finding's reproduce_rossby_spindown.py> [--out results.json]
M48 (J/A+A/583/A73), NGC 2281 (J/A+A/674/A152) and M67 (J/A+A/672/A159) are fetched from VizieR into the same folder.
"""
import argparse, json, sys, urllib.request, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "code" / "pysr-linear-rossby-spindown-law"))
import reproduce_rossby_spindown as Q
ap = argparse.ArgumentParser(); ap.add_argument("--data-dir", type=Path, required=True); ap.add_argument("--out", type=Path); a = ap.parse_args(); OUT = {}
d1, d2, _, _, _ = Q.load_all_tiers(a.data_dir); MODELS = Q.build_models(); num = lambda s: pd.to_numeric(s, errors="coerce")
use = {"B1_Skumanich": "Skumanich 72", "B2_Barnes07": "Barnes 07", "B2c_Barnes10_Ro0": "Barnes 10", "B3_Angus19": "Angus+19", "L2_RoExp2p": "Rossby law (2p)", "L1_RoFlux2p": "T^4 form (2p)", "L4_SelfCont3p": "no-tau form (3p)"}
arr = lambda d: (d.age_gyr.values, d.teff.values, np.log10(d.prot.values)); rm = lambda r: float(np.sqrt(np.mean(np.asarray(r) ** 2)))
fit = lambda k, d: Q.fit_model(MODELS[k]["fn"], MODELS[k]["p0"], MODELS[k]["bounds"], *arr(d)); pred = lambda k, p, d: MODELS[k]["fn"](p, d.age_gyr.values, d.teff.values)

def vizier(cat, name):
    f = a.data_dir / "unseen" / name; f.parent.mkdir(exist_ok=True)
    if not f.exists():
        r = urllib.request.Request("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=" + cat.replace("+", "%2B") + "&-out.max=unlimited&-out.all", headers={"User-Agent": "Mozilla/5.0"}); f.write_bytes(urllib.request.urlopen(r, timeout=90).read())
    L = f.read_text().splitlines(); i = next(i for i, l in enumerate(L) if l.startswith("recno")); j = next((j for j in range(i + 3, len(L)) if not L[j].strip() or L[j][0] == "#"), len(L)); return pd.DataFrame([l.split("\t") for l in L[i + 3:j]], columns=L[i].split("\t")).apply(lambda s: s.str.strip())
mm = pd.read_csv(a.data_dir / "mamajek_table.txt", comment="#", sep=r"\s+")
def to_bprp(x, col): t = mm.assign(x=num(mm[col]), y=num(mm["Bp-Rp"]), T=num(mm.Teff)).dropna(subset=["x", "y"]); t = t[t["T"].between(3300, 8000)].sort_values("x").drop_duplicates("x"); return np.interp(x, t.x, t.y, left=np.nan, right=np.nan)
m48, n2281, m67 = vizier("J/A+A/583/A73/table2", "m48.tsv"), vizier("J/A+A/674/A152/periods", "n2281.tsv"), vizier("J/A+A/672/A159/tablec4", "m67.tsv")
m67 = m67[(m67.MS == "Y") & (m67.M67 == "M") & (m67.binary == "N") & (m67.photbin != "Y")]                         # single main-sequence members by the catalog's own flags
new = pd.concat([pd.DataFrame(dict(cluster="M48", age_gyr=.45, teff=Q.teff_curtis20(to_bprp(num(m48["B-V"]) - .08, "B-V"), 0.), prot=num(m48.Per))), pd.DataFrame(dict(cluster="NGC 2281", age_gyr=.435, teff=Q.teff_curtis20(to_bprp(num(n2281["(G-RP)0"]), "G-Rp"), 0.), prot=num(n2281.Per))), pd.DataFrame(dict(cluster="M67 (Gruner+23)", age_gyr=4., teff=Q.teff_curtis20(num(m67["BP-RP0"]), 0.), prot=num(m67.Per)))]).dropna()
new = new[new.teff.between(3800, 6200) & new.prot.between(.1, 80)]; s = d1[d1.epoch == "E030"]; w = np.polyfit(s.teff / 5000 - 1, np.log10(s.prot), 3)
new = new[np.log10(new.prot) > np.polyval(w, new.teff / 5000 - 1) + np.log10(.8)]                                   # slow sequence: above 0.8x the observed 0.30 Gyr sequence, no model used
P = {k: fit(k, d1) for k in use}; print("[1] constants frozen on the finding's nine clusters: median residual / RMSE / median |residual| (dex)")
for c, d in new.groupby("cluster"):
    y = np.log10(d.prot.values); R = {n: y - pred(k, P[k], d) for k, n in use.items()}
    try: from gyrointerp.models import slow_sequence; R["gyro-interp (56p)"] = y - np.log10([float(np.ravel(slow_sequence(np.array([t]), g * 1000, poly_order=7))[0]) for t, g in zip(d.teff, d.age_gyr)])
    except Exception as e: print("  gyro-interp skipped:", type(e).__name__)
    OUT.setdefault("unseen", {})[c] = {"N": len(d), **{n: [float(np.nanmedian(r)), float(np.sqrt(np.nanmean(r ** 2))), float(np.nanmedian(np.abs(r)))] for n, r in R.items()}}; print(f"  {c:16s} N={len(d):2d}  " + "  ".join(f"{n} {v[0]:+.3f}/{v[1]:.3f}/{v[2]:.3f}" for n, v in OUT["unseen"][c].items() if n != "N"))

u = new[new.cluster.isin(["M48", "NGC 2281"])]; y = np.log10(u.prot.values); r0 = y - pred("L2_RoExp2p", P["L2_RoExp2p"], u); g = np.random.default_rng(1); i = g.integers(0, len(u), (4000, len(u))); print(f"  M48 and NGC 2281 together, N={len(u)}: law RMSE {rm(r0):.4f}; law minus model, star bootstrap 95%, for adopted ages x0.85, x1, x1.15")
for k in list(use)[:4]:
    o = []
    for f in (.85, 1., 1.15): v = u.assign(age_gyr=u.age_gyr * f); a1, a2 = (y - pred(q, P[q], v) for q in ("L2_RoExp2p", k)); o.append([rm(a1) - rm(a2), *np.percentile(np.sqrt((a1[i] ** 2).mean(1)) - np.sqrt((a2[i] ** 2).mean(1)), [2.5, 97.5]).tolist()])
    OUT.setdefault("unseen_paired", {})[use[k]] = o; print(f"    vs {use[k]:14s} " + "  ".join("{:+.4f} [{:+.4f},{:+.4f}]".format(*q) for q in o))
print("\n[2] leave-one-epoch-out residuals, resampling the six epochs instead of the 521 stars"); ep = d1.epoch.values; E = np.unique(ep); R = {}; g = np.random.default_rng(0)
for k in list(use)[:5]:
    R[k] = np.zeros(len(d1))
    for e in E: m = ep == e; R[k][m] = arr(d1[m])[2] - pred(k, fit(k, d1[~m]), d1[m])
L = R["L2_RoExp2p"]; j = g.integers(0, 6, (20000, 6)); tot = lambda r: np.array([[np.sum(r[ep == e] ** 2), np.sum(ep == e)] for e in E]); boot = lambda r: np.sqrt(tot(r)[j].sum(1)[:, 0] / tot(r)[j].sum(1)[:, 1])
for k in list(use)[:4]:
    q = boot(L) - boot(R[k]); OUT.setdefault("epoch_bootstrap", {})[use[k]] = o = [rm(L) - rm(R[k]), *np.percentile(q, [2.5, 97.5]).tolist(), int((tot(L)[:, 0] < tot(R[k])[:, 0]).sum())]; print(f"  law minus {use[k]:14s} {o[0]:+.4f} [{o[1]:+.4f},{o[2]:+.4f}]  epochs won {o[3]}/6")

print("\n[3] stars hotter than 5700 K in the clusters older than 2 Gyr, law residuals"); old = pd.concat([d1[d1.age_gyr > 2], d2[d2.cluster == "NGC-6819"]])
for c, d in old[old.teff > 5700].groupby("cluster"): r = arr(d)[2] - pred("L2_RoExp2p", P["L2_RoExp2p"], d); OUT.setdefault("hot_old", {})[c] = [len(d), float(r.mean()), rm(r)]; print(f"  {c:13s} N={len(d):2d} mean {r.mean():+.3f} rms {rm(r):.3f}")
sun = pd.DataFrame(dict(age_gyr=[4., 4.568], teff=[5772.] * 2)); OUT["sun"] = {use[k]: (10 ** pred(k, P[k], sun)).tolist() for k in use}; print("  period at 5772 K for 4.0 and 4.57 Gyr (Sun 25.4 d):", {k: np.round(v, 1).tolist() for k, v in OUT["sun"].items()})
if a.out: a.out.write_text(json.dumps(OUT, indent=1))
