"""Publication figure: the Orion Trapezium (theta1 Ori) in Roman WFI images, with the geometry, relative proper motions
and parallaxes of a chosen four-star subset from Gaia DR3.  Two variants are written: the classical four {A,B,C,D} and
the Gaia-consistent four {A,B,C,E}.
Inputs : figures/orion_trapezium/orion_trapezium_data.npz and stars.csv (from 24_orion_figure_data.py),
         work/trapezium/deliverables/track1_orion_trapezium.csv (chi-squared and distance per subset)
Outputs: figures/orion_trapezium/orion_trapezium_{ABCD,ABCE}.{pdf,png}, orion_trapezium_image_clean.png, figure_values.json
Run    : .venv/bin/python code/trapezium/25_orion_figure.py
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import json, itertools
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.lines import Line2D
from astropy.visualization import make_lupton_rgb
from PIL import Image
from scipy import ndimage

OUT = "figures/orion_trapezium"
INK, INK2, RULE = "#191919", "#666666", "#c8c8c8"          # text inks and recessive rule colour
C_MEMBER, C_PM = "#257de0", "#f47230"                      # slots 1 and 2 of the validated default categorical palette
plt.rcParams.update({"font.family": "STIXGeneral", "mathtext.fontset": "stix", "font.size": 8, "axes.linewidth": 0.6, "axes.edgecolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "xtick.labelcolor": INK, "ytick.labelcolor": INK, "axes.labelcolor": INK,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.size": 2.5, "ytick.major.size": 2.5, "pdf.fonttype": 42, "ps.fonttype": 42})

z = np.load(os.path.join(OUT, "orion_trapezium_data.npz")); N = int(z["N"]); S = float(z["S"]); info = json.loads(str(z["info"]))
st = pd.read_csv(os.path.join(OUT, "stars.csv"), dtype={"source_id": str}).set_index("label")
tb = pd.read_csv("work/trapezium/deliverables/track1_orion_trapezium.csv").drop_duplicates("name")
half = N * S / 2


def channel(f):
    a = z[f].astype("f8"); bad = np.isnan(a)
    med = ndimage.median_filter(np.where(bad, np.nanmedian(a), a), 17)
    low = ~bad & (a < med - 0.35 * np.abs(med))          # isolated low pixels (unflagged bad pixels) take the local median; display only
    a = np.where(low, med, a)
    a = a - np.nanpercentile(a, 1.0)
    return a / np.nanpercentile(a, 90.0), bad


(r, br), (g, bg), (b, bb) = channel("f213"), channel("f158"), channel("f106")
bad = br | bg | bb
top = 1e4
rgb = make_lupton_rgb(np.where(bad, top, r), np.where(bad, top, g), np.where(bad, top, b), minimum=0.0, stretch=1.5, Q=8.0)
Image.fromarray(rgb).save(os.path.join(OUT, "orion_trapezium_image_clean.png"))
STROKE = [pe.withStroke(linewidth=1.6, foreground="black")]
# label offsets on the image (arcsec east, north), chosen to sit clear of the diffraction spikes
LABEL_PLACE = {"ABCD": {"AB": ("n", -1.7), "BC": ("f", 0.72)}, "ABCE": {"AB": ("f", 0.5), "CE": ("f", 0.6), "BC": ("n", 2.3)}}   # ("n", offset in arcsec along the outward normal) or ("f", fraction along the segment)
LOFF = {"A": (-2.6, -2.4), "B": (-2.4, 2.6), "C": (3.2, -2.6), "D": (3.0, 2.6), "E": (-3.2, 1.2)}


def figure(members):
    key = "".join(members); other = [l for l in st.index if l not in members]
    row = tb[tb.name.str.contains("{%s}" % ",".join(members), regex=False)].iloc[0]
    dpc = float(row.distance_pc)
    fig = plt.figure(figsize=(7.1, 3.86))
    axI = fig.add_axes([0.008, 0.015, 0.528, 0.97])
    axG = fig.add_axes([0.628, 0.435, 0.362, 0.455])
    axP = fig.add_axes([0.628, 0.105, 0.362, 0.165])

    # ---------------------------------------------------------------- (a) image
    axI.imshow(rgb, extent=[half, -half, -half, half], interpolation="lanczos")
    axI.set_xticks([]); axI.set_yticks([])
    for s_ in axI.spines.values(): s_.set_visible(False)
    for l in st.index:
        x, y = st.xi_arcsec[l], st.eta_arcsec[l]; dx, dy = LOFF[l]; m = l in members
        axI.plot([x + 0.42 * dx, x + 0.78 * dx], [y + 0.42 * dy, y + 0.78 * dy], color="white", lw=0.7, alpha=0.95 if m else 0.7, path_effects=[pe.withStroke(linewidth=1.5, foreground="black")])
        axI.text(x + dx, y + dy, l, color="white", fontsize=11 if m else 9, fontweight="bold" if m else "normal", fontstyle="normal" if m else "italic",
                 ha="center", va="center", path_effects=STROKE, alpha=1.0 if m else 0.85)
    x0, y0 = half - 3.0, -half + 3.2
    axI.plot([x0, x0 - 10], [y0, y0], color="white", lw=1.6, solid_capstyle="butt", path_effects=[pe.withStroke(linewidth=2.8, foreground="black")])
    axI.text(x0 - 5, y0 + 1.0, "10$''$ = %s au" % format(int(round(10 * dpc, -1)), ","), color="white", ha="center", va="bottom", fontsize=8.5, path_effects=STROKE)
    cx, cy, L = -half + 4.2, half - 9.0, 4.6
    for (ddx, ddy, t) in ((0, L, "N"), (L, 0, "E")):
        axI.annotate("", xy=(cx + ddx, cy + ddy), xytext=(cx, cy), arrowprops=dict(arrowstyle="-|>", color="white", lw=1.0, mutation_scale=7, path_effects=[pe.withStroke(linewidth=2.2, foreground="black")]))
        axI.text(cx + ddx * 1.28, cy + ddy * 1.22, t, color="white", ha="center", va="center", fontsize=8.5, path_effects=STROKE)
    axI.text(half - 1.6, half - 1.6, "(a)", color="white", ha="left", va="top", fontsize=10, fontweight="bold", path_effects=STROKE)
    axI.text(-half + 1.6, -half + 1.6, "Roman WFI  F106 / F158 / F213", color="white", ha="right", va="bottom", fontsize=7.5, path_effects=STROKE)
    axI.set_xlim(half, -half); axI.set_ylim(-half, half)

    # ---------------------------------------------------------------- (b) geometry and relative proper motions
    X = st.xi_arcsec[members].values; Y = st.eta_arcsec[members].values
    cxm, cym = X.mean(), Y.mean()
    ang = np.arctan2(Y - cym, X - cxm); hull = list(np.array(members)[np.argsort(ang)])
    sides = {frozenset((hull[i], hull[(i + 1) % 4])) for i in range(4)}
    seps = {}
    for p, q in itertools.combinations(members, 2):
        d = float(np.hypot(st.xi_arcsec[p] - st.xi_arcsec[q], st.eta_arcsec[p] - st.eta_arcsec[q])); seps[p + q] = d
        side = frozenset((p, q)) in sides
        axG.plot([st.xi_arcsec[p], st.xi_arcsec[q]], [st.eta_arcsec[p], st.eta_arcsec[q]], color=INK2, lw=0.9 if side else 0.7, ls="-" if side else (0, (3, 2.2)), zorder=1)
        # separation labels: beside each side (outside the quadrilateral), on each diagonal away from the crossing point; LABEL_PLACE holds the exceptions
        kind, val = LABEL_PLACE.get(key, {}).get(p + q, ("n", 1.7) if side else ("f", 0.3))
        P = np.array([st.xi_arcsec[p], st.eta_arcsec[p]]); Q = np.array([st.xi_arcsec[q], st.eta_arcsec[q]])
        if kind == "f": pos = P + val * (Q - P); box = dict(boxstyle="round,pad=0.12", fc="white", ec="none")
        else:
            u = (Q - P) / np.hypot(*(Q - P)); nrm = np.array([-u[1], u[0]]); mid = 0.5 * (P + Q)
            if nrm @ (mid - np.array([cxm, cym])) < 0: nrm = -nrm
            pos = mid + val * nrm; box = None
        axG.text(pos[0], pos[1], "%.1f$''$" % d, ha="center", va="center", fontsize=6.8, color=INK, zorder=3, bbox=box)
    pmx = st.pmra - st.pmra[members].mean(); pmy = st.pmdec - st.pmdec[members].mean()
    K = 5.0                                # arcsec on the plot per mas/yr
    for l in st.index:
        m = l in members; x, y = st.xi_arcsec[l], st.eta_arcsec[l]; ms = 3.2 + 1.15 * (10.0 - st.G[l])
        axG.plot(x, y, "o", ms=ms, mfc=C_MEMBER if m else "white", mec="white" if m else INK2, mew=1.0 if m else 0.9, zorder=4)
        axG.annotate("", xy=(x + K * pmx[l], y + K * pmy[l]), xytext=(x, y), zorder=5,
                     arrowprops=dict(arrowstyle="-|>", color=C_PM if m else RULE, lw=1.1, mutation_scale=6.5, shrinkA=0, shrinkB=0))
        v = np.array([x - cxm, y - cym]); v = v / np.hypot(*v) * (2.3 + 0.12 * ms)
        if l == "B": v = np.array([2.6, 1.5])          # clear of its own arrow
        axG.text(x + v[0], y + v[1], l, ha="center", va="center", fontsize=9.5 if m else 8.5, fontweight="bold" if m else "normal", fontstyle="normal" if m else "italic", color=INK if m else INK2, zorder=6)
    axG.set_aspect("equal", adjustable="box")
    xs = np.r_[st.xi_arcsec.values, st.xi_arcsec.values + K * pmx.values]; ys = np.r_[st.eta_arcsec.values, st.eta_arcsec.values + K * pmy.values]
    cxa, cya = 0.5 * (xs.max() + xs.min()), 0.5 * (ys.max() + ys.min())
    bb_ = axG.get_position(); asp = (bb_.width * fig.get_figwidth()) / (bb_.height * fig.get_figheight())      # panel width / height
    R = max(0.5 * (ys.max() - ys.min()) + 4.4, (0.5 * (xs.max() - xs.min()) + 4.0) / (asp * 1.11))
    XR = R * 1.11 * asp; axG.set_xlim(cxa + XR, cxa - XR); axG.set_ylim(cya - R * 1.22, cya + R * 1.0)
    axG.set_xlabel(r"$\Delta\alpha\,\cos\delta$ (arcsec)", labelpad=1.5); axG.set_ylabel(r"$\Delta\delta$ (arcsec)", labelpad=1.0)
    for s_ in ("top", "right"): axG.spines[s_].set_visible(False)
    axG.tick_params(labelsize=7.5)
    kx, ky = axG.get_xlim()[0] - 0.05 * 2 * XR, axG.get_ylim()[0] + 0.055 * 2 * R
    axG.annotate("", xy=(kx - K * 1.0, ky), xytext=(kx, ky), arrowprops=dict(arrowstyle="-|>", color=C_PM, lw=1.1, mutation_scale=6.5, shrinkA=0, shrinkB=0))
    axG.text(kx - K * 1.0 - 0.9, ky, "1 mas yr$^{-1}$ = %.1f km s$^{-1}$" % (4.74047 * dpc / 1000), ha="left", va="center", fontsize=7, color=INK)
    axG.text(-0.185, 1.075, "(b)", transform=axG.transAxes, ha="left", va="bottom", fontsize=10, fontweight="bold", color=INK)
    hs = [Line2D([], [], marker="o", ls="", ms=5.5, mfc=C_MEMBER, mec="white", label="{%s}" % ", ".join(members)),
          Line2D([], [], marker="o", ls="", ms=5.0, mfc="white", mec=INK2, mew=0.9, label="%s (not one\nof the four)" % ", ".join(other)),
          Line2D([], [], color=C_PM, lw=1.1, marker=">", ms=3.5, label="motion relative to\nthe mean of the four")]
    axG.legend(handles=hs, loc="lower left", bbox_to_anchor=(-0.02, 1.0), ncol=3, fontsize=6.6, frameon=False, handlelength=1.2, handletextpad=0.4, columnspacing=1.0, borderaxespad=0.0, labelcolor=INK)

    # ---------------------------------------------------------------- (c) parallaxes
    wts = 1.0 / st.parallax_error[members] ** 2; pm_ = float((st.parallax[members] * wts).sum() / wts.sum()); pe_ = float(wts.sum() ** -0.5)
    axP.axvspan(pm_ - pe_, pm_ + pe_, color=C_MEMBER, alpha=0.16, lw=0); axP.axvline(pm_, color=C_MEMBER, lw=0.8)
    for k, l in enumerate(st.index):
        m = l in members
        axP.errorbar(st.parallax[l], k, xerr=st.parallax_error[l], fmt="o", ms=4.2, mfc=C_MEMBER if m else "white", mec=C_MEMBER if m else INK2, mew=0.9, ecolor=INK2, elinewidth=0.8, capsize=1.8, capthick=0.8, zorder=3)
    axP.set_yticks(range(len(st.index))); axP.set_yticklabels(list(st.index), fontsize=7.5); axP.set_ylim(len(st.index) - 0.4, -0.6)
    axP.tick_params(axis="y", length=0); axP.tick_params(axis="x", labelsize=7.5)
    axP.set_xlabel("Gaia DR3 parallax (mas)", labelpad=1.5)
    for s_ in ("top", "right", "left"): axP.spines[s_].set_visible(False)
    axP.text(-0.185, 1.10, "(c)", transform=axP.transAxes, ha="left", va="bottom", fontsize=10, fontweight="bold", color=INK)
    axP.text(1.0, 1.10, r"common distance and motion of {%s}: $\chi^2$ = %.1f for 9 d.o.f." % (",".join(members), float(row.chi2_9dof)), transform=axP.transAxes, ha="right", va="bottom", fontsize=7.2, color=INK)
    for ext in ("pdf", "png"): fig.savefig(os.path.join(OUT, "orion_trapezium_%s.%s" % (key, ext)), dpi=600)
    plt.close(fig)
    return dict(members=members, distance_pc=dpc, separations_arcsec=seps, separations_au={k: v * dpc for k, v in seps.items()}, ratio_longest_shortest=max(seps.values()) / min(seps.values()),
                chi2_9dof=float(row.chi2_9dof), p_chi2=float(row.p_chi2), weighted_mean_parallax_mas=pm_, weighted_mean_parallax_error_mas=pe_,
                relative_pm_mas_yr={l: [float(pmx[l]), float(pmy[l])] for l in st.index}, km_s_per_mas_yr=4.74047 * dpc / 1000)


vals = dict(image=dict(field_arcsec=N * S, pixel_arcsec=S, red="F213", green="F158", blue="F106", exposures={f: info[f] for f in ("f106", "f158", "f213")},
                       frac_pixels_without_valid_value=float(bad.mean()), epoch=float(z["epoch"])),
            variants=[figure(["A", "B", "C", "D"]), figure(["A", "B", "C", "E"])])
json.dump(vals, open(os.path.join(OUT, "figure_values.json"), "w"), indent=1)
print(json.dumps(vals["variants"], indent=0)[:1500])
