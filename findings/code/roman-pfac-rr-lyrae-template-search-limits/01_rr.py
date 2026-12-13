"""RRab/RRc template matched-filter screen on deepvar PFAC curves.
RULES frozen 2026-12-13T14:04Z in work/muse_rrpfsc/RULES.md (read it first).
Usage: 01_rr.py <real|scramble|inverted|inject> [test_n]
1 worker per launch. Thread vars BEFORE numpy. Read-only deepvar inputs.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, time
import numpy as np, pandas as pd

ROOT = "."
SRC = f"{ROOT}/work/muse_deepvar/results"
OUT = f"{ROOT}/work/muse_rrpfsc/results"
os.makedirs(OUT, exist_ok=True)
mode = sys.argv[1]
test_n = int(sys.argv[2]) if len(sys.argv) > 2 else 0

lc = pd.read_parquet(f"{SRC}/lightcurves.parquet")
samp = pd.read_csv(f"{SRC}/sample.csv")
cov = pd.read_csv(f"{SRC}/lc_coverage.csv")
assert len(lc) == 328365, len(lc)
assert lc.rid.nunique() == 2656, lc.rid.nunique()
assert len(samp) == 2656
searchable = cov.loc[cov.searchable == True, "rid"].tolist()  # noqa: E712
assert len(searchable) == 2649, len(searchable)
print(f"verified: {len(lc)} points, {lc.rid.nunique()} rids, {len(searchable)} searchable", flush=True)

off = pd.read_csv(f"{SRC}/ensemble_offsets.csv")
corr = {(r.date, r.filt): (r.offset if abs(r.offset) >= 0.02 else 0.0) for r in off.itertuples()}
lc["c"] = [corr.get((d, f), 0.0) for d, f in zip(lc.date.values, lc.filt.values)]
lc["fluxc"] = lc.flux.values / (1 + lc.c.values); lc["errc"] = lc.err.values / (1 + lc.c.values)
med = lc.groupby(["rid", "filt"], observed=True)["fluxc"].transform("median")
lc["medf"] = med.values
lc["y"] = lc.fluxc.values / med.values - 1.0; lc["dy"] = lc.errc.values / med.values
jit = pd.read_csv(f"{SRC}/jitter.csv").set_index("filt")["jitter"].to_dict()
lc["dyt"] = np.sqrt(lc.dy.values**2 + np.array([jit[x] for x in lc.filt.values])**2)
print(f"jitter {jit}", flush=True)

TMIN = float(lc.mjd.min()); TMAX = float(lc.mjd.max()); TSPAN = TMAX - TMIN
TREF = TMIN
print(f"span {TMIN:.2f}..{TMAX:.2f} T={TSPAN:.2f}", flush=True)
samp_idx = samp.set_index("rid")
groups = dict(tuple(lc.groupby("rid", observed=True)))

# --- colour box (RULES sec.3) ---
def abmag(f):
    return 31.4 - 2.5*np.log10(np.where(np.asarray(f, float) > 0, np.asarray(f, float), np.nan))
col = {}
for rid in searchable:
    r = samp_idx.loc[rid]
    def cc(f1, f2):
        a, b = r[f1], r[f2]
        if not (np.isfinite(a) and np.isfinite(b) and a > 0 and b > 0):
            return np.nan
        return float((31.4-2.5*np.log10(a)) - (31.4-2.5*np.log10(b)))
    c087 = cc("f_f087", "f_f158") if (np.isfinite(r["f_f087"]) and r["nrow_f087"] >= 3) else np.nan
    c129 = cc("f_f129", "f_f158"); c184 = cc("f_f158", "f_f184")
    ok = (np.isfinite(c087) and -0.60 <= c087 <= 0.70 and np.isfinite(c129) and -0.30 <= c129 <= 0.30
          and np.isfinite(c184) and -0.35 <= c184 <= 0.20)
    col[int(rid)] = dict(c087_158=c087, c129_158=c129, c158_184=c184, colour_pass=int(ok))
ncol = sum(v["colour_pass"] for v in col.values())
print(f"colour_pass stars: {ncol}/{len(searchable)}", flush=True)

# --- templates (RULES sec.2) ---
_u = np.linspace(0, 1, 10000, endpoint=False)
_s = np.sin(2*np.pi*_u) + 0.20*np.sin(4*np.pi*_u - 0.7)
C_MEAN = float(_s.mean()); C_HALF = float((_s.max()-_s.min())/2)
print(f"RRc constants: mean={C_MEAN:.6f} half_range={C_HALF:.6f} min={_s.min():.4f} max={_s.max():.4f}", flush=True)

def template_h(u, kind):
    if kind == "ab":
        return np.where(u < 0.18, -1.0 + (2.0/0.18)*u, 1.0 - (2.0/0.82)*(u-0.18))
    if kind == "ab12":
        return np.where(u < 0.12, -1.0 + (2.0/0.12)*u, 1.0 - (2.0/0.88)*(u-0.12))
    if kind == "ab25":
        return np.where(u < 0.25, -1.0 + (2.0/0.25)*u, 1.0 - (2.0/0.75)*(u-0.25))
    if kind == "c":
        return (np.sin(2*np.pi*u) + 0.20*np.sin(4*np.pi*u - 0.7) - C_MEAN)/C_HALF
    if kind == "sine":
        return np.sin(2*np.pi*u)
    raise ValueError(kind)

DF = 1.0/(10*TSPAN)
FREQ = {"ab": np.arange(1/1.0, 1/0.35 + 0.5*DF, DF),
        "c":  np.arange(1/0.55, 1/0.20 + 0.5*DF, DF)}
AMIN = {"ab": 0.12, "c": 0.08}
SHIFTS = np.arange(20)/20.0
print(f"freq grid df={DF:.6f} ab n={len(FREQ['ab'])} c n={len(FREQ['c'])} shifts=20", flush=True)

# Lookup tables (2048 phase bins) for speed; identical shapes to template_h
# evaluated at bin centres, phase quantisation 1/2048 negligible vs shift grid.
TAB = {}
for _kind in ("ab", "c", "ab12", "ab25", "sine"):
    _uu = (np.arange(2048)+0.5)/2048.0
    TAB[_kind] = template_h(_uu, _kind)

def search_class(t, y, dy, kind):
    """Return (best_any, best_screen) dicts: max SNR overall (a>0) and max SNR with a>=AMIN."""
    w = 1.0/np.maximum(dy, 1e-12)**2
    wy = w*y
    S0 = float(w.sum()); Sy = float(wy.sum())
    tt = t - TREF
    best_any = None; best_scr = None
    freq = FREQ["ab" if kind.startswith("ab") else "c"]
    blk = 128
    for i0 in range(0, len(freq), blk):
        fb = freq[i0:i0+blk]
        phi0 = (tt[None, :]*fb[:, None]) % 1.0
        for sh in SHIFTS:
            phi = phi0 + sh
            h = TAB[kind][((phi*2048).astype(np.int32)) % 2048]
            S1 = h @ w; S2 = np.einsum('ij,ij,j->i', h, h, w); Shy = h @ wy
            det = S0*S2 - S1*S1
            ok = det > 0
            if not ok.any():
                continue
            with np.errstate(divide='ignore', invalid='ignore'):
                a = np.where(ok, (S0*Shy - S1*Sy)/np.where(ok, det, 1.0), -np.inf)
                sig = np.sqrt(np.where(ok, S0/np.where(ok, det, 1.0), np.inf))
                snr = a/sig
            k = int(np.argmax(snr))
            if a[k] > 0 and (best_any is None or snr[k] > best_any["snr"]):
                best_any = dict(kind=kind, P=float(1/fb[k]), f=float(fb[k]), shift=float(sh),
                                a=float(a[k]), sigma_a=float(sig[k]), snr=float(snr[k]),
                                c=float((Sy-a[k]*S1[k])/S0))
            m = ok & (a >= AMIN["ab" if kind.startswith("ab") else "c"])
            if m.any():
                k2 = int(np.argmax(np.where(m, snr, -np.inf)))
                if best_scr is None or snr[k2] > best_scr["snr"]:
                    best_scr = dict(kind=kind, P=float(1/fb[k2]), f=float(fb[k2]), shift=float(sh),
                                    a=float(a[k2]), sigma_a=float(sig[k2]), snr=float(snr[k2]),
                                    c=float((Sy-a[k2]*S1[k2])/S0))
    return best_any, best_scr

def diagnostics(t, y, dy, dates, bt):
    """Support diagnostics at a screen template (RULES sec.4.3)."""
    phi = ((t-TREF)*bt["f"] + bt["shift"]) % 1.0
    h = template_h(phi, bt["kind"])
    bins = np.unique(np.minimum((phi*10).astype(int), 9))
    phase_cov = len(bins)/10.0
    m_hi = h > 0.4; m_lo = h < -0.4
    def dstats(m):
        if m.sum() == 0:
            return 0, 0.0
        d, cn = np.unique(dates[m], return_counts=True)
        return len(d), float(cn.max()/m.sum())
    nd_hi, top_hi = dstats(m_hi); nd_lo, top_lo = dstats(m_lo)
    return dict(phase_cov=float(phase_cov), n_hgt05=int((h > 0.5).sum()), n_hltm05=int((h < -0.5).sum()),
                n_hi04=int(m_hi.sum()), n_lo04=int(m_lo.sum()), ndates_hi04=nd_hi, ndates_lo04=nd_lo,
                topdate_hi04=top_hi, topdate_lo04=top_lo)

def support_pass(d):
    return int(d["phase_cov"] >= 0.6 and d["n_hgt05"] >= 5 and d["n_hltm05"] >= 5
               and d["ndates_hi04"] >= 3 and d["ndates_lo04"] >= 3
               and d["topdate_hi04"] <= 0.5 and d["topdate_lo04"] <= 0.5)

def run_star(rid, mutate=None, rng=None, y_inj=None, classes=("ab", "c")):
    g = groups[rid]
    t = g.mjd.values; y = g.y.values.copy(); dy = g.dyt.values
    dates = g.date.values; filts = g.filt.values
    if mutate == "inverted":
        y = -y
    elif mutate == "scramble":
        for fl in np.unique(filts):
            m = filts == fl; y[m] = rng.permutation(y[m])
    if y_inj is not None:
        y = y_inj
    r = dict(rid=int(rid), ra=float(samp_idx.loc[rid, "ra"]), dec=float(samp_idx.loc[rid, "dec"]),
             n=int(len(g)), **col[int(rid)])
    bests = {}
    for kind in classes:
        b_any, b_scr = search_class(t, y, dy, kind)
        tag = "ab" if kind.startswith("ab") else "c"
        if b_any:
            r[f"{tag}_any_P"] = b_any["P"]; r[f"{tag}_any_a"] = b_any["a"]; r[f"{tag}_any_snr"] = b_any["snr"]
            r[f"{tag}_any_shift"] = b_any["shift"]
        if b_scr:
            bests[tag] = b_scr
            r[f"{tag}_P"] = b_scr["P"]; r[f"{tag}_a"] = b_scr["a"]; r[f"{tag}_snr"] = b_scr["snr"]
            r[f"{tag}_shift"] = b_scr["shift"]; r[f"{tag}_sigma_a"] = b_scr["sigma_a"]
    r["pass_nocolour"] = 0; r["screen_pass"] = 0
    if bests:
        bt = max(bests.values(), key=lambda b: b["snr"])
        r.update(kind=bt["kind"], P=bt["P"], a=bt["a"], sigma_a=bt["sigma_a"], snr=bt["snr"],
                 shift=bt["shift"], c0=bt["c"])
        d = diagnostics(t, y, dy, dates, bt)
        r.update(d)
        sup = support_pass(d)
        tpl = int(bt["snr"] >= 12 and sup)
        r["pass_nocolour"] = tpl
        r["screen_pass"] = int(tpl and r["colour_pass"])
    else:
        r.update(kind="", P=np.nan, a=np.nan, sigma_a=np.nan, snr=np.nan, shift=np.nan, c0=np.nan)
    return r

t_start = time.time()
if mode in ("real", "scramble", "inverted"):
    rids_all = sorted(searchable)
    if test_n: rids_all = rids_all[:test_n]
    rng = np.random.default_rng(20261212)
    rows = []
    for i, rid in enumerate(rids_all):
        rows.append(run_star(int(rid), mutate=(None if mode == "real" else mode), rng=rng))
        if (i+1) % 200 == 0:
            print(f"{mode} {i+1}/{len(rids_all)} elapsed {time.time()-t_start:.0f}s "
                  f"pass={sum(r['screen_pass'] for r in rows)} nocol={sum(r['pass_nocolour'] for r in rows)}", flush=True)
    out = pd.DataFrame(rows)
    fn = f"{OUT}/screen_{mode}{'_test' if test_n else ''}.csv"; out.to_csv(fn, index=False)
    print(f"DONE {mode} n={len(out)} pass={int(out.screen_pass.sum())} nocolour={int(out.pass_nocolour.sum())} "
          f"elapsed={time.time()-t_start:.0f}s -> {fn}", flush=True)
    print(out.sort_values("snr", ascending=False).head(15).to_string(index=False), flush=True)

elif mode == "inject":
    def chi2dof(g): return float(np.sum((g.y.values/g.dyt.values)**2)/max(len(g)-1, 1))
    chi = {r: chi2dof(groups[r]) for r in searchable}
    const_pool = [r for r in searchable if chi[r] < 2.0]
    print(f"constant pool chi2dof(jitter)<2: {len(const_pool)} of {len(searchable)}", flush=True)
    rng = np.random.default_rng(20261212)
    sel400 = rng.choice(np.array(sorted(const_pool)), size=min(400, len(const_pool)), replace=False)
    sel150 = rng.choice(sel400, size=min(150, len(sel400)), replace=False)
    try:
        dv = pd.read_csv(f"{SRC}/injections_eclipse.csv")
        dv_rids = sorted(dv.rid.unique().tolist())
        print(f"sel150 matches deepvar injections_eclipse rids: {dv_rids == sorted(int(x) for x in sel150)} (dv n={len(dv_rids)})", flush=True)
    except Exception as e:
        print(f"deepvar rid check failed: {e!r}", flush=True)
    try:
        pf = pd.read_csv(f"{ROOT}/work/muse_pfaceclipse/results/injections_bls.csv")
        pf_rids = sorted(pf.rid.unique().tolist())
        print(f"sel150 matches pfaceclipse injection rids: {pf_rids == sorted(int(x) for x in sel150)} (n={len(pf_rids)})", flush=True)
    except Exception as e:
        print(f"pfaceclipse rid check skipped: {e!r}", flush=True)
    cfgs = []
    for P in (0.45, 0.65, 0.85):
        for a in (0.08, 0.12, 0.20, 0.35): cfgs.append(("ab", "ab", P, a))
    for P in (0.25, 0.35, 0.50):
        for a in (0.05, 0.08, 0.12, 0.20): cfgs.append(("c", "c", P, a))
    for shape in ("ab12", "ab25"):
        for a in (0.12, 0.20): cfgs.append((shape, "ab", 0.65, a))
    for a in (0.08, 0.12): cfgs.append(("sine", "c", 0.35, a))
    print(f"injection configs={len(cfgs)} stars={len(sel150)} total={len(cfgs)*len(sel150)}", flush=True)
    rows = []
    rngI = np.random.default_rng(20261212)
    for (shape, scls, Pi, ai) in cfgs:
        for rid in sel150:
            rid = int(rid); g = groups[rid]
            t = g.mjd.values; y0 = g.y.values.copy()
            ph_i = float(rngI.uniform(0, 1))
            hi = template_h(((t-TREF)/Pi + ph_i) % 1.0, shape)
            yi = y0 + ai*hi
            r = run_star(rid, y_inj=yi, classes=(scls,))
            ph_rec = r.get("shift", np.nan)
            dph = abs(((ph_rec - ph_i + 0.5) % 1.0) - 0.5) if np.isfinite(ph_rec) else np.nan
            prec = int(np.isfinite(r.get("P", np.nan)) and abs(r["P"]-Pi)/Pi <= 0.02 and dph <= 0.10)
            r.update(shape=shape, scls=scls, P_inj=Pi, a_inj=ai, phase_inj=ph_i, dphase=dph, precise=prec)
            rows.append(r)
        sub = [r for r in rows if r["shape"] == shape and r["P_inj"] == Pi and r["a_inj"] == ai]
        print(f"inject {shape} P={Pi} a={ai}: pass {sum(r['screen_pass'] for r in sub)}/{len(sub)} "
              f"nocol {sum(r['pass_nocolour'] for r in sub)} precise+pass {sum(r['screen_pass'] and r['precise'] for r in sub)} "
              f"elapsed {time.time()-t_start:.0f}s", flush=True)
    out = pd.DataFrame(rows); fn = f"{OUT}/injections_rr.csv"; out.to_csv(fn, index=False)
    print(f"DONE inject n={len(out)} elapsed={time.time()-t_start:.0f}s -> {fn}", flush=True)
else:
    raise SystemExit(f"unknown mode {mode}")
