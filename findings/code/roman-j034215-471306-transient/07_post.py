"""Second search, selection stage: apply the frozen candidate-level cuts to the output of 05_search.py, build cross-filter tiers,
Gaia bright-star flags, merge epoch pairs into unique sky positions, count real versus controls at each cut, and report which
known transients are recovered.
usage: 07_post.py <field> <tag> [--blind]     (--blind: print controls and known-transient rows only; nothing about other real rows)
outputs in work/transients2/<field>/<tag>/: post_T.parquet, post_F.parquet (row level, all kinds, with pass flags),
   cutflow_T.csv, cutflow_F.csv, pos_T_<kind>.csv, pos_F_<kind>.csv (unique positions), known_recovery.csv, star_control_F.csv"""
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t2lib as T
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
field, tag = sys.argv[1], sys.argv[2]; blind = "--blind" in sys.argv
out = "work/transients2/%s/%s" % (field, tag); run = json.load(open(out + "/run.json")); C = run["cuts"]; ra0, dec0 = run["ra0"], run["dec0"]
E = pd.read_csv(out + "/exposures.csv", index_col=0); cnt = pd.read_csv(out + "/counts.csv")
epd = E.groupby("epoch").date.first().to_dict(); epm = E.groupby("epoch").mjd.mean().to_dict()
Tc = pd.read_parquet(out + "/cand_T.parquet"); Fc = pd.read_parquet(out + "/cand_F.parquet")
kn = pd.read_csv("work/transients2/known/known_transients.csv"); kx, ky = T.tan_project(kn.ra, kn.dec, ra0, dec0)
P = print
def fof(xy, r):
    if len(xy) == 0: return np.zeros(0, int)
    pr = cKDTree(xy).query_pairs(r, output_type="ndarray")
    return connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(xy), len(xy))), directed=False)[1]
# ---------------- Gaia (bright-star flag; proper-motion stars for the F-channel star control)
gf = "work/transients2/%s/gaia.csv" % field
G = pd.read_csv(gf) if os.path.exists(gf) else None
def star_flags(t):
    if G is None or not len(t): return np.zeros(len(t), bool), np.full(len(t), np.inf), np.zeros(len(t), bool)
    gx, gy = T.tan_project(G.ra, G.dec, ra0, dec0); veto = np.zeros(len(t), bool)
    for lo, hi, rad in C["star_veto"]:
        m = ((G.gmag >= lo) & (G.gmag < hi)).values
        if m.any(): veto |= cKDTree(np.c_[gx[m], gy[m]]).query(np.c_[t.xi, t.eta])[0] < rad
    d, j = cKDTree(np.c_[gx, gy]).query(np.c_[t.xi, t.eta]); pmsig = (G.pm / G.pm_error).fillna(0).values; plxsig = (G.parallax / G.parallax_error).fillna(0).values
    isstar = (d < 0.5) & ((pmsig[j] > 5) | (plxsig[j] > 5))
    return veto, d, isstar
