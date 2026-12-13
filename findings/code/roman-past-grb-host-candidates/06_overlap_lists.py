"""Test every listed burst position (04_lists.py) against the Roman imaging footprint.

A position is "inside" if it lies within a detector outline of at least one imaging exposure; "edge" if its error
circle touches an outline (distance outside <= error radius, or <= 20 arcmin for the coarse Greiner positions, which
only nominate a burst for a look-up of its accurate position).
Control (printed): 2,000 random sky positions give the footprint's sky fraction; the list's hit fraction is compared.
Inputs : work/grb/positions_lists.csv   Outputs: work/grb/overlap_lists.csv
Run    : .venv/bin/python code/grb/06_overlap_lists.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fp import *
P = pd.read_csv(os.path.join(W, "positions_lists.csv")); F = Footprint(imaging_only=True)
d, j = F.tree.query(unit(P.ra.values, P.dec.values)); P["cen_sep_deg"] = np.degrees(2 * np.arcsin(d / 2))
lim = np.where(P.kind.isin(["coarse"]) | P.src.eq("heasarc_grbcat"), 1200.0, np.clip(P.err_arcsec.fillna(10.0), 5.0, 1200.0))
N = P[P.cen_sep_deg < 0.1 + lim / 3600.0 + 0.02].copy(); lim = lim[N.index.values]; dep = []; nexp = []; first = []; last = []; filts = []
for r, L in zip(N.itertuples(), lim):
    cv = F.cover(r.ra, r.dec, margin=-float(L)); ins = [x for x in cv if x[2] >= 0]
    dep.append(max([x[2] for x in cv]) if cv else np.nan); nexp.append(len(set(x[0] for x in ins)))
    ee = F.e.iloc[sorted(set(x[0] for x in ins))]
    first.append(ee.start.min()[:10] if len(ee) else ""); last.append(ee.start.max()[:10] if len(ee) else ""); filts.append(" ".join(sorted(ee.filt.unique())) if len(ee) else "")
N["depth_arcsec"] = dep; N["n_exp_inside"] = nexp; N["first"] = first; N["last"] = last; N["filters"] = filts
N = N[np.isfinite(N.depth_arcsec)]
N.to_csv(os.path.join(W, "overlap_lists.csv"), index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400)
I = N[N.n_exp_inside > 0]
print(I[["src", "grb", "kind", "ra", "dec", "err_arcsec", "depth_arcsec", "n_exp_inside", "first", "last", "filters"]].sort_values(["grb", "src"]).to_string(index=False))
print("near but not inside:")
print(N[N.n_exp_inside == 0][["src", "grb", "kind", "ra", "dec", "err_arcsec", "depth_arcsec"]].sort_values(["grb", "src"]).to_string(index=False))
# control: random positions -> sky fraction of the imaging footprint
rng = np.random.default_rng(20261212); n = 200000; ra = rng.uniform(0, 360, n); dec = np.degrees(np.arcsin(rng.uniform(-1, 1, n)))
d, j = F.tree.query(unit(ra, dec)); near = np.flatnonzero(np.degrees(2 * np.arcsin(d / 2)) < 0.11); hit = sum(1 for i in near if F.cover(ra[i], dec[i]))
print("control: %d of %d random positions inside an imaging outline -> %.2f deg2 (%.4f%% of the sky)" % (hit, n, hit / n * 41252.96, 100 * hit / n))
for s, k in (("swift", "XRT"), ("ukssdc", None), ("swift", "UVOT")):
    q = P[(P.src == s) & ((P.kind == k) if k else True)]; qi = I[(I.src == s) & ((I.kind == k) if k else True)]
    print("%s %s: %d of %d positions inside; expected from the sky fraction %.1f" % (s, k or "all", qi.grb.nunique(), q.grb.nunique(), q.grb.nunique() * hit / n))
