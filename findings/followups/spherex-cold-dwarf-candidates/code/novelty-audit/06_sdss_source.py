"""Nature of the SDSS source 1.4" from CWISE J013425.70+333752.4 (computed from the saved archive answers).

Inputs (saved in data/j0134/): sdss_dr17.csv (SkyServer DR17 fGetNearbyObjEq 0.4'), ps1_stack.csv, ps1_mean.csv
(MAST PS1 DR2, 10.8" cone), catwise.csv, allwise.csv, unwise.csv (IRSA TAP, 14.4" cone), gaia.csv (Gaia DR3, 20"),
legacy_*.csv (NOIRLab Data Lab, ls_dr9/ls_dr10 tractor 2' cone). UltracoolSheet Main for the colour control.
The colour control uses data/j0134/ucs_T6.5-T8_colours.csv, an extract of the UltracoolSheet v2.1.0 Main table
(Best et al., Zenodo 10.5281/zenodo.15802304, CC BY 4.0); give the full Main.csv as a 2nd argument to rebuild it.
Usage: python3 06_sdss_source.py [<data/j0134 dir> [<UltracoolSheet Main.csv>]]
"""
import csv, math, os, sys, statistics
from common import *
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "data", "j0134")
UCS = sys.argv[2] if len(sys.argv) > 2 else None
EXTRACT = os.path.join(D, "ucs_T6.5-T8_colours.csv")
def rd(fn):
    L = [l for l in open(os.path.join(D, fn)) if not l.startswith("#")]
    return list(csv.DictReader(L))
o = [x for x in load_objects() if "J013425.70" in x["name"]][0]
CAR = dict(pmra=0.322, pmdec=-0.012, e=0.040)   # Cepeda-Arroita & Rebolo catalogue.csv row (CatWISE -> SPHEREx motion)
def yr(mjd): return 2000.0 + (float(mjd) - 51544.5) / 365.25
def off(ra, dec, ra0, dec0):
    return (ra - ra0) * math.cos(math.radians(dec0)) * 3600, (dec - dec0) * 3600
def pred(ep, pm=None):
    p = dict(o); 
    if pm: p.update(pmra=pm["pmra"], pmdec=pm["pmdec"])
    return track(p, ep)
out = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)

P("Target: %s  CatWISE2020 ra_pm,dec_pm = %.7f %.7f (2015.405), pm = (%+.3f, %+.3f) +- %.3f arcsec/yr" % (o["name"], o["ra0"], o["dec0"], o["pmra"], o["pmdec"], o["sigpm"]))
s = rd("sdss_dr17.csv")
P("\nSDSS DR17 primary objects within 24 arcsec of the 2025.9 position: %d" % len(s))
g = min(s, key=lambda r: sep_arcsec(float(r["ra"]), float(r["dec"]), o["ra0"], o["dec0"]))
ra_s, dec_s, ep_s = float(g["ra"]), float(g["dec"]), yr(g["mjd"])
P("Nearest to the CatWISE position: objid %s  ra,dec = %.7f %.7f  epoch %.2f (MJD %s)" % (g["objid"], ra_s, dec_s, ep_s, g["mjd"]))
P("  separation from CatWISE 2015.4 position: %.2f arcsec (dRA*, dDec = %+.2f, %+.2f)" % ((sep_arcsec(ra_s, dec_s, o["ra0"], o["dec0"]),) + off(ra_s, dec_s, o["ra0"], o["dec0"])))
P("  type=%s (3 = galaxy, 6 = star); per band r/i/z: %s/%s/%s; probPSF=%s; clean=%s; petroRad_r = %.2f +- %.2f arcsec" % (g["type"], g["type_r"], g["type_i"], g["type_z"], g["probPSF"], g["clean"], float(g["petroRad_r"]), float(g["petroRadErr_r"])))
for b in "ugriz":
    e = float(g["psfMagErr_" + b]); P("  psfMag_%s = %.2f +- %.2f  (S/N ~ %.1f)   modelMag_%s = %.2f" % (b, float(g["psfMag_" + b]), e, 1.0857 / e, b, float(g["modelMag_" + b])))
