"""Track 1, other public Roman WFI fields (still Priority 1: real Roman imagery, not survey footprints).

Which systems of the two classical Trapezium catalogues (Abt & Corbally 2000, J/ApJ/541/841 table `trap`; Salukvadze,
I/134) lie inside ANY calibrated detector image of the public Roman commissioning release?  Step 1 is a coarse match of
catalogue positions to the pointing target of every visit (0.75 deg); step 2 downloads the 51 KB `_wcs.asdf` files of the
nearest visits and tests the catalogue position against each detector polygon (wcsinfo.s_region).

Salukvadze positions come from the IDS designation (B1900, 0.1 min / 1 arcmin precision) and are refined, where possible,
by the WDS entry nearest to that position (queried later in 14_other_fields_test.py).

Inputs : work/transients/followup/CT1_third_roman_visits.csv (visit index of the release), data/index/keys.tsv,
         work/trapezium/queries/track1/vizier_I_134_allsky.tsv, vizier_J_ApJ_541_841_allsky.tsv
Outputs: work/trapezium/other_fields/wcs/*.asdf, work/trapezium/other_fields/coverage.csv
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/13_other_fields_coverage.py
"""
import os, sys, re, warnings, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tlib import *
import pandas as pd, requests, asdf
import vz, qlog
from astropy.coordinates import SkyCoord, FK4
import astropy.units as u
from scipy.spatial import cKDTree
from concurrent.futures import ThreadPoolExecutor
warnings.simplefilter("ignore")
OD = os.path.join(W, "other_fields"); os.makedirs(os.path.join(OD, "wcs"), exist_ok=True)
B = "https://stpubdata.s3.amazonaws.com/"; UA = {"User-Agent": "astro-research-script/1.0"}

v = pd.read_csv(os.path.join(ROOT, "work/transients/followup/CT1_third_roman_visits.csv")).drop_duplicates(["prog", "visit"])
v = v[v.exposure_type == "WFI_IMAGE"] if "exposure_type" in v else v
def unit(ra, dec):
    ra = np.radians(ra); dec = np.radians(dec); return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]
tree = cKDTree(unit(v.target_ra.values, v.target_dec.values))

t = vz.parse_tsv(open(os.path.join(qlog.QDIR, "track1/vizier_I_134_allsky.tsv"), errors="replace").read())[0]["I/134/data"]
s = t[t.MainFlag.str.strip() == "*"]
def parse(i):
    m = re.match(r"^(\d{2})(\d{3})([NS])(\d{2})(\d{2})$", i.strip())
    return ((int(m.group(1)) + int(m.group(2)) / 600.0) * 15, (int(m.group(4)) + int(m.group(5)) / 60.0) * (1 if m.group(3) == "N" else -1))
rd = np.array([parse(i) for i in s.IDS]); c = SkyCoord(rd[:, 0] * u.deg, rd[:, 1] * u.deg, frame=FK4(equinox="B1900")).icrs
sal = pd.DataFrame(dict(cat="Salukvadze I/134", name=s.IDS.str.strip().values, ra=c.ra.deg, dec=c.dec.deg, pos_precision_arcsec=90.0))
t = vz.parse_tsv(open(os.path.join(qlog.QDIR, "track1/vizier_J_ApJ_541_841_allsky.tsv"), errors="replace").read())[0]
a = t["J/ApJ/541/841/trap"]
ab = pd.DataFrame(dict(cat="Abt & Corbally 2000", name=("Trap " + a.Trap.str.strip() + " = " + a.Name.str.strip()).values,
                       ra=pd.to_numeric(a._RAJ2000).values, dec=pd.to_numeric(a._DEJ2000).values, pos_precision_arcsec=1.0))
allc = pd.concat([sal, ab], ignore_index=True)
hits = tree.query_ball_point(unit(allc.ra.values, allc.dec.values), 2 * np.sin(np.radians(0.75) / 2))
print(len(sal), "Salukvadze systems,", len(ab), "Abt & Corbally rows;", sum(1 for h in hits if h), "within 0.75 deg of a Roman visit target")

