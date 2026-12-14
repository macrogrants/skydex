#!/usr/bin/env python3
"""Static unions (>=3of4, sign-specific seeds), clean clusters, rates by
date/class/detector, distributions, summary.json. RULES.md frozen."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import glob, json
import numpy as np

WORK = "work/muse_keptracks"
H = W = 4088
CLSN = ["PAIR", "TRACK", "COMPACT"]
ELBIN = [(0.0, 1.5), (1.5, 1.8), (1.8, 2.5), (2.5, 1e9)]


def elbin_idx(e):
    for i, (a, b) in enumerate(ELBIN):
        if a <= e < b:
            return i
    return 3


def main():
    files = sorted(glob.glob(f"{WORK}/chunks/*.npz"))
    print("chunks:", len(files), flush=True)
    assert len(files) == 72, len(files)
    chunks = []
    for f in files:
        z = np.load(f)
        chunks.append({k: z[k] for k in z.files})

    # per-detector static maps
    hw = {d: np.zeros((H, W), bool) for d in range(1, 19)}
    dnu_cnt = {d: np.zeros((H, W), np.uint8) for d in range(1, 19)}
    seed_cnt = {"r": {d: np.zeros((H, W), np.uint8) for d in range(1, 19)},
                "i": {d: np.zeros((H, W), np.uint8) for d in range(1, 19)}}
    nexp = {d: 0 for d in range(1, 19)}
    for c in chunks:
        d = int(c["det"]); nexp[d] += 1
        if len(c["hw_y"]):
            hw[d][c["hw_y"], c["hw_x"]] = True
        if len(c["dn_y"]):
            t = np.zeros((H, W), bool); t[c["dn_y"], c["dn_x"]] = True
            dnu_cnt[d] += t.astype(np.uint8)
        for sgn in ("r", "i"):
            yy = c[sgn + "_cand_y"]; xx = c[sgn + "_cand_x"]
            if len(yy):
                t = np.zeros((H, W), bool); t[yy, xx] = True
                seed_cnt[sgn][d] += t.astype(np.uint8)
    for d in range(1, 19):
        assert nexp[d] == 4, (d, nexp[d])
    union = {}
    for sgn in ("r", "i"):
        for d in range(1, 19):
            union[(sgn, d)] = hw[d] | (dnu_cnt[d] >= 3) | (seed_cnt[sgn][d] >= 3)
    union_sizes = {f"{s}{d}": int(union[(s, d)].sum()) for s in ("r", "i") for d in range(1, 19)}
    print("union sizes (r,i per det):", [int(union[("r", d)].sum()) for d in range(1, 19)],
          [int(union[("i", d)].sum()) for d in range(1, 19)], flush=True)

    # accumulators: key -> dict(nr, ni, pixsec_r, pixsec_i, sat_r[3], sat_i[3], static_r[3], static_i[3])
    A = {}

    def acc(key):
        return A.setdefault(key, dict(nr=np.zeros(3, int), ni=np.zeros(3, int),
                                      pixsec_r=0.0, pixsec_i=0.0,
                                      satr=np.zeros(3, int), sati=np.zeros(3, int),
                                      staticr=np.zeros(3, int), statici=np.zeros(3, int)))

    size_acc = {}
    elong_acc = {}
    orient_acc = {}
    dq_acc = {}

    tally = dict(r_single=0, i_single=0, r_ext=0, i_ext=0, r_low=0, i_low=0)

    for c in chunks:
        d = int(c["det"]); date = str(c["date"]); exptime = float(c["exptime"])
        for sgn in ("r", "i"):
            tally[f"{sgn}_single"] += int(c[f"{sgn}_tally_single"])
            tally[f"{sgn}_ext"] += int(c[f"{sgn}_tally_extended"])
            tally[f"{sgn}_low"] += int(c[f"{sgn}_tally_lowpeak"])
        keys = [("date", date), ("pooled",), ("det", d), ("detdate", d, date)]
        for sgn in ("r", "i"):
            u = union[(sgn, d)]
            area = int(c["valid_count"]) - int(u.sum())
            pixsec = area * exptime
            uf = u.ravel()
            starts = c[sgn + "_pix_start"]; py = c[sgn + "_pix_y"]; px = c[sgn + "_pix_x"]
            ncol = len(c[sgn + "_y"])
            idx = py.astype(np.int64) * W + px.astype(np.int64)
            hit = uf[idx].astype(np.int32)
            seg = np.add.reduceat(hit, starts[:-1]) if ncol else np.array([], int)
            static_hit = (seg > 0)
            sat = c[sgn + "_sat"].astype(bool)
            keep = (~static_hit) & (~sat)
            clsarr = c[sgn + "_cls"]; npixarr = c[sgn + "_npix"]
            el = c[sgn + "_elong"]; pa = c[sgn + "_pa"]
            for key in keys:
                a = acc(key)
                if sgn == "r":
                    a["pixsec_r"] += pixsec
                else:
                    a["pixsec_i"] += pixsec
                for ci in range(3):
                    m = (clsarr == ci)
                    nkeep = int((keep & m).sum())
                    if sgn == "r":
                        a["nr"][ci] += nkeep
                        a["satr"][ci] += int((m & sat).sum())
                        a["staticr"][ci] += int((m & static_hit & (~sat)).sum())
                    else:
                        a["ni"][ci] += nkeep
                        a["sati"][ci] += int((m & sat).sum())
                        a["statici"][ci] += int((m & static_hit & (~sat)).sum())
            for j in range(ncol):
                if not keep[j]:
                    continue
                npix = int(npixarr[j]); ci = int(clsarr[j])
                v = size_acc.setdefault((npix, ci), [0, 0]); v[0 if sgn == "r" else 1] += 1
                if npix >= 3:
                    eb = elbin_idx(float(el[j]))
                    ve = elong_acc.setdefault((npix, eb), [0, 0]); ve[0 if sgn == "r" else 1] += 1
                    if ci == 1:
                        ob = int(float(pa[j]) // 30) % 6
                        vo = orient_acc.setdefault(("TRACK", ob), [0, 0]); vo[0 if sgn == "r" else 1] += 1
                if ci == 0:
                    ob = int(float(pa[j]) // 30) % 6
                    vo = orient_acc.setdefault(("PAIR", ob), [0, 0]); vo[0 if sgn == "r" else 1] += 1
                if sgn == "r":
                    dqv = dq_acc.setdefault(ci, dict(n=0, jumpany=0, jumppeak=0, dnupeak=0, persist=0, outlier=0))
                    dqv["n"] += 1
                    dqv["jumpany"] += int(c["r_jumpany"][j]); dqv["jumppeak"] += int(c["r_jumppeak"][j])
                    dqv["dnupeak"] += int(c["r_dnupeak"][j]); dqv["persist"] += int(c["r_persistpeak"][j])
                    dqv["outlier"] += int(c["r_outlierpeak"][j])

    dates = sorted(set(str(c["date"]) for c in chunks))

    def rate_of(a, ci):
        nr = int(a["nr"][ci]); ni = int(a["ni"][ci])
        pr = a["pixsec_r"]; pi = a["pixsec_i"]
        if pr <= 0 or pi <= 0:
            return dict(nr=nr, ni=ni, net=nr - ni, rate=None, err=None, raw_r=None, pixsec_r=pr, pixsec_i=pi)
        rr = nr / pr * 1e6; ri = ni / pi * 1e6
        err = np.sqrt(nr / pr ** 2 + ni / pi ** 2) * 1e6
        return dict(nr=nr, ni=ni, net=nr - ni, rate=float(rr - ri), err=float(err),
                    raw_r=float(rr), raw_i=float(ri), pixsec_r=pr, pixsec_i=pi)

    headline = []
    date_rates = {}
    for ci, clsn in enumerate(CLSN):
        dr = []
        for dt in dates:
            a = A[("date", dt)]; r = rate_of(a, ci)
            date_rates[(dt, clsn)] = r
            dr.append((dt, r, a))
        z = 0.0
        if len(dr) == 2 and all(x[1]["rate"] is not None for x in dr):
            z = abs(dr[0][1]["rate"] - dr[1][1]["rate"]) / np.sqrt(dr[0][1]["err"] ** 2 + dr[1][1]["err"] ** 2 + 1e-30)
        pooled_a = A[("pooled",)]
        pooled_r = rate_of(pooled_a, ci)
        if z >= 3.0:
            for dt, r, a in dr:
                headline.append(dict(filt="f146", cls=clsn, level="per-date", date=dt, z_between_dates=float(z),
                                     sat_r=int(a["satr"][ci]), sat_i=int(a["sati"][ci]),
                                     static_r=int(a["staticr"][ci]), static_i=int(a["statici"][ci]),
                                     pooled_reference=dict(rate=pooled_r["rate"], err=pooled_r["err"], net=pooled_r["net"]),
                                     **r))
        else:
            headline.append(dict(filt="f146", cls=clsn, level="pooled", date=None, z_between_dates=float(z),
                                 sat_r=int(pooled_a["satr"][ci]), sat_i=int(pooled_a["sati"][ci]),
                                 static_r=int(pooled_a["staticr"][ci]), static_i=int(pooled_a["statici"][ci]),
                                 pooled_reference=None, **pooled_r))

    with open(f"{WORK}/rates_headline.csv", "w") as fh:
        fh.write("filt,cls,level,date,z_between_dates,n_real,n_inv,net,net_rate,err,raw_real_rate,sat_r,sat_i,static_r,static_i\n")
        for h in headline:
            fh.write(f"{h['filt']},{h['cls']},{h['level']},{h['date'] or ''},{h['z_between_dates']:.3f},"
                     f"{h['nr']},{h['ni']},{h['net']},{h['rate'] if h['rate'] is None else round(h['rate'],6)},"
                     f"{h['err'] if h['err'] is None else round(h['err'],6)},{round(h.get('raw_r') or 0,6)},"
                     f"{h['sat_r']},{h['sat_i']},{h['static_r']},{h['static_i']}\n")

    with open(f"{WORK}/rates_perdate.csv", "w") as fh:
        fh.write("date,cls,n_real,n_inv,net,net_rate,err,raw_real_rate\n")
        for dt in dates:
            for ci, clsn in enumerate(CLSN):
                r = date_rates[(dt, clsn)]
                fh.write(f"{dt},{clsn},{r['nr']},{r['ni']},{r['net']},"
                         f"{r['rate'] if r['rate'] is None else round(r['rate'],6)},"
                         f"{r['err'] if r['err'] is None else round(r['err'],6)},{round(r.get('raw_r') or 0,6)}\n")

    with open(f"{WORK}/rates_perdetector.csv", "w") as fh:
        fh.write("det,cls,n_real,n_inv,net,net_rate,err\n")
        for d in range(1, 19):
            for ci, clsn in enumerate(CLSN):
                r = rate_of(A[("det", d)], ci)
                fh.write(f"{d},{clsn},{r['nr']},{r['ni']},{r['net']},"
                         f"{r['rate'] if r['rate'] is None else round(r['rate'],6)},"
                         f"{r['err'] if r['err'] is None else round(r['err'],6)}\n")

    with open(f"{WORK}/rates_perdetector_date.csv", "w") as fh:
        fh.write("det,date,cls,n_real,n_inv,net,net_rate,err\n")
        for d in range(1, 19):
            for dt in dates:
                for ci, clsn in enumerate(CLSN):
                    r = rate_of(A[("detdate", d, dt)], ci)
                    fh.write(f"{d},{dt},{clsn},{r['nr']},{r['ni']},{r['net']},"
                             f"{r['rate'] if r['rate'] is None else round(r['rate'],6)},"
                             f"{r['err'] if r['err'] is None else round(r['err'],6)}\n")

    with open(f"{WORK}/size_distribution.csv", "w") as fh:
        fh.write("npix,cls,n_real,n_inv,net\n")
        for (npix, ci), v in sorted(size_acc.items()):
            fh.write(f"{npix},{CLSN[ci]},{v[0]},{v[1]},{v[0]-v[1]}\n")
    with open(f"{WORK}/elong_distribution.csv", "w") as fh:
        fh.write("npix,elong_bin,n_real,n_inv,net\n")
        for (npix, eb), v in sorted(elong_acc.items()):
            lab = f"{ELBIN[eb][0]}-{ELBIN[eb][1] if ELBIN[eb][1]<1e8 else 'inf'}"
            fh.write(f"{npix},{lab},{v[0]},{v[1]},{v[0]-v[1]}\n")
    with open(f"{WORK}/orientation_distribution.csv", "w") as fh:
        fh.write("cls,pa_bin30,n_real,n_inv,net\n")
        for (cls, ob), v in sorted(orient_acc.items()):
            fh.write(f"{cls},{ob*30}-{(ob+1)*30},{v[0]},{v[1]},{v[0]-v[1]}\n")
    with open(f"{WORK}/dq_summary.csv", "w") as fh:
        fh.write("cls,n,jump_any,jump_peak,dnu_peak,persist_peak,outlier_peak\n")
        for ci, v in sorted(dq_acc.items()):
            fh.write(f"{CLSN[ci]},{v['n']},{v['jumpany']},{v['jumppeak']},{v['dnupeak']},{v['persist']},{v['outlier']}\n")
    with open(f"{WORK}/tallies.csv", "w") as fh:
        fh.write("r_single,i_single,r_extended,i_extended,r_lowpeak,i_lowpeak\n")
        fh.write(f"{tally['r_single']},{tally['i_single']},{tally['r_ext']},{tally['i_ext']},{tally['r_low']},{tally['i_low']}\n")

    lines = []
    for h in headline:
        ub = " UPPER-BOUND(net<=0)" if h["net"] <= 0 else ""
        ref = ""
        if h.get("pooled_reference"):
            pr = h["pooled_reference"]
            ref = f" pooled-ref net={pr['net']} rate={pr['rate']:.5f}+-{pr['err']:.5f}"
        lines.append(f"1087 f146 {h['cls']} {h['level']} {h['date'] or ''} "
                     f"N={h['nr']} I={h['ni']} net={h['net']} rate={h['rate']:.5f}+-{h['err']:.5f} "
                     f"z_dates={h['z_between_dates']:.2f} satR={h['sat_r']} satI={h['sat_i']} "
                     f"staticR={h['static_r']} staticI={h['static_i']}{ref}{ub}")
    txt = "\n".join(lines) + f"\n\nTALLIES {tally}\nUNION_SIZES {union_sizes}\n\nDQ (clean real)\n"
    for ci, v in sorted(dq_acc.items()):
        txt += f"{CLSN[ci]} n={v['n']} jumpany={v['jumpany']} jumppeak={v['jumppeak']} dnu={v['dnupeak']} persist={v['persist']} outlier={v['outlier']}\n"
    with open(f"{WORK}/summary_numbers.txt", "w") as fh:
        fh.write(txt)
    print(txt, flush=True)
    perdet = []
    for d in range(1, 19):
        for ci, clsn in enumerate(CLSN):
            r = rate_of(A[("det", d)], ci)
            perdet.append(dict(det=d, cls=clsn, **r))
    with open(f"{WORK}/summary.json", "w") as fh:
        json.dump(dict(headline=headline, tally=tally, union_sizes=union_sizes,
                       dates=dates, perdetector=perdet,
                       date_rates={f"{k[0]}|{k[1]}": v for k, v in date_rates.items()}),
                  fh, indent=1, default=float)
    print("ANALYZE_DONE", flush=True)


if __name__ == "__main__":
    main()
