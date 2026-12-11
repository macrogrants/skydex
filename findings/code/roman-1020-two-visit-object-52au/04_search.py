"""Slow-mover tracklet search of one stare (rules D, S, L, T, M, B, C, N, I of work/movers/RULES_preregistered_2026-12-11.txt).
usage: 04_search.py <stare> <tier: S5|S35> [--inject N [seed]] [--redo-dets]
 stage 0  load catalogues of the stare; stationary-source veto (S-x or S-i)  -> search/<stare>_dets.parquet (cached; all rows with
          S/N >= 3.5: veto flag, eligibility)
 stage 1  controls (SHUF x3, DISP x3, MIRR x1): link + T + M + B   -> search/<stare>_<tier>_controls.csv
 stage 2  real: link + T + M + B                                   -> search/<stare>_<tier>_tracklets.csv (every tracklet passing T)
 stage 3  NMIN from the controls (rule N), survivors               -> search/<stare>_<tier>_summary.json, _survivors.csv,
                                                                       _survivor_dets.csv (catalogue rows of the survivors)
 --inject: catalogue-level injection (rule I); needs the summary of a previous run (NMIN). -> search/<stare>_<tier>_inj<seed>.csv"""
import sys, os, json, time, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib
from mlib import P
from scipy.spatial import cKDTree
stare, tier = sys.argv[1:3]; SN_MIN = {"S5": 5.0, "S35": 3.5}[tier]; cfg = mlib.stares()[stare]; out = mlib.W + "/search"; os.makedirs(out, exist_ok=True)
NINJ = int(sys.argv[sys.argv.index("--inject") + 1]) if "--inject" in sys.argv else 0
ISEED = int(sys.argv[sys.argv.index("--inject") + 2]) if NINJ and len(sys.argv) > sys.argv.index("--inject") + 2 and sys.argv[sys.argv.index("--inject") + 2].isdigit() else 1
LINKMIN = int(sys.argv[sys.argv.index("--linkmin") + 1]) if "--linkmin" in sys.argv else P["NMIN0"]      # amendment A3(c): tracklets with fewer exposures are not enumerated
tag = "%s/%s_%s" % (out, stare, tier); LOG = open(tag + (".inj%d.log" % ISEED if NINJ else ".log"), "w"); T00 = time.time()
def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()
ra0, dec0 = cfg["ra0"], cfg["dec0"]; EX = pd.DataFrame(cfg["exps"]).sort_values("mjd").reset_index(drop=True); E = len(EX); Texp = (EX.mjd.values - EX.mjd.min()) * 24.0; groups = EX.group.values
FOOT = pd.read_csv(cfg["catdir"] + "/footprints.csv"); FOOT["filt"] = FOOT.filt.str.lower(); FP = mlib.polygons(FOOT, ra0, dec0)
log("stare %s tier %s: %d exposures, span %.2f h, veto mode %s, %s" % (stare, tier, E, cfg["span_h"], cfg["veto"], time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())))
if cfg["veto"] == "none": log("not searchable: span < 2.4 h and no other date (rule S)"); sys.exit(0)

# ---------------------------------------------------------------- stage 0: catalogues and veto
def all_rows():
    L = []
    for k, e in enumerate(EX.itertuples()):
        c = mlib.load_exposure(cfg["catdir"], e.exp, e.filt, ra0, dec0); c["e"] = k; c["filt"] = e.filt; c["row"] = np.arange(len(c)); L.append(c)
    return L
def pos2(c):          # PSF positions and centroid positions of every row (rule S uses both)
    a = np.c_[c.xi.values, c.eta.values]; b = np.c_[c.xic.values, c.etac.values]; return np.r_[a[np.isfinite(a).all(1)], b[np.isfinite(b).all(1)]]
