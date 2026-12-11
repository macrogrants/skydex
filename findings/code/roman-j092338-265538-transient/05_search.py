"""Second transient search, catalogue stage.  One field, all filters, all epoch pairs, both directions, with controls run through
the identical code path (only the exposure sets differ).
usage: 05_search.py <field> <cuts.json> <tag> [--filters f158,f184] [--kinds real,scramble,split] [--inject <inj.parquet>]
Channels
  T (appear/disappear): present in exposure set S (>= n_on good detections on >= min_pixsets pixel sets, mutually within r_assoc),
     absent in set R (no catalogue row of any quality within r_absent, in >= 2 R exposures [>= 2 pixel sets when R has them] that
     cover the position by >= foot_margin AND are deep enough: mean S psf flux / exposure point-source noise >= absent_expected_sn).
  F (flux change of a source present in S and R): weighted-mean aperture flux differs by >= fc_sig sigma (error = formal + fc_sys*flux)
     and >= fc_dmag mag in aperture 0.2", 0.4" or 0.8"; every S exposure on the same side of every R exposure (complete separation);
     the next larger aperture changes in the same direction at >= fc_next_sig.  Fluxes are first put on a common scale per
     detector-exposure (median ratio of bright compact sources to their all-exposure median).
Comparisons
  real      S = epoch a, R = epoch b, for every ordered pair (a later than b: "appear"; a earlier: "disappear")
  scramble  each epoch is cut in two halves (alternating pixel sets; alternating exposures if one pixel set); S = half of a + half
            of b, R = the other halves (4 combinations per pair).  A source present in one epoch only cannot pass.
  split     S = one half of an epoch, R = the other half (both directions); pixel-set rule relaxed to 1 (stated in the counts file).
Outputs in work/transients2/<field>/<tag>/: counts.csv, cand_T.parquet, cand_F.parquet, exposures.csv, depth.csv"""
import gc, sys, os, json, time, itertools, argparse, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t2lib as T
from fields2 import FIELDS
from scipy.spatial import cKDTree
ap = argparse.ArgumentParser(); ap.add_argument("field"); ap.add_argument("cuts"); ap.add_argument("tag")
ap.add_argument("--filters", default=""); ap.add_argument("--kinds", default="real,scramble,split"); ap.add_argument("--inject", default="")
ap.add_argument("--max-pairs", type=int, default=0); ap.add_argument("--blind", action="store_true", help="do not print real-comparison counts (tuning stage)")
a = ap.parse_args()
C = json.load(open(a.cuts)); cfg = FIELDS[a.field]; kinds = a.kinds.split(",")
out = "work/transients2/%s/%s" % (a.field, a.tag); os.makedirs(out, exist_ok=True)
P = lambda *x: print(*x, flush=True)
E, FP = T.load_exposures(cfg["progs"], cfg.get("box"))
ra0, dec0 = float(E.cra.mean()), float(E.cdec.mean())
MINPIX = cfg.get("min_pixsets", C["min_pixsets"])
# halves within each (filter, epoch)
E["half"] = 0
# halves within each (filter, epoch): exposures are first grouped into "tiles" (pointing centres within 4 arcmin, friends of friends) so
# that both halves cover the same sky; within a tile the pixel sets alternate in time order (the exposures alternate if one pixel set)
from scipy.sparse import coo_matrix as _coo
from scipy.sparse.csgraph import connected_components as _cc
for (f, ep), g in E.groupby(["filt", "epoch"]):
    u = np.c_[g.cra.values * np.cos(np.radians(g.cdec.values)) * 60.0, g.cdec.values * 60.0]
    pr = cKDTree(u).query_pairs(4.0, output_type="ndarray"); tile = _cc(_coo((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(g), len(g))), directed=False)[1]
    for tl in np.unique(tile):
        gg = g[tile == tl].sort_values("mjd"); ps = gg.pixset.drop_duplicates().tolist()
        if len(ps) >= 2: E.loc[gg.index, "half"] = gg.pixset.map({p: i % 2 for i, p in enumerate(ps)}).values
        else: E.loc[gg.index, "half"] = np.arange(len(gg)) % 2
E.to_csv(out + "/exposures.csv")
json.dump(dict(ra0=ra0, dec0=dec0, cuts=C, field=a.field, min_pixsets=MINPIX), open(out + "/run.json", "w"))
ep_info = E.groupby("epoch").agg(date=("date", "first"), mjd=("mjd", "mean")).reset_index()
P("field %s: %d exposures, %d epochs: %s" % (a.field, len(E), len(ep_info), " ".join(ep_info.date)))
filters = a.filters.split(",") if a.filters else sorted(E.filt.unique())
INJ = pd.read_parquet(a.inject) if a.inject else None

