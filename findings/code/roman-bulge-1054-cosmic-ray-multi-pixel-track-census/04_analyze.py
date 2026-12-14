#!/usr/bin/env python3
"""Static/pair unions (RULES.md frozen), clean clusters, rates/distributions.
Per-detector processing. Outputs rates_*.csv, distributions, summary.json/txt."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import glob, json
import numpy as np

WORK = "work/muse_bulgetracks"
H = W = 4088
CLSN = ["PAIR", "TRACK", "COMPACT"]
FILTS = ["f146", "f062", "f087", "f106", "f129", "f158", "f184", "f213"]
ELBIN = [(0.0, 1.5), (1.5, 1.8), (1.8, 2.5), (2.5, 1e9)]


def elbin_idx(e):
    for i, (a, b) in enumerate(ELBIN):
        if a <= e < b:
            return i
    return 3


def newacc():
    return dict(nr=np.zeros(3, int), ni=np.zeros(3, int), pixsec_r=0.0, pixsec_i=0.0)


def rate_of(a, ci):
    nr = int(a["nr"][ci]); ni = int(a["ni"][ci]); pr = a["pixsec_r"]; pi = a["pixsec_i"]
    if pr <= 0 or pi <= 0:
        return dict(nr=nr, ni=ni, net=nr - ni, rate=None, err=None, raw_r=None, raw_i=None,
                    pixsec_r=pr, pixsec_i=pi)
    rr = nr / pr * 1e6; ri = ni / pi * 1e6
    err = float(np.sqrt(nr / pr ** 2 + ni / pi ** 2) * 1e6)
    return dict(nr=nr, ni=ni, net=nr - ni, rate=float(rr - ri), err=err,
                raw_r=float(rr), raw_i=float(ri), pixsec_r=pr, pixsec_i=pi)


def boolmap(ys, xs):
    t = np.zeros((H, W), bool)
    if len(ys):
        t[ys, xs] = True
    return t


def main():
    files = sorted(glob.glob(f"{WORK}/chunks/*.npz"))
    print(f"chunks: {len(files)}", flush=True)
    assert len(files) == 279, len(files)
    # Amendment A3 mechanics: load per-detector only (first chained analyze died
    # with no output after loading all 279 chunks; no rate had been computed).
    det_files = {}
    for f in files:
        det_files.setdefault(int(f.rsplit("_wfi", 1)[1][:2]), []).append(f)

    A_filt = {}       # (filt,ci)
    A_sf = {}         # (sf,ci) F146 only
    A_det = {}        # (det,ci) F146 only
    A_exp = {}        # (exp,filt,ci)
    sat_acc = {}      # (filt,ci,sign) sat-vetoed pool counts
    size_acc = {}     # (filtgroup,npix,ci)->[r,i] clean
    elong_acc = {}    # (filtgroup,npix,eb)->[r,i] clean npix>=3
    orient_acc = {}   # (filtgroup,ci,ob)->[r,i] clean TRACK/PAIR
    dq_acc = {}       # (sign,ci)->dict
    tally = {}        # filtgroup -> dict raw tallies

    for d in range(1, 19):
        chs = []
        for f in det_files.get(d, []):
            z = np.load(f)
            chs.append({k: z[k] for k in z.files})
        if not chs:
            continue
        hw = np.zeros((H, W), bool)
        dnu_cnt = np.zeros((H, W), np.uint8)
        cand_maps = {"r": [], "i": []}  # per chunk bool maps kept for pair reuse
        cand_cnt = {"r": np.zeros((H, W), np.uint8), "i": np.zeros((H, W), np.uint8)}
        for c in chs:
            if len(c["hw_y"]):
                hw[c["hw_y"], c["hw_x"]] = True
            if len(c["dn_y"]):
                dnu_cnt[c["dn_y"], c["dn_x"]] += 1
            for sgn in ("r", "i"):
                t = boolmap(c[sgn + "_cand_y"], c[sgn + "_cand_x"])
                cand_maps[sgn].append(t)
                cand_cnt[sgn] += t.astype(np.uint8)
        dnu_static = dnu_cnt >= 3
        del dnu_cnt
        base = {sgn: (hw | dnu_static | (cand_cnt[sgn] >= 3)) for sgn in ("r", "i")}
        # aligned pair maps per sf: candidate in both A and B members (same det)
        pair_union = {}  # sf -> {sign: bool}
        for sf in range(6):
            pair_union[sf] = {}
            idxs = [i for i, c in enumerate(chs) if str(c["grp"]) in ("A", "B") and int(c["sf"]) == sf]
            for sgn in ("r", "i"):
                u = np.zeros((H, W), bool)
                if len(idxs) == 2:
                    u = cand_maps[sgn][idxs[0]] & cand_maps[sgn][idxs[1]]
                pair_union[sf][sgn] = u
        del cand_maps, cand_cnt, hw, dnu_static

        for c in chs:
            filt = str(c["filt"]); grp = str(c["grp"]); sf = int(c["sf"]); exp = str(c["exp"])
            fgroup = "f146" if filt == "f146" else filt
            exptime = float(c["exptime"])
            trow = tally.setdefault(fgroup, dict(r_single=0, i_single=0, r_ext=0, i_ext=0, r_low=0, i_low=0))
            for sgn in ("r", "i"):
                trow[f"{sgn}_single"] += int(c[f"{sgn}_tally_single"])
                trow[f"{sgn}_ext"] += int(c[f"{sgn}_tally_extended"])
                trow[f"{sgn}_low"] += int(c[f"{sgn}_tally_lowpeak"])
            unions = {}
            areas = {}
            for sgn in ("r", "i"):
                u = base[sgn] | pair_union[sf][sgn] if grp in ("A", "B") else base[sgn]
                unions[sgn] = u
                areas[sgn] = int(c["valid_count"]) - int(u.sum())
            # pixsec/ndet bookkeeping once per chunk per grouping
            def touch(accdict, key, sgn, pixsec):
                a = accdict.setdefault(key, newacc())
                a["pixsec_" + ("r" if sgn == "r" else "i")] += pixsec
            for sgn in ("r", "i"):
                ps = areas[sgn] * exptime
                for ci in range(3):
                    touch(A_filt, (filt, ci), sgn, ps)
                    touch(A_exp, (exp, filt, ci), sgn, ps)
                    if filt == "f146":
                        touch(A_sf, (sf, ci), sgn, ps)
                        touch(A_det, (d, ci), sgn, ps)
            for sgn in ("r", "i"):
                starts = c[sgn + "_pix_start"]; py = c[sgn + "_pix_y"]; px = c[sgn + "_pix_x"]
                ncol = len(c[sgn + "_y"])
                if ncol == 0:
                    continue
                uf = unions[sgn].ravel()
                idx = py.astype(np.int64) * W + px.astype(np.int64)
                hit = uf[idx]
                seg = np.add.reduceat(hit.astype(np.int32), starts[:-1]) if ncol else np.array([], int)
                sat = c[sgn + "_sat"].astype(bool)
                keep = (seg == 0) & (~sat)
                clsarr = c[sgn + "_cls"]; npixarr = c[sgn + "_npix"]
                el = c[sgn + "_elong"]; pa = c[sgn + "_pa"]
                for ci in range(3):
                    m = keep & (clsarr == ci)
                    n = int(m.sum())
                    A_filt[(filt, ci)]["n" + sgn][ci] += n
                    A_exp[(exp, filt, ci)]["n" + sgn][ci] += n
                    if filt == "f146":
                        A_sf[(sf, ci)]["n" + sgn][ci] += n
                        A_det[(d, ci)]["n" + sgn][ci] += n
                    sat_acc[(filt, ci, sgn)] = sat_acc.get((filt, ci, sgn), 0) + int((sat & (clsarr == ci)).sum())
                si = 0 if sgn == "r" else 1
                for j in range(ncol):
                    if not keep[j]:
                        continue
                    npix = int(npixarr[j]); ci = int(clsarr[j])
                    v = size_acc.setdefault((fgroup, npix, ci), [0, 0]); v[si] += 1
                    if npix >= 3:
                        eb = elbin_idx(float(el[j]))
                        ve = elong_acc.setdefault((fgroup, npix, eb), [0, 0]); ve[si] += 1
                        if ci == 1:
                            ob = int(float(pa[j]) // 30) % 6
                            vo = orient_acc.setdefault((fgroup, 1, ob), [0, 0]); vo[si] += 1
                    if ci == 0:
                        ob = int(float(pa[j]) // 30) % 6
                        vo = orient_acc.setdefault((fgroup, 0, ob), [0, 0]); vo[si] += 1
                    dqv = dq_acc.setdefault((sgn, ci), dict(n=0, jumpany=0, jumppeak=0, dnupeak=0, persist=0, outlier=0))
                    dqv["n"] += 1
                    dqv["jumpany"] += int(c[sgn + "_jumpany"][j]); dqv["jumppeak"] += int(c[sgn + "_jumppeak"][j])
                    dqv["dnupeak"] += int(c[sgn + "_dnupeak"][j]); dqv["persist"] += int(c[sgn + "_persistpeak"][j])
                    dqv["outlier"] += int(c[sgn + "_outlierpeak"][j])
            del unions
        nch = len(chs)
        del base, pair_union, chs
        print(f"det {d:02d}: {nch} chunks done", flush=True)

    headline = []
    for filt in FILTS:
        for ci, clsn in enumerate(CLSN):
            a = A_filt.get((filt, ci))
            if a is None:
                continue
            r = rate_of(a, ci)
            r.update(dict(filt=filt, cls=clsn, ci=ci,
                          sat_r=sat_acc.get((filt, ci, "r"), 0), sat_i=sat_acc.get((filt, ci, "i"), 0)))
            headline.append(r)
    with open(f"{WORK}/rates_headline.csv", "w") as fh:
        fh.write("filt,cls,n_real,n_inv,net,net_rate,err,raw_real_rate,raw_inv_rate,sat_r,sat_i,pixsec_r,pixsec_i\n")
        for h in headline:
            fh.write(f"{h['filt']},{h['cls']},{h['nr']},{h['ni']},{h['net']},"
                     f"{'' if h['rate'] is None else round(h['rate'],6)},{'' if h['err'] is None else round(h['err'],6)},"
                     f"{'' if h['raw_r'] is None else round(h['raw_r'],6)},{'' if h['raw_i'] is None else round(h['raw_i'],6)},"
                     f"{h['sat_r']},{h['sat_i']},{h['pixsec_r']:.3f},{h['pixsec_i']:.3f}\n")
    with open(f"{WORK}/rates_f146_subfield.csv", "w") as fh:
        fh.write("sf,cls,n_real,n_inv,net,net_rate,err\n")
        for sf in range(6):
            for ci, clsn in enumerate(CLSN):
                a = A_sf.get((sf, ci))
                if a is None: continue
                r = rate_of(a, ci)
                fh.write(f"{sf},{clsn},{r['nr']},{r['ni']},{r['net']},"
                         f"{'' if r['rate'] is None else round(r['rate'],6)},{'' if r['err'] is None else round(r['err'],6)}\n")
    with open(f"{WORK}/rates_f146_detector.csv", "w") as fh:
        fh.write("det,cls,n_real,n_inv,net,net_rate,err\n")
        for d in range(1, 19):
            for ci, clsn in enumerate(CLSN):
                a = A_det.get((d, ci))
                if a is None: continue
                r = rate_of(a, ci)
                fh.write(f"{d},{clsn},{r['nr']},{r['ni']},{r['net']},"
                         f"{'' if r['rate'] is None else round(r['rate'],6)},{'' if r['err'] is None else round(r['err'],6)}\n")
    with open(f"{WORK}/rates_perexp.csv", "w") as fh:
        fh.write("exp,filt,cls,n_real,n_inv,net,net_rate,err\n")
        for (exp, filt, ci) in sorted(A_exp.keys()):
            r = rate_of(A_exp[(exp, filt, ci)], ci)
            fh.write(f"{exp},{filt},{CLSN[ci]},{r['nr']},{r['ni']},{r['net']},"
                     f"{'' if r['rate'] is None else round(r['rate'],6)},{'' if r['err'] is None else round(r['err'],6)}\n")
    with open(f"{WORK}/size_distribution.csv", "w") as fh:
        fh.write("filtgroup,npix,cls,n_real,n_inv,net\n")
        for (fg, npix, ci), v in sorted(size_acc.items()):
            fh.write(f"{fg},{npix},{CLSN[ci]},{v[0]},{v[1]},{v[0]-v[1]}\n")
    with open(f"{WORK}/elong_distribution.csv", "w") as fh:
        fh.write("filtgroup,npix,elong_bin,n_real,n_inv,net\n")
        for (fg, npix, eb), v in sorted(elong_acc.items()):
            lab = f"{ELBIN[eb][0]}-{ELBIN[eb][1] if ELBIN[eb][1] < 1e8 else 'inf'}"
            fh.write(f"{fg},{npix},{lab},{v[0]},{v[1]},{v[0]-v[1]}\n")
    with open(f"{WORK}/orientation_distribution.csv", "w") as fh:
        fh.write("filtgroup,cls,pa_bin30,n_real,n_inv,net\n")
        for (fg, ci, ob), v in sorted(orient_acc.items()):
            fh.write(f"{fg},{CLSN[ci]},{ob*30}-{(ob+1)*30},{v[0]},{v[1]},{v[0]-v[1]}\n")
    with open(f"{WORK}/dq_summary.csv", "w") as fh:
        fh.write("sign,cls,n,jump_any,jump_peak,dnu_peak,persist_peak,outlier_peak\n")
        for (sgn, ci), v in sorted(dq_acc.items()):
            fh.write(f"{sgn},{CLSN[ci]},{v['n']},{v['jumpany']},{v['jumppeak']},{v['dnupeak']},{v['persist']},{v['outlier']}\n")
    with open(f"{WORK}/tallies.csv", "w") as fh:
        fh.write("filtgroup,r_single,i_single,r_ext,i_ext,r_lowpeak,i_lowpeak\n")
        for fg in sorted(tally):
            t = tally[fg]
            fh.write(f"{fg},{t['r_single']},{t['i_single']},{t['r_ext']},{t['i_ext']},{t['r_low']},{t['i_low']}\n")

    lines = []
    for h in headline:
        ub = " UPPER-BOUND(net-rate<=0; all TRACK/PAIR are upper bounds on CR rate per frozen rule)" if (h["rate"] is not None and h["rate"] <= 0) else " apparent-rate/upper-bound-on-CR"
        lines.append(f"{h['filt']} {h['cls']}: N={h['nr']} I={h['ni']} net={h['net']} "
                     f"rate={h['rate']:.5f}+-{h['err']:.5f} rawR={h['raw_r']:.5f} satR={h['sat_r']} satI={h['sat_i']}{ub}")
    txt = "\n".join(lines) + "\n\nTALLIES (raw, pre-exclusion)\n"
    for fg in sorted(tally):
        txt += f"{fg} {tally[fg]}\n"
    txt += "\nDQ (clean)\n"
    for (sgn, ci), v in sorted(dq_acc.items()):
        txt += f"{sgn} {CLSN[ci]} n={v['n']} jumpany={v['jumpany']} jumppeak={v['jumppeak']} dnu={v['dnupeak']} persist={v['persist']} outlier={v['outlier']}\n"
    with open(f"{WORK}/summary_numbers.txt", "w") as fh:
        fh.write(txt)
    print(txt, flush=True)
    with open(f"{WORK}/summary.json", "w") as fh:
        json.dump(dict(headline=headline), fh, indent=1, default=float)
    print("ANALYZE_DONE", flush=True)


if __name__ == "__main__":
    main()