CATS = None; TREES = None; OTREE = None; OPOLY = None
def build_trees():
    global CATS, TREES, OTREE, OPOLY
    CATS = all_rows(); TREES = [cKDTree(pos2(c)) for c in CATS]
    if cfg["veto"] == "x":
        o = []
        for r in cfg["other"]:
            c = pd.read_parquet("%s/%s_%s.parquet" % (cfg["catdir"], r["exp"], r["filt"]), columns=["ra", "dec", "ra_psf", "dec_psf"])
            for a, b in (("ra_psf", "dec_psf"), ("ra", "dec")):
                x, y = mlib.tan_project(c[a].values, c[b].values, ra0, dec0); m = np.isfinite(x) & np.isfinite(y); o.append(np.c_[x[m], y[m]])
        OTREE = cKDTree(np.concatenate(o)); OPOLY = [FP[(r["exp"], r["filt"])] for r in cfg["other"] if abs(r["mjd"] - cfg["mjd_mid"]) * 24 > P["XDATE_GAP_H"]]
def veto(xy, k_of, skip_self=None):
    """rule S for points xy (n,2) belonging to exposure indices k_of (n,). returns (vetoed, eligible)"""
    n = len(xy); v = np.zeros(n, bool); el = np.ones(n, bool)
    if cfg["veto"] == "x":
        d, _ = OTREE.query(xy, distance_upper_bound=P["R_STAT_X"]); v = np.isfinite(d); ncov = np.zeros(n, int)
        for polys in OPOLY: ncov += mlib.covered(xy[:, 0], xy[:, 1], polys, 2.0)[0]
        el = ncov >= P["XDATE_MINCOV"]
    else:
        for a in np.unique(k_of):
            ia = np.where(k_of == a)[0]
            for b in np.argsort(-np.abs(Texp - Texp[a])):
                if abs(Texp[b] - Texp[a]) < P["T_STAT_I"]: break
                live = ia[~v[ia]]
                if not len(live): break
                d, _ = TREES[b].query(xy[live], distance_upper_bound=P["R_STAT_I"]); v[live[np.isfinite(d)]] = True
    return v, el
DF = "%s/%s_dets.parquet" % (out, stare)
if os.path.exists(DF) and "--redo-dets" not in sys.argv:
    D = pd.read_parquet(DF)
    if NINJ: build_trees()
else:
    build_trees(); D = pd.concat([c[np.isfinite(c.xi) & np.isfinite(c.eta) & (c.sn >= 3.5)] for c in CATS], ignore_index=True)
    nrow = sum(len(c) for c in CATS); v, el = veto(np.c_[D.xi.values, D.eta.values], D.e.values); D["vetoed"] = v; D["eligible"] = el
    if not NINJ: D.to_parquet(DF, index=False)
    log("stage 0: %d catalogue rows; %d with finite PSF position and S/N>=3.5; eligible %d; not vetoed & eligible %d  (%.0f s)" % (nrow, len(D), el.sum(), (el & ~v).sum(), time.time() - T00))
for sn in (3.5, 5.0):
    s = D.sn >= sn; log("  S/N>=%.1f: %d detections, eligible %d, surviving rule S %d (per exposure median %d)" % (sn, s.sum(), (s & D.eligible).sum(), (s & D.eligible & ~D.vetoed).sum(), np.median(np.bincount(D.e[s & D.eligible & ~D.vetoed], minlength=E))))

# Gaia (rule B)
GF = "%s/gaia_%s.csv" % (mlib.W, stare)
if not os.path.exists(GF):
    import requests, io
    ra_lo, ra_hi, de_lo, de_hi = D.ra_psf.min() - 0.02, D.ra_psf.max() + 0.02, D.dec_psf.min() - 0.02, D.dec_psf.max() + 0.02
    q = "SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr3.gaia_source WHERE ra BETWEEN %f AND %f AND dec BETWEEN %f AND %f AND phot_g_mean_mag < 17.5" % (ra_lo, ra_hi, de_lo, de_hi)
    for attempt in range(4):
        try:
            r = requests.post("https://gea.esac.esa.int/tap-server/tap/sync", data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), timeout=(30, 600), headers={"User-Agent": "python-requests"}); r.raise_for_status()
            g = pd.read_csv(io.StringIO(r.text)); g.columns = ["source_id", "ra", "dec", "G"]; g.to_csv(GF, index=False); break
        except Exception as ex_: log("  Gaia query attempt %d failed: %s" % (attempt + 1, repr(ex_)[:120])); time.sleep(15)
