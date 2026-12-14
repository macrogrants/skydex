#!/usr/bin/env python3
"""DQ-only Tier A/B unions (RULES.md frozen, single exposure), clean
clusters, rates/distributions, clean_clusters.csv, summary.json +
summary_numbers.txt. Per detector (one chunk each) to bound memory."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import glob, json
import numpy as np

WORK = "work/muse_1026tracks"
H = W = 4088
CLSN = ["PAIR", "TRACK", "COMPACT"]
TIERS = ["A", "B"]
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
    files = sorted(glob.glob(f"{WORK}/chunks/p1026_*.npz"))
    print(f"chunks: {len(files)}", flush=True)
    assert len(files) == 18, len(files)
    A = {}        # (tier, scope...) -> acc ; scope ("pool",) or ("det",d)
    size_acc = {}   # (npix,ci) -> [nr,ni] Tier A
    elong_acc = {}  # (npix,elbin) -> [nr,ni] Tier A
    orient_acc = {} # (cls,bin6) -> [nr,ni] Tier A, PAIR/TRACK
    dq_acc = {}     # (tier,ci) -> dict
    tally = dict(r_single=0, i_single=0, r_ext=0, i_ext=0, r_low=0, i_low=0)
    exptimes = []
    clean_rows = []  # det,cls,y,x per pixel (Tier A real clean) for catrows

    def acc_for(key):
        return A.setdefault(key, newacc())

    for f in files:
        z = np.load(f)
        c = {k: z[k] for k in z.files}
        d = int(c["det"]); exptime = float(c["exptime"]); exptimes.append(exptime)
        hw = np.zeros((H, W), bool); dn = np.zeros((H, W), bool)
        if len(c["hw_y"]): hw[c["hw_y"], c["hw_x"]] = True
        if len(c["dn_y"]): dn[c["dn_y"], c["dn_x"]] = True
        unions = {"A": (hw | dn).ravel(), "B": hw.ravel()}
        areas = {t: int(c["valid_count"]) - int(u.sum()) for t, u in unions.items()}
        for sgn in ("r", "i"):
            tally[f"{sgn}_single"] += int(c[f"{sgn}_tally_single"])
            tally[f"{sgn}_ext"] += int(c[f"{sgn}_tally_extended"])
            tally[f"{sgn}_low"] += int(c[f"{sgn}_tally_lowpeak"])
        for tier in TIERS:
            uf = unions[tier]
            for sgn in ("r", "i"):
                pixsec = areas[tier] * exptime
                starts = c[sgn + "_pix_start"]; py = c[sgn + "_pix_y"]; px = c[sgn + "_pix_x"]
                ncol = len(c[sgn + "_y"])
                sat = c[sgn + "_sat"].astype(bool) if ncol else np.zeros(0, bool)
                if ncol:
                    idx = py.astype(np.int64) * W + px.astype(np.int64)
                    seg = np.add.reduceat(uf[idx].astype(np.int32), starts[:-1])
                    keep = (seg == 0) & (~sat)
                else:
                    keep = np.ones(0, bool)
                clsarr = c[sgn + "_cls"]; npixarr = c[sgn + "_npix"]
                el = c[sgn + "_elong"]; pa = c[sgn + "_pa"]
                for key in ((tier, "pool"), (tier, "det", d)):
                    a = acc_for(key)
                    a["pixsec_r" if sgn == "r" else "pixsec_i"] += float(pixsec)
                    for ci in range(3):
                        n = int((keep & (clsarr == ci)).sum())
                        if sgn == "r":
                            a["nr"][ci] += n; a["satr"][ci] += int((sat & (clsarr == ci)).sum())
                        else:
                            a["ni"][ci] += n; a["sati"][ci] += int((sat & (clsarr == ci)).sum())
                for j in range(ncol):
                    if not keep[j]:
                        continue
                    npix = int(npixarr[j]); ci = int(clsarr[j])
                    v = dq_acc.setdefault((tier, ci), dict(nr=0, ni=0, jumpany=0, jumppeak=0,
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
                    if tier == "A":
                        vv = size_acc.setdefault((npix, ci), [0, 0]); vv[0 if sgn == "r" else 1] += 1
                        if npix >= 3:
                            eb = elbin_idx(float(el[j]))
                            ve = elong_acc.setdefault((npix, eb), [0, 0]); ve[0 if sgn == "r" else 1] += 1
                        if ci in (0, 1):
                            ob = int(float(pa[j]) // 30) % 6
                            vo = orient_acc.setdefault((CLSN[ci], ob), [0, 0]); vo[0 if sgn == "r" else 1] += 1
                        if sgn == "r":
                            for yy, xx in zip(py[starts[j]:starts[j+1]], px[starts[j]:starts[j+1]]):
                                clean_rows.append((d, CLSN[ci], int(yy), int(xx)))
            acc_for((tier, "pool"))["nd"] += 1
        print(f"det wfi{d:02d} done exptime={exptime:.5f} areaA={areas['A']} areaB={areas['B']}", flush=True)
        del hw, dn, unions, c

    def rate_of(a, ci):
        nr = int(a["nr"][ci]); ni = int(a["ni"][ci])
        pr = a["pixsec_r"]; pi = a["pixsec_i"]
        if pr <= 0 or pi <= 0:
            return dict(nr=nr, ni=ni, net=nr - ni, rate=None, err=None, raw_r=None, raw_i=None,
                        pixsec_r=float(pr), pixsec_i=float(pi))
        rr = nr / pr * 1e6; ri = ni / pi * 1e6
        err = np.sqrt(nr / pr ** 2 + ni / pi ** 2) * 1e6
        return dict(nr=nr, ni=ni, net=nr - ni, rate=float(rr - ri), err=float(err),
                    raw_r=float(rr), raw_i=float(ri), pixsec_r=float(pr), pixsec_i=float(pi))

    headline = []
    for tier in TIERS:
        a = acc_for((tier, "pool"))
        for ci, clsn in enumerate(CLSN):
            r = rate_of(a, ci)
            headline.append(dict(tier=tier, cls=clsn, sat_r=int(a["satr"][ci]), sat_i=int(a["sati"][ci]),
                                 nd=int(a["nd"]), **r))
    perdet = []
    for tier in TIERS:
        for d in range(1, 19):
            a = acc_for((tier, "det", d))
            for ci, clsn in enumerate(CLSN):
                r = rate_of(a, ci)
                perdet.append(dict(tier=tier, det=d, cls=clsn, **r))
    # heterogeneity chi2 (Tier A, per class): per-det net rates vs pooled, Poisson errs, 17 dof
    chi2 = {}
    for ci, clsn in enumerate(CLSN):
        pool = next(h for h in headline if h["tier"] == "A" and h["cls"] == clsn)
        if pool["rate"] is None:
            chi2[clsn] = dict(chi2=None, dof=17)
            continue
        val = 0.0; nused = 0
        for d in range(1, 19):
            r = next(x for x in perdet if x["tier"] == "A" and x["det"] == d and x["cls"] == clsn)
            if r["rate"] is None or not r["err"]:
                continue
            val += ((r["rate"] - pool["rate"]) / r["err"]) ** 2; nused += 1
        chi2[clsn] = dict(chi2=float(val), dof=int(nused - 1) if nused else 0, nused=int(nused))

    dom = {}
    for tier in TIERS:
        a = acc_for((tier, "pool"))
        dom[tier] = dict(nr=int(a["nr"].sum()), ni=int(a["ni"].sum()),
                         by_class={CLSN[ci]: dict(nr=int(a["nr"][ci]), ni=int(a["ni"][ci])) for ci in range(3)})

    with open(f"{WORK}/rates_headline.csv", "w") as fh:
        fh.write("tier,cls,n_real,n_inv,net,net_rate,err,raw_real_rate,raw_inv_rate,sat_r,sat_i,ndetexp\n")
        for h in headline:
            g = lambda v: "" if v is None else round(v, 6)
            fh.write(f"{h['tier']},{h['cls']},{h['nr']},{h['ni']},{h['net']},"
                     f"{g(h['rate'])},{g(h['err'])},{g(h['raw_r'])},{g(h['raw_i'])},{h['sat_r']},{h['sat_i']},{h['nd']}\n")
    with open(f"{WORK}/rates_perdetector.csv", "w") as fh:
        fh.write("tier,det,cls,n_real,n_inv,net,net_rate,err,raw_real_rate\n")
        for r in perdet:
            g = lambda v: "" if v is None else round(v, 6)
            fh.write(f"{r['tier']},{r['det']},{r['cls']},{r['nr']},{r['ni']},{r['net']},"
                     f"{g(r['rate'])},{g(r['err'])},{g(r['raw_r'])}\n")
    with open(f"{WORK}/size_distribution.csv", "w") as fh:
        fh.write("tier,npix,cls,n_real,n_inv,net\n")
        for (npix, ci), v in sorted(size_acc.items()):
            fh.write(f"A,{npix},{CLSN[ci]},{v[0]},{v[1]},{v[0]-v[1]}\n")
    with open(f"{WORK}/elong_distribution.csv", "w") as fh:
        fh.write("tier,npix,elong_bin,n_real,n_inv,net\n")
        for (npix, eb), v in sorted(elong_acc.items()):
            lab = f"{ELBIN[eb][0]}-{ELBIN[eb][1] if ELBIN[eb][1]<1e8 else 'inf'}"
            fh.write(f"A,{npix},{lab},{v[0]},{v[1]},{v[0]-v[1]}\n")
    with open(f"{WORK}/orientation_distribution.csv", "w") as fh:
        fh.write("tier,cls,pa_bin30,n_real,n_inv,net\n")
        for (cls, ob), v in sorted(orient_acc.items()):
            fh.write(f"A,{cls},{ob*30}-{(ob+1)*30},{v[0]},{v[1]},{v[0]-v[1]}\n")
    with open(f"{WORK}/dq_summary.csv", "w") as fh:
        fh.write("tier,cls,n_real,n_inv,jump_any,jump_peak,dnu_peak,persist_peak,outlier_peak,"
                 "i_jump_any,i_jump_peak,i_dnu_peak,i_persist_peak,i_outlier_peak\n")
        for (tier, ci), v in sorted(dq_acc.items()):
            fh.write(f"{tier},{CLSN[ci]},{v['nr']},{v['ni']},{v['jumpany']},{v['jumppeak']},"
                     f"{v['dnupeak']},{v['persist']},{v['outlier']},"
                     f"{v['ijumpany']},{v['ijumppeak']},{v['idnupeak']},{v['ipersist']},{v['ioutlier']}\n")
    with open(f"{WORK}/tallies.csv", "w") as fh:
        fh.write("r_single,i_single,r_extended,i_extended,r_lowpeak,i_lowpeak\n")
        fh.write(f"{tally['r_single']},{tally['i_single']},{tally['r_ext']},{tally['i_ext']},"
                 f"{tally['r_low']},{tally['i_low']}\n")
    with open(f"{WORK}/clean_clusters.csv", "w") as fh:
        fh.write("det,cls,y,x\n")
        for row in clean_rows:
            fh.write(",".join(str(v) for v in row) + "\n")

    lines = [f"exptimes: min={min(exptimes):.5f} max={max(exptimes):.5f} n={len(exptimes)}", ""]
    for h in headline:
        ub = " UPPER-BOUND(net<=0)" if h["net"] <= 0 else ""
        rt = "unmeasurable" if h["rate"] is None else f"{h['rate']:.5f}+-{h['err']:.5f}"
        rr = "unmeasurable" if h["raw_r"] is None else f"{h['raw_r']:.5f}"
        lines.append(f"Tier {h['tier']} {h['cls']} N={h['nr']} I={h['ni']} net={h['net']} "
                     f"rate={rt} rawR={rr} satR={h['sat_r']} satI={h['sat_i']}{ub}")
    lines.append("\nDOMINANCE (clean headline pool)")
    for t in TIERS:
        lines.append(f"Tier {t}: real={dom[t]['nr']} inverted={dom[t]['ni']} net={dom[t]['nr']-dom[t]['ni']}")
    lines.append("\nHETEROGENEITY chi2 (Tier A per-det net rates vs pooled, diagnostic only)")
    for clsn, v in chi2.items():
        lines.append(f"{clsn}: chi2={v['chi2']} dof={v['dof']} nused={v.get('nused')}")
    lines.append(f"\nTALLIES {tally}\n\nDQ clean")
    for (tier, ci), v in sorted(dq_acc.items()):
        lines.append(f"Tier {tier} {CLSN[ci]} nr={v['nr']} ni={v['ni']} jumpany={v['jumpany']} jumppeak={v['jumppeak']} dnu={v['dnupeak']} persist={v['persist']} outlier={v['outlier']} | inv jumpany={v['ijumpany']} jumppeak={v['ijumppeak']} dnu={v['idnupeak']} persist={v['ipersist']} outlier={v['ioutlier']}")
    txt = "\n".join(lines) + "\n"
    with open(f"{WORK}/summary_numbers.txt", "w") as fh:
        fh.write(txt)
    print(txt, flush=True)
    with open(f"{WORK}/summary.json", "w") as fh:
        json.dump(dict(headline=headline, perdetector=perdet, dominance=dom, tally=tally,
                       exptimes=[float(x) for x in exptimes], chi2=chi2), fh, indent=1, default=float)
    print("ANALYZE_DONE", flush=True)


if __name__ == "__main__":
    main()
