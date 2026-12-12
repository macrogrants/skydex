"""Selection (RULES sections 4-7): channels A (both measured), B (in archive, absent in Roman), C (in Roman, absent in
archive), D (saturated in Roman, faint in archive); controls by displaced positions and catalogue-level injections.
usage: 06_select.py <field> <survey> [--shift dx dy] [--inject seed [chromatic]] [--tag name] [--others s1,s2]
Outputs (work/irvar/sel/<field>_<survey>_<tag>.*): .parquet = every archival row with its comparison columns,
        _C.parquet = channel-C Roman rows, _cutflow.json = counts at each cut (the only thing printed).
Nothing about individual objects is printed; candidate tables are opened by 07_candidates.py after the controls exist.
"""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd, cmp, arch
from scipy.spatial import cKDTree

ap = argparse.ArgumentParser()
ap.add_argument("field"); ap.add_argument("survey")
ap.add_argument("--shift", nargs=2, type=float, default=None)
ap.add_argument("--inject", nargs="+", default=None)
ap.add_argument("--tag", default="real")
ap.add_argument("--others", default="")
a = ap.parse_args()
field, survey = a.field, a.survey
OUT = os.path.join(W, "sel"); os.makedirs(OUT, exist_ok=True)
cal = json.load(open(os.path.join(W, "calib", "%s_%s_calib.json" % (field, survey))))
F = cmp.Field(field); filts = F.filts; M = F.M
A = arch.load(field, survey); rb = arch.RBEAM[survey]; bands = [b for b in arch.BANDS[survey] if b in cal["bands"] and cal["bands"][b].get("one")]
mj = np.c_[[A["mjd_" + b].values for b in bands if "mjd_" + b in A]]
A["epoch"] = 1858.879 + np.nanmedian(mj, axis=0) / 365.25
ra, dec, gi, pm = F.predict(A, A.epoch.values)
if a.shift:
    ra = ra + a.shift[0] / 3600.0 / np.cos(np.radians(dec)); dec = dec + a.shift[1] / 3600.0
A["ra_p"] = ra; A["dec_p"] = dec; A["gi"] = gi; A["pm"] = pm
xy = F.proj(ra, dec)
cut = dict(field=field, survey=survey, tag=a.tag, shift=a.shift, inject=a.inject, n_arch=len(A), bands={})

