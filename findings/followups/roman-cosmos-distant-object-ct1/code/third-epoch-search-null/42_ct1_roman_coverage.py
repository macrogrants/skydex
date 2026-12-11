"""Which Roman exposures of the whole public release contain the candidate's predicted position at their own time? (rules A1, A2, A4)
 1 every visit header of work/transients/followup/third/roman_visit_index.csv (41_roman_visit_index.py): the orbit families
   (bound, Dchi2 <= 9; N-body model of orbfit.py) are propagated to the header time and seen from Roman (barycentric state in the
   header); angular distance between the header reference position and the nearest family orbit
 2 visits with a header within SEL deg: every exposure x detector footprint (s_region of the L2 wcs file, streamed, not kept);
   an exposure covers the candidate if a family orbit is inside a detector footprint by >= 1.5 arcsec
usage: 42_ct1_roman_coverage.py <id> <family tag or -> [<family tag> ...]
-> work/transients/followup/<id>_third_roman_visits.csv, _third_roman_coverage.csv, _third_roman.txt"""
import sys, os, io, re, warnings, numpy as np, pandas as pd, requests
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orbfit as of, tlib
import asdf
from astropy.time import Time
from concurrent.futures import ThreadPoolExecutor
cid = sys.argv[1]; tags = ["" if t == "-" else t for t in sys.argv[2:]] or [""]; out = "work/transients/followup"; T3 = out + "/third"; L = []; SEL = 2.0; MARGIN = 1.5
B = "https://stpubdata.s3.amazonaws.com/"; UA = {"User-Agent": "python-requests"}
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); L.append(s)
V = pd.read_csv(T3 + "/roman_visit_index.csv", dtype={"prog": str}); bad = V[V.error.fillna("") != ""]; V = V[V.error.fillna("") == ""].reset_index(drop=True)
P("visit headers: %d read, %d failed; programs %d; visits %d; dates %s .. %s; optical elements: %s" % (len(V), len(bad), V.prog.nunique(), V.visit.nunique(), V.start.min()[:10], V.start.max()[:10], V.filt.value_counts().to_dict()))
dark = V.filt.str.lower().eq("dark") | V.ra_ref.isna(); P("dark exposures / headers without a sky position (not usable): %d headers in programs %s" % (dark.sum(), sorted(V.prog[dark].unique())))
V = V[~dark].reset_index(drop=True)
def roman_state(df):
    t = Time(df.mjd_mid.values, format="mjd", scale="utc"); dt = (df.mjd_mid.values - df.eph_time.values) * 86400.0
    return t.tdb.mjd, (df[["rx", "ry", "rz"]].values + df[["vx", "vy", "vz"]].values * dt[:, None]) / of.AU
FAMS = {}
for tag in tags:
    F = np.load("%s/%s%s_orbit_family.npz" % (out, cid, tag)); p = F["p"][F["dchi2"] <= 9.0]; FAMS[tag] = dict(p=np.vstack([p, F["p_best"][None]]), t0=float(F["t0"]), Rref=F["Rref"], Vref=F["Vref"])
tmjd, Rrom = roman_state(V); eph = of.Ephem(min(tmjd.min(), min(f["t0"] for f in FAMS.values())) - 3, max(tmjd.max(), max(f["t0"] for f in FAMS.values())) + 3)
def sep_deg(ra, dec, ra0, dec0):
    a, d, a0, d0 = map(np.radians, (ra, dec, ra0, dec0)); return np.degrees(np.arccos(np.clip(np.sin(d) * np.sin(d0) + np.cos(d) * np.cos(d0) * np.cos(a - a0), -1, 1)))
