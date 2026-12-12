"""Channel A: literature check of the survivors against published WISE-excess lists, through the VizieR mirror at CfA
(vizier.cfa.harvard.edu; the Strasbourg TAP service timed out on 2026-12-11). For each catalogue: (1) control: read the
first rows of the catalogue without a position, take one row's position, and require that a 5 arcsec cone at that
position returns it; (2) a 5 arcsec cone at every survivor position (J2000 = Gaia position moved to epoch 2000).
A catalogue whose control fails is recorded as not checked. usage: a25_vizier_lit.py <ids.csv> <out.csv>"""
import sys, io, time, datetime, re, requests, numpy as np, pandas as pd
sys.path.insert(0, "code/dyson"); from a_lib import OUT, UA
CATS = {"J/MNRAS/426/91": "Kennedy & Wyatt 2012 (Kepler field WISE excesses)", "J/ApJ/752/53": "Lawler & Gladman 2012 (Kepler planet hosts)", "J/A+A/541/A38": "Ribas et al. 2012 (Kepler candidates warm discs)",
        "J/ApJS/225/15": "Cotten & Song 2016 (IR excess census)", "J/ApJ/794/146": "Theissen & West 2014 (M dwarfs extreme MIR excess)", "J/ApJS/212/10": "Patel et al. 2014 (WISE Hipparcos excesses)"}
BASE = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
def get(params):
    t0 = time.time()
    url = BASE + "?" + "&".join("%s=%s" % (k, str(v).replace("+", "%2B").replace(" ", "+")) for k, v in params.items())   # commas and slashes left unencoded (VizieR needs them)
    try: r = requests.get(url, headers=UA, timeout=90); st = r.status_code; tx = r.text
    except Exception as e: st = "EXC " + type(e).__name__; tx = ""
    open(OUT + "/queries_A.log", "a").write("%s | VizieR CfA %s | GET | %s | %s | %s | %d | %.1f\n" % (datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"), params.get("-source"), BASE, params.get("-c", "first rows"), st, len(tx), time.time() - t0)); return st, tx
def rows(tx): return [l for l in tx.splitlines() if l and not l.startswith("#") and not re.match(r"^[-\s]*$", l)]
V = pd.read_csv(sys.argv[1], dtype={"id": str}); X = pd.read_csv(OUT + "/excess_main.csv", dtype={"source_id": str}).set_index("source_id"); out = []
for cat, desc in CATS.items():
    st, tx = get({"-source": cat, "-out.max": "3", "-out.add": "_RAJ,_DEJ"}); rr = rows(tx); ok = False; note = "control failed: HTTP %s, %d lines" % (st, len(rr))
    data = [l.split("\t") for l in rr]; data = [d for d in data if len(d) > 2 and re.match(r"^\s*[\d.]+\s*$", d[0] or "") and re.match(r"^\s*[-+\d.]+\s*$", d[1] or "")]
    if data:
        ra, de = float(data[0][0]), float(data[0][1]); st2, tx2 = get({"-source": cat, "-c": "%.6f %+.6f" % (ra, de), "-c.rs": "5", "-out.max": "5", "-out.add": "_r"}); ok = len([l for l in rows(tx2) if re.match(r"^\s*[\d.]+\t", l)]) > 0; note = "control ok" if ok else "control cone returned nothing (HTTP %s)" % st2
    print(cat, desc, "|", note)
    for v in V.itertuples():
        if not ok: out.append(dict(id=v.id, catalogue=cat, desc=desc, result="not checked (%s)" % note)); continue
        x = X.loc[v.id]; ra = x.ra - (x.pmra if np.isfinite(x.pmra) else 0) * 16 / 3.6e6 / np.cos(np.radians(x.dec)); de = x.dec - (x.pmdec if np.isfinite(x.pmdec) else 0) * 16 / 3.6e6
        st3, tx3 = get({"-source": cat, "-c": "%.6f %+.6f" % (ra, de), "-c.rs": "5", "-out.max": "5", "-out.add": "_r"}); hit = [l for l in rows(tx3) if re.match(r"^\s*[\d.]+\t", l)]
        out.append(dict(id=v.id, catalogue=cat, desc=desc, result=("MATCH: " + hit[0][:150]) if hit else ("no match within 5 arcsec" if st3 == 200 else "not checked (HTTP %s)" % st3)))
R = pd.DataFrame(out); R.to_csv(sys.argv[2], index=False); print(R.groupby(["catalogue", R.result.str[:24]]).size().to_string()); print(R[R.result.str.startswith("MATCH")].to_string(index=False))
