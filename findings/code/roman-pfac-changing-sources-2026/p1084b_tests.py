"""Reality tests R1 (detector positions), R2 (roll blocks and diffraction spikes), R4 (position of the varying light) and R5
(other filters) of TESTS_2026-12-12.txt for the thirteen program-1084 changing sources.  No network.
Spikes: 12 directions fixed in the telescope frame, sky position angle = roll_ref + SPK (measured by p1084b_spikes.py on a G 8.2 star
at rolls 266, 237 and 179 deg on three detectors, agreement 0.5 deg); assumed reach L(G) = 100 arcsec * 10^(-0.133 (G - 8.3))
(100 arcsec at G 8.3 from the roll-linked positions T64/T69; surface brightness taken to fall as r^-3).
usage: p1084b_tests.py -> work/transients2/p1084_b/tests.csv, tests.txt, <id>/positions.csv, <id>/spikes.csv, <id>/diff_centroid.json"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, json, itertools, numpy as np, pandas as pd
from scipy.stats import chi2 as CH
from scipy.ndimage import map_coordinates, gaussian_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p1084b_lib as B
SPK = np.array([17.0, 42.1, 77.5, 101.8, 138.9, 163.5, 197.0, 222.3, 257.0, 281.3, 318.5, 343.3]); BAD = 1 | 1024 | 2048
G = pd.read_csv("work/transients2/pfac1084/gaia.csv"); G = G[G.gmag < 14]; C = B.cands(); rows = []; txt = []
def angdiff(a, b): return np.abs(((a - b + 180) % 360) - 180)
def resamp(p, H=22, ps=0.055):
    z = np.load(p, allow_pickle=True); gy, gx = np.mgrid[-H:H + 1, -H:H + 1]; E = -gx * ps; N = gy * ps
    d = np.linalg.inv(z["J"]) @ np.vstack([E.ravel(), N.ravel()]); xy = 60 + np.asarray(z["xy"], float) - np.asarray(z["x0y0"], float)
    img = z["data"].astype(float) * float(z["njy_per_pix"]) if False else z["data"].astype(float); img[(z["dq"] & BAD) > 0] = np.nan
    r = map_coordinates(np.nan_to_num(img, nan=np.nanmedian(img)), [xy[1] + d[1], xy[0] + d[0]], order=3, cval=np.nan).reshape(gx.shape)
    return r - np.nanmedian(r), float(z["mjd"])
def centroid(im, ps=0.055, H=22, rmax=0.35, c0=(0.0, 0.0)):
    """iterative Gaussian-weighted centroid (sigma 0.09 arcsec) started at the brightest pixel of the lightly smoothed image (Gaussian sigma 1 resampled
    pixel) within rmax of c0; returns east, north offsets (arcsec)"""
    gy, gx = np.mgrid[-H:H + 1, -H:H + 1]; e = -gx * ps; n = gy * ps; rr = np.hypot(e - c0[0], n - c0[1]); sm = gaussian_filter(np.nan_to_num(im), 1.0)
    m = np.where(rr < rmax, sm, -np.inf); k = np.unravel_index(np.argmax(m), im.shape); ce, cn = e[k], n[k]
    for _ in range(30):
        w = np.exp(-((e - ce) ** 2 + (n - cn) ** 2) / (2 * 0.09 ** 2)) * np.clip(np.nan_to_num(im), 0, None); s = w.sum()
        if s <= 0: return np.nan, np.nan
        ce2, cn2 = (w * e).sum() / s, (w * n).sum() / s
        if np.hypot(ce2 - ce, cn2 - cn) < 1e-4: break
        ce, cn = ce2, cn2
    return float(ce), float(cn)
def offset(A, R):
    a = np.nanmean(A, axis=0); r = np.nanmean(R, axis=0); se, sn_ = centroid(r, rmax=0.5); de, dn = centroid(a - r, c0=(se, sn_)); return de, dn, se, sn_, a, r
for cid in B.IDS:
    sense, rr, cr = B.CFG[cid]; sgn = 1; f = B.forced(cid); l = B.lc(cid); ra, dec = C.loc[cid, "ra"], C.loc[cid, "dec"]; d = dict(id=cid, sense=sense); os.makedirs(B.OUT + cid, exist_ok=True)
    f["is_ref"] = B.in_range(f.epoch, rr); f["is_chg"] = B.in_range(f.epoch, cr); l["is_ref"] = B.in_range(l.epoch, rr); l["is_chg"] = B.in_range(l.epoch, cr)
    # ---- R1: detector positions on the change dates (F158, F184)
    pos = []; ngrp = 0; nok = 0; nsingle = 0; worst = 0.0; dets = set(); ndis = 0
    for (filt, ep), g in f[f.is_chg & (f.filt != "f146")].groupby(["filt", "epoch"]):
        ref = l[(l.filt == filt) & l.is_ref]
        if not len(ref): continue
        rm, re = B.wmean(ref.flux_nJy, ref.err_fl); dm, de = B.wmean(g.F_ap02, g.e_fl); sig = sgn * (dm - rm) / np.hypot(de, re)
        P = []
        for r in g.itertuples():
            if not any(q[0] == r.det and np.hypot(q[1] - r.x, q[2] - r.y) < 8 for q in P): P.append((r.det, r.x, r.y))
        pc = max([((a.F_ap02 - b.F_ap02) ** 2 / (a.e_fl ** 2 + b.e_fl ** 2)) for a, b in itertools.combinations(list(g.itertuples()), 2)] or [0.0])
        carries = sig >= 3
        pos.append(dict(filt=filt, date=ep, n_exp=len(g), n_positions=len(P), detectors=",".join(str(int(x)) for x in sorted(set(g.det))), flux=round(dm, 1), err=round(de, 1), excess_sigma=round(sig, 1), pair_chi2_max=round(pc, 1), carries=bool(carries)))
        if carries:
            ngrp += 1; dets |= set(int(x) for x in g.det); worst = max(worst, pc)
            if len(P) >= 2 and pc < 9: nok += 1
            if len(P) < 2: nsingle += 1
            if pc >= 9: ndis += 1
    pd.DataFrame(pos).to_csv(B.OUT + cid + "/positions.csv", index=False)
    d.update(R1_groups=ngrp, R1_groups_2pos_agree=nok, R1_single_position_groups=nsingle, R1_worst_pair_chi2=round(worst, 1), R1_detectors=",".join(map(str, sorted(dets))))
    d["R1_groups_disagree"] = ndis
    d["R1"] = ("pass" if nok >= 2 else ("needs pixel-share test" if ngrp >= 1 and nsingle else ("fail" if ngrp else "no change date above 3 sigma"))) + (" (%d of %d groups have a pair chi2 >= 9)" % (ndis, ngrp) if ndis else "")
    # ---- R2: roll blocks
    roll = f.groupby("epoch").roll.median(); l["roll"] = l.epoch.map(roll); l["blk"] = (l.roll / 8.0).round().astype(int); within = {}; mono = {}; amb = {}; exc = {}
    for filt in ("f158", "f184"):
        g = l[l.filt == filt].sort_values("mjd").reset_index(drop=True)
        if len(g) < 2: continue
        best = 0.0; bp = ""
        for b, q in g.groupby("blk"):
            for a, c in itertools.combinations(q.index, 2):
                s = (g.flux_nJy[c] - g.flux_nJy[a]) / np.hypot(g.err_fl[c], g.err_fl[a])
                for sg in (1, -1): within[(filt, b, sg)] = max(within.get((filt, b, sg), 0.0), sg * s)
                if abs(s) > abs(best): best = s; bp = "%s>%s roll %.0f" % (str(g.epoch[a])[5:], str(g.epoch[c])[5:], g.roll[a])
        bm = [B.wmean(q.flux_nJy, q.err_fl) for b, q in g.groupby("blk", sort=False)]; dif = np.diff([x[0] for x in bm]); tot = (bm[-1][0] - bm[0][0]) / np.hypot(bm[-1][1], bm[0][1]) if len(bm) > 1 else 0
        mono[filt] = (bool(len(bm) >= 3 and (np.all(dif > 0) or np.all(dif < 0)) and abs(tot) >= 5), float(tot), len(bm))
        cw = sum((((q.flux_nJy - B.wmean(q.flux_nJy, q.err_fl)[0]) / q.err_fl) ** 2).sum() for b, q in g.groupby("blk")); nw = sum(len(q) - 1 for b, q in g.groupby("blk"))
        amb[filt] = (cw, nw, CH.sf(cw, nw) if nw > 0 else 1.0)
        ref = g[g.is_ref]
        if len(ref):
            rm, re = B.wmean(ref.flux_nJy, ref.err_fl); e = g[(g.flux_nJy - rm) / np.hypot(g.err_fl, re) >= 3]; exc[filt] = (len(e), e.blk.nunique())
        d["R2_within_%s" % filt] = "%.1f sigma (%s)" % (best, bp); d["R2_blocks_%s" % filt] = " ".join("%.0f" % x[0] for x in bm) + " (first to last %+.1f sigma)" % tot; d["R2_withinchi2_%s" % filt] = "%.1f/%d" % (cw, nw)
    inside = any(within.get((fa, b, sg), 0) >= 4 and within.get((fb, b, sg), 0) >= 3 for (fa, b, sg) in list(within) for fb in ("f158", "f184") if fb != fa)
    monot = ("f158" in mono and "f184" in mono and mono["f158"][0] and mono["f184"][0] and np.sign(mono["f158"][1]) == np.sign(mono["f184"][1]))
    d["R2"] = "pass (change inside a constant-roll block in both filters)" if inside else ("pass (monotonic over >= 3 roll blocks in both filters)" if monot else ("ambiguous (between blocks only)" if all(v[2] > 0.01 for v in amb.values()) else "not established as written (no block with a change in both filters; not monotonic)"))
    # amendment AM1 (TESTS file): one filter changes by >= 4 sigma inside a block, the changed level is seen in that filter at >= 2 roll angles, and the other filter exceeds its reference by >= 3 sigma
    am1 = any(v >= 4 and exc.get(fa, (0, 0))[1] >= 2 and exc.get("f184" if fa == "f158" else "f158", (0, 0))[0] >= 1 for (fa, b, sg), v in within.items())
    d["R2_AM1"] = "pass" if (inside or monot or am1) else "not established"
    d["R2_dates_above_reference"] = " ".join("%s: %d dates at %d roll angles" % (k, v[0], v[1]) for k, v in exc.items())
    # ---- spikes
    cd = np.cos(np.radians(dec)); sep = np.hypot((G.ra - ra) * cd, G.dec - dec) * 3600; st = G[sep < 120].copy(); st["sep"] = sep[sep < 120]
    st["pa"] = np.degrees(np.arctan2((ra - st.ra) * cd, dec - st.dec)) % 360; st["reach"] = 100 * 10 ** (-0.133 * (st.gmag - 8.3)); sp = []; flagged = set()
    for s in st.itertuples():
        for ep, ro in roll.items():
            dmin = float(angdiff(s.pa, (ro + SPK) % 360).min()); on = dmin < 4 and s.sep < s.reach
            sp.append(dict(star_G=round(s.gmag, 2), sep=round(s.sep, 1), pa_star_to_source=round(s.pa, 1), reach=round(s.reach, 1), date=ep, roll=round(ro, 1), nearest_spike_deg=round(dmin, 1), on_spike=bool(on)))
            if on: flagged.add(ep)
    pd.DataFrame(sp).to_csv(B.OUT + cid + "/spikes.csv", index=False)
    d["stars_G14_120"] = "; ".join("G %.1f at %.0f arcsec (reach %.0f)" % (s.gmag, s.sep, s.reach) for s in st.sort_values("sep").itertuples()) or "none"
    d["spike_dates"] = " ".join(sorted(str(x)[5:] for x in flagged)) or "none"
    # ---- R4: position of the varying light (F158; F184 as a second measure)
    r4 = {}
    for filt in ("f158", "f184"):
        A = []; R = []
        for p in B.cut_files(cid, filt):
            try: im, mjd = resamp(p)
            except Exception: continue
            ep = pd.Timestamp("1858-11-17") + pd.Timedelta(days=mjd); day = ep.strftime("%m-%d")
            (A if cr[0] <= day <= cr[1] else R if rr[0] <= day <= rr[1] else []).append(im)
        if not A or not R: continue
        de, dn, se, sn_, a, r = offset(A, R); df = a - r; low = r
        jk = []
        for i in range(len(A)):
            if len(A) > 1: o = offset(A[:i] + A[i + 1:], R); jk.append((o[0] - o[2], o[1] - o[3]))
        for i in range(len(R)):
            if len(R) > 1: o = offset(A, R[:i] + R[i + 1:]); jk.append((o[0] - o[2], o[1] - o[3]))
        jk = np.array(jk); nj = len(jk); ejk = float(np.sqrt((nj - 1) / nj * ((jk - jk.mean(0)) ** 2).sum())) if nj > 2 else np.nan
        noise = 1.4826 * np.nanmedian(np.abs(df - np.nanmedian(df))); gy, gx = np.mgrid[-22:23, -22:23]; ap = np.hypot(gx, gy) * 0.055 < 0.2
        apc = np.hypot(-gx * 0.055 - de, gy * 0.055 - dn) < 0.2; snr = float(df[apc].sum() / (noise * np.sqrt(apc.sum()) * 2.0))    # resampled pixels are correlated (4 per native pixel): factor 2
        erule = float(max(0.02, 0.17 / 2.35 / max(snr, 1)))
        r4[filt] = dict(diff_E=de, diff_N=dn, src_E=se, src_N=sn_, off=float(np.hypot(de - se, dn - sn_)), err_rule=erule, err_jackknife=ejk, err=float(np.nanmax([erule, ejk])), snr=snr, n_change_exp=len(A), n_ref_exp=len(R), src_peak_over_noise=float(np.nanmax(low[14:31, 14:31]) / noise))
    json.dump(r4, open(B.OUT + cid + "/diff_centroid.json", "w"), indent=1)
    for filt, v in r4.items(): d["R4_%s" % filt] = "varying light at E %+.2f N %+.2f; source at E %+.2f N %+.2f; offset %.2f +- %.2f arcsec (rule error %.2f, jackknife %.2f; difference S/N %.0f; %d and %d exposures)" % (v["diff_E"], v["diff_N"], v["src_E"], v["src_N"], v["off"], v["err"], v["err_rule"], v["err_jackknife"], v["snr"], v["n_change_exp"], v["n_ref_exp"])
    if "f158" in r4:
        v = r4["f158"]; d["R4"] = "not applicable (nothing at reference)" if cid in ("P1084_T71", "P1084_T73") else ("nuclear (%.2f +- %.2f arcsec)" % (v["off"], v["err"]) if v["off"] < 2 * v["err"] and v["off"] < 0.1 else "offset %.2f +- %.2f arcsec" % (v["off"], v["err"]))
    # ---- R5: other filters
    con = []
    for filt, g in l[~l.filt.isin(["f158", "f184", "f146"])].groupby("filt"):
        a = g[g.is_chg]; r = g[g.is_ref]
        if len(a) and len(r):
            am, ae = B.wmean(a.flux_nJy, a.err_fl); rm, re = B.wmean(r.flux_nJy, r.err_fl); s = sgn * (am - rm) / np.hypot(ae, re); con.append("%s %+.1f" % (filt, s))
    d["R5_other_filters_sigma"] = " ".join(con) or "no filter with both reference and change dates"; d["R5"] = "fail" if any(float(c.split()[1]) < -3 for c in con) else "pass"
    blks = set(); nd = 0; refflat = []
    for filt, g in l[l.filt != "f146"].groupby("filt"):
        r = g[g.is_ref]
        if not len(r): continue
        rm, re = B.wmean(r.flux_nJy, r.err_fl); e = g[(g.flux_nJy - rm) / np.hypot(g.err_fl, re) >= 3]; blks |= set(e.blk); nd += e.epoch.nunique()
        chi = float((((r.flux_nJy - rm) / r.err_fl) ** 2).sum()); refflat.append("%s: %d dates chi2 %.1f/%d p %.3f" % (filt, len(r), chi, len(r) - 1, CH.sf(chi, len(r) - 1) if len(r) > 1 else 1.0))
        if filt in ("f158", "f184"): d["ref_n_%s" % filt] = len(r); d["ref_p_%s" % filt] = round(float(CH.sf(chi, len(r) - 1)), 4) if len(r) > 1 else np.nan; d["n_change_dates_3sigma_%s" % filt] = int(len(e))
    d["changed_level_roll_angles_all_filters"] = len(blks); d["changed_level_dates_all_filters"] = nd; d["reference_flatness"] = "; ".join(refflat)
    rows.append(d)
    txt.append("\n".join(["", cid] + ["  %s: %s" % (k, v) for k, v in d.items() if k not in ("id",)]))
o = pd.DataFrame(rows); o.to_csv(B.OUT + "tests.csv", index=False); open(B.OUT + "tests.txt", "w").write("\n".join(txt) + "\n"); print("\n".join(txt))
