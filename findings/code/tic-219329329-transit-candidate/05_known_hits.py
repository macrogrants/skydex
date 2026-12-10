"""Step 5: first-pass 'already known?' for every hit, target and neighbours out to 42 arcsec.
Paths: (1) VizieR cone (Harvard mirror, ASU interface) on VSX (B/vsx), ASAS-SN (II/366), ATLAS (J/AJ/156/241), ZTF Chen+ 2020 (J/ApJS/249/18),
WISE Chen+ 2018 (J/ApJS/237/28), TESS EB catalogue Prsa+ 2022 (J/ApJS/258/16); (2) Gaia DR3 at ESA: gaia_source + vari_eclipsing_binary +
vari_classifier_result + vari_summary + nss_two_body_orbit. Every path is first run on a positive control; a failed lookup is stored as an error.
Usage: 05_known_hits.py hits.csv known_hits.csv"""
import sys, csv, time, json, requests, io
from concurrent.futures import ThreadPoolExecutor
from astropy.table import Table
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) research-script"}
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
GAIA = "https://gea.esac.esa.int/tap-server/tap/sync"
SRC = {"vsx": ("B/vsx/vsx", ["Name", "Type", "Period", "V"]), "asassn": ("II/366/catv2021", ["ASASSN-V", "Type", "Per"]),
       "atlas": ("J/AJ/156/241/table4", ["ATOID", "Class", "fp-LSper"]), "ztf": ("J/ApJS/249/18/table2", ["ID", "Type", "Per"]),
       "wise": ("J/ApJS/237/28/table2", ["WISE", "Type", "Per"]), "prsa22": ("J/ApJS/258/16/tess-ebs", ["TIC", "Per", "Morph"])}
CTRL = {"vsx": (0.06334, 64.60735), "asassn": (183.64405, -67.03202), "atlas": (105.13624, -13.36704), "ztf": (0.40765, 50.09434),
        "wise": (147.05182, 9.58021), "prsa22": (175.1082987591, -6.1025301959)}
def viz(ra, dec, rad=42.0):
    """Returns {key: [rows]} or None on failure."""
    p = [("-source", ",".join(v[0] for v in SRC.values())), ("-c", "%.6f %+.6f" % (ra, dec)), ("-c.rs", str(rad)), ("-out.max", "50"), ("-out.add", "_r")]
    for k in SRC.values():
        pass
    p += [("-out", c) for c in sorted({c for v in SRC.values() for c in v[1]})]
    for k in range(3):
        try:
            r = requests.get(VIZ, params=p, headers=UA, timeout=60)
            if r.status_code == 200 and "#INFO" in r.text[:3000] or r.text.startswith("#"):
                out = {k_: [] for k_ in SRC}; cur = None; hdr = None; st = 0
                for l in r.text.split("\n"):
                    if l.startswith("#Name:"):
                        nm = l.split(":", 1)[1].strip(); cur = next((k_ for k_, v in SRC.items() if v[0] == nm), None); st = 0; hdr = None; continue
                    if l.startswith("#") or cur is None: continue
                    if not l.strip(): 
                        if st >= 3: cur = None
                        continue
                    if st == 0: hdr = l.split("\t"); st = 1; continue
                    if st in (1, 2): st += 1; continue
                    out[cur].append(dict(zip(hdr, [x.strip() for x in l.split("\t")])))
                if "error" in r.text[:2000].lower() and not any(out.values()): raise RuntimeError("vizier error text")
                return out
        except Exception as e:
            pass
        time.sleep(3 * (k + 1))
    return None
def gaia(ra, dec, rad=42.0):
    q = ("SELECT g.source_id, DISTANCE(POINT('ICRS', g.ra, g.dec), POINT('ICRS', %.7f, %.7f))*3600 AS sep, g.phot_g_mean_mag AS g, g.phot_rp_mean_mag AS rp, "
         "g.phot_variable_flag AS vflag, g.non_single_star AS nss, e.frequency AS eb_freq, c.best_class_name AS cls, c.best_class_score AS cls_score, n.nss_solution_type AS nss_type, n.period AS nss_period "
         "FROM gaiadr3.gaia_source AS g LEFT JOIN gaiadr3.vari_eclipsing_binary AS e ON e.source_id = g.source_id "
         "LEFT JOIN gaiadr3.vari_classifier_result AS c ON c.source_id = g.source_id LEFT JOIN gaiadr3.nss_two_body_orbit AS n ON n.source_id = g.source_id "
         "WHERE 1 = CONTAINS(POINT('ICRS', g.ra, g.dec), CIRCLE('ICRS', %.7f, %.7f, %.6f)) ORDER BY sep" % (ra, dec, ra, dec, rad / 3600))
    for k in range(3):
        try:
            r = requests.post(GAIA, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, headers=UA, timeout=120)
            if r.status_code == 200 and r.text.startswith("source_id"):
                return list(csv.DictReader(io.StringIO(r.text)))
        except Exception: pass
        time.sleep(4 * (k + 1))
    return None
