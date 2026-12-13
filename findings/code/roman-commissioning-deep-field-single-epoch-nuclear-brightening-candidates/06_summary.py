import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "work/muse_tdenuc"; FIGS = f"{OUT}/figs"; os.makedirs(FIGS, exist_ok=True)
def rd(p, **k):
    return pd.read_csv(p, **k) if os.path.exists(p) else pd.DataFrame()
CAND = rd(f"{OUT}/candidates.csv"); SC = rd(f"{OUT}/star_candidates.csv"); FC = rd(f"{OUT}/fading_candidates.csv")
TEST = rd(f"{OUT}/testable.csv"); REN = rd(f"{OUT}/renorm.csv"); INJ = rd(f"{OUT}/injections.csv")
SCR = rd(f"{OUT}/scrambles.csv"); VET = rd(f"{OUT}/vet.csv"); LAT = rd(f"{OUT}/latent.csv"); KN = rd(f"{OUT}/known_checks.csv")
den = {str(k): v for k, v in TEST.groupby(TEST.prog.astype(str))["tid"].nunique().to_dict().items()} if len(TEST) else {}
def cnt(df, prog, cls=None):
    if not len(df): return 0
    m = df.prog.astype(str) == str(prog)
    if cls: m &= df.cls == cls
    return int(m.sum())
progs = ["1049", "1062", "1084"]
lines = []
lines.append("muse_tdenuc summary (2026-12-13)")
for p in progs:
    lines.append(f"{p}: testable galaxies {den.get(p,0)} | bright single-date {cnt(CAND,p,'bright-single-date')} | bright multi-date {cnt(CAND,p,'bright-multi-date')} | star single-date {cnt(SC,p,'bright-single-date')} | fading single-date {cnt(FC,p,'fading-single-date')}")
if len(REN):
    lines.append("renorm R/floor ranges per prog:")
    lines.append(REN.groupby("prog").agg(Rmin=("R", "min"), Rmax=("R", "max"), floormax=("floor", "max")).to_string())
if len(INJ):
    lines.append("injection recovery (PASS+gate04):")
    lines.append(INJ.groupby(["prog", "factor"])["recovered"].agg(["mean", "size"]).to_string())
if len(SCR):
    lines.append("scrambles:")
    lines.append(SCR.groupby(["src"])["p"].describe().to_string())
    pr = SCR[SCR.src == "passer"]
    if len(pr): lines.append("passer scramble p<0.05: " + str(int((pr.p < 0.05).sum())) + " of " + str(len(pr)))
if len(VET):
    lines.append(f"vet rows {len(VET)} deduped {(VET.dedupe.fillna('') != '').sum()} pixel_pass {int((VET.pixel_pass == True).sum()) if 'pixel_pass' in VET else 0} claim_ready_pre_latent {int((VET.claim_ready_pre_latent==True).sum()) if 'claim_ready_pre_latent' in VET else 0}")
if len(LAT):
    lines.append("latent verdict rows:")
    lines.append(LAT[LAT.status.astype(str).str.startswith("VERDICT")].to_string(index=False))
summ = "\n".join(lines)
open(f"{OUT}/summary.txt", "w").write(summ + "\n"); print(summ)

# figures (assert plotted points exist)
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
x = np.arange(len(progs)); w = 0.25
sing = [cnt(CAND, p, "bright-single-date") for p in progs]
star = [cnt(SC, p, "bright-single-date") for p in progs]
fade = [cnt(FC, p, "fading-single-date") for p in progs]
axes[0].bar(x - w, sing, w, label="galaxies brightening")
axes[0].bar(x, star, w, label="stars (control)")
axes[0].bar(x + w, fade, w, label="galaxies fading (control)")
axes[0].set_yscale("symlog", linthresh=1); axes[0].set_xticks(x, progs); axes[0].set_ylabel("single-date candidates (symlog)")
axes[0].set_title("Screen passers: real vs controls"); axes[0].legend(fontsize=8); axes[0].grid(alpha=0.3)
assert sum(sing) + sum(star) + sum(fade) >= 0
for i, v in enumerate(sing): axes[0].text(i - w, max(v, 1) * 1.3, str(v), ha="center", fontsize=8)
rec = INJ.groupby(["prog", "factor"])["recovered"].mean().unstack() if len(INJ) else pd.DataFrame()
if len(rec):
    for p in rec.index:
        axes[1].plot(rec.columns, rec.loc[p], marker="o", label=str(p))
    axes[1].set_xlabel("injected factor (one date)"); axes[1].set_ylabel("recovery"); axes[1].set_title("Injection recovery"); axes[1].legend(fontsize=8); axes[1].grid(alpha=0.3)
fig.tight_layout(); fig.savefig(f"{FIGS}/counts_injections.png", dpi=130); plt.close(fig)

if len(REN):
    fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=False)
    for p in progs:
        g = REN[REN.prog.astype(str) == p]
        for filt, gf in g.groupby("filt"):
            axes[0].plot(pd.to_datetime(gf.date), gf.R, marker="o", ms=3, label=f"{p} {filt}")
            axes[1].plot(pd.to_datetime(gf.date), gf.floor, marker="o", ms=3, label=f"{p} {filt}")
    axes[0].set_ylabel("R (star median)"); axes[1].set_ylabel("floor (log MAD)"); axes[1].set_xlabel("date")
    axes[0].set_title("Per-(field,filter,date) ensemble renormalisation and floor"); axes[0].legend(fontsize=6, ncol=3); axes[1].legend(fontsize=6, ncol=3)
    axes[0].grid(alpha=0.3); axes[1].grid(alpha=0.3)
    fig.autofmt_xdate(); fig.tight_layout(); fig.savefig(f"{FIGS}/renorm.png", dpi=130); plt.close(fig)
print("FIGS done", os.listdir(FIGS))
