"""Track 2 tables for the second field (Roman program 1083, Orion): ranked survivors (if any) and nearest misses.

Pixel coordinates are detector pixels in one named calibrated (L2) image per quartet (the first F213 exposure that
contains the quartet centroid at least 100 px from the detector edge), from that image's gwcs at the Gaia position
moved to the exposure epoch.

Inputs : work/trapezium/search_real_K1_orion.parquet, gaia_orion.parquet, l2_index_1083.csv, images/l2wcs/
Outputs: deliverables/track2_ranked_orion.md/.csv, deliverables/track2_near_misses_orion.md/.csv
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/18_orion_track2_tables.py
"""
import os, sys, json, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fields import *
import l2cut, tables
from astropy.time import Time

cat, cfg = load_field("orion")
T = pd.read_parquet(os.path.join(W, "search_real_K1_orion.parquet"))
T = T[T.pass_K1].copy()
pix = {}; refimg = {}


def set_pix(idx, name):
    ra = cat.df.ra.values[idx].astype(float); dec = cat.df.dec.values[idx].astype(float)
    cov = l2cut.covering(float(ra.mean()), float(dec.mean()), margin=100, prog=1083)
    cov = cov[cov.file.str.startswith("r0108303")]
    c = cov[cov.filt == "f213"] if (cov.filt == "f213").any() else cov
    if not len(c): refimg[name] = "none"; return
    r = c.sort_values("start").iloc[0]
    rae, dece = propagate(ra, dec, cat.pmra[idx], cat.pmdec[idx], Time(r.start).jyear - EPOCH_GAIA)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        x, y = l2cut.detector_wcs(r.file).invert(rae, dece)
    for i, a, b in zip(idx, np.atleast_1d(x), np.atleast_1d(y)): pix[int(i)] = (float(a), float(b))
    refimg[name] = "%s (%s, start %s UTC); %d detector-exposures of program 1083 contain the centroid" % (r.file, r.filt.upper(), str(r.start)[:19], len(cov))


tables.setup(cat, {}, {}, pixfun_=lambda i: pix.get(int(i), (np.nan, np.nan)))
fin = T[T.pass_F1]
t2 = []
for n, r in enumerate(fin.sort_values("P3").head(5).itertuples(), 1):
    idx = np.array([r.i0, r.i1, r.i2, r.i3]); set_pix(idx, "T2-ORI-%d" % n)
    t2.append(tables.quartet_record(idx, "T2-ORI-%d" % n, dict(status="passes every Track 2 criterion", pixels="pixel coordinates in " + refimg["T2-ORI-%d" % n])))
nm = T[~T.pass_F1].copy()
nm["score"] = nm.N_iso + np.clip(np.log10(nm.P3.clip(lower=1e-300) / 1e-3), 0, None)
near = []; seen = []
for r in nm.sort_values(["score", "P3"]).itertuples():
    s = {r.sid0, r.sid1, r.sid2, r.sid3}
    if any(len(s & o) >= 2 for o in seen): continue
    seen.append(s)
    f = []
    if r.N_iso > 0: f.append("I1 (strict isolation): %d co-moving neighbour(s) within 2.5 R4" % r.N_iso)
    if not (r.P3 < 1e-3): f.append("F1: P_false = %.2g >= 1e-3 (annulus count %d)" % (r.P3, r.N_ann))
    name = "NM-ORI-%d" % (len(near) + 1)
    idx = np.array([r.i0, r.i1, r.i2, r.i3]); set_pix(idx, name)
    near.append(tables.quartet_record(idx, name, dict(status="NEAR MISS - not a candidate under the pre-registered rules", fails="; ".join(f), pixels="pixel coordinates in " + refimg[name])))
    if len(near) >= 5: break
HEAD = ("Field: calibrated Roman WFI images of program 1083 (Orion Nebula region, 2026-10-08); there is no release raster. Coordinates are Gaia DR3 ICRS at epoch 2016.0. "
        "Pixel coordinates are 0-based detector pixels in the calibrated image named under each quartet, from that image's own gwcs "
        "(the pipeline aligns each exposure to Gaia; see REPORT.md for the reported rms). Distance = 1/(mean parallax). Masses are approximate main-sequence "
        "values from Gaia photometry at that distance (pre-main-sequence stars are over-estimated). RUWE >= 1.4 is marked (!). "
        "Passing means consistent with common distance and motion within the stated errors, not bound.\n")
for qs, stem, title, intro in [
        (t2, "track2_ranked_orion", "Track 2, Orion field: uncatalogued Trapezium candidates from the blind Gaia DR3 search (ranked)", "%d quartet(s) pass every criterion of RULES.md." % len(fin)),
        (near, "track2_near_misses_orion", "Track 2, Orion field: nearest misses (NOT candidates)", "Quartets that pass the geometric and kinematic cuts but fail isolation and/or the Poisson test, ordered by how little they fail (%d quartets pass K1/K1R in total; all of them have at least one co-moving neighbour within 2.5 R4)." % len(T))]:
    tables.flat(qs).to_csv(os.path.join(DELIV, stem + ".csv"), index=False)
    md = ["# " + title, "", intro, "", HEAD]
    if not qs: md.append("**None.**\n")
    for n, q in enumerate(qs, 1): md.append(tables.md_quartet(q, n))
    open(os.path.join(DELIV, stem + ".md"), "w").write("\n".join(md))
    print(stem, len(qs))
print(json.dumps(refimg, indent=1))
print(min(T.N_iso), "= smallest N_iso among K1-pass quartets")