if not os.path.exists(GF): log("FATAL: Gaia not available, rule B cannot be applied"); sys.exit(1)
GAIA = pd.read_csv(GF); GAIA["xi"], GAIA["eta"] = mlib.tan_project(GAIA.ra.values, GAIA.dec.values, ra0, dec0); log("  Gaia DR3 G<17: %d stars" % (GAIA.G < 17).sum())

BLK = mlib.blocks_of(Texp); NBLK = int(BLK.max() + 1); log("  time blocks (gaps >= 10 min): %d %s" % (NBLK, "-> >= 3 blocks required, SHUF permutes blocks (A4)" if NBLK >= 3 else "-> two-cluster mode not testable by time shuffling (A4b)"))
def run(Dsel, X, Tx, label):
    """link + rule T + dedupe + M + B on detections Dsel (DataFrame) with positions X and exposure times Tx"""
    trk = mlib.link(X, Tx, Dsel.e.values, Dsel.sig.values.astype(float), nmin=LINKMIN, log=log); T = mlib.tracklet_table(trk, Dsel, Tx, Dsel.e.values, ra0, dec0, EX.exptime.values, BLK)
    if not len(T): return T
    nT0 = len(T); T = T[T.pass_T].reset_index(drop=True); T = mlib.dedupe(T); T["pass_B"] = ~mlib.bright_veto(T, GAIA); T["case"] = label
    log("    %-8s fitted %d, pass T (after de-duplication) %d, +M %d, +B %d" % (label, nT0, len(T), T.pass_M.sum(), (T.pass_M & T.pass_B).sum()))
    return T
def counts(T, lab):
    r = dict(case=lab, T=len(T), TM=int(T.pass_M.sum()) if len(T) else 0, TMB=int((T.pass_M & T.pass_B).sum()) if len(T) else 0)
    for n in range(3, E + 1): r["n>=%d" % n] = int((T.pass_M & T.pass_B & (T.n >= n)).sum()) if len(T) else 0
    for n in range(4, E + 1): r["Q n=%d" % n] = int((T.pass_M & T.pass_B & T.pass_Q & (T.n == n)).sum()) if len(T) else 0
    return r

if cfg["veto"] == "i":                                                                                                           # amendments A5, A5(b): rule X (program 1020)
    if "detfixed" not in D.columns:
        from scipy.spatial import cKDTree
        fx = np.zeros(len(D), bool); xyd = np.c_[D.x_psf.values, D.y_psf.values].astype(float); sky = np.c_[D.xi.values, D.eta.values].astype(float); ok = np.isfinite(xyd).all(1)
        for det in np.unique(D.det.values):
            idx = {k: np.where((D.det.values == det) & (D.e.values == k) & ok)[0] for k in range(E)}; tr = {k: cKDTree(xyd[i]) for k, i in idx.items() if len(i)}
            for j in tr:
                for k in tr:
                    if abs(Texp[k] - Texp[j]) < 10 / 60.0: continue
                    d, m = tr[k].query(xyd[idx[j]], distance_upper_bound=0.5); g = np.isfinite(d); ii = idx[j][g]; kk = idx[k][m[g]]
                    fx[ii[np.hypot(*(sky[ii] - sky[kk]).T) > P["R_STAT_I"]]] = True
        D["detfixed"] = fx
        if not NINJ: D.to_parquet(DF, index=False)
    s5 = (D.sn >= 5) & D.eligible & ~D.vetoed; log("  rule X: detector-fixed rows %d of %d; among S/N>=5 rows surviving rule S: %d of %d removed" % (D.detfixed.sum(), len(D), (s5 & D.detfixed).sum(), s5.sum()))