# ================= T channel =================
if len(Tc):
    # AM5: the density of T3 is counted among rows that already pass T1, T2 and T4 (in fields with many exposures per epoch the T0 list
    # is dominated by threshold flickers, and a density counted on it removes everything)
    pre = ((Tc.sn_min >= C["t_sn_min"]) & (Tc.exp_sn2 >= C["t_exp_sn2"]) & (Tc.nS >= C["t_nS_frac"] * Tc.nScov)).values
    dens = np.zeros(len(Tc), int)
    for name, idx in Tc.groupby("comparison").indices.items():
        xy = Tc[["xi", "eta"]].values[idx]; sub = pre[idx]
        if not sub.any(): continue
        tr = cKDTree(xy[sub])
        dens[idx] = np.array([len(a_) for a_ in tr.query_ball_point(xy, C["t_dens_radius"])]) - np.array([len(a_) for a_ in tr.query_ball_point(xy, 1.5)])
    Tc["dens"] = dens
    Tc["veto_star"], Tc["d_gaia"], Tc["gaia_star"] = star_flags(Tc)
    steps = [("T0 present in S, absent in R (deep)", np.ones(len(Tc), bool)),
             ("T1 min S/N of the S detections", Tc.sn_min >= C["t_sn_min"]),
             ("T2 expected S/N in 2nd-deepest R exposure", Tc.exp_sn2 >= C["t_exp_sn2"]),
             ("T4 detected in most covering S exposures", Tc.nS >= C["t_nS_frac"] * Tc.nScov),
             ("T3 candidate density (AM5: among rows passing T1, T2, T4)", Tc.dens <= C["t_dens_max"]),
             ("T5 fwhm", Tc.fwhm < np.where(Tc.sn_med < C["t_fwhm_bright_sn"], C["t_fwhm_max"], C["t_fwhm_max_bright"])),
             ("T6 sharpness", (Tc.sharp >= C["t_sharp_lo"]) & (Tc.sharp <= C["t_sharp_hi"])),
             ("T7 position scatter", (Tc.sd_xi.fillna(0) < C["t_possd_max"]) & (Tc.sd_eta.fillna(0) < C["t_possd_max"])),
             ("T8 bright-star veto", ~Tc.veto_star)]
    ok = np.ones(len(Tc), bool); flow = []
    for nm, m in steps:
        ok &= np.asarray(m); Tc["pass_" + nm.split()[0]] = ok.copy()
        flow.append(dict(step=nm, **{k: int((ok & (Tc.kind == k)).sum()) for k in ("real", "scramble", "split")}))
    Tc["pass"] = ok
    # tiers: same comparison, positions within r_xfilt
    grp = np.full(len(Tc), -1); n = 0; sel = Tc[ok]
    for name, idx in sel.groupby("comparison").indices.items():
        lab = fof(sel[["xi", "eta"]].values[idx], C["r_xfilt"]); grp[np.flatnonzero(ok)[idx]] = lab + n; n += lab.max() + 1
    Tc["grp"] = grp; nf = Tc[ok].groupby("grp").filt.nunique(); Tc["nfilt"] = Tc.grp.map(nf).fillna(0).astype(int)
    strict1 = (Tc.sn_min >= C["t2_sn_min"]) & (Tc.exp_sn2 >= C["t2_exp_sn"]) & (Tc.nS >= Tc.nScov) & (Tc.ext <= C["t_ext_max"])
    Tc["tier"] = np.where(~ok, 0, np.where(Tc.nfilt >= 2, 1, np.where(strict1, 2, 3)))
    for tr_, lab_ in ((1, "tier 1 (>=2 filters) [positions per comparison]"), (2, "tier 2 (1 filter, strict S/N) [positions per comparison]"), (3, "tier 3 (1 filter, rest) [positions per comparison]")):
        flow.append(dict(step=lab_, **{k: int(Tc[(Tc.tier == tr_) & (Tc.kind == k)].grp.nunique()) for k in ("real", "scramble", "split")}))
    flow = pd.DataFrame(flow); ncmp = cnt.groupby("kind").comparison.nunique()
    flow["scramble_per_real"] = (flow.scramble * ncmp.get("real", 0) / max(1, ncmp.get("scramble", 1))).round(1)
    flow.to_csv(out + "/cutflow_T.csv", index=False); Tc.to_parquet(out + "/post_T.parquet")
    P("T cut flow (comparisons: %s)" % ncmp.to_dict()); P((flow.drop(columns=["real"]) if blind else flow).to_string(index=False))
    # unique positions per kind (tiers 1,2), merged over comparisons within 0.3"
    for kind in ("real", "scramble", "split"):
        s = Tc[(Tc.kind == kind) & Tc.tier.isin([1, 2])].copy()
        if not len(s): pd.DataFrame().to_csv(out + "/pos_T_%s.csv" % kind); continue
        s["pos"] = fof(s[["xi", "eta"]].values, 0.3); rows = []
        for p_, g in s.groupby("pos"):
            comps = sorted(set(g.comparison)); on = sorted(set(g.ea)); off = sorted(set(g.eb))
            d = dict(pos=p_, xi=g.xi.mean(), eta=g.eta.mean(), tier=int(g.tier.min()), nfilt=g.filt.nunique(), filters=",".join(sorted(set(g.filt))), ncomp=len(comps),
                     on_epochs=",".join(epd[e] for e in on) if kind != "split" else "", off_epochs=",".join(epd[e] for e in off) if kind != "split" else "",
                     direction=",".join(sorted({c.split("_")[0] for c in comps})), sn_med=g.sn_med.max(), sn_min=g.sn_min.min(), mag_on=T.abmag(g.f_on.median()), exp_sn2=g.exp_sn2.max(),
                     dR_min=g.dR.min(), ext=g.ext.mean(), sharp=g.sharp.median(), fwhm=g.fwhm.median(), dens=int(g.dens.max()), gaia_star=bool(g.gaia_star.any()), d_gaia=g.d_gaia.min(),
                     flags_or=int(np.bitwise_or.reduce(g.flags_or.values.astype(np.int64))), comparisons=";".join(comps[:12]))
            rows.append(d)
        o = pd.DataFrame(rows); o["ra"], o["dec"] = T.tan_deproject(o.xi, o.eta, ra0, dec0); o["cls"] = np.where(o.ext <= C["t_ext_max"], "A", "B")      # A = compact in most detections, B = flagged extended (label, not a veto)
        o.to_csv(out + "/pos_T_%s.csv" % kind, index=False)
        if not (blind and kind == "real"): P("  T unique positions, %s: tier1 %d, tier2 %d (class A %d, B %d)" % (kind, (o.tier == 1).sum(), (o.tier == 2).sum(), (o.cls == "A").sum(), (o.cls == "B").sum()))
