"""Rank every program / pointing group of the Roman public release for a slow-mover search.
Input : work/transients/followup/third/roman_visit_index.csv (first+last exposure header of every visit, all 53 programs),
        data/index/keys.tsv (number of exposures and of L4 catalogues per visit).
Method: imaging visits only (exposure_type WFI_IMAGE, no grism/prism/dark). Visits are grouped into "stares": friends-of-friends on
        pointing (link if < 0.25 deg; the WFI field is ~0.8 x 0.4 deg) AND in time (gap between consecutive visits of the group
        < 3 h). For each stare: n visits, n exposures (name x element), time span, filters, summed exposure time (estimated from
        first/last exptime of each visit), ecliptic latitude, Galactic latitude, solar elongation seen from Roman, expected TNO
        rate (reflex motion at 40 au) -> minutes needed for 2 pixels.
Output: work/movers/stares.csv (one row per stare), work/movers/program_rank.csv (one row per program), printed table.
usage : 01_rank_fields.py"""
import os, re, sys, numpy as np, pandas as pd, warnings
warnings.simplefilter("ignore")
from astropy.coordinates import SkyCoord, get_body_barycentric
from astropy.time import Time
import astropy.units as u
out = "work/movers"; os.makedirs(out, exist_ok=True)
V = pd.read_csv("work/transients/followup/third/roman_visit_index.csv", dtype={"prog": str}); V = V[V.error.fillna("") == ""].copy()
V["spec"] = V.filt.isin(["grism", "prism", "dark"]) | ~V.exposure_type.str.contains("IMAGE", na=False)
# exposure and catalogue counts per visit from the bucket listing
cnt = {}; catn = {}
pat = re.compile(r"roman/public/(\d+)/L2/(r\d{19})_(\d{4})_wfi(\d\d)_([a-z0-9]+)_wcs\.asdf"); patc = re.compile(r"roman/public/(\d+)/L4/(r\d{19})_(\d{4})_wfi(\d\d)_([a-z0-9]+)_cat\.parquet")
for l in open("data/index/keys.tsv"):
    if "_wcs.asdf" in l:
        m = pat.match(l)
        if m: cnt.setdefault(m.group(2), set()).add((m.group(3), m.group(5)))
    elif "_cat.parquet" in l:
        m = patc.match(l)
        if m: catn[m.group(2)] = catn.get(m.group(2), 0) + 1
g = V.groupby("visit"); T = g.agg(prog=("prog", "first"), t0=("mjd_mid", "min"), t1=("mjd_mid", "max"), ra=("ra_ref", "mean"), dec=("dec_ref", "mean"), exptime=("exptime", "mean"), filts=("filt", lambda s: ",".join(sorted(set(s)))),
                                 spec=("spec", "all"), rx=("rx", "mean"), ry=("ry", "mean"), rz=("rz", "mean")).reset_index()
T["nexp"] = [len(cnt.get(v, ())) for v in T.visit]; T["ncat"] = [catn.get(v, 0) for v in T.visit]; T["allfilts"] = [",".join(sorted(set(f for _, f in cnt.get(v, ())))) for v in T.visit]
T = T[~T.spec].sort_values("t0").reset_index(drop=True)
# friends-of-friends in (position, time)
c = SkyCoord(T.ra.values * u.deg, T.dec.values * u.deg); xyz = c.cartesian.xyz.value.T
from scipy.spatial import cKDTree
tree = cKDTree(xyz); pairs = tree.query_pairs(2 * np.sin(np.radians(0.25) / 2), output_type="ndarray")
par = np.arange(len(T))
def find(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
t0 = T.t0.values; t1 = T.t1.values
for i, j in pairs:
    if min(abs(t0[i] - t1[j]), abs(t0[j] - t1[i]), abs(t0[i] - t0[j])) < 3.0 / 24: par[find(i)] = find(j)
T["stare"] = [find(i) for i in range(len(T))]
rows = []
for s, d in T.groupby("stare"):
    ra = np.degrees(np.arctan2(np.sin(np.radians(d.ra)).mean(), np.cos(np.radians(d.ra)).mean())) % 360; dec = d.dec.mean(); cc = SkyCoord(ra * u.deg, dec * u.deg)
    tm = Time(d.t0.mean(), format="mjd"); sun = -np.array([d.rx.mean(), d.ry.mean(), d.rz.mean()]) + get_body_barycentric("sun", tm).xyz.to_value("km"); sun /= np.linalg.norm(sun)
    elong = np.degrees(np.arccos(np.clip(sun @ cc.cartesian.xyz.value, -1, 1)))
    # reflex rate of a body at 40 au on a circular orbit (arcsec/h), order of magnitude: v_obs*cos(angle)/d - v_obj/d
    rows.append(dict(stare=s, prog=d.prog.iloc[0], ra=round(ra, 4), dec=round(dec, 4), ecl_lat=round(cc.barycentrictrueecliptic.lat.deg, 2), gal_lat=round(cc.galactic.b.deg, 2), elong=round(elong, 1),
                     start=Time(d.t0.min(), format="mjd").isot[:16], span_h=round((d.t1.max() - d.t0.min()) * 24, 2), nvisit=len(d), nexp=int(d.nexp.sum()), ncat=int(d.ncat.sum()), filts="|".join(sorted(set(",".join(d.allfilts).split(",")))),
                     exptime=round(d.exptime.median(), 0), extent_deg=round(float(cc.separation(SkyCoord(d.ra.values * u.deg, d.dec.values * u.deg)).max().deg), 3)))
S = pd.DataFrame(rows).sort_values(["prog", "start"]); S.to_csv(out + "/stares.csv", index=False)
sky = pd.read_csv("work/skydex_index/roman_programs.csv", dtype=str); mv = sky[sky.kind.str.contains("moving|asteroid|trans-nep|kuiper|distant", case=False, na=False)].groupby("roman_program").finding_id.agg(lambda s: ";".join(sorted(set(s))))
P = []
for p, d in S.groupby("prog"):
    ok = d[(d.span_h >= 0.2) & (d.nexp >= 3)]
    P.append(dict(prog=p, n_stares=len(d), n_usable=len(ok), min_abs_ecl_lat=round(d.ecl_lat.abs().min(), 1), med_abs_gal_lat=round(d.gal_lat.abs().median(), 1), max_span_h=d.span_h.max(), med_span_usable_h=round(ok.span_h.median(), 2) if len(ok) else np.nan,
                  nexp_usable=int(ok.nexp.sum()), exptime=d.exptime.median(), filts="|".join(sorted(set("|".join(d.filts).split("|")))), usable_lowecl=int(((ok.ecl_lat.abs() < 20) & (ok.gal_lat.abs() > 15)).sum()), skydex_mover_entries=mv.get(p, "")))
P = pd.DataFrame(P); P.to_csv(out + "/program_rank.csv", index=False)
pd.set_option("display.width", 300); pd.set_option("display.max_rows", 500); pd.set_option("display.max_colwidth", 70)
print(P.sort_values(["usable_lowecl", "min_abs_ecl_lat"], ascending=[False, True]).to_string(index=False))
print("\nstares with |ecl lat| < 25 deg, span >= 0.2 h, >= 3 exposures:")
print(S[(S.ecl_lat.abs() < 25) & (S.span_h >= 0.2) & (S.nexp >= 3)].to_string(index=False))
