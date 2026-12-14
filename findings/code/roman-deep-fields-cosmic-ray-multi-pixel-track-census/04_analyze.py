#!/usr/bin/env python3
"""Build static-exclusion unions (RULES.md frozen windows), clean clusters,
rates/distributions, summary.json + summary_numbers.txt."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import glob, json
import numpy as np

WORK = "work/muse_deepcosmictracks"
H = W = 4088
CLSN = ["PAIR", "TRACK", "COMPACT"]
ELBIN = [(0.0, 1.5), (1.5, 1.8), (1.8, 2.5), (2.5, 1e9)]


def elbin_idx(e):
    for i, (a, b) in enumerate(ELBIN):
        if a <= e < b:
            return i
    return 3


def process_prog(prog):
    files = sorted(glob.glob(f"{WORK}/chunks/p{prog}_*.npz"))
    print(f"prog {prog}: {len(files)} chunks", flush=True)
    chunks = []
    for f in files:
        z = np.load(f)
        chunks.append({k: z[k] for k in z.files})
    nexp_det = {}
    for c in chunks:
        nexp_det[int(c["det"])] = nexp_det.get(int(c["det"]), 0) + 1
    # shared static maps per detector
    hw = {d: np.zeros((H, W), bool) for d in range(1, 19)}
    dnu_cnt = {d: np.zeros((H, W), np.uint8) for d in range(1, 19)}
    seed_pool = {"r": {d: np.zeros((H, W), np.uint8) for d in range(1, 19)},
                 "i": {d: np.zeros((H, W), np.uint8) for d in range(1, 19)}}
    for c in chunks:
        d = int(c["det"])
        if len(c["hw_y"]):
            hw[d][c["hw_y"], c["hw_x"]] = True
        if len(c["dn_y"]):
            t = np.zeros((H, W), bool); t[c["dn_y"], c["dn_x"]] = True
            dnu_cnt[d] += t.astype(np.uint8)
        for sgn in ("r", "i"):
            yy = c[sgn + "_cand_y"]; xx = c[sgn + "_cand_x"]
            if len(yy):
                t = np.zeros((H, W), bool); t[yy, xx] = True
                seed_pool[sgn][d] += t.astype(np.uint8)
    # static-DNU threshold (frozen): >=3 if n>=3 else all
    dnu_static = {}
    for d in range(1, 19):
        thr = 3 if nexp_det.get(d, 0) >= 3 else max(nexp_det.get(d, 0), 1)
        dnu_static[d] = dnu_cnt[d] >= thr
    for d in range(1, 19):
        del dnu_cnt[d]
    # pair-persistence maps
    pair_map = {}  # (sign, pairkey, det) -> bool map (1062 only built lazily below)
    if prog == 1062:
        pass  # built per (filt,date) group in second pass
    else:
        pair_map = {}
        for sgn in ("r", "i"):
            for d in range(1, 19):
                pair_map[(sgn, "prog", d)] = seed_pool[sgn][d] >= 2
    pool_thr = 3 if prog == 1062 else 999  # 1049/1084: no c2 (only 2 det-exp/det)
    pooled_seed = {sgn: {d: (seed_pool[sgn][d] >= pool_thr) for d in range(1, 19)} for sgn in ("r", "i")} if prog == 1062 else None

    def base_union(sgn, d):
        u = hw[d] | dnu_static[d]
        if pooled_seed is not None:
            u = u | pooled_seed[sgn][d]
        return u

    # group exposures for pair maps (1062)
    groups = {}
    for c in chunks:
        key = (str(c["filt"]), str(c["date"]), int(c["det"])) if prog == 1062 else ("prog", "prog", int(c["det"]))
        groups.setdefault(key, []).append(c)

    # accumulators
    def newacc():
        return dict(nr=np.zeros(3, int), ni=np.zeros(3, int), satr=np.zeros(3, int), sati=np.zeros(3, int),
                    pixsec_r=0.0, pixsec_i=0.0, ndet=0, valid=0)
    acc_filt = {}    # (filt, cls_i) via dict below instead
    A = {}  # key -> acc ; keys defined at add time
    size_acc = {}    # (npix) -> [nr, ni] clean pool
    elong_acc = {}   # (filt,npix,elbin) -> [nr, ni]
    orient_acc = {}  # (cls_is_track_or_pair, bin6) -> [nr, ni]
    dq_acc = {}      # (cls_i) -> sums over clean real
    tally = dict(r_single=0, i_single=0, r_ext=0, i_ext=0, r_low=0, i_low=0)

    def add(key, ci, sgn, n, pixsec):
        a = A.setdefault(key, newacc())
        if sgn == "r":
            a["nr"][ci] += n; a["pixsec_r"] += pixsec
        else:
            a["ni"][ci] += n; a["pixsec_i"] += pixsec

    for key, gchunks in sorted(groups.items()):
        filt, date, d = key
        # pair maps per sign for this group
        pair = {}
        if prog == 1062:
            for sgn in ("r", "i"):
                cnt = np.zeros((H, W), np.uint8)
                for c in gchunks:
                    yy = c[sgn + "_cand_y"]; xx = c[sgn + "_cand_x"]
                    if len(yy):
                        t = np.zeros((H, W), bool); t[yy, xx] = True
                        cnt += t.astype(np.uint8)
                pair[sgn] = cnt >= 2
                del cnt
        for c in gchunks:
            dd = int(c["det"]); exptime = float(c["exptime"])
            for sgn in ("r", "i"):
                tally[f"{sgn}_single"] += int(c[f"{sgn}_tally_single"])
                tally[f"{sgn}_ext"] += int(c[f"{sgn}_tally_extended"])
                tally[f"{sgn}_low"] += int(c[f"{sgn}_tally_lowpeak"])
            unions = {}
            areas = {}
            for sgn in ("r", "i"):
                if prog == 1062:
                    u = base_union(sgn, dd) | pair[sgn]
                else:
                    u = base_union(sgn, dd) | pair_map[(sgn, "prog", dd)]
                unions[sgn] = u
                areas[sgn] = int(c["valid_count"]) - int(u.sum())
            for sgn in ("r", "i"):
                pixsec = areas[sgn] * exptime
                uf = unions[sgn].ravel()
                starts = c[sgn + "_pix_start"]; py = c[sgn + "_pix_y"]; px = c[sgn + "_pix_x"]
                ncol = len(c[sgn + "_y"])
                # clean mask: no pixel in union and not sat
                keep = np.ones(ncol, bool)
                sat = c[sgn + "_sat"].astype(bool)
                idx = py.astype(np.int64) * W + px.astype(np.int64)
                hit = uf[idx]
                # cluster hit if any pixel hit
                seg = np.add.reduceat(hit.astype(np.int32), starts[:-1]) if ncol else np.array([], int)
                keep = (seg == 0) & (~sat)
                clsarr = c[sgn + "_cls"]; npixarr = c[sgn + "_npix"]
                flt = str(c["filt"]); dt = str(c["date"])
                for ci in range(3):
                    m = keep & (clsarr == ci)
                    n = int(m.sum())
                    add(("filt", flt, ci), ci, sgn, n if sgn == "r" else 0, pixsec if sgn == "r" else 0.0)
                    # store counts properly below (add handles sign)
                    a = A[("filt", flt, ci)]
                    if sgn == "i":
                        a["ni"][ci] = a["ni"][ci]  # placeholder (fixed later recomputation guard)
                    add(("filtdate", flt, dt, ci), ci, sgn, n if sgn == "r" else 0, pixsec if sgn == "r" else 0.0)
                    add(("prog", ci), ci, sgn, n if sgn == "r" else 0, pixsec if sgn == "r" else 0.0)
                    add(("det", dd, ci), ci, sgn, n if sgn == "r" else 0, pixsec if sgn == "r" else 0.0)
                    add(("filtdet", flt, dd, ci), ci, sgn, n if sgn == "r" else 0, pixsec if sgn == "r" else 0.0)
                    if sgn == "r":
                        a = A[("filt", flt, ci)]; a["nr"][ci] = a["nr"][ci]
                # The add() calls above only added real counts/pixsec (n if r else 0) and
                # pixsec_r; inverted counts/pixsec added in a second explicit pass:
                for ci in range(3):
                    m = keep & (clsarr == ci)
                    n = int(m.sum())
                    if sgn == "i":
                        for key2 in [("filt", flt, ci), ("filtdate", flt, dt, ci), ("prog", ci), ("det", dd, ci), ("filtdet", flt, dd, ci)]:
                            aa = A.setdefault(key2, newacc())
                            aa["ni"][ci] += n; aa["pixsec_i"] += pixsec
                    else:
                        for key2 in [("filt", flt, ci), ("filtdate", flt, dt, ci), ("prog", ci), ("det", dd, ci), ("filtdet", flt, dd, ci)]:
                            aa = A.setdefault(key2, newacc())
                            aa["pixsec_r"] += 0.0  # already added via add()
                # det-exp count/pixsec bookkeeping (once per sign handled by caller below)
                # sat counts (pool sat clusters regardless of union, for reporting)
                for ci in range(3):
                    msat = sat & (clsarr == ci)
                    a = A.setdefault(("filt", flt, ci), newacc())
                    if sgn == "r":
                        a["satr"][ci] += int(msat.sum())
                    else:
                        a["sati"][ci] += int(msat.sum())
                # distributions (clean only)
                el = c[sgn + "_elong"]; pa = c[sgn + "_pa"]
                for j in range(ncol):
                    if not keep[j]:
                        continue
                    npix = int(npixarr[j]); ci = int(clsarr[j])
                    ksize = (npix, ci)
                    v = size_acc.setdefault(ksize, [0, 0])
                    v[0 if sgn == "r" else 1] += 1
                    if npix >= 3:
                        eb = elbin_idx(float(el[j]))
                        ke = (flt, npix, eb)
                        ve = elong_acc.setdefault(ke, [0, 0]); ve[0 if sgn == "r" else 1] += 1
                        if ci == 1:  # TRACK orientation
                            ob = int(float(pa[j]) // 30) % 6
                            ko = ("TRACK", ob); vo = orient_acc.setdefault(ko, [0, 0]); vo[0 if sgn == "r" else 1] += 1
                    if ci == 0 and sgn in ("r", "i"):
                        ob = int(float(pa[j]) // 30) % 6
                        ko = ("PAIR", ob); vo = orient_acc.setdefault(ko, [0, 0]); vo[0 if sgn == "r" else 1] += 1
                    if sgn == "r":
                        dqv = dq_acc.setdefault(ci, dict(n=0, jumpany=0, jumppeak=0, dnupeak=0, persist=0, outlier=0))
                        dqv["n"] += 1
                        dqv["jumpany"] += int(c["r_jumpany"][j]); dqv["jumppeak"] += int(c["r_jumppeak"][j])
                        dqv["dnupeak"] += int(c["r_dnupeak"][j]); dqv["persist"] += int(c["r_persistpeak"][j])
                        dqv["outlier"] += int(c["r_outlierpeak"][j])
            for sgn in ("r", "i"):
                pass
            # ndet per filt/date/prog/det keys: increment once per det-exp on real pass is
            # avoided; use filtdate keys counts from chunks directly in rate assembly.
            del unions, areas
    return A, size_acc, elong_acc, orient_acc, dq_acc, tally, nexp_det


def rate_of(a, ci):
    nr = int(a["nr"][ci]); ni = int(a["ni"][ci])
    pr = a["pixsec_r"]; pi = a["pixsec_i"]
    if pr <= 0 or pi <= 0:
        return dict(nr=nr, ni=ni, net=nr - ni, rate=None, err=None, pixsec_r=pr, pixsec_i=pi)
    rr = nr / pr * 1e6; ri = ni / pi * 1e6
    err = np.sqrt(nr / pr ** 2 + ni / pi ** 2) * 1e6
    return dict(nr=nr, ni=ni, net=nr - ni, rate=rr - ri, err=float(err),
                raw_r=rr, raw_i=ri, pixsec_r=pr, pixsec_i=pi)


def main():
    os.makedirs(WORK, exist_ok=True)
    allA = {}; size_all = {}; elong_all = {}; orient_all = {}; dq_all = {}; tally_all = {}
    for prog in (1049, 1084, 1062):
        A, size_acc, elong_acc, orient_acc, dq_acc, tally, nexp_det = process_prog(prog)
        for k, v in A.items():
            allA[(prog,) + k] = v
        for k, v in size_acc.items():
            size_all[(prog,) + k] = v
        for k, v in elong_acc.items():
            elong_all[(prog,) + k] = v
        for k, v in orient_acc.items():
            orient_all[(prog,) + k] = v
        for k, v in dq_acc.items():
            dq_all[(prog, k)] = v
        tally_all[prog] = tally
        # fix pixsec double counting: pixsec_r was added once per class-loop in add()
        # (3 classes per det-exp) -> divide prog-level pixsec by 3 for filt/prog keys is
        # WRONG per key because each key is class-specific: add() was called per ci with
        # full pixsec for that ci's key, which is correct. (No division needed.)

    # ---- rates.csv (per filt, per filtdate, per det, per filtdet) ----
    def get(key):
        return allA.get(key)

    rows = []
    headline = []
    prog_filts = {1049: ["f158"], 1084: ["f158"], 1062: ["f062", "f087", "f106", "f129", "f158", "f184"]}
    for prog in (1049, 1084, 1062):
        for filt in prog_filts[prog]:
            for ci, clsn in enumerate(CLSN):
                a = get((prog, "filt", filt, ci))
                if a is None:
                    continue
                r = rate_of(a, ci)
                # date cells
                dates = sorted(set(k[3] for k in allA if k[0] == prog and k[1] == "filtdate" and k[2] == filt and k[4] == ci))
                date_rates = []
                for dt in dates:
                    ad = get((prog, "filtdate", filt, dt, ci))
                    if ad is not None:
                        date_rates.append((dt, rate_of(ad, ci), ad))
                pooled = (len(date_rates) <= 1)
                zmax = 0.0
                if len(date_rates) >= 2 and all(d[1]["rate"] is not None for d in date_rates):
                    zmax = abs(date_rates[0][1]["rate"] - date_rates[1][1]["rate"]) / np.sqrt(
                        date_rates[0][1]["err"] ** 2 + date_rates[1][1]["err"] ** 2 + 1e-30)
                    pooled = zmax < 3.0
                if pooled:
                    headline.append(dict(prog=prog, filt=filt, cls=clsn, level="per-filter",
                                         date=None, zmax=float(zmax), **r,
                                         sat_r=int(a["satr"][ci]), sat_i=int(a["sati"][ci])))
                else:
                    for dt, rd, ad in date_rates:
                        headline.append(dict(prog=prog, filt=filt, cls=clsn, level="per-date",
                                             date=dt, zmax=float(zmax), **rd,
                                             sat_r=int(ad["satr"][ci]), sat_i=int(ad["sati"][ci])))
    with open(f"{WORK}/rates_headline.csv", "w") as fh:
        fh.write("prog,filt,cls,level,date,zmax,n_real,n_inv,net,net_rate,err,raw_real_rate,sat_r,sat_i\n")
        for h in headline:
            fh.write(f"{h['prog']},{h['filt']},{h['cls']},{h['level']},{h['date'] or ''},{h['zmax']:.3f},"
                     f"{h['nr']},{h['ni']},{h['net']},{h['rate'] if h['rate'] is None else round(h['rate'],6)},"
                     f"{h['err'] if h['err'] is None else round(h['err'],6)},"
                     f"{round(h.get('raw_r',0),6)},{h['sat_r']},{h['sat_i']}\n")
    # per-detector reference
    with open(f"{WORK}/rates_perdetector.csv", "w") as fh:
        fh.write("prog,det,cls,n_real,n_inv,net,net_rate,err\n")
        for prog in (1049, 1084, 1062):
            for d in range(1, 19):
                for ci, clsn in enumerate(CLSN):
                    a = get((prog, "det", d, ci))
                    if a is None: continue
                    r = rate_of(a, ci)
                    fh.write(f"{prog},{d},{clsn},{r['nr']},{r['ni']},{r['net']},"
                             f"{r['rate'] if r['rate'] is None else round(r['rate'],6)},"
                             f"{r['err'] if r['err'] is None else round(r['err'],6)}\n")
    # distributions
    with open(f"{WORK}/size_distribution.csv", "w") as fh:
        fh.write("prog,npix,cls,n_real,n_inv,net\n")
        for (prog, npix, ci), v in sorted(size_all.items()):
            fh.write(f"{prog},{npix},{CLSN[ci]},{v[0]},{v[1]},{v[0]-v[1]}\n")
    with open(f"{WORK}/elong_distribution.csv", "w") as fh:
        fh.write("prog,filt,npix,elong_bin,n_real,n_inv,net\n")
        for (prog, filt, npix, eb), v in sorted(elong_all.items()):
            lab = f"{ELBIN[eb][0]}-{ELBIN[eb][1] if ELBIN[eb][1]<1e8 else 'inf'}"
            fh.write(f"{prog},{filt},{npix},{lab},{v[0]},{v[1]},{v[0]-v[1]}\n")
    with open(f"{WORK}/orientation_distribution.csv", "w") as fh:
        fh.write("prog,cls,pa_bin30,n_real,n_inv,net\n")
        for (prog, cls, ob), v in sorted(orient_all.items()):
            fh.write(f"{prog},{cls},{ob*30}-{(ob+1)*30},{v[0]},{v[1]},{v[0]-v[1]}\n")
    with open(f"{WORK}/dq_summary.csv", "w") as fh:
        fh.write("prog,cls,n,jump_any,jump_peak,dnu_peak,persist_peak,outlier_peak\n")
        for (prog, ci), v in sorted(dq_all.items()):
            fh.write(f"{prog},{CLSN[ci]},{v['n']},{v['jumpany']},{v['jumppeak']},{v['dnupeak']},{v['persist']},{v['outlier']}\n")
    with open(f"{WORK}/tallies.csv", "w") as fh:
        fh.write("prog,r_single,i_single,r_extended,i_extended,r_lowpeak,i_lowpeak\n")
        for prog, t in tally_all.items():
            fh.write(f"{prog},{t['r_single']},{t['i_single']},{t['r_ext']},{t['i_ext']},{t['r_low']},{t['i_low']}\n")

    # summary text + json
    lines = []
    for h in headline:
        ub = " UPPER-BOUND(net<=0)" if h["net"] <= 0 else ""
        lines.append(f"p{h['prog']} {h['filt']} {h['cls']} {h['level']} {h['date'] or ''} "
                     f"N={h['nr']} I={h['ni']} net={h['net']} rate={h['rate']:.5f}±{h['err']:.5f} "
                     f"zmax={h['zmax']:.2f} satR={h['sat_r']} satI={h['sat_i']}{ub}")
    txt = "\n".join(lines) + "\n\nTALLIES\n"
    for prog, t in tally_all.items():
        txt += f"p{prog} {t}\n"
    txt += "\nDQ (clean real)\n"
    for (prog, ci), v in sorted(dq_all.items()):
        txt += f"p{prog} {CLSN[ci]} n={v['n']} jumpany={v['jumpany']} jumppeak={v['jumppeak']} dnu={v['dnupeak']} persist={v['persist']} outlier={v['outlier']}\n"
    with open(f"{WORK}/summary_numbers.txt", "w") as fh:
        fh.write(txt)
    print(txt, flush=True)
    with open(f"{WORK}/summary.json", "w") as fh:
        json.dump(dict(headline=headline, tally={str(k): v for k, v in tally_all.items()}), fh, indent=1, default=float)
    print("ANALYZE_DONE", flush=True)


if __name__ == "__main__":
    main()
