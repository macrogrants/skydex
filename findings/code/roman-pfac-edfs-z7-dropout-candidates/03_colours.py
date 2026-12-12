"""Expected colours through the Roman filters (before any selection): high-redshift galaxies and quasars (z = 5.5-10, Inoue+14 IGM)
and contaminants (z = 0.2-4 galaxies of every EAZY template, M/L/T dwarfs from SpeX, ATMO 2020 T/Y models, BT-Settl stars, reddened stars).
outputs: work/highz/colours/tracks_galaxy.csv   one row per (template, z): AB colours between adjacent Roman filters and break colours
         work/highz/colours/stars.csv           one row per stellar/dwarf template
         work/highz/colours/template_info.csv   rest-frame description of each EAZY template (UV slope, 4000 A break, strongest line excess)
         work/highz/colours/summary.txt         the numbers the selection rules are built on
         work/highz/colours/colours.png
usage: 03_colours.py"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, "code/highz")
import sedlib as S
O = "work/highz/colours"; os.makedirs(O, exist_ok=True)
FL = ["F062", "F087", "F106", "F129", "F158", "F184", "F213", "F146"]
PAIRS = [("F062", "F087"), ("F087", "F106"), ("F106", "F129"), ("F129", "F158"), ("F158", "F184"), ("F184", "F213"),
         ("F062", "F106"), ("F062", "F129"), ("F062", "F158"), ("F087", "F129"), ("F087", "F158"), ("F106", "F158"), ("F129", "F184"), ("F106", "F184")]
def cols(f):
    d = {}
    for a, b in PAIRS:
        fa, fb = f[FL.index(a)], f[FL.index(b)]
        d["%s-%s" % (a, b)] = np.nan if not (np.isfinite(fa) and np.isfinite(fb) and fb > 0) else (99.0 if fa <= 0 else min(99.0, -2.5 * np.log10(fa / fb)))
    return d
# ---- template description
T = S.eazy_templates(); info = []
for i, (w, f) in enumerate(T):
    k = (w > 1300) & (w < 2600); beta = np.polyfit(np.log(w[k]), np.log(np.clip(f[k], 1e-40, None)), 1)[0]
    d4 = np.mean((f * w * w)[(w > 4000) & (w < 4100)]) / np.mean((f * w * w)[(w > 3850) & (w < 3950)])
    cont = np.median(f[(w > 4700) & (w < 5200)]); line = f[(w > 4990) & (w < 5025)].max() / cont
    info.append(dict(template=i + 1, uv_slope_beta=round(beta, 2), d4000=round(d4, 2), oiii5007_peak_over_cont=round(line, 1)))
pd.DataFrame(info).to_csv(O + "/template_info.csv", index=False)
# ---- galaxy / quasar tracks
zg = np.round(np.concatenate([np.arange(0.2, 5.5, 0.1), np.arange(5.5, 10.01, 0.1)]), 2)
G = S.galaxy_grid(FL, zg)
rows = []
for iz, z in enumerate(zg):
    for it in range(G.shape[1]):
        r = dict(template="QSO" if it == 12 else "E%02d" % (it + 1), z=z); r.update(cols(G[iz, it])); rows.append(r)
GT = pd.DataFrame(rows); GT.to_csv(O + "/tracks_galaxy.csv", index=False)
# ---- stars and dwarfs
SG = S.star_grid(FL); rows = []
for name, kind, f in SG:
    r = dict(name=name, kind=kind); r.update(cols(f)); rows.append(r)
ST = pd.DataFrame(rows); ST.to_csv(O + "/stars.csv", index=False)
# ---- summary
I = pd.DataFrame(info); blue = ["E%02d" % t for t in I.template[I.uv_slope_beta < -1.2]]
L = []
L.append("EAZY templates with rest-UV slope beta < -1.2 (used as 'Lyman-break galaxy' templates): " + " ".join(blue))
L.append(I.to_string(index=False)); L.append("")
def rng(df, c): return "%.2f .. %.2f" % (df[c].min(), df[c].max())
for zlo, zhi in ((5.5, 6.0), (6.0, 6.5), (6.5, 7.0), (7.0, 7.5), (7.5, 8.0), (8.0, 8.5), (8.5, 9.0), (9.0, 9.5), (9.5, 10.0)):
    a = GT[(GT.z >= zlo) & (GT.z < zhi + 1e-6) & GT.template.isin(blue)]; q = GT[(GT.z >= zlo) & (GT.z < zhi + 1e-6) & (GT.template == "QSO")]
    L.append("z %.1f-%.1f  LBG templates:  " % (zlo, zhi) + "  ".join("%s %s" % (c, rng(a, c)) for c in ("F062-F087", "F087-F106", "F106-F129", "F129-F158", "F158-F184", "F087-F129", "F106-F158")))
    L.append("z %.1f-%.1f  quasar:         " % (zlo, zhi) + "  ".join("%s %s" % (c, rng(q, c)) for c in ("F062-F087", "F087-F106", "F106-F129", "F129-F158", "F158-F184", "F087-F129", "F106-F158")))
L.append("")
low = GT[(GT.z <= 4.0) & (GT.template != "QSO")]
for c in ("F062-F087", "F087-F106", "F106-F129", "F129-F158", "F087-F129", "F106-F158", "F062-F129", "F062-F158"):
    j = low[c].idxmax(); L.append("reddest z<=4 galaxy template in %s: %.2f (%s at z=%.1f; there F129-F158 %.2f, F158-F184 %.2f)" % (c, low.loc[j, c], low.loc[j, "template"], low.loc[j, "z"], low.loc[j, "F129-F158"], low.loc[j, "F158-F184"]))
L.append("")
for kind in ("spex", "atmo2020", "btsettl", "reddened"):
    a = ST[ST.kind == kind]
    L.append("%-9s n=%d  " % (kind, len(a)) + "  ".join("%s %s" % (c, rng(a, c)) for c in ("F087-F106", "F106-F129", "F129-F158", "F158-F184", "F087-F129", "F106-F158")))
L.append(""); L.append("SpeX by type (median of the picked spectra):")
sp = ST[ST.kind == "spex"].copy(); sp["type"] = sp.name.str.extract(r"SpeX (\S+)")[0]
L.append(sp.groupby("type", sort=False)[["F087-F106", "F106-F129", "F129-F158", "F158-F184", "F087-F129", "F106-F158"]].median().round(2).to_string())
L.append(""); L.append("ATMO 2020 (logg 5.0):")
at = ST[(ST.kind == "atmo2020") & ST.name.str.contains("logg 5.0")]
L.append(at[["name", "F062-F087", "F087-F106", "F106-F129", "F129-F158", "F158-F184", "F087-F129", "F106-F158"]].round(2).to_string(index=False))
open(O + "/summary.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
# ---- figure
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(16, 5.2))
for a, (cx, cy, ttl) in zip(ax, (("F129-F158", "F087-F129", "F087 dropouts (z about 6.5-7.5)"), ("F158-F184", "F106-F158", "F106 dropouts (z about 7.5-9)"), ("F158-F184", "F129-F158", "F129 dropouts (z above 9.5)"))):
    lo = GT[(GT.z <= 4) & (GT.template != "QSO")]; a.scatter(lo[cx], lo[cy].clip(upper=6), s=5, c="0.6", label="EAZY templates, z 0.2-4")
    hi = GT[(GT.z >= 5.5) & GT.template.isin(blue)]; sc = a.scatter(hi[cx], hi[cy].clip(upper=6), s=9, c=hi.z, cmap="viridis", label="LBG templates, z 5.5-10")
    q = GT[(GT.z >= 5.5) & (GT.template == "QSO")]; a.plot(q[cx], q[cy].clip(upper=6), "-", c="tab:red", lw=1.5, label="quasar composite, z 5.5-10")
    for kind, m, c in (("spex", "*", "tab:orange"), ("atmo2020", "v", "tab:brown"), ("btsettl", ".", "k"), ("reddened", "x", "tab:purple")):
        s = ST[ST.kind == kind]; a.scatter(s[cx], s[cy].clip(upper=6), s=22, marker=m, c=c, label={"spex": "SpeX M6-T8", "atmo2020": "ATMO 2020, 250-2000 K", "btsettl": "BT-Settl stars", "reddened": "reddened stars, A_V 2-10"}[kind])
    a.set_xlabel(cx + " (AB)"); a.set_ylabel(cy + " (AB, clipped at 6)"); a.set_title(ttl); a.set_xlim(-2.5, 3)
ax[0].legend(fontsize=7, loc="upper left"); plt.colorbar(sc, ax=ax[2], label="redshift")
plt.tight_layout(); plt.savefig(O + "/colours.png", dpi=110)