# ------------------------------------------------------------------ injections (catalogue level)
scale = None
if a.inject:
    rng = np.random.default_rng(int(a.inject[0])); chrom = len(a.inject) > 1
    bm0 = F.beams(ra, dec, rb)
    f0s = [cmp.ONEFILT[field][b] for b in bands]
    elig0 = np.zeros(len(A), bool)
    for b, f0 in zip(bands, f0s): elig0 |= (A["ok_" + b].values & bm0["use_" + f0].values)
    pick = rng.choice(np.flatnonzero(elig0), size=min(20000, int(elig0.sum() // 3)), replace=False)
    dm = rng.uniform(0.5, 4.0, len(pick)) * rng.choice([-1, 1], len(pick))
    A["inj_dm"] = np.nan; A.loc[pick, "inj_dm"] = dm
    WL = dict(f062=0.62, f087=0.87, f106=1.06, f129=1.29, f146=1.46, f158=1.58, f184=1.84, f213=2.13)
    scale = {f: np.ones(len(M)) for f in filts}
    tp = cKDTree(xy[pick]); S = tp.sparse_distance_matrix(F.tree, rb, output_type="coo_matrix")
    for f in filts:
        k = 1.0 if not chrom else float(np.interp(WL[f], [1.06, 2.13], [1.0, 0.5]))     # chromatic set: Ks change = half the J change
        scale[f][F.sel[S.col]] = 10 ** (-0.4 * dm[S.row] * k)
bm = F.beams(ra, dec, rb, scale)

# ------------------------------------------------------------------ channel A and D, per band
R = A.copy()
for c in ("nbeam",): R[c] = bm[c].values
nel = np.zeros(len(A), int); nhit = np.zeros(len(A), int); sgn_conflict = np.zeros(len(A), bool); maxabs = np.zeros(len(A)); sgn = np.zeros(len(A))
prox_bad = (A.prox.values < 6.0) if "prox" in A else np.zeros(len(A), bool)
_ta = cKDTree(xy)
for b in bands:
    cb = cal["bands"][b]; m = A["m_" + b].values; e = A["e_" + b].values; okb = A["ok_" + b].values
    f0 = cmp.ONEFILT[field][b]
    cov = F.coverage(ra, dec, f0)
    msyn, which, erom, f1u, cext = cmp.synth(field, bm, b, cal, filts)
    z = np.load(os.path.join(W, "calib", "%s_%s_zpcal_%s.npz" % (field, survey, b)))
    zp, cnt = cmp.local_zp(z["xy"], z["d"], xy)
    d = msyn - m - np.nan_to_num(zp)
    cl = cmp.classes(bm, f1u, filts)
    sig = cmp.sigma_lookup(cal, b, which, cl, m)
    ringamb = np.zeros(len(A), bool); shortvar = np.zeros(len(A), bool)
    for f in filts:
        s = f1u == f
        ringamb |= s & bm["ringamb_" + f].values; shortvar |= s & bm["shortvar_" + f].values
    mn = cb.get("m_bright", np.nan)
    roman_lin = (msyn - np.nan_to_num(zp) >= mn) if np.isfinite(mn) else np.ones(len(A), bool)     # amendments 1, 2: bright limit on the Roman side
    # amendment 3: the Roman primary must not lie nearer (by more than 0.3 arcsec) to a different archival source of this survey
    stolen = np.zeros(len(A), bool); f1idx = np.full(len(A), -1)
    for f in filts:
        s_ = f1u == f
        f1idx[s_] = bm["prim_" + f].values[s_]
    hp = f1idx >= 0
    if hp.any():
        ppos = F.proj(M.ra.values[f1idx[hp]], M.dec.values[f1idx[hp]])
        dn, inn = _ta.query(ppos); dself = np.hypot(*(ppos - xy[hp]).T)
        stolen[np.flatnonzero(hp)] = (inn != np.flatnonzero(hp)) & (dn < dself - 0.3)
    R["stolen_" + b] = stolen
    elig = okb & (cov >= 2) & np.isfinite(d) & roman_lin & ~ringamb & ~prox_bad & np.isfinite(sig) & ~stolen
    thr = np.maximum(1.5, 5 * sig)
    hit = elig & (np.abs(d) >= thr) & (np.abs(d) >= 5 * np.hypot(e, erom))
    R["d_" + b] = d; R["sig_" + b] = sig; R["which_" + b] = which; R["cl_" + b] = cl; R["erom_" + b] = erom; R["elig_" + b] = elig
    R["hit_" + b] = hit; R["f1_" + b] = f1u; R["cext_" + b] = cext; R["shortvar_" + b] = shortvar; R["cov_" + b] = cov; R["msyn_" + b] = msyn
    R["ring_" + b] = ringamb | prox_bad; R["zp_" + b] = zp
    # channel D (amendment 2): Roman beam brighter than m_bright (or hard-saturated without usable flux), archive >= 1.5 mag fainter
    pi = bm["prim_" + f0].values; h = pi >= 0
    many = bm["mab_" + f0].values + cb["one"]["a0"]                 # single-filter transformed magnitude of the beam, any flags
    toobright = h & ((many < mn) | (bm["sat_" + f0].values & ~bm["use_" + f0].values & (many < mn + 1.0)))
    R["D_" + b] = okb & (cov >= 2) & toobright & (m >= mn + 1.5) if np.isfinite(mn) else False
    R["Dmargin_" + b] = m - mn; R["many_" + b] = many
    nel += elig; nhit += hit
    stronger = elig & (np.abs(d) > maxabs)
    cut["bands"][b] = dict(okb=int(okb.sum()), in_cov=int((okb & (cov >= 2)).sum()), finite=int((okb & (cov >= 2) & np.isfinite(d)).sum()),
                           roman_linear=int((okb & (cov >= 2) & np.isfinite(d) & roman_lin).sum()), ring_excluded=int((okb & (cov >= 2) & np.isfinite(d) & roman_lin & (ringamb | prox_bad)).sum()),
                           eligible=int(elig.sum()), hits_brighter=int((hit & (d < 0)).sum()), hits_fainter=int((hit & (d > 0)).sum()),
                           hits_by_class={c: int((hit & (cl == c)).sum()) for c in ("iso", "crowd", "neb")}, D=int(np.sum(R["D_" + b])),
                           above_1p5_only=[int((elig & (d <= -1.5)).sum()), int((elig & (d >= 1.5)).sum())])
# consistency across bands (same sign, |Delta| >= 0.5 in every other eligible band)
D = np.c_[[np.where(R["elig_" + b].values, R["d_" + b].values, np.nan) for b in bands]].T
H = np.c_[[R["hit_" + b].values for b in bands]].T
with np.errstate(all="ignore"):
    lead = np.nanargmax(np.where(H, np.abs(D), -1), axis=1)
    dlead = D[np.arange(len(A)), lead]
    other_ok = np.ones(len(A), bool)
    for k in range(len(bands)):
        o = np.isfinite(D[:, k]) & (k != lead)
        other_ok &= ~o | ((np.sign(D[:, k]) == np.sign(dlead)) & (np.abs(D[:, k]) >= 0.5))
anyhit = H.any(1)
R["A_lead"] = np.where(anyhit, np.array(bands)[lead], ""); R["A_dlead"] = np.where(anyhit, dlead, np.nan)
R["A_nelig"] = nel; R["A_nhit"] = H.sum(1)
R["A_cand"] = anyhit & other_ok
R["A_1band"] = R.A_cand & (nel == 1)

# ------------------------------------------------------------------ moved-star veto for dimmings (channel A fainter, channel B)
def moved_veto(rows, band):
    """True where a Roman source within 3 r_beam (10 arcsec without Gaia proper motion), not the counterpart of another
    archival source, has a transformed magnitude within 0.75 mag of the archival magnitude."""
    out = np.zeros(len(rows), bool)
    if len(rows) == 0: return out
    ta = cKDTree(xy)
    f0 = cmp.ONEFILT[field][band]; a0 = cal["bands"][band]["one"]["a0"]
    ms = M["m_" + f0].values + a0
    for n, i in enumerate(rows):
        rad = 3 * rb if gi[i] >= 0 else 10.0
        js = F.sel[F.tree.query_ball_point(xy[i], rad)]
        js = js[M["det_" + f0].values[js]]
        if len(js) == 0: continue
        dj = np.hypot(*(F.proj(M.ra.values[js], M.dec.values[js]) - xy[i]).T)
        js = js[dj > rb]
        for j in js:
            if abs(ms[j] - A["m_" + band].values[i]) <= 0.75:
                near = ta.query_ball_point(F.proj([M.ra.values[j]], [M.dec.values[j]])[0], rb)
                if len([q for q in near if q != i]) == 0:
                    out[n] = True; break
    return out

R["moved"] = False
rows = np.flatnonzero(R.A_cand.values & (R.A_dlead.values > 0))
if len(rows) and not a.inject:
    mv = np.zeros(len(rows), bool)
    for b in bands:
        s = R.A_lead.values[rows] == b
        mv[s] = moved_veto(rows[s], b)
    R.loc[rows, "moved"] = mv
cut["A"] = dict(any_hit=int(anyhit.sum()), cand=int(R.A_cand.sum()), cand_brighter=int((R.A_cand & (R.A_dlead < 0)).sum()), cand_fainter=int((R.A_cand & (R.A_dlead > 0)).sum()),
                one_band=int(R.A_1band.sum()), moved=int(R.moved.sum()), sign_inconsistent=int((anyhit & ~other_ok).sum()),
                two_band_hits=int((R.A_cand & (R.A_nhit >= 2)).sum()))
cut["D"] = dict(any=int(np.any(np.c_[[R["D_" + b].values for b in bands]], axis=0).sum()))

# ------------------------------------------------------------------ channel B (in the archive, nothing in the Roman beam)
others = [s for s in a.others.split(",") if s]
in_other = np.zeros(len(A), bool)
for s in others:
    try:
        O = arch.load(field, s); t = cKDTree(F.proj(O.ra.values, O.dec.values))
        dd, _ = t.query(F.proj(A.ra.values, A.dec.values), distance_upper_bound=1.0); in_other |= np.isfinite(dd)
    except Exception as ex:
        cut.setdefault("warnings", []).append("other survey %s not loaded: %s" % (s, str(ex)[:80]))
nok = np.sum(np.c_[[A["ok_" + b].values for b in bands]], axis=0)
solid = (nok >= 2) | ((nok >= 1) & in_other)
Bc = np.zeros(len(A), bool); Bband = np.array([""] * len(A), dtype=object); Bdepth = np.full(len(A), np.nan)
if a.inject and not a.shift:                    # channel-B injection: remove the Roman beam of a second random set
    rng2 = np.random.default_rng(int(a.inject[0]) + 1000)
    cand0 = np.flatnonzero(solid & (bm.nbeam.values > 0) & np.isnan(A.inj_dm.values))
    pickB = rng2.choice(cand0, size=min(5000, len(cand0) // 5), replace=False)
    A["inj_B"] = False; A.loc[pickB, "inj_B"] = True; R["inj_B"] = A.inj_B.values
    nbeam = bm.nbeam.values.copy(); nbeam[pickB] = 0
else:
    nbeam = bm.nbeam.values
for b in bands[::-1]:                              # reddest first
    cb = cal["bands"][b]; f0 = cmp.ONEFILT[field][b]; m = A["m_" + b].values
    ms = cb.get("m_bright", np.nan)
    m5, _ = F.m5(ra, dec, f0)
    mpred = m - cb["one"]["a0"]                    # predicted Roman AB magnitude if unchanged
    c = solid & A["ok_" + b].values & (R["cov_" + b].values >= 2) & (nbeam == 0) & (mpred <= m5 - 1.5) & ((m >= ms) if np.isfinite(ms) else True) & ~Bc
    Bband[c] = b; Bdepth[c] = (m5 - mpred)[c]; Bc |= c
R["B_cand"] = Bc; R["B_band"] = Bband; R["B_depth"] = Bdepth; R["in_other"] = in_other
R["B_moved"] = False
rows = np.flatnonzero(Bc)
if len(rows) and len(rows) < 20000:
    mv = np.zeros(len(rows), bool)
    for b in bands:
        s = Bband[rows] == b
        mv[s] = moved_veto(rows[s], b)
    R.loc[rows, "B_moved"] = mv
cut["B"] = dict(solid=int(solid.sum()), cand=int(Bc.sum()), moved=int(R.B_moved.sum()), cand_after_moved=int((Bc & ~R.B_moved).sum()))
R.to_parquet(os.path.join(OUT, "%s_%s_%s.parquet" % (field, survey, a.tag)))

# ------------------------------------------------------------------ channel C (in Roman, absent from the archive); not for displaced runs
if not a.shift:
    good = np.zeros(len(M), int)
    for f in filts:
        good += (M["use_" + f].values & (M["snr_" + f].values >= 20) & (np.nan_to_num(M["ext_" + f].values) < 0.5)).astype(int)
    rs = np.flatnonzero(good >= 2)
    bmr = F.beams(M.ra.values[rs], M.dec.values[rs], rb)
    Pm = F.proj(M.ra.values[rs], M.dec.values[rs])
    # archive positions: both as catalogued and as propagated
    Axy0 = F.proj(A.ra.values, A.dec.values); keepA = np.ones(len(A), bool)
    if a.inject:                                   # channel-C injection: delete the archival entry of random matched stars
        rng3 = np.random.default_rng(int(a.inject[0]) + 2000)
        delA = rng3.choice(len(A), size=min(5000, len(A) // 10), replace=False); keepA[delA] = False
    t0 = cKDTree(Axy0[keepA]); t1 = cKDTree(xy[keepA])
    d0, _ = t0.query(Pm, distance_upper_bound=rb + 0.5); d1, _ = t1.query(Pm, distance_upper_bound=rb + 0.5)
    unmatched = ~np.isfinite(d0) & ~np.isfinite(d1)
    nfoot = np.array([len(x) for x in t0.query_ball_point(Pm, 60.0)]) if len(Pm) < 3_000_000 else np.full(len(Pm), 99)
    C = pd.DataFrame(dict(mi=rs, ra=M.ra.values[rs], dec=M.dec.values[rs], unmatched=unmatched, nfoot=nfoot))
    # halo of bright archival stars
    halo = np.zeros(len(rs), bool)
    brightest = np.nanmin(np.c_[[A["m_" + b].values for b in bands if b in ("H", "K")]], axis=0) if any(b in ("H", "K") for b in bands) else np.full(len(A), 99.0)
    for mlim, rad in ((12, 5.0), (10, 10.0), (8, 20.0), (6, 45.0)):
        s = np.flatnonzero(brightest < mlim)
        if len(s):
            tb = cKDTree(Axy0[s]); dd, _ = tb.query(Pm, distance_upper_bound=rad); halo |= np.isfinite(dd)
    C["halo"] = halo
    primary_self = np.ones(len(rs), bool); Cany = np.zeros(len(rs), bool)
    for b in bands:
        cb = cal["bands"][b]; f0 = cmp.ONEFILT[field][b]
        msyn, which, erom, f1u, cext = cmp.synth(field, bmr, b, cal, filts)
        # local survey limit: 90th percentile of magnitudes (error < 0.2) of the 3 arcmin neighbourhood, on a 1 arcmin grid
        g = np.isfinite(A["m_" + b].values) & (A["e_" + b].values < 0.2) & keepA
        tg = cKDTree(Axy0[g]); mg = A["m_" + b].values[g]
        cell = np.round(Pm / 60.0).astype(int); uc, inv = np.unique(cell, axis=0, return_inverse=True)
        lim = np.full(len(uc), np.nan)
        for k, cc in enumerate(uc):
            ii = tg.query_ball_point(cc * 60.0, 180.0)
            if len(ii) >= 20: lim[k] = np.percentile(mg[ii], 90)
        L = lim[inv.ravel()]
        prim_is_self = bmr["prim_" + f0].values == rs
        c = unmatched & ~halo & (nfoot >= 5) & np.isfinite(msyn) & (msyn <= L - 1.5) & prim_is_self
        C["msyn_" + b] = msyn; C["lim_" + b] = L; C["C_" + b] = c; Cany |= c
        cut.setdefault("C", {})[b] = dict(roman_bright_enough=int((np.isfinite(msyn) & (msyn <= L - 1.5) & prim_is_self & (nfoot >= 5)).sum()),
                                          unmatched=int((np.isfinite(msyn) & (msyn <= L - 1.5) & prim_is_self & (nfoot >= 5) & unmatched).sum()), after_halo=int(c.sum()))
    C["C_cand"] = Cany
    for f in filts:
        C["m_" + f] = M["m_" + f].values[rs]; C["sat_" + f] = bmr["sat_" + f].values
    if a.inject:
        # which deleted archival stars had a Roman source that could be tested, and were they flagged?
        td = cKDTree(Axy0[~keepA]); dd, ii = td.query(Pm, distance_upper_bound=rb)
        C["inj_C"] = np.isfinite(dd)
    C[C.unmatched | (C.get("inj_C", False))].to_parquet(os.path.join(OUT, "%s_%s_%s_C.parquet" % (field, survey, a.tag)))
    cut["C"]["any"] = int(Cany.sum()); cut["C"]["roman_rows_tested"] = int(len(rs))

# ------------------------------------------------------------------ injection efficiency
if a.inject:
    inj = np.isfinite(R.inj_dm.values)
    eff = []
    for lo in np.arange(-4, 4, 0.5):
        s = inj & (R.inj_dm.values >= lo) & (R.inj_dm.values < lo + 0.5)
        if s.sum(): eff.append((float(lo), int(s.sum()), float(R.A_cand.values[s].mean()), float(np.any(np.c_[[R["elig_" + b].values for b in bands]], axis=0)[s].mean())))
    cut["inj_A"] = dict(n=int(inj.sum()), by_dm=eff)     # (dm_lo, n, fraction selected, fraction eligible) ; dm<0 = brightening
    if "inj_B" in R:
        s = R.inj_B.values
        cut["inj_B"] = dict(n=int(s.sum()), selected=int((R.B_cand.values & ~R.B_moved.values)[s].sum()))
    if not a.shift:
        cut["inj_C"] = dict(n_deleted=int((~keepA).sum()), roman_rows_on_deleted=int(C.inj_C.sum()), selected=int((C.inj_C & C.C_cand).sum()))
json.dump(cut, open(os.path.join(OUT, "%s_%s_%s_cutflow.json" % (field, survey, a.tag)), "w"), indent=1)
print(json.dumps(cut, indent=1))
