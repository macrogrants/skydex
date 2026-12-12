"""Assemble candidates of one field from the selection runs of all surveys; apply the section-7 vetoes (labels ext,
neb-bkg, edge, halo, moved, 1band+neb/crowd) to the real run and, for channels A and D, to every displaced control.
usage: 08_candidates.py <field> <survey1,survey2,...>
Outputs: work/irvar/cand/<field>_{A,B,C,D}.csv (all candidates with labels; `carry` = goes to triage/inspection),
         work/irvar/cand/<field>_cutflow.json and .txt (real against control counts at each veto).
"""
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd, cmp, arch
from scipy.spatial import cKDTree
import pyarrow.dataset as ds

field = sys.argv[1]; surveys = sys.argv[2].split(",")
OUT = os.path.join(W, "cand"); os.makedirs(OUT, exist_ok=True)
F = cmp.Field(field); M = F.M; filts = F.filts
T = arch.load(field, "tmass"); Txy = F.proj(T.ra.values, T.dec.values)
tb = np.fmin(np.where(np.isfinite(T.m_H), T.m_H, 99), np.where(np.isfinite(T.m_K), T.m_K, 99))
HALO = ((12, 5.0), (10, 10.0), (8, 20.0), (6, 45.0))
halo_trees = [(mlim, rad, cKDTree(Txy[tb < mlim]), tb[tb < mlim]) for mlim, rad in HALO if (tb < mlim).any()]
medfwhm = {f: float(np.nanmedian(M["fwhm_" + f].values[M["use_" + f].values])) for f in filts}
z = dict(np.load(os.path.join(W, "master", field + "_wcsfit.npz"), allow_pickle=True))


def halo(xy, mag=None, self_excl=2.5):
    """True if within the halo radius of a 2MASS star brighter than the thresholds; when `mag` (the object's own H/K
    magnitude) is given the halo star must be another source (> self_excl arcsec away) and at least 2 mag brighter."""
    out = np.zeros(len(xy), bool)
    for mlim, rad, tr, mm in halo_trees:
        for n, p in enumerate(xy):
            if out[n]: continue
            for k in tr.query_ball_point(p, rad):
                dd = np.hypot(*(tr.data[k] - p))
                if mag is None or (dd > self_excl and mm[k] < mag[n] - 2.0):
                    out[n] = True; break
    return out


_zf = {}
def edge(ra, dec, f):
    """True if the position is within 30 px of a detector edge in every covering exposure of filter f."""
    if f not in _zf: _zf[f] = np.flatnonzero(z["filt"] == f)
    kf = _zf[f]; out = np.zeros(len(ra), bool)
    for n in range(len(ra)):
        ks = kf[(np.abs(z["dc"][kf] - dec[n]) < 0.12) & (np.abs((z["rc"][kf] - ra[n]) * np.cos(np.radians(dec[n]))) < 0.12)]
        best = -1
        for k in ks:
            u = (ra[n] - z["rc"][k]) * np.cos(np.radians(z["dc"][k])) * 20.0; v = (dec[n] - z["dc"][k]) * 20.0
            A_ = np.array([u ** a * v ** b for a in range(4) for b in range(4 - a)])
            x, y = A_ @ z["cx"][k], A_ @ z["cy"][k]
            if 0 < x < 4087 and 0 < y < 4087: best = max(best, min(x, y, 4087 - x, 4087 - y))
        out[n] = best < 30
    return out