def comparisons(e):
    """e: exposures of one filter.  yields (name, kind, Smask over E.index, Rmask, epoch_a, epoch_b, minpix)"""
    eps = sorted(e.epoch.unique()); n = len(E); idx = E.index.values
    def mask(sel):   # sel: list of (epoch, half or None)
        m = np.zeros(n, bool)
        for ep, h in sel:
            mm = (e.epoch == ep) if h is None else ((e.epoch == ep) & (e.half == h))
            m[e.index[mm.values]] = True
        return m
    pairs = list(itertools.combinations(eps, 2))
    # many-epoch fields: every epoch against the first and against the last epoch of that filter, plus adjacent epochs (rule fixed in the cuts file)
    if len(eps) > C.get("all_pairs_max_epochs", 4):
        pairs = sorted({(eps[0], x) for x in eps[1:]} | {(x, eps[-1]) for x in eps[:-1]} | ({(x, y) for x, y in zip(eps[:-1], eps[1:])} if C.get("adjacent_pairs", True) else set()))
    if a.max_pairs and len(pairs) > a.max_pairs: pairs = pairs[:a.max_pairs]
    nscr = 4 if len(pairs) <= 3 else 2          # scrambles per pair (k = 0,1 are the S/R swap of each other, as appear/disappear are)
    for x, y in pairs:
        if "real" in kinds:
            yield ("appear_%d_vs_%d" % (y, x), "real", mask([(y, None)]), mask([(x, None)]), y, x, MINPIX)
            yield ("disappear_%d_vs_%d" % (x, y), "real", mask([(x, None)]), mask([(y, None)]), x, y, MINPIX)
        if "scramble" in kinds:
            for k, (S, R) in enumerate([([(x, 0), (y, 0)], [(x, 1), (y, 1)]), ([(x, 1), (y, 1)], [(x, 0), (y, 0)]),
                                        ([(x, 0), (y, 1)], [(x, 1), (y, 0)]), ([(x, 1), (y, 0)], [(x, 0), (y, 1)])][:nscr]):
                yield ("scramble%d_%d_%d" % (k, x, y), "scramble", mask(S), mask(R), x, y, MINPIX)
    if "split" in kinds:
        for x in eps:
            yield ("split_%d_0v1" % x, "split", mask([(x, 0)]), mask([(x, 1)]), x, x, 1)
            yield ("split_%d_1v0" % x, "split", mask([(x, 1)]), mask([(x, 0)]), x, x, 1)

