#!/usr/bin/env python
"""Step 10: measurements for the periodic lists (PR = replicated on both dates, PS = single date).

For every star: period from each date separately (least-squares sinusoid; error from the delta chi2 = 1
width, chi2 scaled to a reduced chi2 of 1), the weighted mean of the two dates, the coherent two-date
solution with its alias ambiguity (the dates are 33 days apart), semi-amplitude per date, harmonic content,
test of the doubled period, a shape class, proper-motion membership, colours, catalogue flags from the
star table.  Writes one figure per star.

Outputs (work/m13/results/): periodic_catalogue.csv, periodic_for_pixel_vet.csv, candidates_positions.csv
         (work/m13/cand/): P_{gid}.png
"""
import os, sys, json, argparse
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import *
import perlib as P

RES = os.path.join(WORK, "results"); CAND = os.path.join(WORK, "cand")
SPAN = {0: 17.53 / 24, 1: 16.68 / 24}


def measure(entries, f0):
    """entries: list of (det, date, sid) (one or two dates).  Returns dict of measurements and the light curves."""
    out = {}; lcs = {}
    for det, date, sid in entries:
        L = P.load_lc(det, date, sid)
        if L is None: continue
        t, y = P.clip(L[0], L[1])
        if len(t) < 100: continue
        lcs[date] = (t, y)
        s = P.single_date(t - t.mean(), y, f0, SPAN[date])
        out.update({f"f_d{date}": s["f"], f"e_f_d{date}": s["e_f"], f"amp_d{date}": s["amp"], f"e_amp_d{date}": s["e_amp"], f"rms_d{date}": s["rms"],
                    f"dchi2_d{date}": s["dchi2"], f"n_d{date}": s["n"]})
    if not lcs: return None, None
    ds = sorted(lcs)
    if len(ds) == 2 and all(np.isfinite(out.get(f"e_f_d{d}", np.nan)) and out[f"e_f_d{d}"] > 0 for d in ds):
        w0, w1 = 1 / out["e_f_d0"] ** 2, 1 / out["e_f_d1"] ** 2
        fw = (out["f_d0"] * w0 + out["f_d1"] * w1) / (w0 + w1); ew = (w0 + w1) ** -0.5
        out["f_diff_sig"] = (out["f_d0"] - out["f_d1"]) / np.hypot(out["e_f_d0"], out["e_f_d1"])
        # if the two dates disagree by more than their formal errors, inflate the error of the mean accordingly
        ew = ew * max(1.0, abs(out["f_diff_sig"]))
        out["f"] = fw; out["e_f"] = ew; out["f_source"] = "weighted mean of two dates"
        j = P.joint(lcs[0][0], lcs[0][1], lcs[1][0], lcs[1][1], fw, ew)
        out.update(f_joint=j["f"], e_f_joint=j["e_f"], joint_next_alias_dchi2=j["next_alias_dchi2"], joint_alias_spacing=j["alias_spacing"])
        t = np.r_[lcs[0][0], lcs[1][0]]; y = np.r_[lcs[0][1], lcs[1][1]]; bl = np.r_[np.zeros(len(lcs[0][0]), int), np.ones(len(lcs[1][0]), int)]
        sh = P.shape(t - t.mean(), y, j["f"], bl)
    else:
        d = ds[0] if len(ds) == 1 else (0 if out.get("dchi2_d0", 0) > out.get("dchi2_d1", 0) else 1)
        out["f"] = out[f"f_d{d}"]; out["e_f"] = out[f"e_f_d{d}"]; out["f_source"] = f"date {d} only"
        t, y = lcs[d]; sh = P.shape(t - t.mean(), y, out["f"])
    out.update(sh)
    out["P_h"] = 24.0 / out["f"]; out["e_P_h"] = 24.0 / out["f"] ** 2 * out["e_f"]
    out["P_min"] = out["P_h"] * 60; out["e_P_min"] = out["e_P_h"] * 60
    out["two_p"] = bool(sh["dchi2_halfF"] > 30)
    out["shape_class"] = P.classify(out["P_h"], sh, out["two_p"])
    out["ptp_mmag"] = 1085.7 * sh["ptp"]
    return out, lcs


