"""Priority-2 fallback (planned survey footprints, NO Roman image): which classical Trapezium-catalogue systems lie
inside the planned pointings of the Roman community-defined surveys.

Footprints come from the public APT files of the approved programs (downloaded from the STScI Roman program pages):
  1430 Roman Galactic Plane Survey, 1400 High-Latitude Wide-Area Survey: RegionTarget tile centres + tile size;
  1420 Galactic Bulge Time-Domain Survey: fixed targets (one WFI field each, mosaic offsets not applied).
A system is called
  "inside"  if its position is inside the outline polygon (RegionCoordinates) of a planned survey region, or within 15'
            of a fixed-target centre (one WFI field; mosaic offsets and roll are not modelled);
  "edge"    if it is outside every outline but within the tile half-diagonal of a planned tile centre of that region
            (tiles overhang the outline), or within 25' of a fixed-target centre.
These are region-level tests: detector gaps, roll angles and the as-flown schedule are not modelled.

Inputs : work/trapezium/queries/survey_apt/roman_<prog>.aptx, queries/track1/vizier_I_134_allsky.tsv, vizier_J_ApJ_541_841_allsky.tsv
Outputs: work/trapezium/survey/tiles.csv, work/trapezium/survey/coverage.csv (systems inside/edge; input of 14_other_fields_test.py)
Run    : .venv/bin/python code/trapezium/22_survey_footprints.py
"""
import os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tlib import *
import pandas as pd
import qlog, vz
from astropy.coordinates import SkyCoord, FK4
import astropy.units as u

SD = os.path.join(W, "survey"); os.makedirs(SD, exist_ok=True)
PROGS = {1430: "Galactic Plane Survey", 1400: "High-Latitude Wide-Area Survey", 1420: "Galactic Bulge Time-Domain Survey"}
for p in PROGS:
    qlog.http_get("https://www.stsci.edu/roman-program-info/download/roman/apt/%d/" % p, "survey_apt/roman_%d" % p, "aptx", timeout=300, binary=True)


def sex(v):
    a = [float(x) for x in re.split(r"[:\s]+", v.strip())]
    ra = (a[0] + a[1] / 60 + a[2] / 3600) * 15
    sgn = -1 if v.strip().split()[-1].startswith("-") or re.search(r"\s-", v) else 1
    dec = sgn * (abs(a[3]) + a[4] / 60 + a[5] / 3600)
    return ra, dec


tiles = []; regions = []
for p, sname in PROGS.items():
    t = open(os.path.join(qlog.QDIR, "survey_apt/roman_%d.aptx" % p), errors="replace").read()
    for m in re.finditer(r"<RegionTarget ([^>]*)>(.*?)</RegionTarget>", t, re.S):
        at = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
        tw, th = float(at.get("TileWidth", "nan")), float(at.get("TileHeight", "nan"))
        for c in re.findall(r'<EquatorialCoordinates Value="([^"]+)"', m.group(2)):
            ra, dec = sex(c)
            tiles.append(dict(prog=p, survey=sname, region=at.get("Name", ""), kind="region tile", ra=ra, dec=dec, tile_w_arcmin=tw, tile_h_arcmin=th))
        poly = np.array([sex(c) for c in re.findall(r'<RegionCoordinates Value="([^"]+)"', m.group(2))])
        regions.append(dict(prog=p, survey=sname, region=at.get("Name", ""), poly=poly))
    for m in re.finditer(r"<FixedTarget>(.*?)</FixedTarget>", t, re.S):
        nm = re.search(r"<TargetName>(.*?)</TargetName>", m.group(1)); c = re.search(r'<EquatorialCoordinates Value="([^"]+)"', m.group(1))
        if c:
            ra, dec = sex(c.group(1))
            tiles.append(dict(prog=p, survey=sname, region=nm.group(1) if nm else "", kind="fixed target", ra=ra, dec=dec, tile_w_arcmin=np.nan, tile_h_arcmin=np.nan))
T = pd.DataFrame(tiles)
T.to_csv(os.path.join(SD, "tiles.csv"), index=False)
json.dump([dict(prog=r["prog"], survey=r["survey"], region=r["region"], outline_radec=r["poly"].tolist()) for r in regions], open(os.path.join(SD, "region_outlines.json"), "w"))
print(T.groupby(["prog", "survey", "kind"]).agg(n=("ra", "size"), regions=("region", "nunique"), w=("tile_w_arcmin", "median"), h=("tile_h_arcmin", "median")).to_string())
from matplotlib.path import Path
for r in regions:      # gnomonic projection about the mean direction of the outline: great-circle edges become straight lines
    P = r["poly"]; v = np.c_[np.cos(np.radians(P[:, 1])) * np.cos(np.radians(P[:, 0])), np.cos(np.radians(P[:, 1])) * np.sin(np.radians(P[:, 0])), np.sin(np.radians(P[:, 1]))].mean(0)
    v /= np.linalg.norm(v); r["cen"] = (float(np.degrees(np.arctan2(v[1], v[0])) % 360), float(np.degrees(np.arcsin(v[2]))))
    X, Y = local_xy(P[:, 0], P[:, 1], *r["cen"]); r["path"] = Path(np.c_[X, Y]); r["rmax"] = float(np.hypot(X, Y).max())
    # area of the outline (flat approximation in the projection), square degrees
    r["area_deg2"] = float(0.5 * abs(np.dot(X, np.roll(Y, -1)) - np.dot(Y, np.roll(X, -1))) / 3600.0 ** 2)