else: D["detfixed"] = False
S = D[(D.sn >= SN_MIN) & D.eligible & ~D.vetoed & ~D.detfixed].reset_index(drop=True); X = np.c_[S.xi.values, S.eta.values].astype(float)
SUMF = tag + "_summary.json"
if not NINJ:
    # ------------------------------------------------------------ stage 2 first (written to disk, nothing printed but counts)
    if "--reuse-real" in sys.argv and os.path.exists(tag + "_tracklets.csv"): TR = pd.read_csv(tag + "_tracklets.csv"); log("stage 2: real data: tracklet table of the interrupted run reused (A7): pass T %d, +M %d, +B %d" % (len(TR), TR.pass_M.sum(), (TR.pass_M & TR.pass_B).sum()))
    else: log("stage 2: real data"); TR = run(S, X, Texp, "real"); TR.to_csv(tag + "_tracklets.csv", index=False)
    NCTRL = 1 if "--controls-lite" in sys.argv else 3
    big = [set(int(x) for x in m.split(";")) for m in TR[TR.pass_M & (TR.n >= 5)].members] if len(TR) else []
    # ------------------------------------------------------------ stage 1: controls
    log("stage 1: controls"); rng = np.random.default_rng(20261211); CT = []; C = []
    for i in range(NCTRL):
        T2 = mlib.shuffle_blocks(Texp, BLK, rng) if NBLK >= 3 else mlib.shuffle_times(Texp, groups, rng); T = run(S, X, T2, "SHUF%d" % (i + 1))
        if len(T): T["echo"] = [any(len(b & set(int(x) for x in m.split(";"))) >= 2 for b in big) for m in T.members]; nec = int((T.echo & T.pass_M & T.pass_B).sum()); T = T[~T.echo]
        else: nec = 0
        c = counts(T, "SHUF%d" % (i + 1)); c["echoes_TMB"] = nec; C.append(c); CT.append(T)
    for i in range(NCTRL):
        ang = rng.uniform(0, 2 * np.pi, E); rad = rng.uniform(20, 60, E); T = run(S, X + np.c_[rad * np.cos(ang), rad * np.sin(ang)][S.e.values], Texp, "DISP%d" % (i + 1)); C.append(counts(T, "DISP%d" % (i + 1))); CT.append(T)
    sgn = np.where(np.argsort(np.argsort(Texp)) % 2 == 1, -1.0, 1.0); T = run(S, X * sgn[S.e.values][:, None], Texp, "MIRR")
    if len(T): T["echo"] = [any(len(b & set(int(x) for x in m.split(";"))) >= 2 for b in big) for m in T.members]; nec = int((T.echo & T.pass_M & T.pass_B).sum()); T = T[~T.echo]       # amendment A1
    else: nec = 0
    c = counts(T, "MIRR"); c["echoes_TMB"] = nec; C.append(c); CT.append(T)
    CT = pd.concat([t for t in CT if len(t)], ignore_index=True) if any(len(t) for t in CT) else pd.DataFrame(); CT.to_csv(tag + "_controls.csv", index=False)
    C = pd.DataFrame(C).fillna(0); nm = None
    for n in range(LINKMIN, E + 1):
        if C["n>=%d" % n].mean() <= P["CTRL_MAX"]: nm = n; break
    log("stage 3: rule N. mean control tracklets passing T,M,B by n_exp: " + ", ".join("n>=%d: %.2f" % (n, C["n>=%d" % n].mean()) for n in range(3, min(E, 10) + 1)))
    log("NMIN = %s" % nm)
    R = counts(TR, "real"); pd.set_option("display.width", 250); log(pd.concat([pd.DataFrame([R]), C], ignore_index=True)[["case", "T", "TM", "TMB"] + ["n>=%d" % n for n in range(3, min(E, 10) + 1)] + ["Q n=%d" % n for n in range(4, min(E, 7) + 1)] + ["echoes_TMB"]].to_string(index=False))
    SV = TR[TR.pass_M & TR.pass_B & (TR.n >= nm)].reset_index(drop=True) if (nm is not None and len(TR)) else pd.DataFrame()
    nb = nm - 1 if (nm is not None and nm - 1 >= 4) else None; expB = float(C["Q n=%d" % nb].mean()) if nb else np.nan      # amendment A2: grade B
    SB = TR[TR.pass_M & TR.pass_B & TR.pass_Q & (TR.n == nb)].reset_index(drop=True) if (nb and len(TR)) else pd.DataFrame()
    log("grade B (n_exp = %s, rule Q): real %d; controls mean %.2f per realisation (max %s)" % (nb, len(SB), expB, C["Q n=%d" % nb].max() if nb else "-"))
    if len(SV): SV["grade"] = "A"
    if len(SB): SB["grade"] = "B"
    nA = len(SV); SV = pd.concat([SV, SB], ignore_index=True) if (len(SV) or len(SB)) else SV
    json.dump(dict(stare=stare, tier=tier, NMIN=nm, n_det=int(len(S)), real=R, controls=C.to_dict("records"), n_survivors=int(nA), n_gradeB=int(len(SB)), gradeB_expected_false=expB), open(SUMF, "w"), indent=1)
    if len(SV):
        SV.insert(0, "sid", ["%s_%s_%03d" % (stare, tier, i) for i in range(len(SV))]); SV.to_csv(tag + "_survivors.csv", index=False); rows = []
        for r in SV.itertuples():
            g = S.iloc[[int(x) for x in r.members.split(";")]].copy(); g.insert(0, "sid", r.sid); g["exp"] = EX.exp.values[g.e.values]; g["mjd"] = EX.mjd.values[g.e.values]; rows.append(g)
        pd.concat(rows, ignore_index=True).to_csv(tag + "_survivor_dets.csv", index=False)
    log("survivors grade A (real, n_exp >= NMIN, pass T, M, B): %d; grade B: %d   -> %s_survivors.csv   (%.0f s)" % (nA, len(SV) - nA, tag, time.time() - T00)); sys.exit(0)