import os
def one(r):
    fn = "known_cache/%s.json" % r["tic"]
    if os.path.exists(fn): return json.load(open(fn))
    o = one_(r)
    if not o["errors"] and r["tic"] != "ctrl": json.dump(o, open(fn, "w"))
    return o
def one_(r):
    tic, ra, dec = r["tic"], float(r["ra"]), float(r["dec"])
    o = dict(tic=tic, errors=[])
    v = viz(ra, dec)
    if v is None: o["errors"].append("vizier")
    else:
        for k, rows in v.items():
            near = [x for x in rows if float(x["_r"]) <= 10.0]; far = [x for x in rows if float(x["_r"]) > 10.0]
            if k == "vsx": near = [x for x in near if x.get("V") != "3"]; far = [x for x in far if x.get("V") != "3"]
            f = lambda xs: "; ".join("%s [%s] P=%s r=%s" % (x.get(SRC[k][1][0], ""), x.get(SRC[k][1][1], ""), x.get(SRC[k][1][2], ""), x["_r"]) for x in xs)
            o[k] = f(near); o[k + "_nb"] = f(far)
    g = gaia(ra, dec)
    if g is None or not g: o["errors"].append("gaia_dr3")
    else:
        fl = lambda x: float(x) if x not in ("", "null") else None
        mag = [(fl(x["rp"]) if fl(x["rp"]) is not None else (fl(x["g"]) or 99) - 0.5) for x in g]
        near = [i for i, x in enumerate(g) if float(x["sep"]) < 3.0]
        it = min(near, key=lambda i: mag[i]) if near else 0
        t = g[it]
        o.update(gaia_source_id=t["source_id"], gaia_sep=round(float(t["sep"]), 2), gaia_rp=mag[it], dr3_vflag=t["vflag"], dr3_nss_flag=t["nss"],
                 dr3_nss_two_body=";".join(sorted({x["nss_type"] for x in g if x["source_id"] == t["source_id"] and x["nss_type"]})),
                 dr3_eb_period=(round(1 / float(t["eb_freq"]), 6) if t["eb_freq"] else ""), dr3_class=t["cls"])
        nbv = []
        for i, x in enumerate(g):
            if x["source_id"] == t["source_id"]: continue
            if x["eb_freq"] or x["cls"] or x["vflag"] == "VARIABLE" or x["nss_type"]:
                nbv.append("%s sep=%.1f dmag=%.1f vflag=%s cls=%s ebP=%s nss=%s" % (x["source_id"], float(x["sep"]), mag[i] - mag[it], x["vflag"], x["cls"], (round(1 / float(x["eb_freq"]), 5) if x["eb_freq"] else ""), x["nss_type"]))
        o["dr3_nb_variable"] = " || ".join(sorted(set(nbv)))
    o["errors"] = "|".join(o["errors"])
    return o
if __name__ == "__main__":
    # positive controls on the VizieR path: each catalogue must return its own known row
    for k, (ra, dec) in CTRL.items():
        v = viz(ra, dec, 5.0)
        assert v is not None and len(v[k]) >= 1, "positive control failed for " + k
        print("control ok:", k, {a: b for a, b in v[k][0].items() if a != "_r"}, flush=True)
    v = viz(10.0, 10.0, 5.0); assert v is not None and not any(v.values()), "negative control failed"
    # Gaia path control: OGLE/Gaia eclipsing binary must come back with an EB period -- use a DR3 vari_eclipsing_binary row found at run time
    r = requests.post(GAIA, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": "SELECT TOP 1 e.source_id, g.ra, g.dec FROM gaiadr3.vari_eclipsing_binary AS e JOIN gaiadr3.gaia_source AS g ON g.source_id = e.source_id WHERE g.phot_g_mean_mag < 12"}, headers=UA, timeout=120)
    c = list(csv.DictReader(io.StringIO(r.text)))[0]
    g = one(dict(tic="ctrl", ra=c["ra"], dec=c["dec"]))
    assert g.get("dr3_eb_period"), "Gaia positive control failed"; print("control ok: gaia", c["source_id"], g["dr3_eb_period"], g["dr3_class"], flush=True)
    rows = list(csv.DictReader(open(sys.argv[1]))); os.makedirs("known_cache", exist_ok=True)
    with ThreadPoolExecutor(4) as ex: out = list(ex.map(one, rows))
    keys = ["tic", "errors", "gaia_source_id", "gaia_sep", "gaia_rp", "dr3_vflag", "dr3_nss_flag", "dr3_nss_two_body", "dr3_eb_period", "dr3_class", "dr3_nb_variable"]
    for k in SRC: keys += [k, k + "_nb"]
    w = csv.DictWriter(open(sys.argv[2], "w"), fieldnames=keys, restval=""); w.writeheader(); w.writerows(out)
    print("rows", len(out), "with errors", sum(1 for o in out if o["errors"]))
