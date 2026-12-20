"""Track R null control (added 2026-12-20, after selection): Euclid DR1 MER catalogue sources around the 227
selected radio positions and around control positions 60 arcsec north of each. Counts catalogue sources in rings
0-1.5, 1.5-2.5, 2.5-4 arcsec. Every query that fails is recorded as an error, never as zero.
Positive control: the same query at the position of a catalogued Euclid source must return it at < 0.1 arcsec."""
import csv, io, json, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, requests

TAP = "https://eas.esac.esa.int/tap-server/tap/sync"
MER = "dr1.mer_catalogue_wide_survey"
R_MAX = 4.0
CTRL = 60.0


def tap(q, tries=4):
    for i in range(tries):
        try:
            r = requests.post(TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), timeout=90)
            if r.status_code == 200 and r.text.startswith("object_id"):
                return list(csv.DictReader(io.StringIO(r.text)))
            err = f"HTTP {r.status_code}: {r.text[:120]}"
        except Exception as e:
            err = repr(e)[:160]
        time.sleep(3 * (i + 1))
    raise RuntimeError(err)


def cone(ra, dec, rad=R_MAX):
    q = (f"SELECT object_id, right_ascension, declination, flux_h_templfit, flux_vis_psf FROM {MER} WHERE 1=CONTAINS("
         f"POINT('ICRS', right_ascension, declination), CIRCLE('ICRS', {ra:.7f}, {dec:.7f}, {rad / 3600:.7f}))")
    rows = tap(q)
    out = []
    for r in rows:
        dx = (float(r["right_ascension"]) - ra) * np.cos(np.radians(dec)) * 3600
        dy = (float(r["declination"]) - dec) * 3600
        out.append([round(float(np.hypot(dx, dy)), 3), r["flux_h_templfit"] or None, r["flux_vis_psf"] or None])
    return sorted(out, key=lambda t: t[0])


def job(args):
    name, kind, ra, dec = args
    try:
        return dict(name=name, kind=kind, ra=ra, dec=dec, seps=cone(ra, dec), error=None)
    except Exception as e:
        return dict(name=name, kind=kind, ra=ra, dec=dec, seps=None, error=str(e))


def main(cands, out):
    rows = [r for r in csv.DictReader(open(cands)) if not r.get("removed")]
    # positive control: re-find one catalogued source near the first candidate
    ra0, dec0 = float(rows[0]["ra"]), float(rows[0]["dec"])
    near = tap(f"SELECT TOP 1 object_id, right_ascension, declination, flux_h_templfit FROM {MER} WHERE 1=CONTAINS("
               f"POINT('ICRS', right_ascension, declination), CIRCLE('ICRS', {ra0}, {dec0}, {20 / 3600}))")
    pc = cone(float(near[0]["right_ascension"]), float(near[0]["declination"]), 1.0)
    print("positive control: nearest separation", pc[:1], flush=True)
    assert pc and pc[0][0] < 0.1, "query path does not recover a catalogued source"
    jobs = []
    for r in rows:
        ra, dec = float(r["ra"]), float(r["dec"])
        jobs += [(r["name"], "source", ra, dec), (r["name"], "control", ra, dec + CTRL / 3600)]
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(job, jobs))
    with open(out, "w") as f:
        for r in res:
            f.write(json.dumps(r) + "\n")
    for kind in ("source", "control"):
        ok = [r for r in res if r["kind"] == kind and r["error"] is None]
        bad = [r for r in res if r["kind"] == kind and r["error"] is not None]
        n = len(ok)
        a = sum(any(s < 1.5 for s, *_ in r["seps"]) for r in ok)
        b = sum(any(1.5 <= s < 2.5 for s, *_ in r["seps"]) for r in ok)
        c = sum(any(2.5 <= s < 4.0 for s, *_ in r["seps"]) for r in ok)
        print(f"{kind}: measured {n}, errors {len(bad)} | any source <1.5\": {a} | 1.5-2.5\": {b} | 2.5-4\": {c}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
