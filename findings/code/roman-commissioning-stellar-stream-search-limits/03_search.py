"""Frozen Hough-style line search (RULES.md sections 3-5).
usage: 03_search.py <prog> <all|colour>
Real catalogue + controls: 10 block-rotated, 5 local-shuffle, (colour only) 5 colour-shuffle.
Outputs in work/muse_streams/search/: <prog>_<sample>_summary.csv (maxima per realisation),
<prog>_<sample>_peaks.csv (suppressed real peaks S>=5), members in <prog>_<sample>_members.csv.
Importable: search_xy(xy, mask_xy, ra0, dec0) -> (global_max_dict, peaks list)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, numpy as np, pandas as pd
BIN = 0.2
LENGTHS = [6.0, 12.0, 24.0]; WIDTHS = [0.6, 1.2, 2.4]
ANGLES = list(range(0, 180, 15))
S_PEAK = 5.0; S_CAND = 6.5

def integral(A):
    II = np.zeros((A.shape[0] + 1, A.shape[1] + 1), dtype=np.int64)
    II[1:, 1:] = np.cumsum(np.cumsum(A, axis=0), axis=1)
    return II

def slab(II, v0, u0, h, w):
    return II[v0 + h, u0 + w] - II[v0, u0 + w] - II[v0 + h, u0] + II[v0, u0]

def search_xy(xy, mask_xy, ra0, dec0, collect_thresh=S_PEAK):
    """xy, mask_xy: (N,2) tangent-plane arcmin. Returns (best dict, peaks list of dicts, per-offset maxima)."""
    x, y = xy[:, 0], xy[:, 1]
    mx_, my_ = mask_xy[:, 0], mask_xy[:, 1]
    best = dict(S=-1e9)
    offmax = {}
    wins = []
    for theta_deg in ANGLES:
        t = np.radians(theta_deg); ct, st = np.cos(t), np.sin(t)
        u = x * ct + y * st; v = -x * st + y * ct
        um = mx_ * ct + my_ * st; vm = -mx_ * st + my_ * ct
        ulo = np.floor(min(u.min(), um.min()) / BIN) * BIN; vvalo = np.floor(min(v.min(), vm.min()) / BIN) * BIN
        nu = int(np.ceil((max(u.max(), um.max()) - ulo) / BIN)) + 1
        nv = int(np.ceil((max(v.max(), vm.max()) - vvalo) / BIN)) + 1
        iu = np.clip(((u - ulo) / BIN).astype(int), 0, nu - 1); iv = np.clip(((v - vvalo) / BIN).astype(int), 0, nv - 1)
        cnt = np.bincount(iv * nu + iu, minlength=nv * nu).reshape(nv, nu)
        imu = np.clip(((um - ulo) / BIN).astype(int), 0, nu - 1); ivm = np.clip(((vm - vvalo) / BIN).astype(int), 0, nv - 1)
        msk0 = (np.bincount(ivm * nu + imu, minlength=nv * nu).reshape(nv, nu) > 0)
        # occupancy mask at 0.4 arcmin parent cells (RULES amendment 2026-12-12): 2x2 block max
        pv, pu = nv % 2, nu % 2
        mp = np.pad(msk0, ((0, pv), (0, pu)))
        msk = np.repeat(np.repeat(mp.reshape(mp.shape[0] // 2, 2, mp.shape[1] // 2, 2).max(axis=(1, 3)), 2, axis=0), 2, axis=1)[:nv, :nu].astype(np.int64)
        IIc = integral(cnt); IIm = integral(msk)
        for W in WIDTHS:
            wb = int(round(W / BIN))
            for L in LENGTHS:
                lb = int(round(L / BIN))
                if nv < 3 * wb or nu < lb: continue
                vstarts = np.arange(wb, nv - 2 * wb + 1, max(1, wb // 2))
                ustarts = np.arange(0, nu - lb + 1, 2)
                if not len(vstarts) or not len(ustarts): continue
                Vs, Us = np.meshgrid(vstarts, ustarts, indexing="ij")
                Nm = slab(IIc, Vs, Us, wb, lb)
                Nl = slab(IIc, Vs - wb, Us, wb, lb); Nr = slab(IIc, Vs + wb, Us, wb, lb)
                Am = slab(IIm, Vs, Us, wb, lb); Al = slab(IIm, Vs - wb, Us, wb, lb); Ar = slab(IIm, Vs + wb, Us, wb, lb)
                nominal = wb * lb
                As = Al + Ar
                with np.errstate(divide="ignore", invalid="ignore"):
                    mu = np.where(As > 0, (Nl + Nr) * Am / np.where(As > 0, As, 1), np.nan)
                    S = (Nm - mu) / np.sqrt(np.maximum(mu, 1.0))
                ok = (Am >= 0.85 * nominal) & (Al >= 0.70 * nominal) & (Ar >= 0.70 * nominal) & (mu >= 1.0) & (Nm >= 15)
                S = np.where(ok, S, -np.inf)
                k = int(np.argmax(S))
                if np.isfinite(S.flat[k]) and S.flat[k] > best["S"]:
                    i_v, i_u = np.unravel_index(k, S.shape)
                    off = int(vstarts[i_v] % wb)
                    best = dict(S=float(S[i_v, i_u]), N=int(Nm[i_v, i_u]), mu=float(mu[i_v, i_u]),
                                L=L, W=W, theta=theta_deg, u0=float(ulo + ustarts[i_u] * BIN),
                                v0=float(vvalo + vstarts[i_v] * BIN), off=off)
                # per-offset maxima (grid parity class)
                for off in (0, 1):
                    sel = (vstarts % wb) == (off * (wb // 2) % wb) if wb > 1 else np.ones(len(vstarts), bool)
                    if sel.any():
                        m = float(np.max(S[sel])) if np.any(np.isfinite(S[sel])) else -np.inf
                        key = (off if wb > 1 else 0)
                        if m > offmax.get(key, -np.inf): offmax[key] = m
                if collect_thresh is not None:
                    idx = np.where(S >= collect_thresh)
                    if len(idx[0]):
                        vals = S[idx]
                        # cap per config to top 200
                        if len(vals) > 200:
                            keep = np.argpartition(vals, -200)[-200:]; idx = (idx[0][keep], idx[1][keep]); vals = vals[keep]
                        for a, b, sv in zip(idx[0], idx[1], vals):
                            uc = ulo + (ustarts[b] + lb / 2) * BIN; vc = vvalo + (vstarts[a] + wb / 2) * BIN
                            cx = uc * ct - vc * st; cy = uc * st + vc * ct
                            wins.append(dict(S=float(sv), N=int(Nm[a, b]), mu=float(mu[a, b]), L=L, W=W, theta=float(theta_deg),
                                             uc=float(uc), vc=float(vc), cx=float(cx), cy=float(cy),
                                             u0=float(ulo + ustarts[b] * BIN), v0=float(vvalo + vstarts[a] * BIN),
                                             covm=float(Am[a, b]) / nominal,
                                             ra=float(ra0 + cx / 60.0 / np.cos(np.radians(dec0))), dec=float(dec0 + cy / 60.0)))
    # non-maximum suppression (RULES section 3)
    wins.sort(key=lambda d: -d["S"])
    peaks = []
    for w in wins:
        dup = False
        dth = np.radians(w["theta"])
        for p in peaks:
            dthp = np.radians(p["theta"])
            if abs((w["theta"] - p["theta"] + 90) % 180 - 90) < 20:
                # perpendicular / along offsets in p frame
                dt = dth - dthp
                du = (w["cx"] - p["cx"]) * np.cos(dthp) + (w["cy"] - p["cy"]) * np.sin(dthp)
                dv = -(w["cx"] - p["cx"]) * np.sin(dthp) + (w["cy"] - p["cy"]) * np.cos(dthp)
                if abs(dv) < max(w["W"], p["W"]) and abs(du) < 0.5 * min(w["L"], p["L"]):
                    dup = True; break
        if not dup:
            peaks.append(w)
        if len(peaks) >= 500: break
    return best, peaks, offmax

def members_of(xy, peak):
    t = np.radians(peak["theta"]); ct, st = np.cos(t), np.sin(t)
    u = xy[:, 0] * ct + xy[:, 1] * st; v = -xy[:, 0] * st + xy[:, 1] * ct
    return np.where((u >= peak["u0"]) & (u < peak["u0"] + peak["L"]) & (v >= peak["v0"]) & (v < peak["v0"] + peak["W"]))[0]

def block_rotate(xy, rng, block=4.0):
    x0, y0 = xy.min(axis=0); x1, y1 = xy.max(axis=0)
    bx = np.floor((xy[:, 0] - x0) / block).astype(int); by = np.floor((xy[:, 1] - y0) / block).astype(int)
    out = xy.copy()
    keys = {}
    for a, b in zip(bx, by):
        if (a, b) not in keys: keys[(a, b)] = rng.uniform(0, 2 * np.pi)
    ang = np.array([keys[(a, b)] for a, b in zip(bx, by)])
    cx = x0 + (bx + 0.5) * block; cy = y0 + (by + 0.5) * block
    dx, dy = xy[:, 0] - cx, xy[:, 1] - cy
    ca, sa = np.cos(ang), np.sin(ang)
    out[:, 0] = cx + dx * ca - dy * sa; out[:, 1] = cy + dx * sa + dy * ca
    keep = (out[:, 0] >= x0) & (out[:, 0] <= x1) & (out[:, 1] >= y0) & (out[:, 1] <= y1)
    return out[keep], float(keep.mean())

def local_shuffle(xy, rng, cell=3.0):
    # Jitter each point uniformly within its 3x3 arcmin cell (amended 2026-12-12: permuting
    # positions among points in a cell leaves the unlabelled point set unchanged, a no-op).
    x0, y0 = xy.min(axis=0); x1, y1 = xy.max(axis=0)
    out = xy.copy()
    out[:, 0] = xy[:, 0] + rng.uniform(-cell / 2, cell / 2, len(xy))
    out[:, 1] = xy[:, 1] + rng.uniform(-cell / 2, cell / 2, len(xy))
    out[:, 0] = np.clip(out[:, 0], x0, x1); out[:, 1] = np.clip(out[:, 1], y0, y1)
    return out

def main():
    prog, sample = sys.argv[1], sys.argv[2]
    os.makedirs("work/muse_streams/search", exist_ok=True)
    S = pd.read_parquet("work/muse_streams/samples/%s_all.parquet" % prog)
    sm = pd.read_csv("work/muse_streams/samples/summary_%s.csv" % prog)
    ra0 = float(sm[sm.step == "ra0"].value.iloc[0]); dec0 = float(sm[sm.step == "dec0"].value.iloc[0])
    mask = pd.read_parquet("work/muse_streams/samples/%s_mask.parquet" % prog)[["x", "y"]].to_numpy()
    if sample == "colour":
        pool = pd.read_parquet("work/muse_streams/samples/%s_colourpool.parquet" % prog)
        sel = (pool.colour >= pool.ca_lo.iloc[0]) & (pool.colour <= pool.ca_hi.iloc[0])
        samp = pool[sel].reset_index(drop=True)
        base_xy = samp[["x", "y"]].to_numpy()
    else:
        samp = S; base_xy = S[["x", "y"]].to_numpy()
    print(prog, sample, "N =", len(base_xy), "mask N =", len(mask), flush=True)
    rows = []
    def run(tag, xy, rng_note=""):
        best, peaks, offmax = search_xy(xy, mask, ra0, dec0)
        cand = [p for p in peaks if p["S"] >= S_CAND and p["N"] >= 20 and p["N"] - p["mu"] >= 15]
        print(tag, "maxS=%.2f" % best["S"], "N=%s mu=%.1f L=%s W=%s th=%s" % (best.get("N"), best.get("mu", float("nan")), best.get("L"), best.get("W"), best.get("theta")),
              "cand=%d off=%s" % (len(cand), {k: round(v, 2) for k, v in offmax.items()}), flush=True)
        rows.append(dict(prog=prog, sample=sample, tag=tag, maxS=best["S"], N=best.get("N"), mu=best.get("mu"),
                         L=best.get("L"), W=best.get("W"), theta=best.get("theta"), extra=rng_note))
        return best, peaks, cand
    best, peaks, cand = run("real", base_xy)
    peak_rows = []
    mem_rows = []
    for i, p in enumerate(peaks):
        if p["S"] < S_PEAK: continue
        p2 = dict(p); p2["peak_id"] = i; p2["is_candidate"] = bool(p["S"] >= S_CAND and p["N"] >= 20 and p["N"] - p["mu"] >= 15)
        peak_rows.append(p2)
        if p2["is_candidate"]:
            mem = members_of(base_xy, p)
            for mi in mem:
                r = samp.iloc[int(mi)]
                mem_rows.append(dict(peak_id=i, sid=int(r["id"]), ra=float(r["ra"]), dec=float(r["dec"]), cell=str(r["cell"]),
                                     x_pix=float(r["x_pix"]), y_pix=float(r["y_pix"]), m_ref=float(r["m_ref"]),
                                     ndet_total=int(r["ndet_total"]), nfilt_det=int(r["nfilt_det"])))
    pd.DataFrame(peak_rows).to_csv("work/muse_streams/search/%s_%s_peaks.csv" % (prog, sample), index=False)
    pd.DataFrame(mem_rows).to_csv("work/muse_streams/search/%s_%s_members.csv" % (prog, sample), index=False)
    for k in range(10):
        rng = np.random.default_rng(1000 + k)
        xy2, frac = block_rotate(base_xy, rng)
        run("blockrot%d" % k, xy2, "keepfrac=%.3f" % frac)
    for k in range(5):
        rng = np.random.default_rng(2000 + k)
        run("localshuffle%d" % k, local_shuffle(base_xy, rng))
    if sample == "colour":
        pool = pd.read_parquet("work/muse_streams/samples/%s_colourpool.parquet" % prog)
        plo, phi = float(pool.ca_lo.iloc[0]), float(pool.ca_hi.iloc[0])
        for k in range(5):
            rng = np.random.default_rng(3000 + k)
            colsh = rng.permutation(pool.colour.to_numpy())
            sel2 = (colsh >= plo) & (colsh <= phi)
            run("colourshuffle%d" % k, pool[["x", "y"]].to_numpy()[sel2], "n=%d" % int(sel2.sum()))
    pd.DataFrame(rows).to_csv("work/muse_streams/search/%s_%s_summary.csv" % (prog, sample), index=False)
    print("done", prog, sample, flush=True)

if __name__ == "__main__":
    main()
