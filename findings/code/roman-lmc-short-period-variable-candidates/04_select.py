#!/usr/bin/env python
"""Step 4: thresholds from controls, cut-flow (real / shuffled / block-shuffled), artefact-frequency list,
neighbour (copy) test, detector-position test, date-A confirmation with mismatched-pair control, agreement
with the earlier agent's by-catch periods, and injection efficiency.  Rules: code/lmcvar/CUTS.md.

Outputs in work/lmcvar/sel/: thresholds.json, cutflow.csv, spikes.csv, cand_periodic.parquet (all stars passing
P1-P5, with flags for P6/P7/date A/by-catch), dateA_summary.csv, bycatch_agreement.csv, inj_sin.parquet,
inj_ecl.parquet, eff_*.csv, cand_dips.parquet
"""
import os, sys, glob, json
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V

S1 = os.path.join(V.W, "s1"); SEL = os.path.join(V.W, "sel"); os.makedirs(SEL, exist_ok=True)
CON_MIN, SPLIT_R, SPLIT_DPH = 4.0, (0.5, 2.0), 0.15
pd.set_option("display.width", 250)


def load_stars(date, cols=None):
    out = []
    for det in V.DETS:
        p = os.path.join(S1, f"{det}_d{date}_stars.parquet")
        if os.path.exists(p): out.append(pd.read_parquet(p, columns=cols))
    return pd.concat(out, ignore_index=True)


def meta(det, date):
    return np.load(os.path.join(S1, f"{det}_d{date}_meta.npz"))


def unit(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]


def chord(arcsec): return 2 * np.sin(np.radians(arcsec / 3600) / 2)


def cuts(df, tag, Z0, T, fd, fnyq, spikes, binw, f0):
    """Boolean columns of cuts P2-P5 for statistic prefix `tag` ('' real, 'sh_', 'bs_')."""
    f = df[tag + "f"].values
    c = pd.DataFrame(index=df.index)
    c["Z"] = df[tag + "Z"].values >= Z0
    c["peak"] = df[tag + "edge"].values == 0
    c["contrast"] = df[tag + "con"].values >= CON_MIN
    k = np.arange(1, 7)[None]; fk = k * fd; fk = np.where(fk > fnyq, 2 * fnyq - fk, fk)
    dith = (np.abs(f[:, None] - fk) <= 1.5 / T).any(1)
    b = np.floor((f - f0) / binw).astype(int)
    c["notdither"] = ~dith
    # amendment A4: the empirical artefact-bin exclusion applies above the 12-step dither frequency only;
    # below it the flagged bins show no excess of detections and are kept (flag column `spikebin`)
    c["notspike"] = ~(np.isin(b, spikes) & (f > 38.0))            # A6: was f > fd - 1.5/T
    # amendment A4: no stronger peak at P > 8.5 h (otherwise the star is a slower variable, listed separately)
    c["global"] = ~((df[tag + "f_all"].values < f0) & (df[tag + "p_all"].values > df[tag + "p"].values))
    c["split"] = (df[tag + "split_ratio"].values >= SPLIT_R[0]) & (df[tag + "split_ratio"].values <= SPLIT_R[1]) & (df[tag + "split_dph"].values < SPLIT_DPH)
    return c


def flow(c):
    m = np.ones(len(c), bool); out = []
    for k in c.columns:
        m &= c[k].values; out.append(int(m.sum()))
    return out, m


