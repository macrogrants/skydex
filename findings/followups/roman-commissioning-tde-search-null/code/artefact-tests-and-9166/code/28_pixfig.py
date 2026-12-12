"""Figure for the follow-up: difference frames in detector pixels (central 11x11 pixels, later date minus earlier date) for the objects named by
the coordinator and for the two objects whose classification changes.  One row per object; one panel per detector position.
usage: 28_pixfig.py <out.webp> field:oid:filt:ea:eb:label ..."""
import sys, tdelib as L
from tdelib import np, pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
out = sys.argv[1]; specs = [a.split(":") for a in sys.argv[2:]]; H = L.HALF; ncol = 5
fig, ax = plt.subplots(len(specs), ncol, figsize=(1.75 * ncol + 1.9, 1.75 * len(specs)), dpi=110, squeeze=False)
for i, (f, oid, fl, ea, eb, label) in enumerate(specs):
    D = L.field_dir(f); F = pd.read_csv(D + "/pixtest_frames.csv"); I = np.load(D + "/pixtest_frames_img.npz")["img"]
    m = (F.oid == int(oid)) & (F.filt == fl) & (F.ea == int(ea)) & (F.eb == int(eb)); idx = list(np.flatnonzero(m.values))[:ncol]; vmax = max(float(np.abs(I[idx][:, H - 5:H + 6, H - 5:H + 6]).max()), 1.0) if idx else 1.0
    for j in range(ncol):
        a = ax[i][j]; a.set_xticks([]); a.set_yticks([])
        if j >= len(idx): a.axis("off"); continue
        r = F.iloc[idx[j]]; a.imshow(I[idx[j]][H - 5:H + 6, H - 5:H + 6], origin="lower", cmap="RdBu_r", vmin=-vmax, vmax=vmax, interpolation="nearest")
        a.set_title("%s det %s, %d exp\nsum %.0f nJy, 1 px %.2f, 3 px %.2f" % (r.native_date[5:], str(r.poskey).split(":")[0], r.n_exp, r.S02_centroid, r.top1, r.top3), fontsize=6.2, pad=2)
    ax[i][0].set_ylabel(label.replace("_", " ").replace("|", "\n"), fontsize=7, rotation=0, ha="right", va="center", labelpad=6)
fig.subplots_adjust(left=0.2, right=0.995, top=0.94, bottom=0.01, wspace=0.05, hspace=0.42); fig.savefig(out.replace(".webp", ".png")); plt.close(fig)
from PIL import Image
im = Image.open(out.replace(".webp", ".png")).convert("RGB"); q = 82
while True:
    im.save(out, "WEBP", quality=q)
    if __import__("os").path.getsize(out) <= 145000 or q <= 40: break
    q -= 8
print(out, __import__("os").path.getsize(out), "bytes", im.size)