print("outline areas (deg2, one per region; HLWAS regions repeat per filter and orientation):")
print(pd.DataFrame([dict(survey=r["survey"], region=r["region"], n_vertices=len(r["poly"]), area_deg2=round(r["area_deg2"], 1)) for r in regions]).groupby("survey").agg(n=("region", "size"), area_max=("area_deg2", "max"), area_sum=("area_deg2", "sum")).to_string())


def in_regions(ra, dec):
    hit = []
    for r in regions:
        if angsep(ra, dec, *r["cen"]) > r["rmax"] + 60: continue
        X, Y = local_xy(ra, dec, *r["cen"])
        if r["path"].contains_point((float(X), float(Y))): hit.append(r)
    return hit


# classical Trapezium catalogues
st = vz.parse_tsv(open(os.path.join(qlog.QDIR, "track1/vizier_I_134_allsky.tsv"), errors="replace").read())[0]["I/134/data"]
sm = st[st.MainFlag.str.strip() == "*"].copy()
def _ids(i):
    m = re.match(r"^(\d{2})(\d{3})([NS])(\d{2})(\d{2})$", i.strip())
    return ((int(m.group(1)) + int(m.group(2)) / 600.0) * 15, (int(m.group(4)) + int(m.group(5)) / 60.0) * (1 if m.group(3) == "N" else -1))
rd = np.array([_ids(i) for i in sm.IDS]); sc = SkyCoord(rd[:, 0] * u.deg, rd[:, 1] * u.deg, frame=FK4(equinox="B1900")).icrs
S = pd.DataFrame(dict(cat="Salukvadze I/134", name=sm.IDS.str.strip().values, ra=sc.ra.deg, dec=sc.dec.deg, pos_precision_arcsec=90.0))
ac = vz.parse_tsv(open(os.path.join(qlog.QDIR, "track1/vizier_J_ApJ_541_841_allsky.tsv"), errors="replace").read())[0]["J/ApJ/541/841/trap"]
A = pd.DataFrame(dict(cat="Abt & Corbally 2000", name=("Trap " + ac.Trap.str.strip() + " = " + ac.Name.str.strip()).values,
                      ra=pd.to_numeric(ac._RAJ2000).values, dec=pd.to_numeric(ac._DEJ2000).values, pos_precision_arcsec=1.0))
C = pd.concat([S, A], ignore_index=True)
tx = np.cos(np.radians(T.dec.values)) * np.cos(np.radians(T.ra.values)); ty = np.cos(np.radians(T.dec.values)) * np.sin(np.radians(T.ra.values)); tz = np.sin(np.radians(T.dec.values))
rows = []
for r in C.itertuples():
    v = np.array([np.cos(np.radians(r.dec)) * np.cos(np.radians(r.ra)), np.cos(np.radians(r.dec)) * np.sin(np.radians(r.ra)), np.sin(np.radians(r.dec))])
    sep = np.degrees(np.arccos(np.clip(tx * v[0] + ty * v[1] + tz * v[2], -1, 1))) * 60.0      # arcmin
    fixed = (T.kind == "fixed target").values
    hit = in_regions(r.ra, r.dec)
    k_fix = np.flatnonzero(fixed & (sep <= 15.0))
    redge = np.where(fixed, 25.0, np.hypot(T.tile_w_arcmin, T.tile_h_arcmin) / 2.0)
    k_ed = np.flatnonzero(sep <= redge)
    if not hit and not len(k_ed): continue
    status = "inside" if (hit or len(k_fix)) else "edge"
    sv = sorted(set([h["survey"] for h in hit] + list(T.survey.values[k_fix]))) if status == "inside" else sorted(set(T.survey.values[k_ed]))
    rg = sorted(set([h["region"] for h in hit] + list(T.region.values[k_fix]))) if status == "inside" else sorted(set(T.region.values[k_ed]))
    rows.append(dict(cat=r.cat, name=r.name, ra=r.ra, dec=r.dec, pos_precision_arcsec=r.pos_precision_arcsec, status=status,
                     surveys="; ".join(sv), regions="; ".join(rg[:3]) + (" (+%d more)" % (len(rg) - 3) if len(rg) > 3 else ""),
                     nearest_tile_centre_arcmin=float(sep.min())))
O = pd.DataFrame(rows)
O.to_csv(os.path.join(SD, "coverage.csv"), index=False)
print(len(C), "catalogue systems;", len(O), "inside or at the edge of a planned tile")
print(O.groupby(["cat", "status", "surveys"]).size().to_string())