def roman_side(R, rb, bandcol):
    """Roman-side labels for rows R (needs ra_p, dec_p and the band in column `bandcol`)."""
    bm = F.beams(R.ra_p.values, R.dec_p.values, rb)
    ext = np.zeros(len(R), bool); nebbkg = np.zeros(len(R), bool); edg = np.zeros(len(R), bool); f1 = []; psat = np.zeros(len(R), bool)
    info = {k: [] for k in ("rm_f106", "rm_f129", "rm_f146", "rm_f158", "rm_f184", "rm_f213", "rm_f062", "rm_f087")}
    for n in range(len(R)):
        b = R[bandcol].values[n]; f = cmp.ONEFILT[field].get(b, filts[-1])
        if ("f1_" + b) in R and isinstance(R["f1_" + b].values[n], str) and R["f1_" + b].values[n]: f = R["f1_" + b].values[n]
        f1.append(f)
        pi = bm["prim_" + f].values[n]
        if pi >= 0:
            ext[n] = (np.nan_to_num(M["ext_" + f].values[pi]) > 0.5) or (M["fwhm_" + f].values[pi] > 1.5 * medfwhm[f])
            psat[n] = np.nan_to_num(M["sat_" + f].values[pi]) > 0.5
            beam_area_px = np.pi * (rb / 0.11) ** 2
            nebbkg[n] = (np.nan_to_num(M["bkg_" + f].values[pi]) * beam_area_px) > 0.5 * bm["bs_" + f].values[n]
        for k in info:
            ff = k[3:]; info[k].append(bm["mab_" + ff].values[n] if ff in filts else np.nan)
    edg = np.array([edge(R.ra_p.values[n:n + 1], R.dec_p.values[n:n + 1], f1[n])[0] for n in range(len(R))]) if len(R) else edg
    # amendment 6: rext_all = label as first defined; rext = the veto (not applied where the primary is SATURATED-flagged)
    o = pd.DataFrame(dict(rext=ext & ~psat, rext_all=ext, psat=psat, nebbkg=nebbkg, edge=edg, f1=f1), index=R.index)
    for k in info: o[k] = info[k]
    for f in filts:
        o["rsat_" + f] = bm["sat_" + f].values; o["ruse_" + f] = bm["use_" + f].values; o["rshortvar_" + f] = bm["shortvar_" + f].values
    o["rnbeam"] = bm.nbeam.values
    return o