keys = collections.defaultdict(list)
for line in open(os.path.join(ROOT, "data/index/keys.tsv")):
    k = line.split("\t")[0]
    if k.endswith("_wcs.asdf") and "/L2/" in k:
        vis = os.path.basename(k)[:20]
        keys[vis].append(k)


def get(k):
    dest = os.path.join(OD, "wcs", os.path.basename(k))
    if not (os.path.exists(dest) and os.path.getsize(dest) > 1000):
        r = requests.get(B + k, headers=UA, timeout=120); r.raise_for_status()
        open(dest, "wb").write(r.content)
    with asdf.open(dest) as af:
        m = af["roman"]["meta"]
        return dict(file=os.path.basename(k).replace("_wcs.asdf", ""), key_cal=k.replace("_wcs.asdf", "_cal.asdf"), filt=str(m["instrument"]["optical_element"]).lower(),
                    det=str(m["instrument"]["detector"]).lower(), start=str(m["exposure"]["start_time"]), exptime=float(m["exposure"]["effective_exposure_time"]),
                    s_region=str(m["wcsinfo"]["s_region"]))


def inpoly(px, py, poly):
    n = len(poly); inside = False
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


rows = []
for i, h in enumerate(hits):
    if not h: continue
    vv = v.iloc[h].copy()
    vv["sep"] = angsep(allc.ra[i], allc.dec[i], vv.target_ra.values, vv.target_dec.values)
    # nearest visits, at most 3 per (program, filter) and 24 in total
    vv = vv.sort_values("sep").groupby(["prog", "filt"]).head(3).head(24)
    cover = []
    for r in vv.itertuples():
        ks = [k for k in keys.get(r.visit, []) if "_0001_wfi" in k] or keys.get(r.visit, [])[:18]
        with ThreadPoolExecutor(6) as ex:
            metas = list(ex.map(get, ks))
        for m in metas:
            P = np.array([float(x) for x in m["s_region"].replace("POLYGON ICRS", "").split()]).reshape(-1, 2)
            X, Y = local_xy(P[:, 0], P[:, 1], allc.ra[i], allc.dec[i])
            if inpoly(0.0, 0.0, np.c_[X, Y]):
                # distance to the nearest polygon edge (arcsec), to judge margins
                d = min(abs(np.cross([X[(a_ + 1) % 4] - X[a_], Y[(a_ + 1) % 4] - Y[a_]], [-X[a_], -Y[a_]])) / np.hypot(X[(a_ + 1) % 4] - X[a_], Y[(a_ + 1) % 4] - Y[a_]) for a_ in range(4))
                cover.append(dict(prog=int(r.prog), visit=r.visit, edge_arcsec=float(d), **m))
    rec = dict(cat=allc.cat[i], name=allc.name[i], ra=allc.ra[i], dec=allc.dec[i], pos_precision_arcsec=allc.pos_precision_arcsec[i],
               progs_near=",".join(str(p) for p in sorted(set(v.iloc[h].prog))), n_visits_within_0p75deg=len(h),
               n_covering_detector_exposures=len(cover), filters=",".join(sorted({c_["filt"] for c_ in cover})),
               max_edge_margin_arcsec=max([c_["edge_arcsec"] for c_ in cover], default=np.nan),
               example_cal_key=cover[int(np.argmax([c_["edge_arcsec"] for c_ in cover]))]["key_cal"] if cover else "",
               covering_files=";".join(sorted(c_["file"] for c_ in cover)))
    rows.append(rec)
    print(rec["cat"], "|", rec["name"], "| progs", rec["progs_near"], "| covering detector-exposures (checked visits):", len(cover), rec["filters"], "| best edge margin %.0f\"" % (rec["max_edge_margin_arcsec"] if cover else float("nan")), flush=True)
pd.DataFrame(rows).to_csv(os.path.join(OD, "coverage.csv"), index=False)
