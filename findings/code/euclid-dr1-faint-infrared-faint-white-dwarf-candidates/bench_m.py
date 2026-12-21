"""Track M benchmark (added 2026-12-20): which infrared-faint white dwarfs of Bergeron et al. 2022 (VizieR J/ApJ/934/36)
lie in the Euclid DR1 wide survey, and does the Euclid catalogue hold a point source for them?
Positions come from Gaia DR3 (resolved from the SIMBAD name when it is a Gaia DR2 id, else from a 10 arcsec cone),
propagated to epoch 2024.5. Coverage = at least 3 Euclid MER sources within 30 arcsec.
Every failed query is kept as an error, never counted as 'not covered'."""
import csv, io, json, re, sys, time
from concurrent.futures import ThreadPoolExecutor
import requests

EUCLID = "https://eas.esac.esa.int/tap-server/tap/sync"
GAIA = "https://gea.esac.esa.int/tap-server/tap/sync"
MER = "dr1.mer_catalogue_wide_survey"


def tap(url, q, tries=4):
    err = None
    for i in range(tries):
        try:
            r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), timeout=120)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"):
                return list(csv.DictReader(io.StringIO(r.text)))
            err = f"HTTP {r.status_code}: {r.text[:150]}"
        except Exception as e:
            err = repr(e)[:150]
        time.sleep(3 * (i + 1))
    raise RuntimeError(err)


def read_bergeron(path):
    rows, cur, hdr = {}, None, None
    for line in open(path):
        if line.startswith("#Table"):
            cur, hdr = line.split()[1].rstrip(":"), None
            continue
        if line.startswith("#") or not line.strip():
            continue
        f = line.rstrip("\n").split("\t")
        if hdr is None:
            hdr = f
            continue
        if f[0].strip() in ("", "-" * len(f[0].strip())) or not f[0].strip().isdigit():
            continue
        d = {h.strip(): v.strip() for h, v in zip(hdr, f)}
        if d.get("_RA") and d.get("Name"):
            rows.setdefault(d["Name"], dict(name=d["Name"], ra=float(d["_RA"]), dec=float(d["_DE"]),
                                            oname=d.get("OName", ""), table=cur))
    return list(rows.values())


def gaia_pos(s):
    q = ("SELECT source_id, ra, dec, pmra, pmdec, phot_g_mean_mag, DISTANCE(POINT('ICRS', ra, dec), "
         f"POINT('ICRS', {s['ra']}, {s['dec']})) AS d FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), "
         f"CIRCLE('ICRS', {s['ra']}, {s['dec']}, {20 / 3600})) AND pm > 100 ORDER BY d")
    r = tap(GAIA, q)
    if not r:
        return None
    g = r[0]
    dt = 2024.5 - 2016.0
    import math
    dec = float(g["dec"]) + float(g["pmdec"]) * dt / 3.6e6
    ra = float(g["ra"]) + float(g["pmra"]) * dt / 3.6e6 / math.cos(math.radians(dec))
    return dict(gaia=g["source_id"], ra24=ra, dec24=dec, G=float(g["phot_g_mean_mag"]))


def job(s):
    try:
        g = gaia_pos(s)
        ra, dec = (g["ra24"], g["dec24"]) if g else (s["ra"], s["dec"])
        q = (f"SELECT right_ascension, declination, point_like_flag, flux_vis_psf, flux_h_templfit FROM {MER} WHERE "
             f"1=CONTAINS(POINT('ICRS', right_ascension, declination), CIRCLE('ICRS', {ra}, {dec}, {30 / 3600}))")
        e = tap(EUCLID, q)
        import math
        near = sorted(((math.hypot((float(x["right_ascension"]) - ra) * math.cos(math.radians(dec)),
                                   float(x["declination"]) - dec) * 3600, x) for x in e), key=lambda t: t[0])
        return dict(s, gaia=g, n30=len(e), nearest=round(near[0][0], 2) if near else None,
                    nearest_row=near[0][1] if near else None, error=None)
    except Exception as ex:
        return dict(s, error=str(ex))


if __name__ == "__main__":
    B = read_bergeron(sys.argv[1])
    print("Bergeron et al. 2022 objects:", len(B), {t: sum(b["table"] == t for b in B) for t in {b["table"] for b in B}})
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(job, B))
    json.dump(res, open(sys.argv[2], "w"), indent=1)
    errs = [r for r in res if r["error"]]
    cov = [r for r in res if not r["error"] and r["n30"] >= 3]
    print("errors:", len(errs), [r["name"] for r in errs][:10])
    print("covered by Euclid DR1 wide:", len(cov))
    for r in cov:
        print(r["name"], r["oname"], r["table"], "Gaia", (r["gaia"] or {}).get("gaia"), "G", (r["gaia"] or {}).get("G"),
              "nearest", r["nearest"], r["nearest_row"])