if __name__ == "__main__":
    st = load_stars(1); S = st[st.searched].reset_index(drop=True)
    m0 = meta("wfi01", 1); T = float(m0["T"]); fd = float(m0["fd"]); fnyq = 0.5 / float(m0["dt"]); npar = int(m0["npar"])
    print(f"date B: {len(st)} reference stars, {len(S)} searched; T = {T * 24:.2f} h, nuisance parameters {npar}, f_dither = {fd:.2f} c/d")
    band = m0["band"]; fgrid = m0["f"]; ret = m0["ret"]
    inb = (fgrid >= 1 / V.PMAX_D) & (fgrid <= 1 / V.PMIN_D)
    blind = fgrid[inb & ~band]
    print(f"blind frequencies (nuisance model absorbs > 50%): {len(blind)} of {int(inb.sum())} grid points: {np.round(blind, 1).tolist()}")
    # ---- Z0 from controls
    # amendment A3: Z0 from the time-shuffled control alone (<= 10 over all searched stars)
    Z0 = None
    for z in np.arange(10, 80.01, 0.5):
        if int((S.sh_Z >= z).sum()) <= 10: Z0 = float(z); break
    nsh_all = int((S.sh_Z >= Z0).sum()); nbs = int(((S.bs_Z >= Z0) & (S.Z < Z0)).sum())
    print(f"Z0 = {Z0}: shuffled >= Z0: {nsh_all}; block-shuffled >= Z0 among real non-detections (diagnostic only): {nbs}; real >= Z0: {int((S.Z >= Z0).sum())}")
    for z in (15, 20, 25, 30, 40, 50):
        print(f"   Z>={z}: real {int((S.Z >= z).sum())}, shuffled {int((S.sh_Z >= z).sum())}, block-shuffled & real<Z {int(((S.bs_Z >= z) & (S.Z < z)).sum())}, block-shuffled all {int((S.bs_Z >= z).sum())}")
    # ---- artefact frequencies from the best frequencies of NON-detected stars
    binw = 0.5 / T; f0 = 1 / V.PMAX_D
    nb = int((1 / V.PMIN_D - f0) / binw) + 1
    nd = S[S.Z < Z0]
    h = np.bincount(np.clip(np.floor((nd.f.values - f0) / binw).astype(int), 0, nb - 1), minlength=nb)
    from scipy.ndimage import median_filter
    loc = median_filter(h.astype(float), size=41, mode="nearest")
    spikes = np.where(h > loc + 5 * np.sqrt(loc) + 5)[0]
    sp = pd.DataFrame(dict(bin=spikes, f_lo=f0 + spikes * binw, f_hi=f0 + (spikes + 1) * binw, n=h[spikes], local_median=loc[spikes]))
    sp["period_min"] = 1440 / (sp.f_lo + binw / 2); sp["f_over_fd"] = (sp.f_lo + binw / 2) / fd
    sp.to_csv(os.path.join(SEL, "spikes.csv"), index=False)
    np.save(os.path.join(SEL, "fhist_nondet.npy"), h)
    print(f"artefact frequency bins (non-detections, width {binw:.3f} c/d): {len(spikes)} of {nb}; {int(h[spikes].sum())} of {len(nd)} non-detections lie in them")
    print(sp.round(3).to_string())
    # ---- cut flow
    rows = []
    for tag, lab in (("", "real"), ("sh_", "time-shuffled"), ("bs_", "block-shuffled (36)")):
        c = cuts(S, tag, Z0, T, fd, fnyq, spikes, binw, f0)
        n, m = flow(c); rows.append([lab] + n)
        if tag == "": passP5 = m; creal = c
        if tag == "bs_":
            n2, _ = flow(c[S.Z.values < Z0]); rows.append(["block-shuffled, real Z<Z0 only"] + n2)
    cf = pd.DataFrame(rows, columns=["sample", "P2 Z>=Z0", "P1 local max", "P3 contrast", "P4 not dither", "P4 not spike (f>fd)", "A4 no stronger slow peak", "P5 split"])
    cf.insert(1, "searched", len(S)); cf.to_csv(os.path.join(SEL, "cutflow.csv"), index=False); print(cf.to_string())
    C = S[passP5].copy().reset_index(drop=True)
    C["P_d"] = 1 / C.f
    C["spikebin"] = np.isin(np.floor((C.f.values - f0) / binw).astype(int), spikes)
    slow = S[creal[["Z", "peak", "contrast", "notdither", "notspike"]].all(axis=1).values & ~creal["global"].values]
    slow[["det", "sid", "ra", "dec", "mag", "f", "Z", "f_all", "p_all", "p", "amp"]].to_parquet(os.path.join(SEL, "slow_variables.parquet"))
    print(f"stars with a significant in-band peak but stronger variability at P > 8.5 h (listed in slow_variables.parquet, not in the catalogue): {len(slow)}")
    # control comparison behind amendment A4
    bb = np.floor((S.f.values - f0) / binw).astype(int); okall = creal.drop(columns=["notspike"]).all(axis=1).values
    for lo, hi in ((0, 40), (40, int((fd - 1.5 / T - f0) / binw)), (int((fd - 1.5 / T - f0) / binw), nb)):
        inr = (bb >= lo) & (bb < hi); fl = np.isin(bb, spikes); nfl = int(np.isin(np.arange(lo, hi), spikes).sum())
        print(f"   survivors per bin, f {f0 + lo * binw:.1f}-{f0 + hi * binw:.1f} c/d: flagged bins {int((okall & inr & fl).sum()) / max(nfl, 1):.2f} ({nfl} bins), "
              f"unflagged {int((okall & inr & ~fl).sum()) / max(hi - lo - nfl, 1):.2f} ({hi - lo - nfl} bins)")
    print(f"P1-P5 survivors: {len(C)}")

    # ---- P6: neighbours within 2 arcsec with the same frequency
    C["nb_n"] = 0; C["copy"] = False; C["nb_sep"] = np.nan; C["nb_ratio"] = np.nan; C["nb_dph"] = np.nan; C["nb_sid"] = -1; C["nb_mag"] = np.nan; C["nb_Z"] = np.nan
    for det in V.DETS:
        ci = np.where(C.det.values == det)[0]
        if not len(ci): continue
        a = st[st.det == det].reset_index(drop=True)
        mt = meta(det, 1); t = mt["t"]; good = mt["good"]
        inf = pd.read_csv(os.path.join(V.LC, f"{det}_d1_exposures.csv")); nu = V.Nuisance(inf, good)
        r = np.load(os.path.join(S1, f"{det}_d1_r.npy"), mmap_mode="r")
        row = {s: i for i, s in enumerate(a.sid.values)}
        tree = cKDTree(unit(a.ra.values, a.dec.values))
        pairs = tree.query_ball_point(unit(C.ra.values[ci], C.dec.values[ci]), chord(2.0))
        pi = []; pj = []
        for k, lst in zip(ci, pairs):
            me = row[C.sid.values[k]]
            for j in lst:
                if j != me and np.isfinite(a.med.values[j]): pi.append(k); pj.append(j)
        if not pi: continue
        pi = np.array(pi); pj = np.array(pj)
        rj = np.array(r[np.sort(np.unique(pj))], "f4"); pos = {j: n for n, j in enumerate(np.sort(np.unique(pj)))}
        rj = rj[[pos[j] for j in pj]][:, good]
        ri = np.array(r[[row[s] for s in C.sid.values[ci]]], "f4"); posi = {k: n for n, k in enumerate(ci)}
        ri = ri[[posi[k] for k in pi]][:, good]
        f = C.f.values[pi]
        out = []
        for s0 in range(0, len(pi), 4000):
            sl = slice(s0, s0 + 4000)
            cj, _, rssj, nj = V.sinfit(t[good], rj[sl], f[sl], Q=nu.Q); cc, _, _, _ = V.sinfit(t[good], ri[sl], f[sl], Q=nu.Q)
            yy = np.nansum(rj[sl].astype("f8") ** 2, axis=1); p = 1 - rssj / np.maximum(yy, 1e-30)
            Zj = (nj - nu.npar - 2) / 2.0 * p / np.maximum(1 - p, 1e-9)
            out.append(np.c_[np.hypot(cj[:, 1], cj[:, 2]), np.arctan2(cj[:, 2], cj[:, 1]), Zj, np.hypot(cc[:, 1], cc[:, 2]), np.arctan2(cc[:, 2], cc[:, 1])])
        out = np.vstack(out)
        absj = out[:, 0] * a.med.values[pj]; absc = out[:, 3] * C.med.values[pi]
        dph = np.abs(((out[:, 1] - out[:, 4]) / (2 * np.pi) + 0.5) % 1 - 0.5)
        sep = np.degrees(2 * np.arcsin(np.linalg.norm(unit(a.ra.values[pj], a.dec.values[pj]) - unit(C.ra.values[pi], C.dec.values[pi]), axis=1) / 2)) * 3600
        sig = out[:, 2] >= 15
        for k in np.unique(pi):
            mk = (pi == k) & sig
            if not mk.any(): continue
            jbest = np.where(mk)[0][np.argmax(absj[mk])]
            C.loc[k, ["nb_n", "nb_sep", "nb_ratio", "nb_dph", "nb_sid", "nb_mag", "nb_Z"]] = [int(mk.sum()), sep[jbest], absj[jbest] / absc[jbest], dph[jbest],
                                                                                         int(a.sid.values[pj[jbest]]), a.mag.values[pj[jbest]], out[jbest, 2]]
            C.loc[k, "copy"] = bool(absj[jbest] > absc[jbest])
    C["nb_sid"] = C.nb_sid.astype(int)
    C["ap_ratio"] = C.amp_ap / C.amp
    C["blend_flag"] = ~((C.ap_ratio >= 0.5) & (C.ap_ratio <= 1.6))
    print(f"P6: {int((C.nb_n > 0).sum())} survivors have a neighbour within 2 arcsec with the same frequency (Z>=15); {int(C['copy'].sum())} are the weaker one (COPY); "
          f"aperture/PSF amplitude ratio outside [0.5,1.6]: {int(C.blend_flag.sum())}")

    # ---- P7: detector-position excess (8x8 cells per detector)
    C["poscell_flag"] = False; posrows = []
    for det in V.DETS:
        s = S[S.det == det]; c = C[(C.det == det) & ~C["copy"]]
        gx = lambda v: np.clip((v / V.NPIX * 8).astype(int), 0, 7)
        ns = np.zeros((8, 8)); nc = np.zeros((8, 8))
        np.add.at(ns, (gx(s.y.values), gx(s.x.values)), 1); np.add.at(nc, (gx(c.y.values), gx(c.x.values)), 1)
        exp = ns * (np.median(nc[ns > 0] / ns[ns > 0]))            # robust detector-wide candidate fraction
        bad = nc > exp + 5 * np.sqrt(exp) + 5
        for (j, i) in zip(*np.where(bad)):
            posrows.append(dict(det=det, cell_x=i, cell_y=j, n_cand=int(nc[j, i]), expected=float(exp[j, i]), n_searched=int(ns[j, i])))
            C.loc[(C.det == det) & (gx(C.y.values) == j) & (gx(C.x.values) == i), "poscell_flag"] = True
    pr = pd.DataFrame(posrows); pr.to_csv(os.path.join(SEL, "position_cells.csv"), index=False)
    print(f"P7: {len(pr)} of {18 * 64} detector cells have a candidate excess; {int(C.poscell_flag.sum())} candidates in them"); print(pr.to_string() if len(pr) else "")
    perdet = pd.DataFrame(dict(searched=S.groupby("det").size(), cand=C[~C["copy"]].groupby("det").size())); perdet["frac"] = perdet.cand / perdet.searched
    print(perdet.round(4).T.to_string())

    # ---- date A
    sa = load_stars(0, ["det", "sid", "ra", "dec", "mag", "sig", "searched", "nval"])
    ta = cKDTree(unit(sa.ra.values, sa.dec.values))
    d, j = ta.query(unit(C.ra.values, C.dec.values), distance_upper_bound=chord(1.0)); ok = np.isfinite(d)
    cosd = np.cos(np.radians(C.dec.values[ok]))
    dra = np.median((sa.ra.values[j[ok]] - C.ra.values[ok]) * cosd) * 3600; dde = np.median(sa.dec.values[j[ok]] - C.dec.values[ok]) * 3600
    print(f"date A - date B median offset of candidates: {dra:+.4f}, {dde:+.4f} arcsec (n = {ok.sum()})")
    d, j = ta.query(unit(C.ra.values + dra / 3600 / np.cos(np.radians(C.dec.values)), C.dec.values + dde / 3600), distance_upper_bound=chord(0.3)); ok = np.isfinite(d)
    C["A_det"] = ""; C["A_sid"] = -1; C["A_meas"] = False
    C.loc[ok, "A_det"] = sa.det.values[j[ok]]; C.loc[ok, "A_sid"] = sa.sid.values[j[ok]]; C.loc[ok, "A_meas"] = sa.searched.values[j[ok]]
    C["A_mag"] = np.nan; C.loc[ok, "A_mag"] = sa.mag.values[j[ok]]
    C["A_Z"] = np.nan; C["A_amp"] = np.nan; C["A_f"] = np.nan; C["A_Zctl"] = np.nan; C["A_ampctl"] = np.nan; C["A_fctl"] = np.nan
    rng = np.random.default_rng(4242)
    allf = C.f.values
    for det in V.DETS:
        ci = np.where((C.A_det.values == det) & C.A_meas.values)[0]
        if not len(ci): continue
        mt = meta(det, 0); t = mt["t"]; good = mt["good"]; TA = float(mt["T"])
        a = pd.read_parquet(os.path.join(S1, f"{det}_d0_stars.parquet"), columns=["sid"]); row = {s: i for i, s in enumerate(a.sid.values)}
        r = np.load(os.path.join(S1, f"{det}_d0_r.npy"), mmap_mode="r")
        rr = np.array(r[[row[s] for s in C.A_sid.values[ci]]], "f4")[:, good]
        fc = allf[ci]
        # control frequency: another candidate's frequency at least 5/T_A away
        fctl = np.empty(len(ci))
        for n in range(len(ci)):
            while True:
                x = allf[rng.integers(len(allf))]
                if abs(x - fc[n]) >= 5 / TA: fctl[n] = x; break
        for lab, f0_ in (("", fc), ("ctl", fctl)):
            best = np.full(len(ci), -1.0); bamp = np.zeros(len(ci)); bf = np.zeros(len(ci))
            for k in range(-8, 9):
                ft = f0_ + k / (8 * TA)
                c, _, rss, n_ = V.sinfit(t[good], rr, ft)
                yy = np.nansum((rr - np.nanmean(rr, axis=1, keepdims=True)).astype("f8") ** 2, axis=1); p = 1 - rss / np.maximum(yy, 1e-30)
                Z = (n_ - 3) / 2.0 * p / np.maximum(1 - p, 1e-9); am = np.hypot(c[:, 1], c[:, 2])
                up = Z > best; best[up] = Z[up]; bamp[up] = am[up]; bf[up] = ft[up]
            C.loc[ci, "A_Z" + lab] = best; C.loc[ci, "A_amp" + lab] = bamp; C.loc[ci, "A_f" + lab] = bf
    TA = float(meta("wfi01", 0)["T"])
    am = C.A_meas.values
    ratio_ok = lambda amp: (amp / C.amp.values >= 0.5) & (amp / C.amp.values <= 2.0)
    ZA0 = float(np.nanpercentile(np.where(ratio_ok(C.A_ampctl.values), C.A_Zctl.values, 0)[am], 99))
    C["A_conf"] = am & (C.A_Z.values >= ZA0) & ratio_ok(C.A_amp.values)
    C["A_conf_ctl"] = am & (C.A_Zctl.values >= ZA0) & ratio_ok(C.A_ampctl.values)
    C["A_testable"] = C.P_d.values <= TA / 1.5
    print(f"date A: T_A = {TA * 24:.2f} h; threshold Z_A0 = {ZA0:.1f} (99th percentile of mismatched-frequency control with amplitude-ratio cut)")
    rows = []
    g0 = ~C["copy"].values
    for lab, m in (("all non-copy survivors", g0), ("P <= 4.6 h (>= 1.5 cycles on date A)", g0 & C.A_testable.values), ("P > 4.6 h", g0 & ~C.A_testable.values)):
        rows.append(dict(sample=lab, n=int(m.sum()), matched_A=int((m & (C.A_sid.values >= 0)).sum()), measured_A=int((m & am).sum()), confirmed_A=int((m & C.A_conf.values).sum()),
                         control_pass=int((m & C.A_conf_ctl.values).sum())))
    da = pd.DataFrame(rows); da["conf_frac"] = da.confirmed_A / da.measured_A; da["ctl_frac"] = da.control_pass / da.measured_A
    da.to_csv(os.path.join(SEL, "dateA_summary.csv"), index=False); print(da.round(4).to_string())

    # ---- agreement with the earlier agent's by-catch periods
    bc = pd.read_csv(os.path.join(V.ROOT, "work", "lmc", "results", "bycatch_periodic.csv"))
    b = bc[["det", "sid", "P_ls", "ls_power", "amp_p2p", "eta", "ogle_id", "cls"]].rename(columns={"P_ls": "P_early"})
    C = C.merge(b[["det", "sid", "P_early"]], on=["det", "sid"], how="left")
    fe = 1 / C.P_early
    C["early_agree"] = np.where(C.P_early.isna(), "", np.where(np.abs(C.f - fe) <= 1 / T, "same", np.where((np.abs(C.f - 2 * fe) <= 1 / T) | (np.abs(2 * C.f - fe) <= 1 / T), "harmonic", "differ")))
    C["in_bycatch"] = C.P_early.notna()
    # by-catch stars: what happened to each in my search
    allS = S.merge(b, on=["det", "sid"], how="right", indicator=True)
    cs = cuts(allS, "", Z0, T, fd, fnyq, spikes, binw, f0)
    fe2 = 1 / allS.P_early
    allS["agree"] = np.where(np.abs(allS.f - fe2) <= 1 / T, "same", np.where((np.abs(allS.f - 2 * fe2) <= 1 / T) | (np.abs(2 * allS.f - fe2) <= 1 / T), "harmonic", "differ"))
    allS["searched_mine"] = allS._merge == "both"
    for k in cs.columns: allS["ok_" + k] = cs[k].values
    allS["pass_all"] = cs.all(axis=1).values & allS.searched_mine
    key = set(zip(C.det[~C["copy"]], C.sid[~C["copy"]])); allS["in_final_noncopy"] = [(d_, s_) in key for d_, s_ in zip(allS.det, allS.sid)]
    allS[["det", "sid", "P_early", "ogle_id", "cls", "searched_mine", "f", "Z", "agree", "pass_all", "in_final_noncopy"] + ["ok_" + k for k in cs.columns]].to_csv(os.path.join(SEL, "bycatch_agreement.csv"), index=False)
    print(f"\nearlier by-catch: {len(bc)} stars; searched by me: {int(allS.searched_mine.sum())}; period agreement (of searched): "
          f"{allS[allS.searched_mine].agree.value_counts().to_dict()}")
    print("  by-catch stars failing each of my cuts (of searched):", {k: int((~allS['ok_' + k] & allS.searched_mine).sum()) for k in cs.columns})
    print(f"  by-catch stars passing all my cuts P1-P5: {int(allS.pass_all.sum())}; of these same/harmonic period: "
          f"{int((allS.pass_all & (allS.agree != 'differ')).sum())}; in final non-copy list: {int(allS.in_final_noncopy.sum())}")
    print(f"  not in OGLE (earlier agent's match): by-catch {int(bc.ogle_id.isna().sum())}; passing all my cuts {int((allS.pass_all & allS.ogle_id.isna()).sum())}")
    print(f"survivors P1-P5: {len(C)}; in by-catch {int(C.in_bycatch.sum())}; new in my search {int((~C.in_bycatch).sum())}")
    C.to_parquet(os.path.join(SEL, "cand_periodic.parquet"))
    json.dump(dict(Z0=Z0, ZA0=ZA0, T_B=T, T_A=TA, fd=fd, fnyq=fnyq, npar=npar, binw=binw, f0=f0, n_searched=len(S), n_ref=len(st)), open(os.path.join(SEL, "thresholds.json"), "w"), indent=1)

    # ---- injections through the same cuts
    for kind in ("sin", "ecl"):
        I = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(S1, f"*_d1_inj_{kind}.parquet")))], ignore_index=True)
        c = cuts(I, "", Z0, T, fd, fnyq, spikes, binw, f0)
        for k in c.columns: I["ok_" + k] = c[k].values
        I["pass_all"] = c.all(axis=1).values
        fi = 1 / I.P.values
        if kind == "sin":
            I["f_ok"] = np.abs(I.f.values - fi) <= 1 / T
        else:
            I["f_ok"] = np.min(np.abs(I.f.values[:, None] - fi[:, None] * np.arange(1, 5)[None]), axis=1) <= 1 / T
        I["rec"] = I.pass_all & I.f_ok
        I.to_parquet(os.path.join(SEL, f"inj_{kind}.parquet"))
        print(f"\ninjections ({kind}): {len(I)}; pass all cuts {I.pass_all.mean():.3f}; recovered with right period {I.rec.mean():.3f}; failing each cut: "
              f"{ {k: round(float((~I['ok_' + k]).mean()), 3) for k in c.columns} }")
        mb = pd.cut(I.mag, [16, 19, 20, 21, 22, 23, 24])
        if kind == "sin":
            ab = pd.cut(I.A, [0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.3]); pb = pd.cut(I.P * 24, [4 / 60, 0.25, 0.5, 1, 2, 4, 8.5])
            e1 = I.groupby([mb, ab], observed=False).rec.mean().unstack(); e2 = I.groupby([pb, ab], observed=False).rec.mean().unstack()
            e1.to_csv(os.path.join(SEL, "eff_sin_mag_amp.csv")); e2.to_csv(os.path.join(SEL, "eff_sin_period_amp.csv"))
            print("recovery vs magnitude (rows) and semi-amplitude (cols):"); print(e1.round(2).to_string())
            print("recovery vs period in hours (rows) and semi-amplitude (cols):"); print(e2.round(2).to_string())
            sb = pd.cut(I.A / I.sig0, [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.7, 1, 2, 5, 1e3])
            e3 = I.groupby(sb, observed=False).rec.agg(["mean", "size"]); e3.to_csv(os.path.join(SEL, "eff_sin_snr.csv")); print(e3.round(3).T.to_string())
        else:
            db = pd.cut(I.depth, [0.02, 0.05, 0.1, 0.2, 0.4, 0.6]); pb = pd.cut(I.P * 24, [2, 4, 8, 12, 17, 20])
            e1 = I.groupby([mb, db], observed=False).rec.mean().unstack(); e2 = I.groupby([pb, db], observed=False).rec.mean().unstack()
            e1.to_csv(os.path.join(SEL, "eff_ecl_mag_depth.csv")); e2.to_csv(os.path.join(SEL, "eff_ecl_period_depth.csv"))
            print("periodic-search recovery of eclipsing injections vs magnitude (rows) and depth (cols):"); print(e1.round(2).to_string())
            print("  vs orbital period in hours (rows) and depth (cols):"); print(e2.round(2).to_string())
