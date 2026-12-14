import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[v] = "1"
import warnings
warnings.filterwarnings("ignore")
import sys, json, csv
sys.path.insert(0, "code/muse_1026crosstalk")
import numpy as np
import xtlib

FLIP = {"ALT-A": "ALT-B", "ALT-B": "ALT-A", "SAME": "MIRR", "MIRR": "SAME"}
W = "work/muse_1026crosstalk/"
EXP = xtlib.EXPS[0]


def coef(agg):
    a = np.asarray(agg, dtype=float)
    while a.ndim > 1:
        a = a.sum(axis=0)
    C, sig, nu, nt = xtlib.coef_from_agg(a)
    return float(C), float(sig), float(nu), float(nt)


def load_intra():
    tot = None; meta = []
    for det in range(1, 19):
        z = np.load(W + "chunks/passA_%s_wfi%02d.npz" % (EXP, det))
        a = z["agg"]
        tot = a.copy() if tot is None else tot + a
        meta.append(dict(exp=EXP, det=det, n_agg=int(z["n_agg"]), n_sat=int(z["n_sat_total"]),
                         med_err=float(z["med_err"]), med_a=float(z["med_a"])))
    return tot, meta


def load_inter():
    z = np.load(W + "chunks/inter_%s.npz" % EXP)
    return z["agg"]  # (18,18,4,3,2,NSTAT)


def scons_intra(agg_tot, fi, fam, parity=None):
    flip_fi = xtlib.FAMS_INTRA.index(FLIP[fam])
    if parity is None:
        C, sig, nu, nt = coef(agg_tot[:, :, fi, 0, :, :].sum(axis=(0, 1)))
        ctrls = [coef(agg_tot[:, :, fi, ci, :, :].sum(axis=(0, 1)))[0] for ci in range(1, 5)]
        Cf = coef(agg_tot[:, :, flip_fi, 0, :, :].sum(axis=(0, 1)))[0]
    else:
        C, sig, nu, nt = coef(agg_tot[:, :, fi, 0, parity, :].sum(axis=(0, 1)))
        ctrls = [coef(agg_tot[:, :, fi, ci, parity, :].sum(axis=(0, 1)))[0] for ci in range(1, 5)]
        Cf = coef(agg_tot[:, :, flip_fi, 0, parity, :].sum(axis=(0, 1)))[0]
    rms = float(np.sqrt(np.mean(np.array(ctrls) ** 2))) if ctrls else np.nan
    return C, sig, max(sig, rms, abs(Cf) / 2.0), rms, Cf, ctrls, nu, nt


def scons_inter(agg, fi, parity=None):
    if parity is None:
        C, sig, nu, nt = coef(agg[:, :, fi, 0, :, :].sum(axis=(0, 1)))
        ctrls = [coef(agg[:, :, fi, ci, :, :].sum(axis=(0, 1)))[0] for ci in range(1, 3)]
    else:
        C, sig, nu, nt = coef(agg[:, :, fi, 0, parity, :].sum(axis=(0, 1)))
        ctrls = [coef(agg[:, :, fi, ci, parity, :].sum(axis=(0, 1)))[0] for ci in range(1, 3)]
    rms = float(np.sqrt(np.mean(np.array(ctrls) ** 2))) if ctrls else np.nan
    return C, sig, max(sig, rms), rms, ctrls, nu, nt


def parity_ok(C, per_par):
    ok = True
    for (Cp, sp) in per_par:
        if not (np.sign(Cp) == np.sign(C) and abs(Cp) >= 2 * sp):
            ok = False
    return ok


