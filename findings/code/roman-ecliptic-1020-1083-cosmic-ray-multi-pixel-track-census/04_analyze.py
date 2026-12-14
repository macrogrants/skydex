#!/usr/bin/env python3
"""Static-exclusion unions per (cell,detector), clean clusters, rates/distributions.
RULES.md frozen: headline per (cell,class-of-exposure-time) ONLY; cells and
exposure-time classes are NEVER pooled anywhere in this script."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import glob, json
import numpy as np

WORK = "work/muse_ecliptictracks"
H = W = 4088
CLSN = ["PAIR", "TRACK", "COMPACT"]
ELBIN = [(0.0, 1.5), (1.5, 1.8), (1.8, 2.5), (2.5, 1e9)]
CELLS = ["A", "B", "C", "D", "E", "F"]
CELLMETA = {"A": ("G307", 1020, "f062"), "B": ("G307", 1020, "f213"),
            "C": ("G120", 1020, "f062"), "D": ("G120", 1020, "f213"),
            "E": ("G294", 1083, "f062"), "F": ("G294", 1083, "f158")}


def elbin_idx(e):
    for i, (a, b) in enumerate(ELBIN):
        if a <= e < b:
            return i
    return 3


def load_chunks():
    files = sorted(glob.glob(f"{WORK}/chunks/*.npz"))
    assert len(files) == 216, len(files)
    chunks = []
    for f in files:
        z = np.load(f)
        chunks.append({k: z[k] for k in z.files})
    return chunks


def build_unions(chunks):
    """Per (cell,det): hw_any, dnu>=3/4, cand_sign>=3/4; union per sign."""
    groups = {}
    for c in chunks:
        groups.setdefault((str(c["cell"]), int(c["det"])), []).append(c)
    unions = {}       # (cell,det,sign) -> bool map
    union_info = []
    for (cell, d), g in sorted(groups.items()):
        nexpp = len(g)
        assert nexpp == 4, (cell, d, nexpp)
        hw = np.zeros((H, W), bool)
        dnu_cnt = np.zeros((H, W), np.uint8)
        cand_cnt = {"r": np.zeros((H, W), np.uint8), "i": np.zeros((H, W), np.uint8)}
        for c in g:
            if len(c["hw_y"]):
                hw[c["hw_y"], c["hw_x"]] = True
            if len(c["dn_y"]):
                t = np.zeros((H, W), bool); t[c["dn_y"], c["dn_x"]] = True
                dnu_cnt += t.astype(np.uint8)
            for sgn in ("r", "i"):
                yy = c[sgn + "_cand_y"]; xx = c[sgn + "_cand_x"]
                if len(yy):
                    t = np.zeros((H, W), bool); t[yy, xx] = True
                    cand_cnt[sgn] += t.astype(np.uint8)
        dnu_static = dnu_cnt >= 3
        for sgn in ("r", "i"):
            persist = cand_cnt[sgn] >= 3
            u = hw | dnu_static | persist
            unions[(cell, d, sgn)] = u
            union_info.append((cell, "{}".format(d), sgn, int(u.sum()), int(hw.sum()),
                               int(dnu_static.sum()), int(persist.sum())))
        del hw, dnu_cnt, cand_cnt
    return unions, union_info


def rate_of(nr, ni, pr, pi):
    if pr <= 0 or pi <= 0:
        return dict(nr=int(nr), ni=int(ni), net=int(nr - ni), rate=None, err=None,
                    raw_r=None, raw_i=None, pixsec_r=float(pr), pixsec_i=float(pi))
    rr = nr / pr * 1e6; ri = ni / pi * 1e6
    err = float(np.sqrt(nr / pr ** 2 + ni / pi ** 2) * 1e6)
    return dict(nr=int(nr), ni=int(ni), net=int(nr - ni), rate=float(rr - ri), err=err,
                raw_r=float(rr), raw_i=float(ri), pixsec_r=float(pr), pixsec_i=float(pi))


def main():
    os.makedirs(WORK, exist_ok=True)
    chunks = load_chunks()
    unions, union_info = build_unions(chunks)

    # accumulators per cell x cls, per (cell,det) x cls, distributions per cell
    cell_acc = {cell: [dict(nr=0, ni=0, satr=0, sati=0, pixsec_r=0.0, pixsec_i=0.0) for _ in range(3)] for cell in CELLS}
    det_acc = {}
    size_acc = {}    # (cell,npix,ci,sgn) -> n
    elong_acc = {}   # (cell,npix,eb,sgn) -> n
    orient_acc = {}  # (cell,clsname,ob,sgn) -> n
    dq_acc = {}      # (cell,ci,sgn) -> dict
    tally = {cell: dict(r_single=0, i_single=0, r_ext=0, i_ext=0, r_low=0, i_low=0) for cell in CELLS}
    per_exp = {}     # (cell,exp,ci,sgn) -> n clean
    perdetexp = []

    for c in chunks:
        cell = str(c["cell"]); d = int(c["det"]); exp = str(c["exp"]); exptime = float(c["exptime"])
        valid = int(c["valid_count"])
        areas = {}
        counts = {}
        for sgn in ("r", "i"):
            u = unions[(cell, d, sgn)]
            area = valid - int(u.sum())
            areas[sgn] = area
            pixsec = area * exptime
            starts = c[sgn + "_pix_start"]; py = c[sgn + "_pix_y"]; px = c[sgn + "_pix_x"]
            ncol = len(c[sgn + "_y"])
            sat = c[sgn + "_sat"].astype(bool)
            keep = np.zeros(ncol, bool)
            if ncol:
                uf = u.ravel()
                idx = py.astype(np.int64) * W + px.astype(np.int64)
                hit = uf[idx].astype(np.int32)
                seg = np.add.reduceat(hit, starts[:-1])
                keep = (seg == 0) & (~sat)
            clsarr = c[sgn + "_cls"]; npixarr = c[sgn + "_npix"]
            el = c[sgn + "_elong"]; pa = c[sgn + "_pa"]
            counts[sgn] = {}
            for ci in range(3):
                m = keep & (clsarr == ci)
                n = int(m.sum())
                counts[sgn][ci] = n
                a = cell_acc[cell][ci]
                if sgn == "r":
                    a["nr"] += n; a["pixsec_r"] += pixsec
                else:
                    a["ni"] += n; a["pixsec_i"] += pixsec
                key = (cell, d, ci)
                da = det_acc.setdefault(key, dict(nr=0, ni=0, pixsec_r=0.0, pixsec_i=0.0))
                if sgn == "r":
                    da["nr"] += n; da["pixsec_r"] += pixsec
                else:
                    da["ni"] += n; da["pixsec_i"] += pixsec
                per_exp[(cell, exp, ci, sgn)] = per_exp.get((cell, exp, ci, sgn), 0) + n
                msat = sat & (clsarr == ci)
                if sgn == "r":
                    a["satr"] += int(msat.sum())
                else:
                    a["sati"] += int(msat.sum())
            # distributions + DQ (clean only)
            for j in range(ncol):
                if not keep[j]:
                    continue
                npix = int(npixarr[j]); ci = int(clsarr[j])
                size_acc[(cell, npix, ci, sgn)] = size_acc.get((cell, npix, ci, sgn), 0) + 1
                if npix >= 3:
                    eb = elbin_idx(float(el[j]))
                    elong_acc[(cell, npix, eb, sgn)] = elong_acc.get((cell, npix, eb, sgn), 0) + 1
                    if ci == 1:
                        ob = int(float(pa[j]) // 30) % 6
                        orient_acc[(cell, "TRACK", ob, sgn)] = orient_acc.get((cell, "TRACK", ob, sgn), 0) + 1
                if ci == 0:
                    ob = int(float(pa[j]) // 30) % 6
                    orient_acc[(cell, "PAIR", ob, sgn)] = orient_acc.get((cell, "PAIR", ob, sgn), 0) + 1
                dqv = dq_acc.setdefault((cell, ci, sgn),
                                        dict(n=0, jumpany=0, jumppeak=0, dnupeak=0, persist=0, outlier=0))
                dqv["n"] += 1
                dqv["jumpany"] += int(c[sgn + "_jumpany"][j])
                dqv["jumppeak"] += int(c[sgn + "_jumppeak"][j])
                dqv["dnupeak"] += int(c[sgn + "_dnupeak"][j])
                dqv["persist"] += int(c[sgn + "_persistpeak"][j])
                dqv["outlier"] += int(c[sgn + "_outlierpeak"][j])
        tally[cell]["r_single"] += int(c["r_tally_single"]); tally[cell]["i_single"] += int(c["i_tally_single"])
        tally[cell]["r_ext"] += int(c["r_tally_extended"]); tally[cell]["i_ext"] += int(c["i_tally_extended"])
        tally[cell]["r_low"] += int(c["r_tally_lowpeak"]); tally[cell]["i_low"] += int(c["i_tally_lowpeak"])
        perdetexp.append((cell, str(c["tclass"]), int(c["prog"]), str(c["filt"]), d, exp, exptime, valid,
                          areas["r"], areas["i"],
                          counts["r"][0], counts["r"][1], counts["r"][2],
                          counts["i"][0], counts["i"][1], counts["i"][2]))

    # --- static unions table
    with open(f"{WORK}/static_unions.csv", "w") as fh:
        fh.write("cell,det,sign,union_pix,hw_pix,dnu_static_pix,persist_pix\n")
        for row in union_info:
            fh.write(",".join(str(v) for v in row) + "\n")

    # --- per-detexp table
    with open(f"{WORK}/per_detexp.csv", "w") as fh:
        fh.write("cell,tclass,prog,filt,det,exp,exptime,valid,area_r,area_i,"
                 "r_pair,r_track,r_compact,i_pair,i_track,i_compact\n")
        for row in sorted(perdetexp):
            fh.write(",".join(str(v) for v in row) + "\n")

    # --- headline rates per (cell,cls) only; never pooled
    headline = []
    with open(f"{WORK}/rates_headline.csv", "w") as fh:
        fh.write("cell,tclass,prog,filt,cls,n_real,n_inv,net,net_rate,err,raw_real_rate,raw_inv_rate,sat_r,sat_i,upper_bound\n")
        for cell in CELLS:
            tclass, prog, filt = CELLMETA[cell]
            for ci, clsn in enumerate(CLSN):
                a = cell_acc[cell][ci]
                r = rate_of(a["nr"], a["ni"], a["pixsec_r"], a["pixsec_i"])
                ub = 1 if r["net"] <= 0 else 0
                h = dict(cell=cell, tclass=tclass, prog=prog, filt=filt, cls=clsn,
                         sat_r=a["satr"], sat_i=a["sati"], upper_bound=bool(ub), **r)
                headline.append(h)
                fh.write(f"{cell},{tclass},{prog},{filt},{clsn},{r['nr']},{r['ni']},{r['net']},"
                         f"{'' if r['rate'] is None else round(r['rate'], 6)},"
                         f"{'' if r['err'] is None else round(r['err'], 6)},"
                         f"{'' if r['raw_r'] is None else round(r['raw_r'], 6)},"
                         f"{'' if r['raw_i'] is None else round(r['raw_i'], 6)},"
                         f"{a['satr']},{a['sati']},{ub}\n")

    # --- per (cell,detector,cls) rates; no pooling across cells/detectors
    with open(f"{WORK}/rates_perdetector.csv", "w") as fh:
        fh.write("cell,tclass,prog,filt,det,cls,n_real,n_inv,net,net_rate,err\n")
        for cell in CELLS:
            tclass, prog, filt = CELLMETA[cell]
            for d in (1, 3, 5, 7, 9, 11, 13, 15, 17):
                for ci, clsn in enumerate(CLSN):
                    a = det_acc.get((cell, d, ci))
                    if a is None:
                        continue
                    r = rate_of(a["nr"], a["ni"], a["pixsec_r"], a["pixsec_i"])
                    fh.write(f"{cell},{tclass},{prog},{filt},{d},{clsn},{r['nr']},{r['ni']},{r['net']},"
                             f"{'' if r['rate'] is None else round(r['rate'], 6)},"
                             f"{'' if r['err'] is None else round(r['err'], 6)}\n")

    # --- per-exposure clean counts per cell
    with open(f"{WORK}/per_exposure_counts.csv", "w") as fh:
        fh.write("cell,tclass,exp,cls,n_real,n_inv,net\n")
        exps_by_cell = {}
        for c in chunks:
            exps_by_cell.setdefault(str(c["cell"]), set()).add(str(c["exp"]))
        for cell in CELLS:
            for exp in sorted(exps_by_cell[cell]):
                for ci, clsn in enumerate(CLSN):
                    nr = per_exp.get((cell, exp, ci, "r"), 0); ni = per_exp.get((cell, exp, ci, "i"), 0)
                    fh.write(f"{cell},{CELLMETA[cell][0]},{exp},{clsn},{nr},{ni},{nr-ni}\n")

    # --- distributions per cell
    with open(f"{WORK}/size_distribution.csv", "w") as fh:
        fh.write("cell,tclass,prog,filt,npix,cls,n_real,n_inv,net\n")
        for cell in CELLS:
            tclass, prog, filt = CELLMETA[cell]
            for npix in range(2, 7):
                for ci, clsn in enumerate(CLSN):
                    nr = size_acc.get((cell, npix, ci, "r"), 0); ni = size_acc.get((cell, npix, ci, "i"), 0)
                    if nr or ni:
                        fh.write(f"{cell},{tclass},{prog},{filt},{npix},{clsn},{nr},{ni},{nr-ni}\n")
    with open(f"{WORK}/elongation_distribution.csv", "w") as fh:
        fh.write("cell,tclass,prog,filt,npix,elong_bin,n_real,n_inv,net\n")
        for cell in CELLS:
            tclass, prog, filt = CELLMETA[cell]
            for npix in range(3, 7):
                for eb, (a, b) in enumerate(ELBIN):
                    nr = elong_acc.get((cell, npix, eb, "r"), 0); ni = elong_acc.get((cell, npix, eb, "i"), 0)
                    if nr or ni:
                        lab = f"{a}-{b if b < 1e8 else 'inf'}"
                        fh.write(f"{cell},{tclass},{prog},{filt},{npix},{lab},{nr},{ni},{nr-ni}\n")
    with open(f"{WORK}/orientation_distribution.csv", "w") as fh:
        fh.write("cell,tclass,prog,filt,cls,pa_bin30,n_real,n_inv,net\n")
        for cell in CELLS:
            tclass, prog, filt = CELLMETA[cell]
            for clsn in ("TRACK", "PAIR"):
                for ob in range(6):
                    nr = orient_acc.get((cell, clsn, ob, "r"), 0); ni = orient_acc.get((cell, clsn, ob, "i"), 0)
                    fh.write(f"{cell},{tclass},{prog},{filt},{clsn},{ob*30}-{(ob+1)*30},{nr},{ni},{nr-ni}\n")
    with open(f"{WORK}/dq_summary.csv", "w") as fh:
        fh.write("cell,tclass,prog,filt,cls,sign,n,jump_any,jump_peak,dnu_peak,persist_peak,outlier_peak\n")
        for cell in CELLS:
            tclass, prog, filt = CELLMETA[cell]
            for ci, clsn in enumerate(CLSN):
                for sgn in ("r", "i"):
                    v = dq_acc.get((cell, ci, sgn))
                    if v is None:
                        fh.write(f"{cell},{tclass},{prog},{filt},{clsn},{sgn},0,0,0,0,0,0\n")
                    else:
                        fh.write(f"{cell},{tclass},{prog},{filt},{clsn},{sgn},{v['n']},{v['jumpany']},{v['jumppeak']},"
                                 f"{v['dnupeak']},{v['persist']},{v['outlier']}\n")
    with open(f"{WORK}/tallies.csv", "w") as fh:
        fh.write("cell,tclass,prog,filt,r_single,i_single,r_extended,i_extended,r_lowpeak,i_lowpeak\n")
        for cell in CELLS:
            tclass, prog, filt = CELLMETA[cell]
            t = tally[cell]
            fh.write(f"{cell},{tclass},{prog},{filt},{t['r_single']},{t['i_single']},{t['r_ext']},{t['i_ext']},{t['r_low']},{t['i_low']}\n")

    # --- summary text + json
    lines = []
    for h in headline:
        ub = " UPPER-BOUND(net<=0)" if h["net"] <= 0 else ""
        lines.append(f"cell {h['cell']} {h['tclass']} p{h['prog']} {h['filt']} {h['cls']} "
                     f"N={h['nr']} I={h['ni']} net={h['net']} rate={h['rate']:.6f}+-{h['err']:.6f} "
                     f"satR={h['sat_r']} satI={h['sat_i']}{ub}")
    txt = "\n".join(lines) + "\n\nTALLIES\n"
    for cell in CELLS:
        txt += f"cell {cell} {tally[cell]}\n"
    txt += "\nDQ clean (real)\n"
    for cell in CELLS:
        for ci, clsn in enumerate(CLSN):
            v = dq_acc.get((cell, ci, "r"))
            if v:
                txt += (f"cell {cell} {clsn} n={v['n']} jumpany={v['jumpany']} jumppeak={v['jumppeak']} "
                        f"dnu={v['dnupeak']} persist={v['persist']} outlier={v['outlier']}\n")
    with open(f"{WORK}/summary_numbers.txt", "w") as fh:
        fh.write(txt)
    print(txt, flush=True)
    with open(f"{WORK}/summary.json", "w") as fh:
        json.dump(dict(headline=headline, tally=tally), fh, indent=1, default=float)
    print("ANALYZE_DONE", flush=True)


if __name__ == "__main__":
    main()
