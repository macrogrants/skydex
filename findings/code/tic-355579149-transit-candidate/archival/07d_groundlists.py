"""D11 step 7d: is the star in a ground-survey or other planet-candidate list? ExoFOP TOI and CTOI tables by TIC and by position
(60 arcsec; positive control: a row of the same table matched by its own position), NASA Exoplanet Archive pscomppars and toi by
position (control pi Men), NEA SuperWASP and KELT time-series tables by position (control: any row), TEPCat (all planets) by
position (control WASP-4), and VizieR (Harvard mirror) catalogues of ground-survey candidates and false positives within 30
arcsec; a VizieR answer counts only when the reply names the table and a second, unconstrained request to the same table returns
rows. Usage: 07d_groundlists.py <tic>"""
import sys, json, csv, io, re, time, math, requests, warnings
warnings.filterwarnings("ignore")
from stars import STARS
tic = sys.argv[1]; C = STARS[tic]; ra, dec = C["ra"], C["dec"]; UA = {"User-Agent": "python-requests (archive-check)"}; out = {}
def sep(a1, d1, a2, d2): return 3600 * math.degrees(math.acos(min(1, math.sin(math.radians(d1)) * math.sin(math.radians(d2)) + math.cos(math.radians(d1)) * math.cos(math.radians(d2)) * math.cos(math.radians(a1 - a2)))))
def hms(s, d):
    try:
        a = [float(x) for x in re.split(r"[:\s]+", s.strip())]; b = [float(x) for x in re.split(r"[:\s]+", d.strip().lstrip("+-"))]
        return 15 * (a[0] + a[1] / 60 + a[2] / 3600), (-1 if d.strip().startswith("-") else 1) * (b[0] + b[1] / 60 + b[2] / 3600)
    except Exception: return None
def run(nm, fn):
    try: out[nm] = fn()
    except Exception as e: out[nm] = dict(status="not checked", error=repr(e)[:200])
    print(nm, json.dumps(out[nm])[:600], flush=True)
def exofop():
    o = {}
    for nm, u in (("TOI", "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=toi&output=csv"), ("CTOI", "https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=ctoi&output=csv")):
        r = requests.get(u, headers=UA, timeout=180); time.sleep(1); rows = list(csv.DictReader(io.StringIO(r.text))); keys = rows[0].keys(); kt = [k for k in keys if k.strip().lower() in ("tic id", "tic")][0]
        kr = [k for k in keys if k.strip().lower() == "ra"][0]; kd = [k for k in keys if k.strip().lower() == "dec"][0]; near, ctl = [], 0; c0 = None
        for i, x in enumerate(rows):
            try: a, d = float(x[kr]), float(x[kd])
            except Exception:
                p = hms(x[kr], x[kd])
                if not p: continue
                a, d = p
            if c0 is None and i > 100: c0 = (a, d)
            if c0 and sep(a, d, *c0) < 60: ctl += 1
            if abs(d - dec) < 0.05 and sep(a, d, ra, dec) < 60: near.append({k: x[k] for k in list(keys)[:6]})
        o[nm] = dict(n_rows=len(rows), by_tic=sum(1 for x in rows if x[kt].strip() == tic), within_60_arcsec=near, positional_control_matches=ctl)
    o["status"] = "ok" if all(o[k]["positional_control_matches"] >= 1 and o[k]["n_rows"] > 1000 for k in ("TOI", "CTOI")) else "control failed"; return o
def tapq(q):
    r = requests.post("https://exoplanetarchive.ipac.caltech.edu/TAP/sync", data={"query": q, "format": "csv"}, headers=UA, timeout=180); time.sleep(1)
    if r.status_code != 200 or "ERROR" in r.text[:200].upper(): raise RuntimeError(f"HTTP {r.status_code} {r.text[:120]}")
    return list(csv.DictReader(io.StringIO(r.text)))
