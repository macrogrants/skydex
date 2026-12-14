#!/usr/bin/env python3
"""Static-exclusion unions (RULES.md frozen: EXACT and DILATED variants),
clean clusters, rates/distributions, summary.json + summary_numbers.txt."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import glob, json
import numpy as np
from scipy import ndimage

WORK = "work/muse_lmctracks"
H = W = 4088
CLSN = ["PAIR", "TRACK", "COMPACT"]
ELBIN = [(0.0, 1.5), (1.5, 1.8), (1.8, 2.5), (2.5, 1e9)]
STRUCT5 = np.ones((5, 5), bool)
GROUPS = ["A_1018epA_f146", "B_1018epB_f146", "C_1006_f062", "C_1006_f106", "C_1006_f146", "C_1006_f213"]


def elbin_idx(e):
    for i, (a, b) in enumerate(ELBIN):
        if a <= e < b:
            return i
    return 3


def group_of(c):
    s = str(c["stratum"]); filt = str(c["filt"])
    if s == "A":
        return "A_1018epA_f146"
    if s == "B":
        return "B_1018epB_f146"
    return f"C_1006_{filt}"


def build_unions(chunks):
    unions = {}
    for d in range(1, 19):
        dch = [c for c in chunks if int(c["det"]) == d]
        assert len(dch) == 4, (d, len(dch))
        hw = np.zeros((H, W), bool)
        dnu = np.zeros((H, W), np.uint8)
        cand = {"r": np.zeros((H, W), np.uint8), "i": np.zeros((H, W), np.uint8)}
        for c in dch:
            if len(c["hw_y"]):
                hw[c["hw_y"], c["hw_x"]] = True
            if len(c["dn_y"]):
                t = np.zeros((H, W), bool); t[c["dn_y"], c["dn_x"]] = True
                dnu += t.astype(np.uint8)
            for sgn in ("r", "i"):
                yy = c[sgn + "_cand_y"]; xx = c[sgn + "_cand_x"]
                if len(yy):
                    t = np.zeros((H, W), bool); t[yy, xx] = True
                    cand[sgn] += t.astype(np.uint8)
        base = hw | (dnu >= 3)
        for sgn in ("r", "i"):
            pers = cand[sgn] >= 3
            unions[(d, sgn, "exact")] = base | pers
            unions[(d, sgn, "dilated")] = base | ndimage.binary_dilation(pers, structure=STRUCT5)
    return unions


def process_stratum(stratum, A, detA_all, size_all, elong_all, orient_all, dq_all, tally_all):
    files = sorted(glob.glob(f"{WORK}/chunks/s{stratum}_*.npz"))
    chunks = []
    for f in files:
        z = np.load(f)
        chunks.append({k: z[k] for k in z.files})
    print(f"stratum {stratum}: {len(chunks)} chunks", flush=True)
    assert len(chunks) == 72, len(chunks)
    unions = build_unions(chunks)

    def acc(store, key):
        return store.setdefault(key, dict(nr=0, ni=0, pr=0.0, pi=0.0, satr=0, sati=0))

    for c in chunks:
        g = group_of(c); d = int(c["det"]); exptime = float(c["exptime"])
        t = tally_all.setdefault(g, dict(r_single=0, i_single=0, r_ext=0, i_ext=0, r_low=0, i_low=0, r_pool=0, i_pool=0))
        for sgn in ("r", "i"):
            t[f"{sgn}_single"] += int(c[f"{sgn}_tally_single"])
            t[f"{sgn}_ext"] += int(c[f"{sgn}_tally_extended"])
            t[f"{sgn}_low"] += int(c[f"{sgn}_tally_lowpeak"])
            t[f"{sgn}_pool"] += len(c[f"{sgn}_y"])
        for variant in ("exact", "dilated"):
            for sgn in ("r", "i"):
                u = unions[(d, sgn, variant)]
                area = int(c["valid_count"]) - int(u.sum())
                pixsec = area * exptime
                uf = u.ravel()
                ncol = len(c[sgn + "_y"])
                starts = c[sgn + "_pix_start"]; py = c[sgn + "_pix_y"]; px = c[sgn + "_pix_x"]
                sat = c[sgn + "_sat"].astype(bool)
                clsarr = c[sgn + "_cls"]
                if ncol:
                    idx = py.astype(np.int64) * W + px.astype(np.int64)
                    seg = np.add.reduceat(uf[idx].astype(np.int32), starts[:-1])
                    keep = (seg == 0) & (~sat)
                else:
                    keep = np.zeros(0, bool)
                for ci in range(3):
                    n = int((keep & (clsarr == ci)).sum())
                    a = acc(A, (g, variant, ci))
                    ad = acc(detA_all, (stratum, d, variant, ci))
                    if sgn == "r":
                        a["nr"] += n; a["pr"] += pixsec; ad["nr"] += n; ad["pr"] += pixsec
                    else:
                        a["ni"] += n; a["pi"] += pixsec; ad["ni"] += n; ad["pi"] += pixsec
                    if variant == "exact":
                        if sgn == "r":
                            a["satr"] += int((sat & (clsarr == ci)).sum())
                        else:
                            a["sati"] += int((sat & (clsarr == ci)).sum())
                if variant == "exact":
                    npixarr = c[sgn + "_npix"]; el = c[sgn + "_elong"]; pa = c[sgn + "_pa"]
                    for j in range(ncol):
                        if not keep[j]:
                            continue
                        npix = int(npixarr[j]); ci = int(clsarr[j])
                        v = size_all.setdefault((g, npix, ci), [0, 0]); v[0 if sgn == "r" else 1] += 1
                        if npix >= 3:
                            ve = elong_all.setdefault((g, npix, elbin_idx(float(el[j]))), [0, 0])
                            ve[0 if sgn == "r" else 1] += 1
                        if ci in (0, 1):
                            ob = int(float(pa[j]) // 30) % 6
                            vo = orient_all.setdefault((g, ci, ob), [0, 0]); vo[0 if sgn == "r" else 1] += 1
                        if sgn == "r":
                            dqv = dq_all.setdefault((g, ci), dict(n=0, jumpany=0, jumppeak=0, dnupeak=0, persist=0, outlier=0))
                            dqv["n"] += 1
                            dqv["jumpany"] += int(c["r_jumpany"][j]); dqv["jumppeak"] += int(c["r_jumppeak"][j])
                            dqv["dnupeak"] += int(c["r_dnupeak"][j]); dqv["persist"] += int(c["r_persistpeak"][j])
                            dqv["outlier"] += int(c["r_outlierpeak"][j])
    return


def rate_of(a):
    nr = int(a["nr"]); ni = int(a["ni"]); pr = a["pr"]; pi = a["pi"]
    if pr <= 0 or pi <= 0:
        return dict(nr=nr, ni=ni, net=nr - ni, rate=None, err=None, raw_r=None, pixsec_r=pr, pixsec_i=pi, satr=int(a.get("satr", 0)), sati=int(a.get("sati", 0)))
    err = float(np.sqrt(nr / pr ** 2 + ni / pi ** 2) * 1e6)
    return dict(nr=nr, ni=ni, net=nr - ni, rate=float(nr / pr * 1e6 - ni / pi * 1e6), err=err,
                raw_r=float(nr / pr * 1e6), pixsec_r=pr, pixsec_i=pi, satr=int(a.get("satr", 0)), sati=int(a.get("sati", 0)))


def main():
    os.makedirs(WORK, exist_ok=True)
    A = {}; detA = {}; size_all = {}; elong_all = {}; orient_all = {}; dq_all = {}; tally_all = {}
    for stratum in ("A", "C", "B"):
        process_stratum(stratum, A, detA, size_all, elong_all, orient_all, dq_all, tally_all)

    headline = []
    for g in GROUPS:
        for ci, clsn in enumerate(CLSN):
            ex = rate_of(A.get((g, "exact", ci), dict(nr=0, ni=0, pr=0.0, pi=0.0)))
            di = rate_of(A.get((g, "dilated", ci), dict(nr=0, ni=0, pr=0.0, pi=0.0)))
            positive = (ex["net"] > 0 and di["net"] > 0)
            headline.append(dict(group=g, cls=clsn, variant="exact", positive_both=bool(positive),
                                 verdict=("positive-both-variants" if positive else "upper-bound-contamination-dominated"),
                                 **ex, dilated_net=di["net"], dilated_nr=di["nr"], dilated_ni=di["ni"],
                                 dilated_rate=di["rate"], dilated_err=di["err"]))

    def fmt(v):
        return "" if v is None else f"{v:.6f}"

    with open(f"{WORK}/rates_headline.csv", "w") as fh:
        fh.write("group,cls,variant,n_real,n_inv,net,net_rate,err,raw_real_rate,dilated_n_real,dilated_n_inv,dilated_net,dilated_rate,dilated_err,positive_both,sat_r,sat_i\n")
        for h in headline:
            fh.write(f"{h['group']},{h['cls']},exact,{h['nr']},{h['ni']},{h['net']},{fmt(h['rate'])},{fmt(h['err'])},{fmt(h['raw_r'])},"
                     f"{h['dilated_nr']},{h['dilated_ni']},{h['dilated_net']},{fmt(h['dilated_rate'])},{fmt(h['dilated_err'])},{int(h['positive_both'])},{h['satr']},{h['sati']}\n")
    with open(f"{WORK}/rates_perdetector.csv", "w") as fh:
        fh.write("stratum,det,variant,cls,n_real,n_inv,net,net_rate,err\n")
        for (stratum, d, variant, ci), a in sorted(detA.items()):
            if variant != "exact":
                continue
            r = rate_of(a)
            fh.write(f"{stratum},{d},exact,{CLSN[ci]},{r['nr']},{r['ni']},{r['net']},{fmt(r['rate'])},{fmt(r['err'])}\n")
    with open(f"{WORK}/size_distribution.csv", "w") as fh:
        fh.write("group,npix,cls,n_real,n_inv,net\n")
        for (g, npix, ci), v in sorted(size_all.items()):
            fh.write(f"{g},{npix},{CLSN[ci]},{v[0]},{v[1]},{v[0]-v[1]}\n")
    with open(f"{WORK}/elong_distribution.csv", "w") as fh:
        fh.write("group,npix,elong_bin,n_real,n_inv,net\n")
        for (g, npix, eb), v in sorted(elong_all.items()):
            lab = f"{ELBIN[eb][0]}-{ELBIN[eb][1] if ELBIN[eb][1] < 1e8 else 'inf'}"
            fh.write(f"{g},{npix},{lab},{v[0]},{v[1]},{v[0]-v[1]}\n")
    with open(f"{WORK}/orientation_distribution.csv", "w") as fh:
        fh.write("group,cls,pa_bin30,n_real,n_inv,net\n")
        for (g, ci, ob), v in sorted(orient_all.items()):
            fh.write(f"{g},{CLSN[ci]},{ob*30}-{(ob+1)*30},{v[0]},{v[1]},{v[0]-v[1]}\n")
    with open(f"{WORK}/dq_summary.csv", "w") as fh:
        fh.write("group,cls,n,jump_any,jump_peak,dnu_peak,persist_peak,outlier_peak\n")
        for (g, ci), v in sorted(dq_all.items()):
            fh.write(f"{g},{CLSN[ci]},{v['n']},{v['jumpany']},{v['jumppeak']},{v['dnupeak']},{v['persist']},{v['outlier']}\n")
    with open(f"{WORK}/tallies.csv", "w") as fh:
        fh.write("group,r_single,i_single,r_ext,i_ext,r_lowpeak,i_lowpeak,r_pool,i_pool\n")
        for g in GROUPS:
            t = tally_all.get(g, {})
            fh.write(f"{g}," + ",".join(str(t.get(k, 0)) for k in ["r_single", "i_single", "r_ext", "i_ext", "r_low", "i_low", "r_pool", "i_pool"]) + "\n")

    lines = []
    for h in headline:
        lines.append(f"{h['group']} {h['cls']} EXACT N={h['nr']} I={h['ni']} net={h['net']} rate={h['rate']:.5f}±{h['err']:.5f} "
                     f"| DILATED N={h['dilated_nr']} I={h['dilated_ni']} net={h['dilated_net']} rate={h['dilated_rate']:.5f} "
                     f"| {h['verdict']} satR={h['satr']} satI={h['sati']}")
    txt = "\n".join(lines) + "\n\nTALLIES (raw pool, pre-exclusion)\n"
    for g in GROUPS:
        txt += f"{g} {tally_all.get(g, {})}\n"
    txt += "\nDQ (EXACT clean real)\n"
    for (g, ci), v in sorted(dq_all.items()):
        txt += f"{g} {CLSN[ci]} n={v['n']} jumpany={v['jumpany']} jumppeak={v['jumppeak']} dnu={v['dnupeak']} persist={v['persist']} outlier={v['outlier']}\n"
    with open(f"{WORK}/summary_numbers.txt", "w") as fh:
        fh.write(txt)
    print(txt, flush=True)
    with open(f"{WORK}/summary.json", "w") as fh:
        json.dump(dict(headline=headline, tally=tally_all), fh, indent=1, default=float)
    print("ANALYZE_DONE", flush=True)


if __name__ == "__main__":
    main()
