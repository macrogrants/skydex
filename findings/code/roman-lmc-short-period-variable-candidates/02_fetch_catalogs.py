#!/usr/bin/env python
"""Step 2: download every external variable-star list for the field (read-only public queries, generic
client name, nothing identifying sent).  Each source is saved raw under work/lmcvar/ext/ and logged with
UTC time and status in work/lmcvar/ext/query_log.csv; a failed query is logged FAILED (never 'no match').

Sources
  OGLE-IV OCVS LMC (rrlyr, dsct, ecl+ell, cep, acep, t2cep, hb): copied from work/lmc/ext/ogle (downloaded by the
      earlier agent from ogle.astrouw.edu.pl, date in its download_date.txt)
  OGLE-III CVS LMC lpv, dpv, rcb, dsct, ecl, rrlyr ident files (ogle.astrouw.edu.pl)
  Gaia DR3 vari_summary + classifier + SOS tables (Gaia archive TAP), and all Gaia sources (depth)
  VSX, EROS-2 periodic variables (Kim+ 2014), MACHO variables (II/247) and MACHO eclipsing binaries
      (Faccioli+ 2007, Derekas+ 2007), VMC variables (Cusano+ 2021 RR Lyrae, Ripepi+ 2022 Cepheids) from a
      VizieR mirror (ASU interface)
  SIMBAD (TAP at the CfA mirror): every object in the box with its object type
"""
import os, sys, io, time, datetime, shutil
import requests, pandas as pd, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V

EXT = os.path.join(V.W, "ext"); os.makedirs(EXT, exist_ok=True)
HDR = {"User-Agent": "python-requests"}
BOX = (79.30, 81.26, -70.05, -69.06)      # ra0, ra1, dec0, dec1: field plus margin
VIZ = ["https://vizier.idia.ac.za/viz-bin/asu-tsv", "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv",
       "https://vizier.cds.unistra.fr/viz-bin/asu-tsv"]
SIMBAD = ["https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]
GAIA = "https://gea.esac.esa.int/tap-server/tap/sync"
LOG = os.path.join(EXT, "query_log.csv")


def now(): return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def log(name, service, status, n, detail=""):
    new = not os.path.exists(LOG)
    with open(LOG, "a") as f:
        if new: f.write("utc,name,service,status,n_rows,detail\n")
        f.write(f'{now()},{name},{service},{status},{n},"{detail}"\n')
    print(now(), name, service, status, n, detail, flush=True)


def vizier(name, table, racol="RAJ2000", deccol="DEJ2000", out="**"):
    dest = os.path.join(EXT, name + ".tsv")
    if os.path.exists(dest): return
    errs = []
    for url in VIZ:
        try:
            p = {"-source": table, "-out.max": "unlimited", "-out": out, "-oc.form": "dec", "-out.add": "_RAJ,_DEJ",
                 racol: f"{BOX[0]}..{BOX[1]}", deccol: f"{BOX[2]}..{BOX[3]}"}
            r = requests.get(url, params=p, headers=HDR, timeout=300)
            txt = r.text
            if r.status_code != 200 or "<html" in txt[:500].lower(): errs.append(f"{url.split('/')[2]}: HTTP {r.status_code}"); continue
            lines = [l for l in txt.splitlines() if l and not l.startswith("#")]
            if len(lines) < 3:
                if "No object found" in txt or "#INFO" in txt and len(lines) == 0:
                    errs.append(f"{url.split('/')[2]}: empty answer"); continue
                errs.append(f"{url.split('/')[2]}: no table in answer"); continue
            open(dest, "w").write(txt)
            log(name, url.split("/")[2] + ":" + table, "OK", len(lines) - 3); return
        except Exception as e:
            errs.append(f"{url.split('/')[2]}: {type(e).__name__}")
    log(name, table, "FAILED", 0, "; ".join(errs))


def tap(name, urls, adql, fmt="csv"):
    dest = os.path.join(EXT, name + ".csv")
    if os.path.exists(dest): return
    errs = []
    for url in urls:
        try:
            r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT=fmt, MAXREC="3000000", QUERY=adql), headers=HDR, timeout=600)
            if r.status_code != 200 or r.text.lstrip().startswith("<"): errs.append(f"{url.split('/')[2]}: HTTP {r.status_code} {r.text[:120]!r}"); continue
            open(dest, "w").write(r.text)
            log(name, url.split("/")[2], "OK", r.text.count("\n") - 1); return
        except Exception as e:
            errs.append(f"{url.split('/')[2]}: {type(e).__name__}")
    log(name, "TAP", "FAILED", 0, "; ".join(errs).replace('"', "'"))


