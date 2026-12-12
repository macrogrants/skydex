"""Known-object and redshift checks for candidate positions. Read-only public queries, generic client name, no identifying details.
usage: 08_checks.py <csv with id,ra,dec> <out_prefix> [radius_arcsec]
Each service is first tried on a canary (the Faure et al. 2008 lens COSMOS 0038+4133); a failed service is recorded as NOT CHECKED."""
import os, sys, io, json, time, subprocess
import numpy as np, pandas as pd, requests
UA = {"User-Agent": "python-requests"}
CANARY = (150.15917, 2.69250)      # COSMOS 0038+4133
SIMBAD = ["https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]
NED = "https://ned.ipac.caltech.edu/tap/sync"
VIZ = ["https://vizier.idia.ac.za/viz-bin/asu-tsv", "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", "https://vizier.cds.unistra.fr/viz-bin/asu-tsv"]
DATALAB = "https://datalab.noirlab.edu/tap/sync"


def tap(url, q, timeout=60):
    r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=UA, timeout=timeout)
    r.raise_for_status()
    t = r.text
    if t.lstrip().startswith("<"):
        raise IOError(t[:200])
    return pd.read_csv(io.StringIO(t))


def simbad(ra, dec, rad):
    q = ("SELECT main_id, otype, ra, dec, rvz_redshift, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', %.6f, %.6f))*3600 AS sep "
         "FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1 ORDER BY sep") % (ra, dec, ra, dec, rad / 3600)
    err = None
    for u in SIMBAD:
        try:
            return tap(u, q), u
        except Exception as e:
            err = e
    raise err


def ned(ra, dec, rad):
    q = ("SELECT prefname, prefphytype, ra, dec, z FROM NEDTAP.objdir WHERE "
         "CONTAINS(POINT('J2000',ra,dec),CIRCLE('J2000',%f,%f,%f))=1") % (ra, dec, rad / 3600)
    return tap(NED, q, 90)


def vizier(source, ra, dec, rad, cols="**"):
    err = None
    for u in VIZ:
        try:
            r = requests.get(u, params={"-source": source, "-c": "%.6f %+.6f" % (ra, dec), "-c.rs": "%.1f" % rad, "-out.max": "50", "-out": cols, "-out.add": "_r"},
                             headers=UA, timeout=60)
            t = r.text
            if "Error=" in t or r.status_code != 200 or "<html" in t[:200].lower():
                raise IOError(t[:150].replace("\n", " "))
            lines = [l for l in t.splitlines() if l and not l.startswith("#")]
            if len(lines) < 4:
                return pd.DataFrame(), u
            hdr = lines[0].split("\t")
            rows = [l.split("\t") for l in lines[3:] if len(l.split("\t")) == len(hdr)]
            return pd.DataFrame(rows, columns=hdr), u
        except Exception as e:
            err = e
    raise err


def legacy_photoz(ra, dec, rad):
    out = []
    for rel in ("ls_dr10", "ls_dr9"):
        q = ("SELECT t.ls_id, t.ra, t.dec, t.type, t.mag_g, t.mag_r, t.mag_z, t.shape_r, p.z_phot_median, p.z_phot_l68, p.z_phot_u68, p.z_spec "
             "FROM %s.tractor AS t JOIN %s.photo_z AS p ON t.ls_id=p.ls_id WHERE 't'=Q3C_RADIAL_QUERY(t.ra,t.dec,%.6f,%.6f,%.6f)") % (rel, rel, ra, dec, rad / 3600)
        try:
            t = tap(DATALAB, q, 150); t.insert(0, "release", rel); out.append(t)
        except Exception as e:
            err = e
    if not out:
        raise err
    return pd.concat(out), "ls"


if __name__ == "__main__":
    src, outp = sys.argv[1], sys.argv[2]
    rad = float(sys.argv[3]) if len(sys.argv) > 3 else 10.0
    c = pd.read_csv(src)
    log = []
    services = {"simbad": lambda a, d: simbad(a, d, rad)[0], "ned": lambda a, d: ned(a, d, rad), "legacy_photoz": lambda a, d: legacy_photoz(a, d, 3.0)[0],
                "lsdr8_photoz_duncan22": lambda a, d: vizier("VII/292", a, d, 3.0)[0],
                "cosmos2020": lambda a, d: vizier("J/ApJS/258/11/classic", a, d, 2.0, "Classic,RAJ2000,DEJ2000,HSCimagAuto,UVISTAKsmagAuto,lpzBEST,EZzphot")[0]}
    canary = {"lsdr8_photoz_duncan22": (265.418011, 73.001057)}      # a bright galaxy in the PFAC field with a DR8 photo-z of 0.239
    ok = {}
    for nm, fn in services.items():
        try:
            t = fn(*canary.get(nm, CANARY)); ok[nm] = len(t) > 0
            if not ok[nm]:
                raise IOError("canary returned no rows")
            log.append("canary %s: OK, %d rows: %s" % (nm, len(t), "; ".join(str(x) for x in t.iloc[:4, 0].tolist())))
        except Exception as e:
            ok[nm] = False; log.append("canary %s: FAILED (%s) -> NOT CHECKED" % (nm, repr(e)[:120]))
    out = {}
    for _, r in c.iterrows():
        for nm, fn in services.items():
            if not ok[nm]:
                continue
            try:
                t = fn(r.ra, r.dec); t.insert(0, "cand", r.id); out.setdefault(nm, []).append(t)
                log.append("%s %s: %d rows" % (r.id, nm, len(t)))
            except Exception as e:
                log.append("%s %s: FAILED (%s) -> NOT CHECKED" % (r.id, nm, repr(e)[:120]))
            time.sleep(0.3)
    for nm, lst in out.items():
        pd.concat(lst).to_csv("%s_%s.csv" % (outp, nm), index=False)
    open(outp + "_log.txt", "w").write("query date (UTC): %s\nradius %.1f arcsec\n" % (time.strftime("%Y-%m-%d %H:%M", time.gmtime()), rad) + "\n".join(log) + "\n")
    print("\n".join(log))