# ---------------------------------------------------------------- injection (rule I)
nm = json.load(open(SUMF))["NMIN"]
if nm is None: log("no NMIN for this stare/tier: injection skipped"); sys.exit(0)
rng = np.random.default_rng(1000 + ISEED)
# empirical detection probability of static point sources versus expected S/N (leave-one-out between same-filter exposures)
sigk = {}; pt = lambda c: (~c.is_extended.values) & np.isfinite(c.xi.values)
for k, c in enumerate(CATS):
    m = pt(c) & (c.sn.values >= 5) & (c.sn.values <= 15)
    sigk[k] = pd.Series(c.psf_flux_err.values[m]).groupby(c.det.values[m]).median().to_dict()
BINS = np.array([2.5, 3.5, 4.5, 5.5, 6.5, 8, 10, 13, 17, 25, 40, 1e9]); num = np.zeros(len(BINS) - 1); den = np.zeros(len(BINS) - 1)
PT = [cKDTree(np.c_[c.xi.values, c.eta.values][np.isfinite(c.xi.values) & (c.sn.values >= SN_MIN)]) for c in CATS]
for j in range(E):
    # reference = REAL static sources of exposure j: rows with a counterpart on another date (mode x) or >= 1.2 h away (mode i), i.e. rows
    # vetoed by rule S (the non-repeating rows are mostly cosmic-ray residuals and must not enter the denominator)
    cj = CATS[j]; isst = np.zeros(len(cj), bool); isst[D.row.values[(D.e.values == j) & D.vetoed.values]] = True
    m = pt(cj) & (cj.sn.values >= 5) & isst; xj = cj.xi.values[m]; yj = cj.eta.values[m]; fj = cj.psf_flux.values[m]
    if len(xj) > 20000: s_ = rng.choice(len(xj), 20000, replace=False); xj, yj, fj = xj[s_], yj[s_], fj[s_]
    for k in range(E):
        if k == j or EX.filt[k] != EX.filt[j]: continue
        if cfg["veto"] == "i" and abs(Texp[k] - Texp[j]) >= P["T_STAT_I"]: continue          # exposure k must not be the one that established the source as static
        cov, det = mlib.covered(xj, yj, FP[(EX.exp[k], EX.filt[k])], 0.44)
        if not cov.any(): continue
        sg = np.array([sigk[k].get(d, np.nan) for d in det[cov]]); s = fj[cov] / sg; d_, _ = PT[k].query(np.c_[xj[cov], yj[cov]], distance_upper_bound=0.15); ok = np.isfinite(s)
        b = np.digitize(s[ok], BINS) - 1; g = (b >= 0) & (b < len(num)); np.add.at(den, b[g], 1); np.add.at(num, b[g], np.isfinite(d_[ok][g]))