P("  position errors: %.2f, %.2f arcsec" % (float(g["raErr"]), float(g["decErr"])))
for lab, pm in (("CatWISE2020 motion", None), ("Cepeda-Arroita & Rebolo motion", CAR)):
    r, d = pred(ep_s, pm); dx, dy = off(ra_s, dec_s, r, d)
    spm = (pm["e"] if pm else o["sigpm"]) * abs(ep_s - o["epoch0"])
    sig = math.hypot(spm, 0.16)
    P("  dwarf predicted at %.2f with %s: %.7f %.7f ; SDSS - predicted = (%+.2f, %+.2f) arcsec = %.2f arcsec ; 1-sigma per axis ~ %.2f arcsec" % (ep_s, lab, r, d, dx, dy, math.hypot(dx, dy), sig))

st = rd("ps1_stack.csv")
p = min(st, key=lambda r: sep_arcsec(float(r["raMean"]), float(r["decMean"]), ra_s, dec_s))
P("\nPan-STARRS1 DR2 stack object nearest the SDSS source: %s (%.2f arcsec from it)" % (p["objName"], sep_arcsec(float(p["raMean"]), float(p["decMean"]), ra_s, dec_s)))
for b in "grizy":
    P("  %sPSFMag = %.2f +- %.2f" % (b, float(p[b + "PSFMag"]), float(p[b + "PSFMagErr"])))
for b in "rizy":
    ra_b, dec_b, ep = float(p[b + "ra"]), float(p[b + "dec"]), yr(p[b + "Epoch"])
    r, d = pred(ep); dx, dy = off(ra_b, dec_b, r, d); gx, gy = off(ra_b, dec_b, ra_s, dec_s)
    P("  %s-band stack position %.7f %.7f, mean epoch %.2f: minus dwarf track = (%+.2f, %+.2f) = %.2f arcsec ; minus SDSS source = (%+.2f, %+.2f) = %.2f arcsec" % (b, ra_b, dec_b, ep, dx, dy, math.hypot(dx, dy), gx, gy, math.hypot(gx, gy)))
# stationarity of the optical source: SDSS r/g position (2008.8) vs PS1 r, i (2012.4-2012.6)
for b in "ri":
    ep = yr(p[b + "Epoch"]); dx, dy = off(float(p[b + "ra"]), float(p[b + "dec"]), ra_s, dec_s)
    ex = o["pmra"] * (ep - ep_s); ey = o["pmdec"] * (ep - ep_s)
    P("  optical source, SDSS %.2f -> PS1 %s %.2f: moved (%+.2f, %+.2f) arcsec; the dwarf moves (%+.2f, %+.2f) in that time" % (ep_s, b, ep, dx, dy, ex, ey))
J = 17.95
y, ey = float(p["yPSFMag"]), float(p["yPSFMagErr"]); z, ez = float(p["zPSFMag"]), float(p["zPSFMagErr"])
P("  y(PS1, AB) - J(MKO, Vega; J = %.2f from the Cepeda-Arroita & Rebolo catalogue) = %.2f +- %.2f ; z - y = %.2f +- %.2f" % (J, y - J, ey, z - y, math.hypot(ey, ez)))
# control: the same colours for known T6.5-T8 dwarfs in the UltracoolSheet
def f(x):
    try: return float(x)
    except Exception: return None
if UCS:
    with open(EXTRACT, "w") as fo:
        fo.write("name,sptnum_formula,y_P1,yerr_P1,z_P1,zerr_P1,J_MKO\n")
        for r in csv.DictReader(open(UCS, encoding="utf-8", errors="replace")):
            sp = f(r.get("sptnum_formula")); yy, jj, ye = f(r.get("y_P1")), f(r.get("J_MKO")), f(r.get("yerr_P1"))
            if sp is not None and 26.5 <= sp <= 28.0 and yy and jj and ye and ye < 0.15:
                fo.write(",".join('"%s"' % r["name"] if k == "name" else (r.get(k) or "") for k in ("name", "sptnum_formula", "y_P1", "yerr_P1", "z_P1", "zerr_P1", "J_MKO")) + "\n")
yj, zy = [], []
for r in csv.DictReader(open(EXTRACT)):
    yy, jj = f(r["y_P1"]), f(r["J_MKO"]); yj.append(yy - jj)
    zz, ze = f(r["z_P1"]), f(r["zerr_P1"])
    if zz and ze and ze < 0.2: zy.append(zz - yy)