flow = {}; outA = []; outB = []; outC = []; outD = []
for sv in surveys:
    rb = arch.RBEAM[sv]; bands = arch.BANDS[sv]
    for tag in ("inj1", "inj2"):                     # amendment 6.2: section-7 vetoes applied to the injected stars
        p = os.path.join(W, "sel", "%s_%s_%s.parquet" % (field, sv, tag))
        if not os.path.exists(p): continue
        R = pd.read_parquet(p); bands_ = [b for b in bands if "d_" + b in R]
        I = R[np.isfinite(R.inj_dm.values)].copy(); A = I[I.A_cand].copy()
        rng = np.random.default_rng(5); 
        if len(A) > 4000: A = A.iloc[np.sort(rng.choice(len(A), 4000, replace=False))].copy()
        A["band"] = A.A_lead; A = A.join(roman_side(A, rb, "band"))
        mag = np.array([np.nanmin([A["m_" + b].values[n] for b in bands_ if b in ("H", "K")] or [np.nan]) for n in range(len(A))])
        A["halo"] = halo(F.proj(A.ra_p.values, A.dec_p.values), np.where(np.isfinite(mag), mag, 99.0))
        cl = np.array([A["cl_" + b].values[n] for n, b in enumerate(A.band.values)])
        A["weak1band"] = A.A_1band & np.isin(cl, ("neb", "crowd")); dim = A.A_dlead.values > 0
        A["carry"] = ~(A.edge | A.halo | A.moved) & np.where(dim, ~(A.rext | A.nebbkg | A.weak1band), ~A.rext | (A.A_nhit >= 2))
        eff = []
        for lo in np.arange(-4.0, 4.0, 0.5):
            if -1.0 <= lo < 0.5 and lo != -1.0: continue
            sa = (I.inj_dm.values >= lo) & (I.inj_dm.values < lo + 0.5); sc = (A.inj_dm.values >= lo) & (A.inj_dm.values < lo + 0.5)
            if sa.sum() == 0: continue
            fsel = float(I.A_cand.values[sa].mean()); fc = float(A.carry.values[sc].mean()) if sc.sum() else float("nan")
            eff.append((float(lo), int(sa.sum()), round(fsel, 3), round(fc, 3), round(fsel * fc, 3) if sc.sum() else float("nan")))
        flow["%s_%s" % (sv, tag)] = dict(inj_n=int(len(I)), by_dm_lo_n_selected_carryfrac_final=eff,
                                         veto_fracs={v: round(float(A[v].mean()), 3) for v in ("rext", "rext_all", "nebbkg", "edge", "halo", "moved", "weak1band")})
    tags = ["real"] + ["ctl%d" % k for k in range(8)]
    for tag in tags:
        p = os.path.join(W, "sel", "%s_%s_%s.parquet" % (field, sv, tag))
        if not os.path.exists(p): continue
        R = pd.read_parquet(p)
        bands_ = [b for b in bands if "d_" + b in R]
        # ---------------- channel A
        A = R[R.A_cand].copy()
        if len(A):
            A["band"] = A.A_lead
            rs = roman_side(A, rb, "band"); A = A.join(rs)
            mag = np.array([np.nanmin([A["m_" + b].values[n] for b in bands_ if b in ("H", "K")] or [np.nan]) for n in range(len(A))])
            A["halo"] = halo(F.proj(A.ra_p.values, A.dec_p.values), np.where(np.isfinite(mag), mag, 99.0))
            cl = np.array([A["cl_" + b].values[n] for n, b in enumerate(A.band.values)])
            A["cl"] = cl
            A["weak1band"] = A.A_1band & np.isin(cl, ("neb", "crowd"))
            dim = A.A_dlead.values > 0
            # amendment 5: neb-bkg and weak1band veto dimmings only; ext vetoes both signs unless a two-band brightening
            A["carry_orig"] = ~(A.rext_all | A.nebbkg | A.edge | A.halo | A.moved | A.weak1band)
            A["carry_A5"] = ~(A.edge | A.halo | A.moved) & np.where(dim, ~(A.rext_all | A.nebbkg | A.weak1band), ~A.rext_all | (A.A_nhit >= 2))
            A["carry"] = ~(A.edge | A.halo | A.moved) & np.where(dim, ~(A.rext | A.nebbkg | A.weak1band), ~A.rext | (A.A_nhit >= 2))
            A["rescued_A5"] = A.carry_A5 & ~A.carry_orig
            A["rescued_A6"] = A.carry & ~A.carry_A5
        fl = dict(A_cand=int(len(A)), A_brighter=int((A.A_dlead < 0).sum()) if len(A) else 0, A_fainter=int((A.A_dlead > 0).sum()) if len(A) else 0)
        for v in ("rext", "nebbkg", "edge", "halo", "moved", "weak1band"):
            fl["A_" + v] = int(A[v].sum()) if len(A) else 0
        fl["A_carry"] = int(A.carry.sum()) if len(A) else 0
        fl["A_carry_brighter"] = int((A.carry & (A.A_dlead < 0)).sum()) if len(A) else 0
        fl["A_carry_fainter"] = int((A.carry & (A.A_dlead > 0)).sum()) if len(A) else 0
        fl["A_carry_2band"] = int((A.carry & (A.A_nhit >= 2)).sum()) if len(A) else 0
        # ---------------- channel D
        dm = np.c_[[R["D_" + b].values for b in bands_]].T
        Dd = R[dm.any(1)].copy()
        if len(Dd):
            Dd["band"] = [[b for b in bands_ if Dd["D_" + b].values[n]][-1] for n in range(len(Dd))]
            Dd["nD"] = dm[dm.any(1)].sum(1)
            rs = roman_side(Dd, rb, "band"); Dd = Dd.join(rs)
            mag = np.array([np.nanmin([Dd["m_" + b].values[n] for b in bands_ if b in ("H", "K")] or [np.nan]) for n in range(len(Dd))])
            Dd["halo"] = halo(F.proj(Dd.ra_p.values, Dd.dec_p.values), np.where(np.isfinite(mag), mag, 99.0))
            Dd["ring"] = [bool(Dd["ring_" + b].values[n]) or bool(Dd["stolen_" + b].values[n]) for n, b in enumerate(Dd.band.values)]
            # amendment 5: contradicted by another eligible band (|Delta| < 0.5 or opposite sign)
            con = np.zeros(len(Dd), bool)
            for b_ in bands_:
                e_ = Dd["elig_" + b_].values & (Dd.band.values != b_)
                con |= e_ & ~(Dd["d_" + b_].values <= -0.5)
            Dd["contradicted"] = con
            Dd["carry"] = ~(Dd.halo | Dd.ring | Dd.edge | Dd.contradicted)
        fl.update(D_cand=int(len(Dd)), D_halo=int(Dd.halo.sum()) if len(Dd) else 0, D_ring=int(Dd.ring.sum()) if len(Dd) else 0, D_contradicted=int(Dd.contradicted.sum()) if len(Dd) else 0, D_carry=int(Dd.carry.sum()) if len(Dd) else 0)
        fl["A_rescued_A5"] = int(A.rescued_A5.sum()) if len(A) else 0
        fl["A_rescued_A6"] = int(A.rescued_A6.sum()) if len(A) else 0
        fl["A_carry_orig"] = int(A.carry_orig.sum()) if len(A) else 0
        flow["%s_%s" % (sv, tag)] = fl
        if tag != "real": continue
        A["survey"] = sv; Dd["survey"] = sv; outA.append(A); outD.append(Dd)
        # ---------------- channel B (real run only)
        B = R[R.B_cand].copy()
        if len(B):
            B["band"] = B.B_band
            B["halo"] = halo(F.proj(B.ra_p.values, B.dec_p.values), None) if False else halo(F.proj(B.ra_p.values, B.dec_p.values), np.array([B["m_" + b].values[n] if b in ("H", "K") else 99.0 for n, b in enumerate(B.band.values)]))
            # archival-side ring: another source of the same survey within 2 r_beam above 20% of the flux (any common band)
            Axy = F.proj(R.ra.values, R.dec.values); ta = cKDTree(Axy); ring = np.zeros(len(B), bool)
            for n, (i, b) in enumerate(zip(B.index.values, B.band.values)):
                for k in ta.query_ball_point(Axy[i], 2 * rb):
                    if k != i and np.isfinite(R["m_" + b].values[k]) and R["m_" + b].values[k] < R["m_" + b].values[i] + 1.75: ring[n] = True
            B["aring"] = ring
            B["edge"] = [edge(B.ra_p.values[n:n + 1], B.dec_p.values[n:n + 1], cmp.ONEFILT[field][b])[0] for n, b in enumerate(B.band.values)]
            B["carry"] = ~(B.halo | B.aring | B.B_moved | B.edge | B.ext)
        B["survey"] = sv; outB.append(B)
        flow["%s_real" % sv].update(B_cand=int(len(B)), B_moved=int(B.B_moved.sum()) if len(B) else 0, B_halo=int(B.halo.sum()) if len(B) else 0,
                                    B_aring=int(B.aring.sum()) if len(B) else 0, B_edge=int(np.sum(B.edge)) if len(B) else 0, B_ext=int(B.ext.sum()) if len(B) else 0,
                                    B_carry=int(B.carry.sum()) if len(B) else 0)
        # ---------------- channel C (real run only)
        pc = os.path.join(W, "sel", "%s_%s_real_C.parquet" % (field, sv))
        if os.path.exists(pc):
            C = pd.read_parquet(pc); C = C[C.C_cand].copy()
            if len(C):
                xy = F.proj(C.ra.values, C.dec.values)
                C["halo"] = halo(xy, None)
                mi = C.mi.values
                C["ext"] = False
                for f in filts:
                    C["ext"] |= (np.nan_to_num(M["ext_" + f].values[mi]) > 0.5) & M["use_" + f].values[mi]
                # reverse moved-star veto: an archival source within 10 arcsec with no Roman source in its beam and magnitude within 0.75
                Rb = R[(R.nbeam == 0)]; mv = np.zeros(len(C), bool)
                if len(Rb):
                    tr_ = cKDTree(F.proj(Rb.ra.values, Rb.dec.values))
                    for n, p_ in enumerate(xy):
                        for k in tr_.query_ball_point(p_, 10.0):
                            for b in bands_:
                                if C["C_" + b].values[n] and abs(Rb["m_" + b].values[k] - C["msyn_" + b].values[n]) <= 0.75: mv[n] = True
                C["moved"] = mv
                C["carry"] = ~(C.halo | C.ext | C.moved)
            C["survey"] = sv; outC.append(C)
            flow["%s_real" % sv].update(C_cand=int(len(C)), C_halo=int(C.halo.sum()) if len(C) else 0, C_ext=int(C.ext.sum()) if len(C) else 0,
                                        C_moved=int(C.moved.sum()) if len(C) else 0, C_carry=int(C.carry.sum()) if len(C) else 0)
for nm, parts in (("A", outA), ("B", outB), ("C", outC), ("D", outD)):
    parts = [p for p in parts if len(p)]
    if parts:
        d = pd.concat(parts, ignore_index=True); d.to_csv(os.path.join(OUT, "%s_%s.csv" % (field, nm)), index=False)
json.dump(flow, open(os.path.join(OUT, field + "_cutflow.json"), "w"), indent=1)
with open(os.path.join(OUT, field + "_cutflow.txt"), "w") as f:
    for k, v in flow.items():
        line = k + "  " + "  ".join("%s=%s" % kv for kv in v.items()); print(line); f.write(line + "\n")
