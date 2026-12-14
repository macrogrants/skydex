#!/usr/bin/env python3
"""Post-census diagnostic (dated amendment: reporting only, no threshold change).
Per program/sign/class: pool count, sat-vetoed, union-hit, clean. Plus
candidate-pixel overlap between detector's exposures (pair identity check)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import glob
import numpy as np

WORK = "work/muse_deepcosmictracks"
H = W = 4088
CLSN = ["PAIR", "TRACK", "COMPACT"]


def unions_for(prog, chunks):
    hw = {d: np.zeros((H, W), bool) for d in range(1, 19)}
    dnu_cnt = {d: np.zeros((H, W), np.uint8) for d in range(1, 19)}
    seed_pool = {"r": {d: np.zeros((H, W), np.uint8) for d in range(1, 19)},
                 "i": {d: np.zeros((H, W), np.uint8) for d in range(1, 19)}}
    nexp = {}
    for c in chunks:
        d = int(c["det"]); nexp[d] = nexp.get(d, 0) + 1
        if len(c["hw_y"]): hw[d][c["hw_y"], c["hw_x"]] = True
        if len(c["dn_y"]):
            t = np.zeros((H, W), bool); t[c["dn_y"], c["dn_x"]] = True; dnu_cnt[d] += t
        for sgn in ("r", "i"):
            yy = c[sgn + "_cand_y"]; xx = c[sgn + "_cand_x"]
            if len(yy):
                t = np.zeros((H, W), bool); t[yy, xx] = True; seed_pool[sgn][d] += t
    dnust = {d: dnu_cnt[d] >= (3 if nexp.get(d, 0) >= 3 else max(nexp.get(d, 0), 1)) for d in range(1, 19)}
    return hw, dnust, seed_pool, nexp


def main():
    out = []
    for prog in (1049, 1084, 1062):
        files = sorted(glob.glob(f"{WORK}/chunks/p{prog}_*.npz"))
        chunks = []
        for f in files:
            z = np.load(f); chunks.append({k: z[k] for k in z.files})
        hw, dnust, seed_pool, nexp = unions_for(prog, chunks)
        # pair maps
        pair = {}
        if prog == 1062:
            groups = {}
            for c in chunks:
                groups.setdefault((str(c["filt"]), str(c["date"]), int(c["det"])), []).append(c)
            for key, gcs in groups.items():
                for sgn in ("r", "i"):
                    cnt = np.zeros((H, W), np.uint8)
                    for c in gcs:
                        yy = c[sgn + "_cand_y"]; xx = c[sgn + "_cand_x"]
                        if len(yy):
                            t = np.zeros((H, W), bool); t[yy, xx] = True; cnt += t
                    pair[(sgn, key)] = cnt >= 2
        else:
            for sgn in ("r", "i"):
                for d in range(1, 19):
                    pair[(sgn, ("prog", "prog", d))] = seed_pool[sgn][d] >= 2
        pool_thr = 3 if prog == 1062 else 999
        # overlap check: candidate pixel sets between first two exposures of det1
        det1 = [c for c in chunks if int(c["det"]) == 1]
        if len(det1) >= 2:
            def pixset(c, sgn):
                return set(zip(c[sgn + "_cand_y"].tolist(), c[sgn + "_cand_x"].tolist()))
            a = pixset(det1[0], "r"); b = pixset(det1[1], "r")
            ov = len(a & b) / max(len(a), 1)
            out.append(f"p{prog} det1 cand-pixel overlap exp0-exp1: {len(a & b)}/{len(a)} = {ov:.3f} "
                       f"(exps {det1[0]['exp']} {det1[0]['filt']} {det1[0]['date']} vs {det1[1]['exp']} {det1[1]['filt']} {det1[1]['date']})")
            # union size det1
            for sgn in ("r", "i"):
                key = (str(det1[0]["filt"]), str(det1[0]["date"]), 1) if prog == 1062 else ("prog", "prog", 1)
                u = hw[1] | dnust[1] | pair[(sgn, key)]
                if prog == 1062:
                    u = u | (seed_pool[sgn][1] >= 3)
                out.append(f"p{prog} det1 union[{sgn}] pix = {int(u.sum())} of {H*W}")
        # reason breakdown
        stats = {}
        for c in chunks:
            d = int(c["det"])
            key = (str(c["filt"]), str(c["date"]), d) if prog == 1062 else ("prog", "prog", d)
            for sgn in ("r", "i"):
                u = hw[d] | dnust[d] | pair[(sgn, key)]
                if prog == 1062:
                    u = u | (seed_pool[sgn][d] >= pool_thr)
                uf = u.ravel()
                starts = c[sgn + "_pix_start"]; py = c[sgn + "_pix_y"]; px = c[sgn + "_pix_x"]
                ncol = len(c[sgn + "_y"])
                if ncol == 0: continue
                hit = uf[py.astype(np.int64) * W + px.astype(np.int64)]
                seg = np.add.reduceat(hit.astype(np.int32), starts[:-1])
                sat = c[sgn + "_sat"].astype(bool); cls = c[sgn + "_cls"]
                for ci in range(3):
                    m = (cls == ci)
                    s = stats.setdefault((sgn, ci), [0, 0, 0, 0])
                    s[0] += int(m.sum()); s[1] += int((m & sat).sum())
                    s[2] += int((m & ~sat & (seg > 0)).sum()); s[3] += int((m & ~sat & (seg == 0)).sum())
        for (sgn, ci), s in sorted(stats.items()):
            out.append(f"p{prog} {sgn} {CLSN[ci]} pool={s[0]} sat={s[1]} unionhit_nonsat={s[2]} clean={s[3]}")
        # free
        del chunks, hw, dnust, seed_pool, pair
    txt = "\n".join(out) + "\n"
    print(txt, flush=True)
    open(f"{WORK}/diag_exclusions.txt", "w").write(txt)
    print("DIAG_DONE", flush=True)


if __name__ == "__main__":
    main()
