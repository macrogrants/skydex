#!/usr/bin/env python3
"""Static-exclusion unions (RULES.md frozen 1061 windows, sign-specific),
clean clusters, rates/distributions, summary.json + summary_numbers.txt.
Processed per detector (10 det-exp each) to bound memory."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import glob, json
import numpy as np

WORK = "work/muse_1061tracks"
H = W = 4088
CLSN = ["PAIR", "TRACK", "COMPACT"]
FILTS = ["f062", "f106", "f146", "f158", "f213"]
ELBIN = [(0.0, 1.5), (1.5, 1.8), (1.8, 2.5), (2.5, 1e9)]


def elbin_idx(e):
    for i, (a, b) in enumerate(ELBIN):
        if a <= e < b:
            return i
    return 3


def newacc():
    return dict(nr=np.zeros(3, int), ni=np.zeros(3, int),
                satr=np.zeros(3, int), sati=np.zeros(3, int),
                pixsec_r=0.0, pixsec_i=0.0, nd=0)


def main():
    files = sorted(glob.glob(f"{WORK}/chunks/p1061_*.npz"))
    print(f"chunks: {len(files)}", flush=True)
    assert len(files) == 180, len(files)
    A = {}          # key -> acc ; keys: (filt,ci) via ("filt",filt), ("filtdet",filt,det), ("det",det), ("all",)
    size_acc = {}   # (filt,npix,ci) -> [nr,ni] clean
    elong_acc = {}  # (filt,npix,elbin) -> [nr,ni]
    orient_acc = {} # ("ALL"/filt, cls, bin6) -> [nr,ni]  cls PAIR/TRACK only
    dq_acc = {}     # (filt,ci) -> dict clean real / inverted DQ sums
    tally = dict(r_single=0, i_single=0, r_ext=0, i_ext=0, r_low=0, i_low=0)
    exptimes = {}

    def acc_for(key):
        return A.setdefault(key, newacc())

    for d in range(1, 19):
        dfiles = sorted(f for f in files if f.endswith(f"_wfi{d:02d}.npz"))
        chunks = []
        for f in dfiles:
            z = np.load(f)
            chunks.append({k: z[k] for k in z.files})
        assert len(chunks) == 10, (d, len(chunks))
        # shared unions
        hw = np.zeros((H, W), bool)
        dnu_cnt = np.zeros((H, W), np.uint8)
        cand_cnt = {"r": np.zeros((H, W), np.uint8), "i": np.zeros((H, W), np.uint8)}
        for c in chunks:
            if len(c["hw_y"]):
                hw[c["hw_y"], c["hw_x"]] = True
            if len(c["dn_y"]):
                t = np.zeros((H, W), bool); t[c["dn_y"], c["dn_x"]] = True
                dnu_cnt += t.astype(np.uint8); del t
            for sgn in ("r", "i"):
                yy = c[sgn + "_cand_y"]; xx = c[sgn + "_cand_x"]
                if len(yy):
                    t = np.zeros((H, W), bool); t[yy, xx] = True
                    cand_cnt[sgn] += t.astype(np.uint8); del t
        base = hw | (dnu_cnt >= 3)
        del hw, dnu_cnt
        pooled = {s: (cand_cnt[s] >= 3) for s in ("r", "i")}
        del cand_cnt
        # pair maps per (filter, sign)
        pair = {}
        for filt in FILTS:
            for sgn in ("r", "i"):
                cnt = np.zeros((H, W), np.uint8)
                grp = [c for c in chunks if str(c["filt"]) == filt]
                assert len(grp) == 2, (d, filt, len(grp))
                for c in grp:
                    yy = c[sgn + "_cand_y"]; xx = c[sgn + "_cand_x"]
                    if len(yy):
                        t = np.zeros((H, W), bool); t[yy, xx] = True
                        cnt += t.astype(np.uint8); del t
                pair[(filt, sgn)] = cnt >= 2
                del cnt
        for c in chunks:
            filt = str(c["filt"]); exptime = float(c["exptime"])
            exptimes[filt] = exptime
            for sgn in ("r", "i"):
                tally[f"{sgn}_single"] += int(c[f"{sgn}_tally_single"])
                tally[f"{sgn}_ext"] += int(c[f"{sgn}_tally_extended"])
                tally[f"{sgn}_low"] += int(c[f"{sgn}_tally_lowpeak"])
            unions = {s: base | pooled[s] | pair[(filt, s)] for s in ("r", "i")}
            areas = {s: int(c["valid_count"]) - int(unions[s].sum()) for s in ("r", "i")}
            keys_here = [("filt", filt), ("filtdet", filt, d), ("det", d), ("all",)]
            for sgn in ("r", "i"):
                pixsec = areas[sgn] * exptime
                uf = unions[sgn].ravel()
                starts = c[sgn + "_pix_start"]; py = c[sgn + "_pix_y"]; px = c[sgn + "_pix_x"]
                ncol = len(c[sgn + "_y"])
                sat = c[sgn + "_sat"].astype(bool)
                if ncol:
                    idx = py.astype(np.int64) * W + px.astype(np.int64)
                    seg = np.add.reduceat(uf[idx].astype(np.int32), starts[:-1])
                    keep = (seg == 0) & (~sat)
                else:
                    keep = np.ones(0, bool)
                clsarr = c[sgn + "_cls"]; npixarr = c[sgn + "_npix"]
                el = c[sgn + "_elong"]; pa = c[sgn + "_pa"]
                for key in keys_here:
                    a = acc_for(key)
                    a["pixsec_r" if sgn == "r" else "pixsec_i"] += pixsec
                    for ci in range(3):
                        n = int((keep & (clsarr == ci)).sum())
                        if sgn == "r":
                            a["nr"][ci] += n; a["satr"][ci] += int((sat & (clsarr == ci)).sum())
                        else:
                            a["ni"][ci] += n; a["sati"][ci] += int((sat & (clsarr == ci)).sum())
                # distributions + DQ (clean only)
                for j in range(ncol):
                    if not keep[j]:
                        continue
                    npix = int(npixarr[j]); ci = int(clsarr[j])
                    for kk in ((filt, npix, ci),):
                        v = size_acc.setdefault(kk, [0, 0]); v[0 if sgn == "r" else 1] += 1
                    if npix >= 3:
                        eb = elbin_idx(float(el[j]))
                        ve = elong_acc.setdefault((filt, npix, eb), [0, 0]); ve[0 if sgn == "r" else 1] += 1
                    if ci in (0, 1):
                        ob = int(float(pa[j]) // 30) % 6
                        for kk in (("ALL", CLSN[ci], ob), (filt, CLSN[ci], ob)):
                            vo = orient_acc.setdefault(kk, [0, 0]); vo[0 if sgn == "r" else 1] += 1
                    v = dq_acc.setdefault((filt, ci), dict(nr=0, ni=0, jumpany=0, jumppeak=0,
                                    dnupeak=0, persist=0, outlier=0,
                                    ijumpany=0, ijumppeak=0, idnupeak=0, ipersist=0, ioutlier=0))
                    if sgn == "r":
                        v["nr"] += 1
                        v["jumpany"] += int(c["r_jumpany"][j]); v["jumppeak"] += int(c["r_jumppeak"][j])
                        v["dnupeak"] += int(c["r_dnupeak"][j]); v["persist"] += int(c["r_persistpeak"][j])
                        v["outlier"] += int(c["r_outlierpeak"][j])
                    else:
                        v["ni"] += 1
                        v["ijumpany"] += int(c["i_jumpany"][j]); v["ijumppeak"] += int(c["i_jumppeak"][j])
                        v["idnupeak"] += int(c["i_dnupeak"][j]); v["ipersist"] += int(c["i_persistpeak"][j])
                        v["ioutlier"] += int(c["i_outlierpeak"][j])
            acc_for(("filt", filt))["nd"] += 1
            del unions
        print(f"det wfi{d:02d} done", flush=True)
        del base, pooled, pair, chunks

    def rate_of(a, ci):
        nr = int(a["nr"][ci]); ni = int(a["ni"][ci])
        pr = a["pixsec_r"]; pi = a["pixsec_i"]
        if pr <= 0 or pi <= 0:
            return dict(nr=nr, ni=ni, net=nr - ni, rate=None, err=None, raw_r=None, raw_i=None,
                        pixsec_r=pr, pixsec_i=pi)
        rr = nr / pr * 1e6; ri = ni / pi * 1e6
        err = np.sqrt(nr / pr ** 2 + ni / pi ** 2) * 1e6
        return dict(nr=nr, ni=ni, net=nr - ni, rate=float(rr - ri), err=float(err),
                    raw_r=float(rr), raw_i=float(ri), pixsec_r=pr, pixsec_i=pi)

    headline = []
    for filt in FILTS:
        a = acc_for(("filt", filt))
        for ci, clsn in enumerate(CLSN):
            r = rate_of(a, ci)
            headline.append(dict(filt=filt, cls=clsn, exptime=exptimes.get(filt),
                                 sat_r=int(a["satr"][ci]), sat_i=int(a["sati"][ci]),
                                 nd=int(a["nd"]), **r))
    # inverted-dominance check (frozen): clean headline-pool totals per filter + overall
    dom = {}
    for filt in FILTS:
        a = acc_for(("filt", filt))
        dom[filt] = dict(nr=int(a["nr"].sum()), ni=int(a["ni"].sum()))
    aa = acc_for(("all",))
    dom["ALL"] = dict(nr=int(aa["nr"].sum()), ni=int(aa["ni"].sum()),
                      by_class={CLSN[ci]: dict(nr=int(aa["nr"][ci]), ni=int(aa["ni"][ci])) for ci in range(3)})

    with open(f"{WORK}/rates_headline.csv", "w") as fh:
        fh.write("filt,cls,exptime,n_real,n_inv,net,net_rate,err,raw_real_rate,raw_inv_rate,sat_r,sat_i,ndetexp\n")
        for h in headline:
            g = lambda v: "" if v is None else round(v, 6)
            fh.write(f"{h['filt']},{h['cls']},{h['exptime']},{h['nr']},{h['ni']},{h['net']},"
                     f"{g(h['rate'])},{g(h['err'])},{g(h['raw_r'])},{g(h['raw_i'])},{h['sat_r']},{h['sat_i']},{h['nd']}\n")
    with open(f"{WORK}/rates_perdetector.csv", "w") as fh:
        fh.write("det,cls,n_real,n_inv,net,net_rate,err\n")
        for d in range(1, 19):
            a = acc_for(("det", d))
            for ci, clsn in enumerate(CLSN):
                r = rate_of(a, ci)
                g = lambda v: "" if v is None else round(v, 6)
                fh.write(f"{d},{clsn},{r['nr']},{r['ni']},{r['net']},{g(r['rate'])},{g(r['err'])}\n")
    with open(f"{WORK}/rates_perfilterdetector.csv", "w") as fh:
        fh.write("filt,det,cls,n_real,n_inv,net,net_rate,err\n")
        for filt in FILTS:
            for d in range(1, 19):
                a = acc_for(("filtdet", filt, d))
                for ci, clsn in enumerate(CLSN):
                    r = rate_of(a, ci)
                    g = lambda v: "" if v is None else round(v, 6)
                    fh.write(f"{filt},{d},{clsn},{r['nr']},{r['ni']},{r['net']},{g(r['rate'])},{g(r['err'])}\n")
    with open(f"{WORK}/size_distribution.csv", "w") as fh:
        fh.write("filt,npix,cls,n_real,n_inv,net\n")
        for (filt, npix, ci), v in sorted(size_acc.items()):
            fh.write(f"{filt},{npix},{CLSN[ci]},{v[0]},{v[1]},{v[0]-v[1]}\n")
    with open(f"{WORK}/elong_distribution.csv", "w") as fh:
        fh.write("filt,npix,elong_bin,n_real,n_inv,net\n")
        for (filt, npix, eb), v in sorted(elong_acc.items()):
            lab = f"{ELBIN[eb][0]}-{ELBIN[eb][1] if ELBIN[eb][1]<1e8 else 'inf'}"
            fh.write(f"{filt},{npix},{lab},{v[0]},{v[1]},{v[0]-v[1]}\n")
    with open(f"{WORK}/orientation_distribution.csv", "w") as fh:
        fh.write("scope,cls,pa_bin30,n_real,n_inv,net\n")
        for (scope, cls, ob), v in sorted(orient_acc.items()):
            fh.write(f"{scope},{cls},{ob*30}-{(ob+1)*30},{v[0]},{v[1]},{v[0]-v[1]}\n")
    with open(f"{WORK}/dq_summary.csv", "w") as fh:
        fh.write("filt,cls,n_real,n_inv,jump_any,jump_peak,dnu_peak,persist_peak,outlier_peak,"
                 "i_jump_any,i_jump_peak,i_dnu_peak,i_persist_peak,i_outlier_peak\n")
        for (filt, ci), v in sorted(dq_acc.items()):
            fh.write(f"{filt},{CLSN[ci]},{v['nr']},{v['ni']},{v['jumpany']},{v['jumppeak']},"
                     f"{v['dnupeak']},{v['persist']},{v['outlier']},"
                     f"{v['ijumpany']},{v['ijumppeak']},{v['idnupeak']},{v['ipersist']},{v['ioutlier']}\n")
    with open(f"{WORK}/tallies.csv", "w") as fh:
        fh.write("r_single,i_single,r_extended,i_extended,r_lowpeak,i_lowpeak\n")
        fh.write(f"{tally['r_single']},{tally['i_single']},{tally['r_ext']},{tally['i_ext']},"
                 f"{tally['r_low']},{tally['i_low']}\n")

    lines = []
    for h in headline:
        ub = " UPPER-BOUND(net<=0)" if h["net"] <= 0 else ""
        lines.append(f"{h['filt']} {h['cls']} N={h['nr']} I={h['ni']} net={h['net']} "
                     f"rate={h['rate']:.5f}±{h['err']:.5f} rawR={h['raw_r']:.5f} "
                     f"satR={h['sat_r']} satI={h['sat_i']}{ub}")
    txt = "\n".join(lines) + "\n\nINVERTED-DOMINANCE (clean headline pool)\n"
    for k, v in dom.items():
        txt += f"{k}: real={v['nr']} inverted={v['ni']} net={v['nr']-v['ni']}\n"
    txt += f"\nTALLIES {tally}\n\nDQ (clean)\n"
    for (filt, ci), v in sorted(dq_acc.items()):
        txt += f"{filt} {CLSN[ci]} nr={v['nr']} ni={v['ni']} jumpany={v['jumpany']} jumppeak={v['jumppeak']} dnu={v['dnupeak']} persist={v['persist']} outlier={v['outlier']} | inv jumpany={v['ijumpany']} jumppeak={v['ijumppeak']} dnu={v['idnupeak']} persist={v['ipersist']} outlier={v['ioutlier']}\n"
    with open(f"{WORK}/summary_numbers.txt", "w") as fh:
        fh.write(txt)
    print(txt, flush=True)
    with open(f"{WORK}/summary.json", "w") as fh:
        json.dump(dict(headline=headline, dominance=dom, tally=tally, exptimes=exptimes), fh, indent=1, default=float)
    print("ANALYZE_DONE", flush=True)


if __name__ == "__main__":
    main()
