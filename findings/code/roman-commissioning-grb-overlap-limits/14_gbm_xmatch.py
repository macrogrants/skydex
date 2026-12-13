"""Track A cross-match: Fermi GBM bursts of 2026-08-15 .. 2026-12-08 against the other agents' Roman transients.

Rules A2-A4 of work/grb/trackA_rules.txt (written 2026-12-12 before this was run):
  set   : rows of the snapshot work/grb/xm_candidates_snapshot_20261212.csv whose verdict does not start with "rejected"
          and is not a known moving object / AGN / known variable / variable star / known to Rubin as variable;
  match : position inside the burst's 90% credible region (public HEALPix map; else Gaussian sigma = hypot(stat, 3.7 deg)),
          and trigger time compatible with the change ("+": between the dates of a pair; "-": within 30 d before the first
          'before' date or between the dates of a pair; "+-": either);
  chance: the same with maps rotated by +90/+180/+270 deg in RA and with trigger times shifted by +-60 and +-120 d.
Inputs : raw/heasarc/fermigbrst_2026.csv, raw/gbm_maps/*.fit, xm_candidates_snapshot_20261212.csv
Outputs: work/grb/gbm_xmatch.csv (real matches), gbm_xmatch_summary.json
Run    : sh code/grb/gate.sh .venv/bin/python code/grb/14_gbm_xmatch.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fp import *
from astropy.io import fits
from astropy_healpix import HEALPix
import astropy.units as u
Hc = HEALPix(nside=128, order="nested")
g = pd.read_csv(os.path.join(W, "raw/heasarc/fermigbrst_2026.csv")); g = g[(g.trigger_time >= 61267.0) & (g.trigger_time < 61383.0)].sort_values("trigger_time").reset_index(drop=True)
C = pd.read_csv(os.path.join(W, "xm_candidates_snapshot_20261212.csv"))
EXCL = {"known moving object", "known AGN", "known variable", "variable star", "variable, known to Rubin"}
C = C[~C.verdict.astype(str).str.startswith("rejected") & ~C.verdict.isin(EXCL)].reset_index(drop=True)
mjd = lambda s: float(Time(s.strip()).mjd)
win = []                                                          # per transient: list of (lo, hi) MJD intervals for t0
for r in C.itertuples():
    pr = [p.split(">") for p in str(r.pairs).split(";") if ">" in p]; iv = []
    for a, b in pr: iv.append((mjd(a), mjd(b) + 1.0))
    if "-" in str(r.sense):
        first = min(mjd(a) for a, b in pr); iv.append((first - 30.0, first + 1.0))
    win.append(iv)
maps = {}
for r in g.itertuples():
    f = os.path.join(W, "raw/gbm_maps", r.trigger_name + ".fit")
    if os.path.exists(f):
        with fits.open(f) as h: p = np.asarray(h[1].data["PROBABILITY"], float).ravel()
        o = np.argsort(p)[::-1]; cs = np.cumsum(p[o]); reg = np.zeros(p.size, bool); reg[o[:np.searchsorted(cs, 0.9) + 1]] = True; maps[r.trigger_name] = ("map", reg)
    else:
        maps[r.trigger_name] = ("gaussian", float(np.hypot(r.error_radius, 3.7) * np.sqrt(-2 * np.log(0.1))))


def inside(r, ra, dec, shift):
    kind, v = maps[r.trigger_name]
    if kind == "map": return v[Hc.lonlat_to_healpix(((ra - shift) % 360) * u.deg, dec * u.deg)]
    return sep_deg((ra - shift) % 360, dec, r.ra, r.dec) <= v


def count(shift=0.0, dt=0.0, keep=False):
    rows = []
    for b in g.itertuples():
        t0 = b.trigger_time + dt; ins = inside(b, C.ra.values, C.dec.values, shift)
        for k in np.nonzero(ins)[0]:
            if any(lo <= t0 <= hi for lo, hi in win[k]):
                rows.append(dict(trigger=b.trigger_name, t0_mjd=b.trigger_time, t0=Time(b.trigger_time, format="mjd").isot[:16], gbm_ra=b.ra, gbm_dec=b.dec, model=maps[b.trigger_name][0], id=C.id[k], ra=C.ra[k], dec=C.dec[k],
                                 sense=C.sense[k], pairs=C.pairs[k], verdict=C.verdict[k], sep_from_gbm_centre_deg=float(sep_deg(C.ra[k], C.dec[k], b.ra, b.dec))))
    return rows


# known-pair check of the separation function and the map lookup (a burst's own catalogue position must lie in its 90% region)
assert abs(sep_deg(10.0, 0.0, 11.0, 0.0) - 1.0) < 1e-9
own = np.mean([bool(inside(b, np.array([b.ra]), np.array([b.dec]), 0.0)[0]) for b in g.itertuples()])
real = count(); R = pd.DataFrame(real); R.to_csv(os.path.join(W, "gbm_xmatch.csv"), index=False)
ctrl = {}
for s in (90.0, 180.0, 270.0): ctrl["rot%d" % s] = len(count(shift=s))
for d in (-120.0, -60.0, 60.0, 120.0): ctrl["dt%+d" % d] = len(count(dt=d))
S = dict(n_bursts=len(g), n_with_map=sum(v[0] == "map" for v in maps.values()), n_transients=len(C), verdicts=C.verdict.value_counts().to_dict(), own_position_in_90pct=float(own),
         n_real_matches=len(real), n_real_transients=int(R.id.nunique()) if len(R) else 0, n_real_bursts=int(R.trigger.nunique()) if len(R) else 0,
         controls=ctrl, control_mean=float(np.mean(list(ctrl.values()))), control_mean_rot=float(np.mean([ctrl[k] for k in ctrl if k.startswith("rot")])), control_mean_dt=float(np.mean([ctrl[k] for k in ctrl if k.startswith("dt")])))
json.dump(S, open(os.path.join(W, "gbm_xmatch_summary.json"), "w"), indent=1, default=str); print(json.dumps(S, indent=1, default=str))
pd.set_option("display.width", 250)
if len(R): print(R.drop(columns=["t0_mjd"]).to_string(index=False))