def ogle3(cls, files=("ident.dat",)):
    for f in files:
        dest = os.path.join(EXT, f"ogle3_{cls}_{f}")
        if os.path.exists(dest): continue
        try:
            r = requests.get(f"https://ogle.astrouw.edu.pl/ogle/ogle3/OIII-CVS/lmc/{cls}/{f}", headers=HDR, timeout=300); r.raise_for_status()
            open(dest, "wb").write(r.content); log(f"ogle3_{cls}_{f}", "ogle.astrouw.edu.pl", "OK", r.content.count(b"\n"))
        except Exception as e:
            log(f"ogle3_{cls}_{f}", "ogle.astrouw.edu.pl", "FAILED", 0, type(e).__name__)


if __name__ == "__main__":
    src = os.path.join(V.ROOT, "work", "lmc", "ext", "ogle"); dst = os.path.join(EXT, "ogle4")
    if not os.path.exists(dst):
        shutil.copytree(src, dst); log("ogle4_ocvs", "copy of work/lmc/ext/ogle", "OK", len(os.listdir(dst)), open(os.path.join(src, "download_date.txt")).read().strip())
    for c in ("lpv", "dpv", "rcb", "dsct", "ecl", "rrlyr"): ogle3(c)
    b = f"s.ra BETWEEN {BOX[0]} AND {BOX[1]} AND s.dec BETWEEN {BOX[2]} AND {BOX[3]}"
    tap("gaia_vari", [GAIA],
        "SELECT s.source_id, s.ra, s.dec, s.phot_g_mean_mag, s.bp_rp, s.parallax, s.parallax_error, s.pmra, s.pmdec, "
        "v.in_vari_classification_result, v.in_vari_rrlyrae, v.in_vari_cepheid, v.in_vari_short_timescale, v.in_vari_long_period_variable, "
        "v.in_vari_eclipsing_binary, v.in_vari_rotation_modulation, v.in_vari_ms_oscillator, v.in_vari_compact_companion, v.in_vari_agn, "
        "c.best_class_name, c.best_class_score, rr.pf, rr.p1_o, eb.frequency AS eb_freq, st.frequency AS st_freq, ms.frequency1 AS ms_freq "
        "FROM gaiadr3.gaia_source AS s JOIN gaiadr3.vari_summary AS v ON s.source_id = v.source_id "
        "LEFT JOIN gaiadr3.vari_classifier_result AS c ON s.source_id = c.source_id "
        "LEFT JOIN gaiadr3.vari_rrlyrae AS rr ON s.source_id = rr.source_id "
        "LEFT JOIN gaiadr3.vari_eclipsing_binary AS eb ON s.source_id = eb.source_id "
        "LEFT JOIN gaiadr3.vari_short_timescale AS st ON s.source_id = st.source_id "
        "LEFT JOIN gaiadr3.vari_ms_oscillator AS ms ON s.source_id = ms.source_id WHERE " + b)
    tap("gaia_all", [GAIA], "SELECT s.source_id, s.ra, s.dec, s.phot_g_mean_mag, s.bp_rp, s.parallax, s.parallax_error, s.pmra, s.pmdec, "
        "s.phot_variable_flag FROM gaiadr3.gaia_source AS s WHERE " + b)
    vizier("vsx", "B/vsx/vsx")
    vizier("eros2_kim2014", "J/A+A/566/A43/table2")
    vizier("macho_var", "II/247/machovar")
    vizier("macho_eb_faccioli2007", "J/AJ/134/1963/EBs")
    vizier("macho_eb_derekas2007", "J/ApJ/663/249/table1")
    vizier("vmc_rrl_cusano2021", "J/MNRAS/504/1/table3")
    vizier("vmc_cep_ripepi2022", "J/MNRAS/512/563/table2")
    tap("simbad", SIMBAD, f"SELECT main_id, ra, dec, otype, V, I FROM basic LEFT JOIN allfluxes ON oid = oidref "
        f"WHERE ra BETWEEN {BOX[0]} AND {BOX[1]} AND dec BETWEEN {BOX[2]} AND {BOX[3]}")