def main():
    os.makedirs(W, exist_ok=True)
    agg_intra, meta = load_intra()
    agg_inter = load_inter()

    intra_pooled = {}
    for fi, fam in enumerate(xtlib.FAMS_INTRA):
        C, sig, sc, rms, Cf, ctrls, nu, nt = scons_intra(agg_intra, fi, fam)
        per_par = []
        par_strs = []
        for p in (0, 1):
            Cp, sigp, scp, rmsp, Cfp, ctrlsp, nup, ntp = scons_intra(agg_intra, fi, fam, parity=p)
            per_par.append((Cp, scp)); par_strs.append("par%d C=%.3e+/-%.3e(cons)" % (p, Cp, scp))
        ok = parity_ok(C, per_par)
        det = bool(abs(C) >= 4 * sc and abs(C) >= 4 * sig and ok)
        intra_pooled[fam] = dict(C=C, sigma_formal=sig, sigma_cons=sc, rms_ctrl=rms, C_flip=Cf,
                                 ctrls=ctrls, n_use=nu, n_tot=nt, detected=det, limit2=2 * sc,
                                 par_vals=par_strs, parity_ok=ok)
    inter_pooled = {}
    for fi, fam in enumerate(xtlib.FAMS_INTER):
        C, sig, sc, rms, ctrls, nu, nt = scons_inter(agg_inter, fi)
        per_par = []; par_strs = []
        for p in (0, 1):
            Cp, sigp, scp, rmsp, ctrlsp, nup, ntp = scons_inter(agg_inter, fi, parity=p)
            per_par.append((Cp, scp)); par_strs.append("par%d C=%.3e+/-%.3e(cons)" % (p, Cp, scp))
        ok = parity_ok(C, per_par)
        det = bool(abs(C) >= 4 * sc and abs(C) >= 4 * sig and ok)
        inter_pooled[fam] = dict(C=C, sigma_formal=sig, sigma_cons=sc, rms_ctrl=rms, C_flip=np.nan,
                                 ctrls=ctrls, n_use=nu, n_tot=nt, detected=det, limit2=2 * sc,
                                 par_vals=par_strs, parity_ok=ok)

    intra_pairs = []
    for fi, fam in enumerate(xtlib.FAMS_INTRA):
        flip_fi = xtlib.FAMS_INTRA.index(FLIP[fam])
        for c in range(32):
            for ch in range(32):
                if c == ch:
                    continue
                def get(ci, p=None, fi=fi, c=c, ch=ch):
                    if p is None:
                        s = agg_intra[c, ch, fi, ci, :, :].sum(axis=0)
                    else:
                        s = agg_intra[c, ch, fi, ci, p, :]
                    return coef(s)
                C, sig, nu, nt = get(0)
                ctrls = [get(ci)[0] for ci in range(1, 5)]
                rms = float(np.sqrt(np.mean(np.array(ctrls) ** 2)))
                Cf = coef(agg_intra[c, ch, flip_fi, 0, :, :].sum(axis=0))[0]
                sc = max(sig, rms, abs(Cf) / 2.0)
                per_par = []; cpar = []
                for p in (0, 1):
                    Cp, sigp, _, _ = get(0, p)
                    cpar.append(Cp)
                    ctrlep = [get(ci, p)[0] for ci in range(1, 5)]
                    rmsp = float(np.sqrt(np.mean(np.array(ctrlep) ** 2)))
                    Cfp = coef(agg_intra[c, ch, flip_fi, 0, p, :])[0]
                    per_par.append((Cp, max(sigp, rmsp, abs(Cfp) / 2.0)))
                ok = parity_ok(C, per_par)
                intra_pairs.append(dict(kind="intra", fam=fam, c=c, ch=ch, C=C, sigma_formal=sig,
                                        sigma_cons=sc, n_use=nu, n_tot=nt, C_par0=cpar[0], C_par1=cpar[1],
                                        detected=bool(abs(C) >= 4 * sc and abs(C) >= 4 * sig and ok)))

    inter_pairs = []
    for fi, fam in enumerate(xtlib.FAMS_INTER):
        for da in range(18):
            for dv in range(18):
                if da == dv:
                    continue
                C, sig, nu, nt = coef(agg_inter[da, dv, fi, 0, :, :].sum(axis=0))
                ctrls = [coef(agg_inter[da, dv, fi, ci, :, :].sum(axis=0))[0] for ci in range(1, 3)]
                rms = float(np.sqrt(np.mean(np.array(ctrls) ** 2)))
                sc = max(sig, rms)
                per_par = []; cpar = []
                for p in (0, 1):
                    Cp, sigp, _, _ = coef(agg_inter[da, dv, fi, 0, p, :])
                    cpar.append(Cp)
                    ctrlep = [coef(agg_inter[da, dv, fi, ci, p, :])[0] for ci in range(1, 3)]
                    per_par.append((Cp, max(sigp, float(np.sqrt(np.mean(np.array(ctrlep) ** 2))))))
                ok = parity_ok(C, per_par)
                inter_pairs.append(dict(kind="inter", fam=fam, Da=da + 1, Dv=dv + 1, C=C, sigma_formal=sig,
                                        sigma_cons=sc, n_use=nu, n_tot=nt, C_par0=cpar[0], C_par1=cpar[1],
                                        detected=bool(abs(C) >= 4 * sc and abs(C) >= 4 * sig and ok)))

    per_det_rows = []
    for det in range(1, 19):
        z = np.load(W + "chunks/passA_%s_wfi%02d.npz" % (EXP, det))
        a = z["agg"]
        for fi, fam in enumerate(xtlib.FAMS_INTRA):
            C, sig, nu, nt = coef(a[:, :, fi, 0, :, :].sum(axis=(0, 1)))
            per_det_rows.append(dict(exp=EXP, det=det, fam=fam, C=C, sigma_formal=sig, n_use=nu, n_tot=nt,
                                     n_agg=int(z["n_agg"]), med_err=float(z["med_err"]), med_a=float(z["med_a"])))
    parity_rows = []
    for fi, fam in enumerate(xtlib.FAMS_INTRA):
        row = dict(fam=fam)
        for p in (0, 1):
            C, sig, nu, nt = coef(agg_intra[:, :, fi, 0, p, :].sum(axis=(0, 1)))
            row["C_par%d" % p] = C; row["sig_par%d" % p] = sig; row["n_par%d" % p] = nu
        parity_rows.append(row)

    def write_csv(path, rows):
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader(); w.writerows(rows)

    write_csv(W + "intra_output_pairs.csv", intra_pairs)
    write_csv(W + "inter_detector_pairs.csv", inter_pairs)
    write_csv(W + "per_detector_intra.csv", per_det_rows)
    write_csv(W + "aggressor_meta.csv", meta)
    write_csv(W + "parity_split.csv", parity_rows)

    pooled_rows = []
    for fam, r in intra_pooled.items():
        pooled_rows.append(dict(kind="intra", fam=fam, C=r["C"], sigma_formal=r["sigma_formal"], sigma_cons=r["sigma_cons"],
                                rms_ctrl=r["rms_ctrl"], C_flip=r["C_flip"], n_use=r["n_use"], n_tot=r["n_tot"],
                                detected=r["detected"], limit2=r["limit2"],
                                par0=r["par_vals"][0], par1=r["par_vals"][1],
                                ctrls=";".join("%.3e" % x for x in r["ctrls"])))
    for fam, r in inter_pooled.items():
        pooled_rows.append(dict(kind="inter", fam=fam, C=r["C"], sigma_formal=r["sigma_formal"], sigma_cons=r["sigma_cons"],
                                rms_ctrl=r["rms_ctrl"], C_flip=np.nan, n_use=r["n_use"], n_tot=r["n_tot"],
                                detected=r["detected"], limit2=r["limit2"],
                                par0=r["par_vals"][0], par1=r["par_vals"][1],
                                ctrls=";".join("%.3e" % x for x in r["ctrls"])))
    write_csv(W + "summary_pooled.csv", pooled_rows)

    det_intra = [r for r in intra_pairs if r["detected"]]
    det_inter = [r for r in inter_pairs if r["detected"]]
    headline = dict(
        n_agg_total=int(sum(m["n_agg"] for m in meta)),
        n_sat_total=int(sum(m["n_sat"] for m in meta)),
        med_err_med=float(np.median([m["med_err"] for m in meta])),
        med_a_med=float(np.median([m["med_a"] for m in meta])),
        intra_pooled=intra_pooled, inter_pooled=inter_pooled,
        n_detected_intra_pairs=len(det_intra), n_detected_inter_pairs=len(det_inter),
        detected_intra_pairs=det_intra[:50], detected_inter_pairs=det_inter[:50],
        parity_split=parity_rows,
    )
    with open(W + "headline.json", "w") as f:
        json.dump(headline, f, indent=1, default=float)
    for r in pooled_rows:
        print("%s %s C=%.3e sigf=%.3e sigcons=%.3e n=%g/%g det=%s lim2=%.3e ctrls=%s par0=%s par1=%s"
              % (r["kind"], r["fam"], r["C"], r["sigma_formal"], r["sigma_cons"], r["n_use"], r["n_tot"],
                 r["detected"], r["limit2"], r["ctrls"], r["par0"], r["par1"]), flush=True)
    print("n_agg_total", headline["n_agg_total"], "n_sat_total", headline["n_sat_total"],
          "med_err", headline["med_err_med"], "med_a", headline["med_a_med"], flush=True)
    print("detected intra pairs", len(det_intra), "inter pairs", len(det_inter), flush=True)
    print("ANALYZE DONE", flush=True)


if __name__ == "__main__":
    main()