pe = num / np.maximum(den, 1); cen = np.array([3, 4, 5, 6, 7.2, 9, 11.5, 15, 21, 32, 60.0])
log("empirical detection probability of static point sources (found in exposure k with S/N>=%.1f | expected S/N from exposure j):" % SN_MIN)
log("   S/N bin centre: " + " ".join("%6.1f" % c for c in cen)); log("   p            : " + " ".join("%6.3f" % p for p in pe)); log("   n            : " + " ".join("%6d" % n for n in den))
good = den >= 30; pfun = lambda s: np.where(s < cen[good][0], np.interp(s, [cen[good][0] - 1.5, cen[good][0]], [0.0, pe[good][0]]), np.interp(s, cen[good], pe[good]))
log("   below S/N %.1f the probability is tapered linearly to 0 at S/N %.1f (extrapolation)" % (cen[good][0], cen[good][0] - 1.5))
# synthetic movers
xlo, xhi, ylo, yhi = D.xi.min(), D.xi.max(), D.eta.min(), D.eta.max(); tmid = 0.5 * (Texp.min() + Texp.max())
I = pd.DataFrame(dict(inj=np.arange(NINJ), x0=rng.uniform(xlo, xhi, NINJ), y0=rng.uniform(ylo, yhi, NINJ), rate=10 ** rng.uniform(np.log10(0.2), np.log10(6.0), NINJ), pa=rng.uniform(0, 360, NINJ), mag=rng.uniform(22.5, 27.0, NINJ)))
I["vE"] = I.rate * np.sin(np.radians(I.pa)); I["vN"] = I.rate * np.cos(np.radians(I.pa)); flux = 10 ** ((31.4 - I.mag.values) / 2.5); add = []; ncov = np.zeros(NINJ, int); ndet = np.zeros(NINJ, int)
ATREE = [cKDTree(pos2(c)) for c in CATS]
for k, e in enumerate(EX.itertuples()):
    px = I.x0.values + I.vE.values * (Texp[k] - tmid); py = I.y0.values + I.vN.values * (Texp[k] - tmid); cov, det = mlib.covered(px, py, FP[(e.exp, e.filt)], 0.44); ncov += cov
    sg = np.array([sigk[k].get(d, np.nan) for d in det]); L = I.rate.values * e.exptime / 3600.0; s_true = flux / sg * (1 + (L / 0.14) ** 2) ** -0.25
    dblend, _ = ATREE[k].query(np.c_[px, py], distance_upper_bound=P["BLEND_R"])
    hit = cov & np.isfinite(s_true) & (rng.random(NINJ) < pfun(np.nan_to_num(s_true))) & ~np.isfinite(dblend); s_meas = s_true + rng.normal(0, 1, NINJ); s_meas = np.where(s_meas >= SN_MIN, s_meas, SN_MIN + np.abs(rng.normal(0, 0.3, NINJ))); i = np.where(hit)[0]; ndet[i] += 1      # the empirical probability already includes the S/N cut
    sig = np.hypot(0.006, 0.17 / s_meas[i])
    add.append(pd.DataFrame(dict(xi=px[i] + rng.normal(0, 1, len(i)) * sig, eta=py[i] + rng.normal(0, 1, len(i)) * sig, psf_flux=s_meas[i] * sg[i], psf_flux_err=sg[i], sn=s_meas[i], sig=sig, det=det[i], e=k, filt=e.filt, inj=i)))
