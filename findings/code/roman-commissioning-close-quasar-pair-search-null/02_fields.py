"""Select the in-focus imaging exposures at |b| >= 30 deg away from the Magellanic Clouds, group them into fields,
and check the focal-plane geometry (detector outlines predicted from the wfi01 reference frame) against real s_regions.
Outputs: work/qsopair/exposures.csv (selected exposures with field id), work/qsopair/fields.csv"""
import os, sys, io, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlib import *
import pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u
from scipy.cluster.hierarchy import fcluster, linkage
os.chdir(ROOT)
E = pd.read_csv(WORK + "/exposures_all.csv")
print("all", len(E), "errors", E.err.notna().sum() if "err" in E else 0)
E = E[E.etype == "WFI_IMAGE"].copy()
print("defocus values", E.defocus.value_counts(dropna=False).to_dict())
print("quality", E.quality.value_counts(dropna=False).to_dict())
sc = SkyCoord(E.ra_ref.values * u.deg, E.dec_ref.values * u.deg)
E["glat"] = sc.galactic.b.deg; E["glon"] = sc.galactic.l.deg
E["d_lmc"] = sc.separation(SkyCoord(80.894 * u.deg, -69.756 * u.deg)).deg
E["d_smc"] = sc.separation(SkyCoord(13.187 * u.deg, -72.829 * u.deg)).deg
keep = (E.glat.abs() >= 30) & (E.d_lmc > 8) & (E.d_smc > 5) & (E.defocus.astype(str).isin(["0", "0.0"]))
print("kept", keep.sum(), "of", len(E))
E = E[keep].copy()
xyz = unit(E.ra_ref.values, E.dec_ref.values)
lab = fcluster(linkage(xyz, "single"), 2 * np.sin(np.radians(0.9) / 2), "distance")
E["fld"] = lab
rows = []
for f, g in E.groupby("fld"):
    c = unit(g.ra_ref.values, g.dec_ref.values).mean(0); c /= np.linalg.norm(c); ra0, dec0 = radec(c)
    rad = sep_arcsec(g.ra_ref.values, g.dec_ref.values, ra0, dec0).max() / 3600.0
    rows.append(dict(fld=f, ra=float(ra0), dec=float(dec0), rad_exp=rad, glat=g.glat.median(), nexp=len(g), progs=" ".join(sorted(set(g.prog.astype(str)))),
                     filts=" ".join("%s:%d" % (k, v) for k, v in sorted(g.filt.value_counts().items())), ndates=g.start.str[:10].nunique(),
                     d0=g.start.str[:10].min(), d1=g.start.str[:10].max(), exptime_med=g.exptime.median()))
F = pd.DataFrame(rows).sort_values("ra")
F["name"] = ["F%02d" % i for i in range(1, len(F) + 1)]
E = E.merge(F[["fld", "name"]], on="fld").rename(columns={"name": "field"})
F.to_csv(WORK + "/fields.csv", index=False); E.to_csv(WORK + "/exposures.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200); pd.set_option("display.max_colwidth", 70)
print(F[["name", "ra", "dec", "rad_exp", "glat", "nexp", "progs", "filts", "ndates", "d0", "d1", "exptime_med"]].to_string(index=False))
# geometry check: predict wfi01 outline for every exposure and compare to its own s_region; and wfi10 of a far exposure
geo = json.load(open(WORK + "/fp_geometry.json"))
dmax = []
for _, r in E.sample(300, random_state=1).iterrows():
    A = attitude(r.ra_ref, r.dec_ref, r.roll_ref)
    pr = np.array(geo["wfi01"]) @ A.T
    v = [float(x) for x in r.s_region.split()[2:]]
    ra, de = radec(pr)
    dmax.append(sep_arcsec(ra, de, v[0::2], v[1::2]).max())
print("wfi01 outline predicted vs header: median %.2f arcsec, max %.2f arcsec (300 exposures)" % (np.median(dmax), np.max(dmax)))
import asdf, re
r = E[E.prog == 1062].iloc[40]
raw = http_get("roman/public/1062/L2/%s_wfi10_%s_wcs.asdf" % (r.exp, r.filt.lower()))
y = re.sub(r"\n\s+", " ", raw[:raw.find(b"\xd3BLK")].decode("utf8", "replace"))
v = [float(x) for x in re.search(r"s_region: ['\"]?POLYGON ICRS([\s\d.eE+\-]+)", y).group(1).split()]
A = attitude(r.ra_ref, r.dec_ref, r.roll_ref); ra, de = radec(np.array(geo["wfi10"]) @ A.T)
print("wfi10 outline of a 1062 exposure predicted vs header: max %.2f arcsec" % sep_arcsec(ra, de, v[0::2], v[1::2]).max())