def box(a, d, r=60): return f"ra between {a - r / 3600 / math.cos(math.radians(d))} and {a + r / 3600 / math.cos(math.radians(d))} and dec between {d - r / 3600} and {d + r / 3600}"
def nea():
    o = {}
    for t, cols in (("pscomppars", "pl_name,ra,dec"), ("toi", "toi,tid,ra,dec,tfopwg_disp")):
        o[t] = dict(rows=tapq(f"select {cols} from {t} where {box(ra, dec)}"), control_pi_Men=len(tapq(f"select {cols} from {t} where {box(84.291198, -80.469119)}")))
    for t in ("superwasptimeseries", "kelttimeseries"):
        try: o[t] = dict(rows=len(tapq(f"select * from {t} where {box(ra, dec)}")), control_rows=len(tapq(f"select top 1 * from {t}")))
        except Exception as e: o[t] = dict(status="not checked", error=repr(e)[:150])
    o["status"] = "ok" if o["pscomppars"]["control_pi_Men"] and o["toi"]["control_pi_Men"] else "control failed"; return o
def tepcat():
    r = requests.get("https://www.astro.keele.ac.uk/jkt/tepcat/observables.csv", headers=UA, timeout=120); time.sleep(1); rows = list(csv.reader(io.StringIO(r.text))); n = 0; near = []; ctl = 0
    for x in rows[1:]:
        try: a = 15 * (float(x[2]) + float(x[3]) / 60 + float(x[4]) / 3600); sg = -1 if x[5].strip().startswith("-") else 1; d = sg * (abs(float(x[5])) + float(x[6]) / 60 + float(x[7]) / 3600)
        except Exception: continue
        n += 1
        if sep(a, d, ra, dec) < 60: near.append(x[0].strip())
        if sep(a, d, 353.5628, -42.0614) < 60: ctl += 1
    return dict(status="ok" if ctl and n > 500 else "control failed", n_rows=n, within_60_arcsec=near, control_WASP4=ctl)
VIZ = [("KELT false positives (Collins+ 2018)", "J/AJ/156/234"), ("WASP candidates/false positives (Schanche+ 2019)", "J/MNRAS/488/4905"), ("SuperWASP variables (Payne 2012/Norton)", "J/A+A/528/A90"), ("HATSouth/HATNet candidate list (Bakos)", "J/PASP/130/L4401"),
       ("NGTS (Wheatley+ 2018)", "J/MNRAS/475/4476"), ("TESS DIAmante candidates (Montalto+ 2020)", "J/MNRAS/498/1726"), ("TESS faint-star QLP candidates (Kunimoto+ 2022)", "J/ApJS/259/33"), ("TESS TOI catalogue (Guerrero+ 2021)", "J/ApJS/254/39"),
       ("Planet Hunters TESS (Eisner+ 2021)", "J/MNRAS/501/4669"), ("TESS giants transiting giants / Yee+ 2022 hot Jupiters", "J/AJ/164/70"), ("ASAS-SN variables (Jayasinghe+)", "II/366"), ("ATLAS variables (Heinze+ 2018)", "J/AJ/156/241"), ("WISE variables (Chen+ 2018)", "J/ApJS/237/28"), ("AAVSO VSX", "B/vsx/vsx")]
def vizier():
    o = {}
    for nm, src in VIZ:
        try:
            x = requests.get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", params={"-source": src, "-c": f"{ra} {dec}", "-c.rs": "30", "-out.max": "20"}, headers=UA, timeout=60); time.sleep(1)
            y = requests.get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", params={"-source": src, "-out.max": "2"}, headers=UA, timeout=60); time.sleep(1)
            named = re.findall(r"^#Name: (\S+)", x.text, flags=re.M); title = (re.findall(r"^#Title: (.*)", y.text, flags=re.M) or [""])[0][:90]
            def cnt(tx):
                n, on = 0, False
                for l in tx.splitlines():
                    if l.startswith("-") and set(l) <= set("-\t"): on = True; continue
                    if on and l.strip() and not l.startswith("#"): n += 1
                    elif on and not l.strip(): on = False
                return n
            o[nm] = dict(source=src, title=title, tables_named=named[:4], rows_within_30_arcsec=cnt(x.text), control_rows=cnt(y.text), counted=bool(named) and cnt(y.text) > 0)
        except Exception as e: o[nm] = dict(source=src, counted=False, note="not checked: " + repr(e)[:100])
    return o
for nm, fn in (("ExoFOP", exofop), ("NASA_Exoplanet_Archive", nea), ("TEPCat", tepcat), ("VizieR_CfA", vizier)): run(nm, fn)
json.dump(out, open(f"archives_d_{tic}.json", "w"), indent=1)
