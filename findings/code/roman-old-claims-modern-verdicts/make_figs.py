"""Hero figure and cutouts for the draft entry roman-old-claims-modern-verdicts. Every number is read from the result files
of the search (work/oldpapers/...); nothing is typed in by hand except labels.
Run from the project root: .venv/bin/python skydex/oldpapers/roman-old-claims-modern-verdicts/make_figs.py"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[v] = "1"
import io
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

W = "work/oldpapers"; D = os.path.dirname(os.path.abspath(__file__))


def webp(src, dst, maxw=1100, limit=145_000):
    im = Image.open(src).convert("RGB") if isinstance(src, str) else src
    if im.width > maxw:
        im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
    for q in (82, 75, 68, 60, 52, 45, 38, 30):
        b = io.BytesIO(); im.save(b, "WEBP", quality=q)
        if b.tell() < limit: break
    open(dst, "wb").write(b.getvalue()); print(dst, im.size, b.tell(), "bytes, quality", q)


fig, ax = plt.subplots(1, 3, figsize=(15, 4.9))
# (a) motion vectors in mas/yr: claim, plate-to-Gaia, Gaia-to-Roman
dm = pd.read_csv(os.path.join(W, "luyten/dss_motion.csv")).set_index("id")
r8 = pd.read_csv(os.path.join(W, "luyten/roman_motion_C8.csv")); r10 = pd.read_csv(os.path.join(W, "luyten/roman_motion_C10.csv"))
a = ax[0]
for key, rr, col, nm in [("C8_LP182-39", r8, "C0", "LP 182-39"), ("C10_LP938-40", r10, "C3", "LP 938-40")]:
    d = dm.loc[key]; mu, pa = d.claim_pm * 1000, d.claim_pa
    cx, cy = mu * np.sin(np.radians(pa)), mu * np.cos(np.radians(pa))
    a.annotate("", xy=(cx, cy), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=col, lw=1.5, ls="--"))
    a.text(cx, cy, " %s: Luyten" % nm, color=col, fontsize=8, va="center")
    px, py = d.pm_measured_mas_yr * np.sin(np.radians(d.pa_measured)), d.pm_measured_mas_yr * np.cos(np.radians(d.pa_measured))
    a.errorbar(px, py, xerr=d.pm_err_mas_yr, yerr=d.pm_err_mas_yr, fmt="s", color=col, mfc="white", ms=6, label="%s: plate %d to Gaia 2016" % (nm, int(d.plate_epoch)))
    a.errorbar(rr.pmra_mas_yr.median(), rr.pmdec_mas_yr.median(), xerr=rr.pm_err_mas_yr.median(), yerr=rr.pm_err_mas_yr.median(), fmt="o", color=col, ms=6,
               label="%s: Gaia 2016 to Roman 2026 (%d exp.)" % (nm, len(rr)))
a.axhline(0, color="0.8", lw=0.5); a.axvline(0, color="0.8", lw=0.5)
a.set_xlim(60, -280); a.set_ylim(-280, 60); a.set_aspect("equal")
a.set_xlabel("motion east (mas/yr)"); a.set_ylabel("motion north (mas/yr)"); a.legend(fontsize=7, loc="upper right")
a.set_title("(a) Luyten's motions: one confirmed, one refuted", fontsize=10)
# (b) PHL colours
ph = pd.read_csv(os.path.join(W, "phl/phot.csv")).dropna(subset=["ab"])
g = ph.groupby(["id", "filt"]).ab.median().unstack(); g = g[~g.index.duplicated()]
x = g.f158 - g.f213; y = g.f062 - g.f213
b = ax[1]
ctrl = g.index.str.contains("control")
b.scatter(x[ctrl], y[ctrl], s=14, c="0.6", label="control stars in the same images (%d)" % ctrl.sum())
for idx, nm, col in [("PHL269_chart_star_87520", "PHL 269 = SDSS quasar", "C3"), ("PHL284_blue_gaia_93952", "PHL 284 = DA white dwarf", "C0"),
                     ("PHL5166_chart_star_42848", "PHL 5166 chart star", "C2"), ("PHL5209_chart_star_45344", "PHL 5209 chart star", "C1")]:
    b.scatter(x[idx], y[idx], s=50, c=col, edgecolor="k", label=nm, zorder=3)
b.set_xlabel("F158 - F213 (AB)"); b.set_ylabel("F062 - F213 (AB)"); b.legend(fontsize=7, loc="lower right")
b.set_title("(b) Haro-Luyten blue objects, Roman 7-filter colours", fontsize=10)
# (c) Hodge third run
h = pd.read_csv(os.path.join(W, "hodge/deep_clouds.csv")).dropna(subset=["excess_max"]).reset_index(drop=True)
c = ax[2]; xi = np.arange(len(h))
colr = ["C2" if v.startswith("confirmed") else "C1" if v.startswith("reddening") else "0.5" for v in h.verdict]
c.bar(xi, h.excess_max, yerr=h.excess_err, color=colr, capsize=2)
c.scatter(xi, h.ctrl_p95_max, marker="_", s=200, c="k", zorder=3, label="95th percentile of control patches")
thr = [0.3 if str(l) in ("3", "4", "3-5", "5") else 0.08 for l in h.lynds]
c.scatter(xi, thr, marker="x", c="C3", zorder=3, label="excess Hodge's class requires")
c.set_xticks(xi); c.set_xticklabels(["%s %s" % ("H72" if p == "H72" else "H88", n) for p, n in zip(h.paper, h["no"])], rotation=90, fontsize=7)
c.set_ylabel("max F062-F158 excess (mag)"); c.legend(fontsize=7, loc="upper right")
c.set_title("(c) Hodge's LMC dark clouds: green = confirmed", fontsize=10)
plt.tight_layout()
buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=110); buf.seek(0)
webp(Image.open(buf).convert("RGB"), os.path.join(D, "hero.webp"), maxw=1650, limit=300_000)
webp(os.path.join(W, "sheets/C10_panel.png"), os.path.join(D, "lp938-40_panel.webp"))
im8 = Image.open(os.path.join(W, "sheets/C8_panel.png")).convert("RGB"); webp(im8.crop((0, 0, im8.width // 3, im8.height)), os.path.join(D, "lp182-39_panel.webp"))   # Roman panel only (the 1953 DSS panels at this scale show nothing)
webp(os.path.join(W, "phl/PHL269_fig6_overlay.png"), os.path.join(D, "phl269_chart.webp"))
webp(os.path.join(W, "phl/PHL284_fig6_overlay.png"), os.path.join(D, "phl284_chart.webp"))
webp(os.path.join(W, "hodge/deep_field_colour_map.png"), os.path.join(D, "hodge_colour_map.webp"))
