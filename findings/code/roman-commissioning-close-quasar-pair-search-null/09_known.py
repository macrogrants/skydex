"""Positive-control lists: catalogued dual/binary quasars, quasar pairs and lensed quasars inside the field cones.
Whole VizieR tables (small literature tables) are fetched through the mirrors and matched to the field cones locally;
SIMBAD is queried per field for lens / lensed-image object types. Outputs in work/qsopair/known/.
usage: 09_known.py"""
import os, sys, io, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catq import *
warnings.simplefilter("ignore")
os.chdir(ROOT)
OUT = WORK + "/known"; os.makedirs(OUT, exist_ok=True)
F = pd.read_csv(WORK + "/fields.csv")
CATS = ["J/ApJ/925/162", "J/A+A/707/A30", "J/A+A/710/A191", "J/A+A/710/A180", "J/A+A/692/A154", "J/ApJS/264/4", "J/MNRAS/520/3305",
        "J/ApJS/269/61", "J/MNRAS/468/77", "J/AJ/131/1", "J/ApJ/719/1672", "J/ApJ/678/635", "J/ApJ/921/42", "J/MNRAS/486/4987", "J/ApJ/658/99",
        "J/ApJS/265/46", "J/ApJ/746/L22", "J/ApJ/753/42", "J/A+A/564/A117", "J/ApJ/888/73"]


def multi(txt):
    """Split an asu-tsv answer with several tables into {table name: DataFrame}."""
    out = {}; cur = None; title = ""
    blocks = txt.split("#RESOURCE=")
    for b in blocks[1:]:
        for tb in b.split("#Table\t")[1:]:
            name = tb.split("\n", 1)[0].strip().rstrip(":")
            d = parse_tsv(tb.split("\n", 1)[1] if "\n" in tb else "")
            if len(d):
                out[name] = d
    return out


rows = []
for cat in CATS:
    fn = OUT + "/" + cat.replace("/", "_") + ".tsv"
    try:
        if not os.path.exists(fn):
            txt = None
            for host in VIZ:
                try:
                    r = session().get(host + "?-source=%s&-out.max=500000&-out.add=_RAJ,_DEJ&-out=**" % cat.replace("+", "%2B"), timeout=600)
                    if r.status_code == 200 and len(r.text) > 500:
                        txt = r.text; log(host.split("/")[2], cat, "whole catalogue", 200, len(txt)); break
                    log(host.split("/")[2], cat, "whole catalogue", "HTTP %d" % r.status_code, -1)
                except Exception as e:
                    log(host.split("/")[2], cat, "whole catalogue", repr(e)[:80], -1)
            if txt is None:
                print(cat, "NOT FETCHED"); rows.append(dict(cat=cat, table="", title="NOT FETCHED", n=0, n_in_cones=0)); continue
            open(fn, "w").write(txt)
        txt = open(fn).read()
        title = [l for l in txt.split("\n") if l.startswith("#Title:")]
        title = title[0][7:].strip() if title else ""
        for name, d in multi(txt).items():
            if "_RAJ2000" not in d.columns:
                rows.append(dict(cat=cat, table=name, title=title, n=len(d), n_in_cones=-1)); continue
            ra = pd.to_numeric(d["_RAJ2000"], errors="coerce").values; de = pd.to_numeric(d["_DEJ2000"], errors="coerce").values
            hit = np.zeros(len(d), bool); fld = np.array([""] * len(d), dtype=object)
            for f in F.itertuples():
                s = sep_arcsec(ra, de, f.ra, f.dec) / 3600.0
                m = s < f.rad_exp + 0.55
                hit |= m; fld[m] = f.name
            rows.append(dict(cat=cat, table=name, title=title, n=len(d), n_in_cones=int(hit.sum())))
            if hit.any():
                dd = d[hit].copy(); dd["field"] = fld[hit]; dd["src_table"] = name
                dd.to_csv(OUT + "/incone_" + name.replace("/", "_") + ".csv", index=False)
            print(cat, name, title[:60], len(d), int(hit.sum()), flush=True)
    except Exception as e:
        print(cat, "FAILED", repr(e)[:200], flush=True); rows.append(dict(cat=cat, table="", title="FAILED " + repr(e)[:100], n=0, n_in_cones=0))
pd.DataFrame(rows).to_csv(OUT + "/literature_tables.csv", index=False)

# SIMBAD: lens-related object types in each field cone
if os.path.exists(OUT + '/simbad_lens_types.csv') and '--simbad' not in sys.argv:
    sys.exit(0)
sim = []
for f in F.itertuples():
    q = ("SELECT main_id, ra, dec, otype, rvz_redshift FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.5f, %.5f, %.4f)) = 1 "
         "AND otype IN ('LeQ', 'gLS', 'LeI', 'LeG', 'gLe', 'LS?', 'Le?', 'LI?', 'BH?')") % (f.ra, f.dec, f.rad_exp + 0.55)
    ok = False
    for url in SIMBAD:
        try:
            d = tap(url, q); d["field"] = f.name; sim.append(d); ok = True; break
        except Exception as e:
            pass
    print(f.name, "SIMBAD lens-type objects:", len(d) if ok else "NOT CHECKED", flush=True)
    if not ok:
        sim.append(pd.DataFrame([dict(main_id="NOT CHECKED", field=f.name)]))
pd.concat(sim, ignore_index=True).to_csv(OUT + "/simbad_lens_types.csv", index=False)
