"""Analyse clone runs: libration of phi* (1:-1 with Neptune). Usage: dyn_analyse.py BWD.npz FWD.npz OUT_PREFIX"""
import sys, json
import numpy as np
b, f = np.load(sys.argv[1], allow_pickle=True), np.load(sys.argv[2], allow_pickle=True)
t = np.concatenate([b["t"][::-1], f["t"][1:]])
A = np.concatenate([b["A"][::-1], f["A"][1:]], 0)             # (nt, ncl, 5)
dt = abs(t[1] - t[0])
W = int(150000 / dt)                                           # 150 kyr windows
phi = np.radians(A[:, :, 4])
nt, ncl = phi.shape
lib = np.zeros((nt, ncl), bool)
for j in range(ncl):
    p = phi[:, j]
    ok = np.isfinite(p)
    u = np.full(nt, np.nan); u[ok] = np.unwrap(p[ok])
    for k in range(0, nt - W):
        seg = u[k:k + W]
        if np.isfinite(seg).all() and (seg.max() - seg.min()) < np.radians(330):
            lib[k:k + W, j] = True
i0 = int(np.argmin(np.abs(t)))
def episode(j):
    if not lib[i0, j]:
        return None
    a = i0
    while a > 0 and lib[a - 1, j]: a -= 1
    z = i0
    while z < nt - 1 and lib[z + 1, j]: z += 1
    return float(t[a]), float(t[z])
eps = [episode(j) for j in range(ncl)]
inres = [e for e in eps if e]
frac_t = {}
for T in (-1e6, -2e5, -1e5, 0, 1e5, 2e5, 1e6, 2e6):
    k = int(np.argmin(np.abs(t - T)))
    frac_t[str(int(T))] = float(lib[k].mean())
phic = np.degrees(phi[i0 - int(200000/dt): i0 + int(200000/dt), 0])
out = dict(n_clones=ncl, span_yr=[float(t[0]), float(t[-1])], window_yr=150000,
           frac_librating_at=frac_t, now_librating=int(sum(e is not None for e in eps)),
           nominal_episode_yr=eps[0],
           episode_start_p16_50_84=np.percentile([e[0] for e in inres], [16, 50, 84]).tolist() if inres else None,
           episode_end_p16_50_84=np.percentile([e[1] for e in inres], [16, 50, 84]).tolist() if inres else None,
           frac_time_librating_total=float(lib.mean()),
           a_range=[float(np.nanmin(A[:, :, 0])), float(np.nanmax(A[:, :, 0]))],
           i_range=[float(np.nanmin(A[:, :, 2])), float(np.nanmax(A[:, :, 2]))],
           q_range=[float(np.nanmin(A[:, :, 3])), float(np.nanmax(A[:, :, 3]))],
           lost=int(np.isnan(A[-1, :, 0]).sum() + np.isnan(A[0, :, 0]).sum()))
print(json.dumps(out, indent=1))
json.dump(out, open(sys.argv[3] + ".json", "w"), indent=1)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
sel = slice(i0 - int(400000/dt), i0 + int(400000/dt))
for j in range(min(ncl, 12)):
    ax[0].plot(t[sel] / 1e3, A[sel, j, 4], ".", ms=1, alpha=0.6)
ax[0].plot(t[sel] / 1e3, A[sel, 0, 4], "k.", ms=2)
ax[0].set_ylabel("phi* (deg)")
ax[1].plot(t / 1e3, lib.mean(1)); ax[1].set_ylabel("fraction of clones librating")
ax[2].plot(t / 1e3, np.nanmedian(A[:, :, 0], 1)); ax[2].set_ylabel("median a (AU)"); ax[2].set_xlabel("time from 2024-12 (kyr)")
fig.savefig(sys.argv[3] + ".png", dpi=110)
