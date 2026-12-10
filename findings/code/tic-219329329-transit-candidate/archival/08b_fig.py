"""D11 step 8: follow-up figure. Panels: TESS fold of every recovered sector with the limb-darkened model; mid-transit timing
residuals; Gaia DR4 epoch photometry of the target and of the neighbour around mid-transit; position in the Gaia colour-magnitude
diagram against the 50-pc sample (Gaia DR3; fetched here and cached in ms_sample.npz). D11b variant for the F/G hosts: a fifth panel
shows the per-sector depth in the QLP light curve and in the cutout photometry (aper_<tic>.json, 11_aper.py); the Gaia panel says so
when the epoch photometry could not be retrieved. Usage: 08b_fig.py <tic> <out.png>"""
import sys, os, json, csv, io, numpy as np, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "pylib")
import batman, lcm, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from stars import STARS
tic, outp = sys.argv[1], sys.argv[2]; C = STARS[tic]; F = json.load(open(f"fit_{tic}.json")); fp = F["density_prior"]; ST = json.load(open(f"stellar_{tic}.json")); GE = json.load(open(f"gaia_epochs_{tic}.json")) if os.path.exists(f"gaia_epochs_{tic}.json") else None; AP = json.load(open(f"aper_{tic}.json"))
P, T0 = fp["P_d"][0], fp["T0_btjd"][0]; T14 = fp["T14_h"][0]
plt.rcParams.update({"font.family": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"], "font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#888888", "axes.labelcolor": "#333333", "xtick.color": "#555555", "ytick.color": "#555555", "figure.facecolor": "#FAFAFA", "axes.facecolor": "#FAFAFA", "savefig.facecolor": "#FAFAFA"})
BL, OR, GR, DK = "#4C72A8", "#C8843C", "#B8B8B8", "#333333"
pm = batman.TransitParams(); pm.t0 = 0.0; pm.per = P; pm.rp = fp["best"]["k"]; a = 4.2066 * (fp["best"]["rho"] * P ** 2) ** (1 / 3); pm.a = a; pm.inc = float(np.degrees(np.arccos(fp["best"]["b"] / a))); pm.ecc = 0.0; pm.w = 90.0; pm.u = list(C.get("ld", (0.28, 0.35))); pm.limb_dark = "quadratic"
mdl = lambda dt_d, exp=200 / 86400: batman.TransitModel(pm, np.asarray(dt_d, float), supersample_factor=5, exp_time=exp).light_curve(pm) - 1
fig, ax = plt.subplots(1, 5, figsize=(16.0, 3.3), gridspec_kw=dict(wspace=0.36, left=0.04, right=0.99, bottom=0.16, top=0.88))
# (1) fold
lcm.BIN = 0.0; H, Y = [], []
for src, sec in C["lcs"]:
    if sec not in F["sectors_with_recovery"]: continue
    z = np.load(f"lc/{tic}_{src}_{sec}.npz"); t, y = lcm.detrend(z["t"], z["f"].astype(float)); k = np.abs(y - np.median(y)) < 8 * lcm.rsig(y); dt = ((t[k] - T0 + 0.5 * P) % P - 0.5 * P) * 24; w = np.abs(dt) < 5; H.append(dt[w]); Y.append(1e3 * y[k][w])
H, Y = np.concatenate(H), np.concatenate(Y); ax[0].plot(H, Y, ".", ms=1.0, color=GR, alpha=0.25, rasterized=True)
bw = 0.25; eb = np.arange(-5, 5 + bw, bw); ib = np.digitize(H, eb) - 1; xb, yb, sb = [], [], []
for i in range(len(eb) - 1):
    m = ib == i
    if m.sum() >= 5: xb.append(H[m].mean()); yb.append(Y[m].mean()); sb.append(Y[m].std() / np.sqrt(m.sum()))
ax[0].errorbar(xb, yb, sb, fmt="o", ms=3, color=BL, lw=0.8); xx = np.linspace(-5, 5, 600); ax[0].plot(xx, 1e3 * mdl(xx / 24), color=DK, lw=1)
ax[0].set_ylim(-1.6 * fp["depth_model_mid_ppt"], 0.6 * fp["depth_model_mid_ppt"]); ax[0].set_xlabel("Hours from mid-transit"); ax[0].set_ylabel("Relative flux (ppt)"); ax[0].set_title(f"TESS, {len(F['sectors_with_recovery'])} sectors, 15-min bins, model b = {fp['best']['b']:.2f}", fontsize=9, loc="left")
# (2) timing
E = [r for r in F["epochs"] if not r["at_edge"] and r["dchi2_vs_flat"] > 9]; x = np.array([r["t_pred"] for r in E]); oc = np.array([r["o_minus_c_min"] for r in E]); er = np.array([max(r["err_min"], 0.5) for r in E])
ax[1].axhline(0, color=GR, lw=0.8); ax[1].errorbar(x, oc, er, fmt="o", ms=3, color=BL, lw=0.8); ax[1].set_xlabel("BTJD"); ax[1].set_ylabel("Mid-transit O - C (min)"); ax[1].set_title(f"{len(E)} transit times, P = {P:.6f} d", fontsize=9, loc="left")
# (3) Gaia epochs
tag = {"201816114": "201", "24978854": "249", "154844593": "154", "219329329": "219", "355579149": "355"}[tic]; win = 8.0
for who, col, lab in (("T", BL, "target"), ("N", OR, "neighbour")):
    fn = f"gaia/ep_{tag}{who}.csv"
    if not os.path.exists(fn): continue
    rows = [r for r in csv.DictReader(open(fn)) if r["g_flux"] not in ("", "NaN")]; jd = np.array([float(r["g_obs_time"]) for r in rows]) + 2455197.5; t = jd - 1.550519768e-8 * (jd - 2443144.5003725) - 2457000.0; f = np.array([float(r["g_flux"]) for r in rows])
    dt = ((t - T0 + 0.5 * P) % P - 0.5 * P) * 24; y = 1e3 * (f / np.median(f[np.abs(dt) > T14]) - 1); sg = GE["sources"]["target" if who == "T" else "neighbour"]["bands"]["g"]["robust_scatter_ppt"]; w = np.abs(dt) < win
    ax[2].errorbar(dt[w], y[w], np.full(w.sum(), sg), fmt="o" if who == "T" else "s", ms=3.5, color=col, lw=0.8, label=f"{lab} (G, n = {len(rows)})")
if GE is None:
    PC = json.load(open(f"phasecurve_{tic}.json")); PH, YY = [], []
    for src, sec in C["lcs"]:
        if sec not in F["sectors_with_recovery"]: continue
        z = np.load(f"lc/{tic}_{src}_{sec}.npz"); t, y = lcm.detrend(z["t"], z["f"].astype(float)); k = np.abs(y - np.median(y)) < 8 * lcm.rsig(y); PH.append(((t[k] - T0) / P) % 1); YY.append(1e3 * y[k])
    PH, YY = np.concatenate(PH), np.concatenate(YY); eb = np.arange(0.2, 0.8001, 0.02); xb, yb, sb = [], [], []
    for i in range(len(eb) - 1):
        m = (PH >= eb[i]) & (PH < eb[i + 1])
        if m.sum() > 20: xb.append(PH[m].mean()); yb.append(np.median(YY[m])); sb.append(1.253 * YY[m].std() / np.sqrt(m.sum()))
    ax[2].errorbar(xb, yb, sb, fmt="o", ms=3, color=BL, lw=0.8, label="TESS cutouts, 0.02-phase bins"); lim = PC["secondary"]["limit_3sigma_ppt"]; ax[2].axhline(-lim, color=OR, lw=0.9, ls="--", label=f"3-sigma limit at phase 0.5: {lim:.2f} ppt"); ax[2].axhline(0, color=GR, lw=0.8)
    ax[2].set_xlim(0.2, 0.8); ax[2].set_ylim(-max(1.5, 2.2 * lim), max(1.0, 1.5 * lim)); ax[2].set_xlabel("Orbital phase"); ax[2].set_ylabel("Relative flux (ppt)"); ax[2].legend(frameon=False, fontsize=7.5, loc="lower left"); ax[2].set_title("Secondary eclipse search (Gaia epochs not retrieved)", fontsize=9, loc="left")
else:
    ax[2].plot(xx * win / 5, 1e3 * mdl(xx * win / 5 / 24, 40 / 86400), color=DK, lw=1, label="TESS model"); ax[2].axvspan(-T14 / 2, T14 / 2, color="#E9E9E9", lw=0); ax[2].set_xlim(-win, win); ax[2].set_xlabel("Hours from mid-transit"); ax[2].set_ylabel("Gaia G flux change (ppt of own flux)"); ax[2].legend(frameon=False, fontsize=7.5, loc="lower left"); ax[2].set_title("Gaia DR4 epoch photometry", fontsize=9, loc="left")
# (4) colour-magnitude diagram
if not os.path.exists("ms_sample.npz"):
    from g1 import q
    s, txt = q("SELECT bp_rp, phot_g_mean_mag+5*log10(parallax)-10 AS mg FROM gaiadr3.gaia_source WHERE parallax>20 AND parallax_over_error>20 AND ruwe<1.2 AND bp_rp BETWEEN 1.5 AND 3.2")
    np.savez_compressed("ms_sample.npz", ms=np.array([[float(r["bp_rp"]), float(r["mg"])] for r in csv.DictReader(io.StringIO(txt))], "f4"))
MS = np.load("ms_sample_fgk.npz" if "teff" in C else "ms_sample.npz")["ms"]; ax[3].plot(MS[:, 0], MS[:, 1], ".", ms=1.2, color=GR, alpha=0.6, rasterized=True); ax[3].plot([ST["bp_rp"]], [ST["M_G"]], "o", ms=7, color=BL, mec="white"); ax[3].annotate(f"TIC {tic}\n{ST['mag_above_ms_median']:.2f} mag above the median", (ST["bp_rp"], ST["M_G"]), xytext=(10, 10), textcoords="offset points", fontsize=7.5, color=DK, ha="left", va="bottom")
if "neighbour_M_G" in ST: ax[3].axhline(ST["neighbour_M_G"], color=OR, lw=0.8, ls="--"); ax[3].text(1.52, ST["neighbour_M_G"] - 0.12, "neighbour (no reliable colour)", fontsize=7, color=OR)
ax[3].set_xlim(0.45, 1.35); ax[3].set_ylim(7.0, 2.0); ax[3].set_xlabel("BP - RP"); ax[3].set_ylabel("M_G"); ax[3].set_title("Against Gaia DR3 stars within 50 pc", fontsize=9, loc="left")
# (5) per-sector depth by reduction
S = [r for r in AP["sectors"] if r.get("bg30_flux_3x3_e_s", 0) > 50]; xs = np.arange(len(S))
for key, col, lab, off in (("QLP_SAP", OR, "QLP light curve", -0.15), ("bg30_r1", BL, "own 3x3-pixel cutout", 0.15)):
    v = [(i + off, r[key][0], r[key][1]) for i, r in enumerate(S) if key in r]
    if v: ax[4].errorbar([a for a, _, _ in v], [b for _, b, _ in v], [c for _, _, c in v], fmt="o", ms=3.5, color=col, lw=0.8, label=lab)
ax[4].set_xticks(xs); ax[4].set_xticklabels([str(r["sector"]) for r in S], fontsize=7.5); ax[4].set_xlabel("TESS sector"); ax[4].set_ylabel("Box depth (ppt)"); ax[4].legend(frameon=False, fontsize=7.5, loc="lower left"); ax[4].set_title("Depth by sector and reduction", fontsize=9, loc="left")
lo = min(r[k][0] - r[k][1] for r in S for k in ("QLP_SAP", "bg30_r1") if k in r); hi = max(r[k][0] + r[k][1] for r in S for k in ("QLP_SAP", "bg30_r1") if k in r); ax[4].set_ylim(lo - 1.5, hi + 0.5)
fig.savefig(outp, dpi=110); print("wrote", outp, os.path.getsize(outp))
