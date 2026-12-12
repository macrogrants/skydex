"""Compact contact pages for the visual check (rule B7): one row per candidate, panels = median stacks of the 4.5 arcsec
cutouts per filter and per Roman date (so each object is seen at two or more detector positions and dates side by side).
Detector orientation, not north-up; grey scale -2 to +8 sigma of each stack; the target is at the centre (red ticks left/below).
usage: 24_montage.py <field> <tag> [names.txt]    (default: every stage-B survivor plus near misses)
Output: work/ucd/<field>/montage_<tag>_NN.png and montage_<tag>_index.csv"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import glob
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
field, tag = sys.argv[1:3]; D = W + "/" + field
S = pd.read_csv(D + "/stageB_%s.csv" % tag)
if len(sys.argv) > 3: names = [l.strip() for l in open(sys.argv[3]) if l.strip()]
else:
    S["m129"] = abmag(S.f_f129.clip(lower=1e-3))
    near = S[~S.pass_B & S.B1 & (S.dchi2 > 0)]                      # failed, but the T/Y class fits best: shown too
    names = list(S[S.pass_B].sort_values("m129").name) + list(near.sort_values("m129").name)
F = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(D + "/forced_%s*.parquet" % tag))], ignore_index=True)
F = F[F.kind == "cand"].drop_duplicates(["name", "ie", "det"])
cuts = {}
for f in sorted(glob.glob(D + "/cut_%s*.npz" % tag)):
    z = np.load(f); cuts.update({k: z[k] for k in z.files})
filts = [f for f in RFILT if f in set(F.filt)]
mj = np.sort(F.mjd.unique()); gaps = np.where(np.diff(mj) > 1.0)[0]; edges = [mj[g] + 0.5 for g in gaps]        # dates separated by more than a day
cols = []
for f in filts:
    if f in ("f062", "f087") or not edges: cols.append((f, None))
    else: cols += [(f, k) for k in range(len(edges) + 1)][:2]
NR = 9; pages = [names[i:i + NR] for i in range(0, len(names), NR)]; idx = []
for ip, pg in enumerate(pages):
    fig, ax = plt.subplots(len(pg), len(cols), figsize=(0.98 * len(cols) + 1.6, 1.02 * len(pg)), squeeze=False)
    for i, nm in enumerate(pg):
        g = F[F.name == nm]; s = S[S.name == nm].iloc[0]; idx.append(dict(page=ip, row=i, name=nm))
        for j, (f, k) in enumerate(cols):
            a = ax[i][j]; a.set_xticks([]); a.set_yticks([])
            q = g[g.filt == f]
            if k is not None: q = q[np.searchsorted(edges, q.mjd.values) == k]
            st = []
            for _, r in q.iterrows():
                v = cuts.get("%s|%d|%d" % (nm, r.ie, r.det))
                if v is not None: im = v[:1681].reshape(41, 41).astype(float); st.append(im - np.nanmedian(im))
            if not st: a.set_facecolor("0.85"); continue
            with np.errstate(all="ignore"): m = np.nanmedian(np.array(st), axis=0) if len(st) > 1 else st[0]
            sg = mad_sigma(m[np.isfinite(m)]); sg = sg if sg > 0 else 1.0
            a.imshow(m, origin="lower", cmap="gray_r", vmin=-2 * sg, vmax=8 * sg, interpolation="nearest")
            a.plot([12, 16], [20, 20], "r-", lw=0.6); a.plot([20, 20], [12, 16], "r-", lw=0.6)
            sn = float(np.nansum(q.f02 / q.e02 ** 2) / np.sqrt(np.nansum(1 / q.e02 ** 2))) if len(q) else np.nan
            a.text(1, 35, "%s%s n%d\nS/N %.0f" % (f.upper(), "" if k is None else "ab"[k], len(st), sn), fontsize=4.2, color="b", va="center")
        ax[i][0].set_ylabel("%d %s\n%s %s\nF129 %.2f\n%s" % (len(idx), nm[4:], str(s.type_best)[:10], "PASS" if s.pass_B else "fail", abmag(max(s.f_f129, 1e-3)), str(s.morph)[:9]), fontsize=4.6, rotation=0, ha="right", va="center")
    fig.subplots_adjust(left=0.16, right=0.995, top=0.995, bottom=0.005, wspace=0.03, hspace=0.03)
    fig.savefig(D + "/montage_%s_%02d.png" % (tag, ip), dpi=100); plt.close(fig)
pd.DataFrame(idx).to_csv(D + "/montage_%s_index.csv" % tag, index=False); print(field, "pages", len(pages), "objects", len(names))