P("  control, UltracoolSheet T6.5-T8 dwarfs with yerr < 0.15: n = %d, y_P1 - J_MKO median %.2f (range %.2f to %.2f); z_P1 - y_P1 (n = %d) median %.2f (range %.2f to %.2f)" % (len(yj), statistics.median(yj), min(yj), max(yj), len(zy), statistics.median(zy), min(zy), max(zy)))

# control that can fail: the same two queries (5" PS1 stack cone, 6" SDSS cone) on an isolated known T7.5 dwarf of the
# same brightness, ULAS J015024.37+135924.0 (J_MKO = 17.73; UltracoolSheet position 27.6017, +13.9900)
c = rd("control_ulas0150_ps1_stack.csv"); cs = rd("control_ulas0150_sdss.csv")
P("\nControl, isolated T7.5 dwarf ULAS J015024.37+135924.0 (J = 17.73):")
for r in c:
    if r["primaryDetection"] == "1":
        P("  PS1 DR2 stack: " + ", ".join("%s = %.2f +- %.2f" % (b, float(r[b + "PSFMag"]), float(r[b + "PSFMagErr"])) for b in "grizy") + " ; z - y = %.2f" % (float(r["zPSFMag"]) - float(r["yPSFMag"])))
P("  SDSS DR17 objects within 6 arcsec: %d" % len(cs))
P("  -> a T7.5 of this brightness is seen by PS1 in y only (g, r, i errors 0.6-1.0 mag = not detected) and is not in SDSS.")

P("\nWISE-family entries within 14.4 arcsec (IRSA):")
for r in rd("allwise.csv"):
    P("  AllWISE %s  sep from CatWISE position %.2f arcsec  W1 = %s +- %s  W2 = %s +- %s" % (r["designation"], sep_arcsec(float(r["ra"]), float(r["dec"]), o["ra0"], o["dec0"]), r["w1mpro"], r["w1sigmpro"], r["w2mpro"], r["w2sigmpro"]))
for r in rd("catwise.csv"):
    P("  CatWISE2020 %s  sep %.2f arcsec  W1 = %s +- %s  W2 = %s +- %s  pm = (%s, %s)" % (r["source_name"], sep_arcsec(float(r["ra"]), float(r["dec"]), o["ra0"], o["dec0"]), r["w1mpro_pm"], r["w1sigmpro_pm"], r["w2mpro_pm"], r["w2sigmpro_pm"], r["pmra"], r["pmdec"]))
for r in rd("unwise.csv"):
    if r["ra_2"] and r["ra_1"]:
        dx, dy = off(float(r["ra_1"]), float(r["dec_1"]), float(r["ra_2"]), float(r["dec_2"]))
        P("  unWISE %s  sep %.2f arcsec  W1 centroid minus W2 centroid = (%+.2f, %+.2f) arcsec ; flux W1 %.1f, W2 %.1f nMgy(Vega)" % (r["unwise_objid"], sep_arcsec(float(r["ra"]), float(r["dec"]), o["ra0"], o["dec0"]), dx, dy, float(r["flux_1"]), float(r["flux_2"])))
P("\nGaia DR3 sources within 20 arcsec: %d" % len(rd("gaia.csv")))
for t in ("ls_dr10.tractor", "ls_dr9.tractor"):
    P("Legacy Surveys %s sources within 2 arcmin: %d (0 = no imaging coverage there)" % (t, len(rd("legacy_%s.csv" % t))))
# geometry: closest approach of the dwarf to the optical source, and separation at key epochs
best = min(((sep_arcsec(*pred(e), ra_s, dec_s), e) for e in [2005 + 0.05 * i for i in range(440)]))
P("\nClosest approach of the CatWISE track to the SDSS position: %.2f arcsec at %.1f" % best)
for e in (2010.5, 2015.4, 2020.0, 2025.9):
    P("  separation dwarf - optical source at %.1f: %.2f arcsec" % (e, sep_arcsec(*pred(e), ra_s, dec_s)))
open(os.path.join(HERE, "j0134_sdss_source.txt"), "w").write("\n".join(out) + "\n")