# ---------------- 1 all visits
ut, inv = np.unique(tmjd, return_inverse=True)
for tag, f in FAMS.items():
    ps = np.vstack([f["p"][:-1][::max(1, (len(f["p"]) - 1) // 300)], f["p"][-1:]]); r, v = of.state_from_attr(ps, f["Rref"], f["Vref"]); smin = np.empty(len(V)); sbest = np.empty(len(V)); ext = np.empty(len(V)); rab = np.empty(len(V)); deb = np.empty(len(V))
    for i0 in range(0, len(V), 400):
        sl = slice(i0, i0 + 400); ra, dec, _ = of.observe(eph, r, v, f["t0"], tmjd[sl], Rrom[sl]); ra = np.degrees(ra); dec = np.degrees(dec)
        s = sep_deg(ra, dec, V.ra_ref.values[sl, None], V.dec_ref.values[sl, None]); smin[sl] = s.min(1); sbest[sl] = s[:, -1]; ext[sl] = sep_deg(ra, dec, ra[:, -1:], dec[:, -1:]).max(1); rab[sl] = ra[:, -1]; deb[sl] = dec[:, -1]
    k = "roman" if tag == "" else tag.strip("_"); V["sep_min_deg_" + k] = np.round(smin, 4); V["sep_best_deg_" + k] = np.round(sbest, 4); V["family_max_offset_deg_" + k] = np.round(ext, 4); V["ra_best_" + k] = rab; V["dec_best_" + k] = deb
    P("family %s%s (%d of %d orbits with Dchi2<=9 used for this pass): over all header times the family's largest offset from its best-fit orbit is %.3f deg (median %.3f); best-fit track from Roman: RA %.2f..%.2f Dec %.2f..%.2f"
      % (cid, tag, len(ps), len(f["p"]), ext.max(), np.median(ext), rab.min(), rab.max(), deb.min(), deb.max()))
sc = [c for c in V.columns if c.startswith("sep_min_deg_")]; V["sep_min_deg"] = V[sc].min(axis=1)
V.drop(columns=["rx", "ry", "rz", "vx", "vy", "vz", "key", "error"]).to_csv("%s/%s_third_roman_visits.csv" % (out, cid), index=False)
g = V.groupby("prog").agg(visits=("visit", "nunique"), first=("start", "min"), last=("start", "max"), nearest_deg=("sep_min_deg", "min")).reset_index().sort_values("nearest_deg")
P("distance of the nearest header reference position to the nearest family orbit at that time, per program (%d programs with sky exposures):" % len(g)); P(g.round(3).to_string(index=False))
near = sorted(V.visit[V.sep_min_deg <= SEL].unique()); P("visits with a header within %.1f deg of a family orbit: %d (programs %s)" % (SEL, len(near), sorted(V.prog[V.visit.isin(near)].unique())))
# ---------------- 2 footprints of the examined visits
keys = [l.split("\t")[0] for l in open(T3 + "/keys_wcs.tsv")]; keys = [k for k in keys if any(("/" + v + "_") in k for v in near)]; FC = T3 + "/roman_footprints_near.csv"
done = pd.read_csv(FC, dtype={"prog": str}) if os.path.exists(FC) else pd.DataFrame(columns=["key"]); todo = [k for k in keys if k not in set(done.key)]
def one(k):
    m_ = re.match(r"roman/public/(\d+)/L2/((r\d{19})_\d{4})_wfi(\d\d)_([a-z0-9]+)_wcs\.asdf$", k); loc = "work/transients/wcs/%s/%s" % (m_.group(1), os.path.basename(k))
    for attempt in range(4):
        try:
            src = loc if os.path.exists(loc) else io.BytesIO(requests.get(B + k, headers=UA, timeout=120).content)
            with asdf.open(src) as af:
                m = af["roman"]["meta"]; e = m["ephemeris"]; t0 = Time(str(m["exposure"]["start_time"]), scale="utc"); t1 = Time(str(m["exposure"]["end_time"]), scale="utc")
                return dict(key=k, prog=m_.group(1), visit=m_.group(3), exp=m_.group(2), det=int(m_.group(4)), filt=m_.group(5), mjd_mid=(t0.mjd + t1.mjd) / 2, start=str(m["exposure"]["start_time"]), exptime=float(m["exposure"]["effective_exposure_time"]),
                            s_region=str(m["wcsinfo"]["s_region"]), eph_time=float(e["time"]), rx=float(e["spatial_x"]), ry=float(e["spatial_y"]), rz=float(e["spatial_z"]), vx=float(e["velocity_x"]), vy=float(e["velocity_y"]), vz=float(e["velocity_z"]), error="")
        except Exception as ex_: err = repr(ex_)[:100]
    return dict(key=k, error=err)
if todo:
    with ThreadPoolExecutor(5) as pool: done = pd.concat([done, pd.DataFrame(list(pool.map(one, todo)))], ignore_index=True)
    done.to_csv(FC, index=False)
Fp = done[done.key.isin(keys) & (done.error.fillna("") == "")].reset_index(drop=True); P("footprints read for the examined visits: %d detector-exposures (%d failed), %d exposures" % (len(Fp), len(keys) - len(Fp), len(Fp.drop_duplicates(["exp", "filt"]))))
rows = []
if len(Fp):
    E = Fp.drop_duplicates(["exp", "filt"]).sort_values("mjd_mid").reset_index(drop=True); te, Re = roman_state(E)
    for tag, f in FAMS.items():
        k = "roman" if tag == "" else tag.strip("_"); r, v = of.state_from_attr(f["p"], f["Rref"], f["Vref"]); cov = []; best = []; dist = []; rb = []; db = []
        for i0 in range(0, len(E), 100):
            sl = slice(i0, i0 + 100); ra, dec, _ = of.observe(eph, r, v, f["t0"], te[sl], Re[sl]); ra = np.degrees(ra); dec = np.degrees(dec)
            for j, e in enumerate(E.iloc[sl].itertuples()):
                ra0, dec0 = ra[j, -1], dec[j, -1]; x, y = tlib.tan_project(ra[j], dec[j], ra0, dec0); inside = np.zeros(len(x), bool); dmin = np.inf
                for d_ in Fp[(Fp.exp == e.exp) & (Fp.filt == e.filt)].itertuples():
                    vtx = np.array(d_.s_region.replace("POLYGON ICRS", "").split(), float).reshape(-1, 2); px, py = tlib.tan_project(vtx[:, 0], vtx[:, 1], ra0, dec0); poly = np.c_[px, py]; inside |= tlib.inside_margin(x, y, poly, MARGIN)
                    dmin = min(dmin, float(np.hypot(px.mean(), py.mean())))
                cov.append(float(inside[:-1].mean())); best.append(bool(inside[-1])); dist.append(dmin / 3600.0); rb.append(ra0); db.append(dec0)
        E["frac_family_covered_" + k] = np.round(cov, 4); E["best_fit_covered_" + k] = best; E["nearest_detector_centre_deg_" + k] = np.round(dist, 4); E["ra_best_" + k] = rb; E["dec_best_" + k] = db
    fc = [c for c in E.columns if c.startswith("frac_family_covered_")]; E["covered_any"] = (E[fc] > 0).any(axis=1)
    E.drop(columns=["key", "det", "s_region", "rx", "ry", "rz", "vx", "vy", "vz", "error"]).to_csv("%s/%s_third_roman_coverage.csv" % (out, cid), index=False)
    s = E.groupby(["prog", "visit", "filt"]).agg(date=("start", lambda v_: v_.min()[:16]), exposures=("exp", "count"), covering=("covered_any", "sum"), **{c: (c, "max") for c in fc}).reset_index()
    P("examined visits (max covered fraction of each family over the visit's exposures):"); pd.set_option("display.width", 250); P(s.to_string(index=False))
    C = E[E.covered_any]; P("exposures covering at least one family orbit: %d (%s)" % (len(C), C.groupby(["prog", "filt"]).size().to_dict()))
    known = {"E2": "r01049020", "E3": "r01049030"}; new = C[~C.exp.str[:9].isin(known.values())]
    P("of these, exposures OUTSIDE the two program-1049 epochs already used (2026-11-12, 2026-12-08): %d" % len(new))
    if len(new): P(new[["prog", "exp", "filt", "start", "exptime"] + fc].to_string(index=False))
    else:
        nn = E[~E.exp.str[:9].isin(known.values())]
        if len(nn):
            dc = [c for c in E.columns if c.startswith("nearest_detector_centre_deg_")]; j = nn[dc].min(axis=1).idxmin(); P("NO FURTHER ROMAN COVERAGE. nearest other examined exposure: %s %s %s (%s): nearest detector centre %.3f deg from the best-fit prediction" % (nn.prog[j], nn.exp[j], nn.filt[j], nn.start[j][:16], nn.loc[j, dc].min()))
        else: P("NO FURTHER ROMAN COVERAGE: no other visit within %.1f deg." % SEL)
        o = V[~V.prog.eq("1049")].sort_values("sep_min_deg").iloc[0]; P("nearest visit of any OTHER program: program %s visit %s (%s, %s): header reference position %.2f deg from the nearest family orbit" % (o.prog, o.visit, o.filt, o.start[:10], o.sep_min_deg))
open("%s/%s_third_roman.txt" % (out, cid), "w").write("\n".join(L) + "\n")