# ================= F channel =================
if len(Fc):
    Fc = Fc[~Fc.comparison.str.startswith("disappear") & ~Fc.comparison.str.startswith("scramble1") & ~Fc.comparison.str.startswith("scramble3") & ~Fc.comparison.str.endswith("1v0")].copy()
    Fc["veto_star"], Fc["d_gaia"], Fc["gaia_star"] = star_flags(Fc)
    same = np.sign(Fc.s2) == np.sign(Fc.s4); S5 = same & (Fc.s2.abs() >= C["f_s_min"]) & (Fc.s4.abs() >= C["f_s_min"])
    with np.errstate(invalid="ignore", divide="ignore"):
        d2, d4, d8 = Fc.f2S - Fc.f2R, Fc.f4S - Fc.f4R, Fc.f8S - Fc.f8R; s8 = (d8 / Fc.s8).abs(); r24 = d2 / d4
        psfd = (r24 >= C["f_psf_r24"][0]) & (r24 <= C["f_psf_r24"][1]) & (((d8 - 1.1 * d4) / s8).abs() <= C["f_psf_k8"])
    P2 = (Fc.npS >= 2) & (Fc.npR >= 2)
    clean = (Fc.flags_or.values.astype(np.int64) & ((1 << 11) | (1 << 12) | (1 << 30))) == 0
    pos = (Fc.f2S > 0) & (Fc.f2R > 0) & (Fc.f4S > Fc.f2S) & (Fc.f4R > Fc.f2R) & (Fc.f8S > 0.9 * Fc.f4S) & (Fc.f8R > 0.9 * Fc.f4R)
    S8 = same & (Fc.s2.abs() >= C["f_p1_s_min"]) & (Fc.s4.abs() >= C["f_p1_s_min"])
    P1 = ~P2 & clean & pos & S8 & (Fc.g2 >= C["f_p1_gap"]) & (Fc.g4 >= C["f_p1_gap"])
    Fc["P"] = np.where(P2, 2, 1)
    steps = [("F0 flux change, complete separation", np.ones(len(Fc), bool)),
             ("F1 0.2 and 0.4 arcsec apertures >= 5 sigma, same sign", S5),
             ("F2 point-like difference", psfd),
             ("F3 class P2, or class P1 with its extra conditions", P2 | P1),
             ("F4 bright-star veto", ~Fc.veto_star)]
    ok = np.ones(len(Fc), bool); flow = []
    for nm, m in steps:
        ok &= np.asarray(m); flow.append(dict(step=nm, **{k: int((ok & (Fc.kind == k)).sum()) for k in ("real", "scramble", "split")}))
    Fc["pass"] = ok; Fc["strict"] = ok & P2 & (Fc.s2.abs() >= C["f_t2_s_min"]) & (Fc.s4.abs() >= C["f_t2_s_min"]) & (Fc.g2 >= C["f_t2_gap"]) & (Fc.g4 >= C["f_t2_gap"])
    grp = np.full(len(Fc), -1); n = 0; sel = Fc[ok]; sg = np.sign(sel.sig.values)
    for (name, s_), idx in sel.groupby(["comparison", sg]).indices.items():
        lab = fof(sel[["xi", "eta"]].values[idx], C["r_xfilt"]); grp[np.flatnonzero(ok)[idx]] = lab + n; n += lab.max() + 1
    Fc["grp"] = grp; okP2 = ok & P2.values; okP1 = ok & ~P2.values
    nf2 = Fc[okP2].groupby("grp").filt.nunique(); nf1 = Fc[okP1].groupby("grp").filt.nunique(); nfs = Fc[Fc.strict].groupby("grp").filt.nunique()
    Fc["nfilt"] = Fc.grp.map(Fc[ok].groupby("grp").filt.nunique()).fillna(0).astype(int)
    Fc["nfP2"] = Fc.grp.map(nf2).fillna(0).astype(int); Fc["nfP1"] = Fc.grp.map(nf1).fillna(0).astype(int); Fc["nfilt_strict"] = Fc.grp.map(nfs).fillna(0).astype(int)
    Fc["tier"] = np.where(~ok, 0, np.where(Fc.nfP2 >= 2, 1, np.where((Fc.nfP1 >= C["f_p1_nfilt"]) | (Fc.nfilt_strict >= 1), 2, 3)))
    for tr_, lab_ in ((1, "tier 1 (P2, >=2 filters) [positions per comparison]"), (2, "tier 2 (P1 >=3 filters, or P2 one filter strict) [positions per comparison]"), (3, "tier 3 (rest) [positions per comparison]")):
        flow.append(dict(step=lab_, **{k: int(Fc[(Fc.tier == tr_) & (Fc.kind == k)].grp.nunique()) for k in ("real", "scramble", "split")}))
    flow = pd.DataFrame(flow); ncmp = Fc.groupby("kind").comparison.nunique(); nreal = cnt[cnt.kind == "real"].comparison.nunique() // 2
    flow["scramble_per_real"] = (flow.scramble * nreal / max(1, cnt[cnt.kind == "scramble"].comparison.nunique() // 2)).round(1)
    flow.to_csv(out + "/cutflow_F.csv", index=False); Fc.to_parquet(out + "/post_F.parquet")
    P("\nF cut flow (one ordering per pair)")
    P((flow.drop(columns=["real"]) if blind else flow).to_string(index=False))
    # star control: Gaia stars with significant proper motion or parallax are Galactic; their F rate in REAL pairs = false-positive rate per tested source
    r = Fc[(Fc.kind == "real")]
    sc = dict(n_real_rows_gaia_star_pass=int((r.gaia_star & r["pass"]).sum()), n_real_positions_gaia_star_tier12=int(r[r.gaia_star & r.tier.isin([1, 2])].grp.nunique()))
    json.dump(sc, open(out + "/star_control_F.json", "w")); P("  star control (real pairs, Gaia PM/parallax stars): %s" % sc)
    for kind in ("real", "scramble", "split"):
        s = Fc[(Fc.kind == kind) & Fc.tier.isin([1, 2])].copy()
        if not len(s): pd.DataFrame().to_csv(out + "/pos_F_%s.csv" % kind); continue
        s["pos"] = fof(s[["xi", "eta"]].values, 0.3); rows = []
        for p_, g in s.groupby("pos"):
            b = g.loc[g.sig.abs().idxmax()]; comps = sorted(set(g.comparison))
            rows.append(dict(pos=p_, xi=g.xi.mean(), eta=g.eta.mean(), tier=int(g.tier.min()), nfilt=g.filt.nunique(), filters=",".join(sorted(set(g.filt))), ncomp=len(comps),
                             best_pair="%s -> %s" % (epd[b.eb], epd[b.ea]) if kind != "split" else b.comparison, best_filt=b.filt, sig=b.sig, dmag=b.dmag, ap=int(b.ap), mag4_S=T.abmag(b.f4S), mag4_R=T.abmag(b.f4R),
                             dflux4=b.f4S - b.f4R, sn_med=g.sn_med.max(), ext=g.ext.mean(), fwhm=g.fwhm.median(), P=int(g.P.max()), gaia_star=bool(g.gaia_star.any()), d_gaia=g.d_gaia.min(),
                             n_strict=int(g.strict.sum()), comparisons=";".join(comps[:12])))
        o = pd.DataFrame(rows); o["ra"], o["dec"] = T.tan_deproject(o.xi, o.eta, ra0, dec0)
        o["rank"] = (-o.nfilt * 1000 - o.sig.abs()).rank(method="first").astype(int)
        o.sort_values("rank").to_csv(out + "/pos_F_%s.csv" % kind, index=False)
        if not (blind and kind == "real"): P("  F unique positions, %s: tier1 %d, tier2 %d; Gaia stars %d; brightening %d fading %d" % (kind, (o.tier == 1).sum(), (o.tier == 2).sum(), o.gaia_star.sum(), (o.sig > 0).sum(), (o.sig < 0).sum()))
# ================= known transients =================
rows = []
from fields2 import FIELDS
_E, _FP = T.load_exposures(FIELDS[field]["progs"], FIELDS[field].get("box")); _n = np.zeros(len(kn), int)
for _f in sorted(_E.filt.unique()):
    _c = T.coverage_table(np.asarray(kx), np.asarray(ky), _E, _FP, _f, ra0, dec0, 0.0)
    if len(_c): _n = np.maximum(_n, np.bincount(_c.ip.values.astype(int), minlength=len(kn)))
inside = _n >= 2
for k in np.flatnonzero(inside):
    d = dict(id=kn.id[k], kind=kn.kind[k])
    for ch, t in (("T", Tc), ("F", Fc)):
        if not len(t): continue
        r = t[t.kind == "real"]; m = r[np.hypot(r.xi - kx[k], r.eta - ky[k]) < 0.5]
        d[ch + "_rows"] = len(m); d[ch + "_pass_rows"] = int(m["pass"].sum()) if len(m) else 0; d[ch + "_tier"] = int(m[m.tier > 0].tier.min()) if len(m) and (m.tier > 0).any() else 0
        d[ch + "_filters"] = ",".join(sorted(set(m[m["pass"]].filt))) if len(m) else ""
        if len(m) and ch == "T" and not m["pass"].any():
            f = [c for c in m.columns if c.startswith("pass_")]; d["T_fails_at"] = ",".join(sorted({next((c[5:] for c in f if not r_[c]), "?") for _, r_ in m.iterrows()}))
        if len(m) and ch == "F": d["F_best"] = "%s sig %.1f dmag %.2f" % (m.loc[m.sig.abs().idxmax()].filt, m.sig.abs().max(), m.loc[m.sig.abs().idxmax()].dmag)
    d["recovered"] = bool((d.get("T_tier", 0) in (1, 2)) or (d.get("F_tier", 0) in (1, 2)))
    rows.append(d)
K = pd.DataFrame(rows); K.to_csv(out + "/known_recovery.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
P("\nknown transients in the field: %d ; recovered (T or F, tier 1 or 2): %d" % (len(K), K.recovered.sum() if len(K) else 0)); P(K.to_string(index=False))