def figure(name, row, lcs, path):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    ds = sorted(lcs); f = row["f"]
    fig, axs = plt.subplots(len(ds), 3, figsize=(15, 3.6 * len(ds)), squeeze=False)
    for k, d in enumerate(ds):
        t, y = lcs[d]; th = (t - t.min()) * 24
        ax = axs[k, 0]; ax.plot(th, y * 100, ".", ms=2.5, color="0.3"); ax.set_xlabel("hours"); ax.set_ylabel("flux change (% of star)")
        ax.set_title(f"{name}  date {d}  ({'2026-10-02' if d == 0 else '2026-11-04/05'})", fontsize=9)
        ax = axs[k, 1]
        fs = np.arange(2, min(420, max(60, 4 * f)), 0.25 / SPAN[d]); tt = t - t.mean(); yy = y - y.mean(); v = (yy ** 2).sum()
        pw = np.array([v - P.chi2_at(tt, yy, x)[0] for x in fs]) / (v / len(yy))
        ax.plot(fs, pw, "-", lw=0.6, color="C0"); ax.axvline(f, color="C3", lw=0.5, ls=":"); ax.set_xlabel("frequency (cycles/day)"); ax.set_ylabel("delta chi2 of sinusoid")
        ff = row.get(f"f_d{d}", f)
        ax.set_title(f"date {d}: {ff:.3f} +- {row.get(f'e_f_d{d}', np.nan):.3f} c/d, semi-amp {100 * row.get(f'amp_d{d}', np.nan):.2f}%", fontsize=9)
        ax = axs[k, 2]
        pf = f / 2 if row.get("two_p") else f
        ph = (tt * pf) % 1.0
        ax.plot(np.r_[ph, ph + 1], np.r_[y, y] * 100, ".", ms=2.5, color="0.3")
        nb = 25; bi = np.floor(ph * nb).astype(int); bm = np.array([np.median(y[bi == b]) if (bi == b).sum() > 3 else np.nan for b in range(nb)])
        ax.plot(np.r_[(np.arange(nb) + 0.5) / nb, (np.arange(nb) + 0.5) / nb + 1], np.r_[bm, bm] * 100, "-", color="C3", lw=1.2)
        ax.set_xlabel("phase"); ax.set_title(f"folded at {24 * 60 / pf:.3f} min" + (" (2 x periodogram period)" if row.get("two_p") else ""), fontsize=9)
    fig.tight_layout(); fig.savefig(path, dpi=70); plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--nofig", action="store_true"); a = ap.parse_args()
    os.makedirs(CAND, exist_ok=True)
    st = pd.read_parquet(os.path.join(RES, "startable.parquet"))
    key = {(r.det, r.date, r.sid): i for i, r in enumerate(st[["det", "date", "sid"]].itertuples(index=False))}
    pr = pd.read_csv(os.path.join(RES, "var_PR.csv")); ps = pd.read_csv(os.path.join(RES, "var_PS.csv"))
    objs = {}
    for r in pr.itertuples():
        objs[int(r.gid)] = dict(gid=int(r.gid), lists="PR", entries=[(r.det, 0, int(r.sid)), (r.det_b, 1, int(r.sid_b))], f0=0.5 * (r.f_d0 + r.f_d1), p_d0=r.p_d0, p_d1=r.p_d1)
    for r in ps.itertuples():
        g = int(r.gid)
        if g in objs:
            objs[g]["lists"] = "PR+PS"; continue
        ent = [(r.det, int(r.date), int(r.sid))]
        if isinstance(r.det_other, str) and r.det_other and r.qual_other == True: ent.append((r.det_other, 1 - int(r.date), int(r.sid_other)))
        objs[g] = dict(gid=g, lists="PS", entries=sorted(ent, key=lambda e: e[1]), f0=float(r.ls_f1), **{f"p_d{int(r.date)}": float(r.ls_p1)})
    pv_path = os.path.join(RES, "var_PSV.csv")          # amendment A1 by-catch (strong peaks inside vetoed frequency bins)
    if os.path.exists(pv_path):
        for r in pd.read_csv(pv_path).itertuples():
            g = int(r.gid)
            if g in objs:
                if "PSV" not in objs[g]["lists"]: objs[g]["lists"] += "+PSV"
                continue
            ent = [(r.det, int(r.date), int(r.sid))]
            if isinstance(r.det_other, str) and r.det_other and r.qual_other == True: ent.append((r.det_other, 1 - int(r.date), int(r.sid_other)))
            objs[g] = dict(gid=g, lists="PSV", entries=sorted(ent, key=lambda e: e[1]), f0=float(r.ls_f1), **{f"p_d{int(r.date)}": float(r.ls_p1)})
    rows = []
    for g, o in sorted(objs.items()):
        m, lcs = measure(o["entries"], o["f0"])
        if m is None: continue
        e0 = o["entries"][0]; s = st.iloc[key[e0]]
        row = dict(name=f"M13-R{g:06d}", gid=g, lists=o["lists"], ra=float(s.ra), dec=float(s.dec), mag_f146=float(s.mag), r_arcmin=float(s.r_arcmin),
                   p_d0=o.get("p_d0", np.nan), p_d1=o.get("p_d1", np.nan))
        for (det, date, sid) in o["entries"]:
            ss = st.iloc[key[(det, date, sid)]]
            row.update({f"det_d{date}": det, f"sid_d{date}": sid, f"sig_eff_d{date}": float(ss.sig_eff), f"dil_d{date}": float(ss.dil), f"nn_arcsec_d{date}": float(ss.nn),
                        f"pri_d{date}": int(ss.pri), f"searched_d{date}": bool(ss.qual)})
        row.update(m)
        row.update(pm_member=s.pm_member, gaia_source_id=int(s.gaia_source_id), gaia_G=float(s.gaia_phot_g_mean_mag), gaia_bp_rp=float(s.gaia_bp_rp), pm_chi=float(s.pm_chi),
                   gaia_var_flag=s.gaia_phot_variable_flag)
        for c in st.columns:
            if c.startswith("m_f"): row[c] = float(s[c])
        kk = []
        for (det, date, sid) in o["entries"]:
            ss = st.iloc[key[(det, date, sid)]]
            kk += [f"{c[2:]}:{ss[c]}" for c in ("k_Clement", "k_VSX", "k_GaiaDR3", "k_SIMBAD", "k_ATNF") if isinstance(ss[c], str) and ss[c]]
        row["known_1arcsec"] = ";".join(sorted(set(kk)))
        rows.append(row)
        if not a.nofig:
            try: figure(row["name"], row, lcs, os.path.join(CAND, f"P_{g:06d}.png"))
            except Exception as ex: print("figure failed", g, repr(ex))
    cat = pd.DataFrame(rows)
    cat.to_csv(os.path.join(RES, "periodic_catalogue.csv"), index=False)
    print(f"periodic catalogue: {len(cat)} stars; lists {cat.lists.value_counts().to_dict()}; with a known variable within 1 arcsec: {int((cat.known_1arcsec != '').sum())}")
    pv = []
    for r in cat.itertuples():
        for d in (0, 1):
            det = getattr(r, f"det_d{d}", None)
            if isinstance(det, str): pv.append(dict(det=det, date=d, sid=int(getattr(r, f"sid_d{d}")), freq_cpd=r.f, name=r.name, known=r.known_1arcsec))
    pd.DataFrame(pv).to_csv(os.path.join(RES, "periodic_for_pixel_vet.csv"), index=False)
    cat[["name", "ra", "dec"]].to_csv(os.path.join(RES, "candidates_positions.csv"), index=False)
    pd.set_option("display.width", 250)
    print(cat[["name", "lists", "ra", "dec", "mag_f146", "r_arcmin", "P_min", "e_P_min", "ptp_mmag", "shape_class", "pm_member", "known_1arcsec"]].to_string())