counts = []; TT = []; FF = []; depth = []
for filt in filters:
    t0 = time.time(); e = E[E.filt == filt]
    if e.epoch.nunique() < 2 and "split" not in kinds: continue
    d = T.load_filter(E, filt, ra0, dec0)
    if not len(d): continue
    if INJ is not None:        # catalogue-level injections: rows appended (new sources) or fluxes modified (on-host), see 08_inject.py
        from importlib import import_module
        d = import_module("injlib").apply(d, INJ[INJ.filt == filt], E, ra0, dec0)
    noise = T.exposure_noise(d, E)
    dn = noise.merge(E[["epoch", "date"]], left_on="ie", right_index=True).groupby("epoch").agg(date=("date", "first"), sig1_med=("sig1", "median"), ndetexp=("sig1", "size")).reset_index()
    dn["filt"] = filt; dn["m5_single"] = T.abmag(5 * dn.sig1_med); depth.append(dn)
    good = T.good_mask(d, C)
    P("%s: %d exposures, %d rows, %d good (%.1f s)" % (filt, len(e), len(d), good.sum(), time.time() - t0))
    G = d[good].reset_index(drop=True); d = d[["xi", "eta", "xic", "etac", "ie"]].copy(); del good; gc.collect()
    oid, ox, oy = T.associate(G.xi.values, G.eta.values, G.ie.values, C["r_assoc"])
    G["obj"] = oid; N = len(ox)
    pix_of = E.pixset.reindex(range(E.index.max() + 1)).fillna(-1).astype(int).values
    G["pixset"] = pix_of[G.ie.values]
    # ---- relative flux scale per detector-exposure (bright compact sources)
    b = G[(G.sn_psf > 50) & (~G.is_extended.astype(bool)) & ((G.image_flags.values & 2) == 0)]
    if len(b) > 1000:
        ref = b.groupby("obj").aper04_flux.agg(["median", "size"]); ref = ref[ref["size"] >= 3]["median"]
        bb = b[b.obj.isin(ref.index)]; rat = (bb.aper04_flux / bb.obj.map(ref)).groupby([bb.ie, bb.det]).agg(["median", "size"])
        rat = rat[rat["size"] >= 15]["median"].rename("zp").reset_index()
        G = G.merge(rat, on=["ie", "det"], how="left"); G["zp"] = G.zp.fillna(1.0).clip(0.7, 1.4)
    else: G["zp"] = 1.0
    for c in ("psf_flux", "aper02_flux", "aper04_flux", "aper08_flux", "psf_flux_err", "aper02_flux_err", "aper04_flux_err", "aper08_flux_err"): G[c] = G[c] / G.zp
    # ---- any-quality rows near objects (psf position and centroid position)
    otree = cKDTree(np.c_[ox, oy]); ar = []
    for xs, ys in ((d.xi.values, d.eta.values), (d.xic.values, d.etac.values)):
        ok = np.isfinite(xs) & np.isfinite(ys)
        dist, j = otree.query(np.c_[xs[ok], ys[ok]], k=3, distance_upper_bound=C["r_absent"])
        for k in range(3):
            h = np.isfinite(dist[:, k]); ar.append(np.c_[j[h, k], d.ie.values[ok][h]])
    AR = np.unique(np.concatenate(ar), axis=0); AR_obj = AR[:, 0]; AR_ie = AR[:, 1]
    # ---- on-capable objects and their coverage
    ng_tot = np.bincount(G.obj.values, minlength=N)
    cap = np.flatnonzero(ng_tot >= C["n_on"])
    cov = T.coverage_table(ox[cap], oy[cap], E, FP, filt, ra0, dec0, C["foot_margin"], noise)
    cov_obj = cap[cov.ip.values].astype(np.int64); cov_ie = cov.ie.values.astype(np.int32); cov_sig = cov.sig1.fillna(np.inf).values.astype(np.float32); cov_pix = pix_of[cov_ie].astype(np.int32)
    ncovrows = len(cov); del cov; gc.collect()
    P("   %d objects, %d on-capable, coverage rows %d, any-rows %d (%.1f s)" % (N, len(cap), ncovrows, len(AR), time.time() - t0))
    g_obj = G.obj.values; g_ie = G.ie.values; g_pix = G.pixset.values
    wp = 1.0 / G.psf_flux_err.values.astype(np.float64) ** 2; fpw = G.psf_flux.values * wp
    AP = {}
    for nm in ("aper02", "aper04", "aper08"):
        f = G[nm + "_flux"].values.astype(np.float64); er = G[nm + "_flux_err"].values.astype(np.float64); okf = np.isfinite(f) & np.isfinite(er) & (er > 0)
        AP[nm] = (np.where(okf, f, 0.0), np.where(okf, 1.0 / np.where(okf, er, 1.0) ** 2, 0.0), np.where(okf, f, np.inf), np.where(okf, f, -np.inf))
    nmax = E.index.max() + 1
    for name, kind, Sm, Rm, ea, eb, minpix in comparisons(e):
        Sx = np.zeros(nmax, bool); Sx[E.index.values] = Sm; Rx = np.zeros(nmax, bool); Rx[E.index.values] = Rm
        if Sx.sum() < 2 or Rx.sum() < 2: continue
        inS = Sx[g_ie]; inR = Rx[g_ie]
        nS = np.bincount(g_obj[inS], minlength=N)
        key = np.unique(g_obj[inS] * 100000 + g_pix[inS]); npS = np.bincount(key // 100000, minlength=N)
        on = (nS >= C["n_on"]) & (npS >= minpix)
        aR = np.bincount(AR_obj[Rx[AR_ie]], minlength=N)
        with np.errstate(invalid="ignore", divide="ignore"):
            fon = np.bincount(g_obj[inS], fpw[inS], minlength=N) / np.bincount(g_obj[inS], wp[inS], minlength=N)
        # ---------- T channel
        c0 = on & (aR == 0); cid = np.flatnonzero(c0)
        m = c0[cov_obj] & Rx[cov_ie]
        deep = m & (fon[cov_obj] / cov_sig >= C["absent_expected_sn"])
        nRcov = np.bincount(cov_obj[m], minlength=N); nRdeep = np.bincount(cov_obj[deep], minlength=N)
        key = np.unique(cov_obj[deep] * 100000 + cov_pix[deep]); npRdeep = np.bincount(key // 100000, minlength=N)
        npR_avail = len(np.unique(pix_of[np.flatnonzero(Rx)]))
        sel = c0 & (nRdeep >= 2) & (npRdeep >= min(minpix, npR_avail))
        # tested = on sources with enough deep R coverage irrespective of aR (denominator); cheap proxy: on & covered by >= 2 R exposures
        m2 = on[cov_obj] & Rx[cov_ie]; ntest = int((np.bincount(cov_obj[m2], minlength=N) >= 2).sum())
        sid = np.flatnonzero(sel)
        if len(sid):
            gs = G[inS & sel[g_obj]]
            agg = gs.groupby("obj").agg(sn_min=("sn_psf", "min"), sn_med=("sn_psf", "median"), sn_ap2=("sn_ap2", "median"), sharp=("sharpness", "median"), ext=("is_extended", "mean"),
                                        fwhm=("fwhm", "median"), flags_or=("image_flags", lambda v: int(np.bitwise_or.reduce(v.values))), flags_and=("image_flags", lambda v: int(np.bitwise_and.reduce(v.values))),
                                        psf_flags=("psf_flags", "max"), warn=("warning_flags", "max"), sd_xi=("xi", "std"), sd_eta=("eta", "std"), xmed=("x_psf", "median"), ymed=("y_psf", "median"),
                                        det=("det", "first"), f_ap4=("aper04_flux", "median"), f_ap8=("aper08_flux", "median")).reindex(sid)
            mS = sel[cov_obj] & Sx[cov_ie]; nScov = np.bincount(cov_obj[mS], minlength=N); aS = np.bincount(AR_obj[Sx[AR_ie]], minlength=N)   # S exposures covering the object; S exposures with any row there
            t = pd.DataFrame(dict(obj=sid, xi=ox[sid], eta=oy[sid], nS=nS[sid], npS=npS[sid], f_on=fon[sid], nRcov=nRcov[sid], nRdeep=nRdeep[sid], npRdeep=npRdeep[sid], nScov=nScov[sid], nSany=aS[sid]))
            t = pd.concat([t, agg.reset_index(drop=True)], axis=1); t["comparison"] = name; t["kind"] = kind; t["filt"] = filt; t["ea"] = ea; t["eb"] = eb
            mm = sel[cov_obj] & Rx[cov_ie]; cs = pd.DataFrame(dict(obj=cov_obj[mm], sig=cov_sig[mm])).sort_values(["obj", "sig"])
            cs["k"] = cs.groupby("obj").cumcount(); s2 = cs[cs.k == 1].set_index("obj").sig; t["exp_sn2"] = (t.f_on / t.obj.map(s2)).values          # S/N the source would have in the 2nd-deepest R exposure
            rr = Rx[d.ie.values]; okr = rr & np.isfinite(d.xi.values) & np.isfinite(d.eta.values)
            if okr.any():
                dd1, _ = cKDTree(np.c_[d.xi.values[okr], d.eta.values[okr]]).query(np.c_[t.xi, t.eta], k=1, distance_upper_bound=3.0)
                okc = rr & np.isfinite(d.xic.values) & np.isfinite(d.etac.values)
                dd2, _ = cKDTree(np.c_[d.xic.values[okc], d.etac.values[okc]]).query(np.c_[t.xi, t.eta], k=1, distance_upper_bound=3.0)
                t["dR"] = np.minimum(dd1, dd2)
            else: t["dR"] = np.inf
            TT.append(t)
        # ---------- F channel
        nF = 0; ntF = 0
        if C.get("do_F", True):
            nR = np.bincount(g_obj[inR], minlength=N); both = (nS >= 2) & (nR >= 2); ntF = int(both.sum())
            key = np.unique(g_obj[inR] * 100000 + g_pix[inR]); npR = np.bincount(key // 100000, minlength=N)
            best = np.zeros(N); bsig = np.zeros(N); bdm = np.zeros(N); bap = np.zeros(N, int); res = {}
            for ia, nm in enumerate(("aper02", "aper04", "aper08")):
                f, w, fmin, fmax = AP[nm]
                with np.errstate(invalid="ignore", divide="ignore"):
                    wS = np.bincount(g_obj[inS], w[inS], minlength=N); wR = np.bincount(g_obj[inR], w[inR], minlength=N)
                    fS = np.bincount(g_obj[inS], (f * w)[inS], minlength=N) / wS; fR = np.bincount(g_obj[inR], (f * w)[inR], minlength=N) / wR
                    sg = (fS - fR) / np.sqrt(1 / wS + 1 / wR + (C["fc_sys"] * fS) ** 2 + (C["fc_sys"] * fR) ** 2)
                    dm = -2.5 * np.log10(fS / fR)
                mnS = np.full(N, np.inf); np.minimum.at(mnS, g_obj[inS], fmin[inS]); mxS = np.full(N, -np.inf); np.maximum.at(mxS, g_obj[inS], fmax[inS])
                mnR = np.full(N, np.inf); np.minimum.at(mnR, g_obj[inR], fmin[inR]); mxR = np.full(N, -np.inf); np.maximum.at(mxR, g_obj[inR], fmax[inR])
                sepd = ((sg > 0) & (mnS > mxR)) | ((sg < 0) & (mxS < mnR))
                with np.errstate(invalid="ignore", divide="ignore"):       # gap between the two sets in units of the single-exposure error
                    gap = np.where(sg > 0, mnS - mxR, mnR - mxS) / np.sqrt(nS / wS + nR / wR)
                res[nm] = (fS, fR, sg, dm, sepd, gap)
            for ia, (nm, nxt) in enumerate((("aper02", "aper04"), ("aper04", "aper08"), ("aper08", None))):
                if (2, 4, 8)[ia] not in C.get("fc_apertures", [2, 4]): continue
                fS, fR, sg, dm, sepd, gap = res[nm]
                ok = both & sepd & (np.abs(sg) >= C["fc_sig"]) & (np.abs(dm) >= C["fc_dmag"]) & (fS > 0) & (fR > 0)
                if nxt is not None: ok &= (np.sign(res[nxt][2]) == np.sign(sg)) & (np.abs(res[nxt][2]) >= C["fc_next_sig"])
                else: ok &= (np.sign(res["aper04"][2]) == np.sign(sg))
                upd = ok & (np.abs(sg) > np.abs(bsig)); bsig[upd] = sg[upd]; bdm[upd] = dm[upd]; bap[upd] = (2, 4, 8)[ia]
            fid = np.flatnonzero(bap > 0); nF = len(fid)
            if nF:
                gs = G[inS & (bap > 0)[g_obj]]
                agg = gs.groupby("obj").agg(sn_med=("sn_psf", "median"), sharp=("sharpness", "median"), ext=("is_extended", "mean"), fwhm=("fwhm", "median"),
                                            flags_or=("image_flags", lambda v: int(np.bitwise_or.reduce(v.values))), det=("det", "first")).reindex(fid)
                t = pd.DataFrame(dict(obj=fid, xi=ox[fid], eta=oy[fid], nS=nS[fid], nR=nR[fid], npS=npS[fid], npR=npR[fid], sig=bsig[fid], dmag=bdm[fid], ap=bap[fid],
                                      f2S=res["aper02"][0][fid], f2R=res["aper02"][1][fid], f4S=res["aper04"][0][fid], f4R=res["aper04"][1][fid], f8S=res["aper08"][0][fid], f8R=res["aper08"][1][fid],
                                      s2=res["aper02"][2][fid], s4=res["aper04"][2][fid], s8=res["aper08"][2][fid],
                                      g2=res["aper02"][5][fid], g4=res["aper04"][5][fid], sep2=res["aper02"][4][fid], sep4=res["aper04"][4][fid]))
                t = pd.concat([t, agg.reset_index(drop=True)], axis=1); t["comparison"] = name; t["kind"] = kind; t["filt"] = filt; t["ea"] = ea; t["eb"] = eb
                FF.append(t)
        counts.append(dict(comparison=name, kind=kind, filt=filt, ea=ea, eb=eb, nSexp=int(Sx.sum()), nRexp=int(Rx.sum()), minpix=minpix, n_on=int(on.sum()), n_tested=ntest,
                           n_on_noRrow=int(c0.sum()), n_T=int(sel.sum()), n_F_tested=ntF, n_F=nF))
    P("   %s done: %d comparisons (%.1f s)" % (filt, sum(1 for c in counts if c["filt"] == filt), time.time() - t0))
    del d, G
counts = pd.DataFrame(counts); counts.to_csv(out + "/counts.csv", index=False)
pd.concat(depth).to_csv(out + "/depth.csv", index=False)
for nm, L in (("T", TT), ("F", FF)):
    t = pd.concat(L, ignore_index=True) if L else pd.DataFrame()
    if len(t): t["ra"], t["dec"] = T.tan_deproject(t.xi, t.eta, ra0, dec0)
    t.to_parquet(out + "/cand_%s.parquet" % nm)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
if len(counts): P((counts[counts.kind != "real"] if a.blind else counts).groupby(["kind", "filt"]).agg(ncomp=("comparison", "size"), n_on=("n_on", "sum"), n_tested=("n_tested", "sum"), n_T=("n_T", "sum"), n_F_tested=("n_F_tested", "sum"), n_F=("n_F", "sum")).to_string())
