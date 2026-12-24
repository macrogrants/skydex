"""Draw orbit.webp from results.json. Needs numpy, matplotlib, pillow."""
import io, json, sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; r = json.load(open(H / "results.json")); p = r["plot"]; plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False})
f, (a, b) = plt.subplots(2, 1, figsize=(8, 8), sharex=True, constrained_layout=True); rv, m, t = (np.array(p[k]) for k in ("rv", "model", "tess_binned_mmag"))
a.errorbar(rv[:, 0], rv[:, 1], rv[:, 2], fmt="o", ms=4, color="#1f4e79", lw=1, label="Gaia DR4 velocities"); a.plot(m[:, 0], m[:, 1], color="#c0392b", lw=1.5, label="orbit fit"); a.set_ylabel("Velocity (km/s)"); a.legend(frameon=False, loc="upper left", fontsize=11)
b.plot(t[:, 0], t[:, 1], "o", ms=5, color="#1f4e79", label=f"TESS, {len(r['tess'])} sectors, flattened and binned"); b.invert_yaxis(); b.set_ylabel("Brightness change (mmag)"); b.set_xlabel(f"Orbital phase (P = {r['orbit']['P_d']:.4f} d; 0 = unseen partner in front)"); b.legend(frameon=False, loc="upper right", fontsize=11); b.margins(y=.25)
q = io.BytesIO(); f.savefig(q, dpi=110); o = Path(sys.argv[1]); o.parent.mkdir(parents=True, exist_ok=True); Image.open(q).convert("RGB").save(o, "WEBP", quality=85); print(o.stat().st_size)