A = pd.concat(add, ignore_index=True); I["n_cov"] = ncov; I["n_det"] = ndet
# rule S for the synthetic detections (static catalogue rows, plus the mover's own detections in mode i)
v, el = veto(np.c_[A.xi.values, A.eta.values], A.e.values)
if cfg["veto"] == "i":
    for i, g in A.groupby("inj"):
        if len(g) > 1:
            dd = np.hypot(g.xi.values[:, None] - g.xi.values[None, :], g.eta.values[:, None] - g.eta.values[None, :]); tt = np.abs(Texp[g.e.values][:, None] - Texp[g.e.values][None, :]); v[g.index.values] |= ((dd <= P["R_STAT_I"]) & (tt >= P["T_STAT_I"])).any(1)
A["vetoed"] = v; A["eligible"] = el; I["n_surv"] = A[~A.vetoed & A.eligible].groupby("inj").size().reindex(I.inj).fillna(0).astype(int).values
S2 = S.copy(); S2["inj"] = -1; S2 = pd.concat([S2, A[~A.vetoed & A.eligible]], ignore_index=True); X2 = np.c_[S2.xi.values, S2.eta.values].astype(float)
log("injection: %d synthetic movers, %d synthetic detections (%d survive rule S); linking with the %d real detections" % (NINJ, len(A), (~A.vetoed & A.eligible).sum(), len(S)))
T = run(S2, X2, Texp, "inject"); inj_of = S2.inj.values; rec = {}; nlow = nm - 1 if nm - 1 >= 4 else nm
for r in T[T.pass_M & T.pass_B & ((T.n >= nm) | (T.pass_Q & (T.n == nm - 1) & (nm - 1 >= 4)))].itertuples():
    ii = inj_of[[int(x) for x in r.members.split(";")]]; ii = ii[ii >= 0]
    if len(ii) >= nlow:
        u, cn = np.unique(ii, return_counts=True); j = u[np.argmax(cn)]
        if cn.max() >= nlow and cn.max() >= r.n - 1 and (j not in rec or r.n > rec[j][0]): rec[j] = (r.n, r.rateE, r.rateN)
I["recovered"] = I.inj.isin([j for j in rec if rec[j][0] >= nm]); I["recovered_AB"] = I.inj.isin(rec.keys()); I["n_link"] = [rec.get(j, (0,))[0] for j in I.inj]
I["drate"] = [np.hypot(rec[j][1] - a, rec[j][2] - b) if j in rec else np.nan for j, a, b in zip(I.inj, I.vE, I.vN)]
I["NMIN"] = nm; I.to_csv("%s_inj%d.csv" % (tag, ISEED), index=False)
I["mbin"] = pd.cut(I.mag, np.arange(22.5, 27.01, 0.5)); I["rbin"] = pd.cut(I.rate, [0.2, 0.5, 1.0, 2.0, 4.0, 6.0]); inside = I[I.n_cov >= nm]
log("injected %d; with >= NMIN (%d) covering exposures %d; recovered grade A %d, grade A or B %d" % (NINJ, nm, len(inside), I.recovered.sum(), I.recovered_AB.sum()))
for col, lab in (("recovered", "grade A"), ("recovered_AB", "grade A or B")):
    log("efficiency (%s) among injections covered by >= NMIN exposures (rows: AB mag, columns: rate arcsec/h):" % lab)
    log((inside.pivot_table(index="mbin", columns="rbin", values=col, aggfunc="mean", observed=False).round(2)).to_string())
log("counts:"); log(inside.pivot_table(index="mbin", columns="rbin", values="recovered", aggfunc="size", observed=False).to_string())
log("done (%.0f s)" % (time.time() - T00))
