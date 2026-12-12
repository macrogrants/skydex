"""Repeat the VizieR checks that 32_novelty.py wrote as NOT CHECKED (the mirror returned empty pages to some of the
parallel parts). One process, one request at a time, a pause of 0.5 s between requests. For each VizieR column of
<prefix>.csv with NOT CHECKED rows: the table's control cone is queried first (and again at the end: the mirror must
answer before and after), then the 3-arcsec cone of every such row. Rows stay NOT CHECKED if either control fails.
usage: 32b_novelty_recheck.py <prefix>      rewrites <prefix>.csv, appends to <prefix>_controls.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
pref = sys.argv[1]; R = pd.read_csv(pref + ".csv"); P = None
for f in sys.argv[2:]: P = pd.read_csv(f) if P is None else pd.concat([P, pd.read_csv(f)], ignore_index=True)
VT = [("zerjal26", "J/A+A/711/A37/tablea3", (58.80, -49.40)), ("dalponte23", "J/MNRAS/522/1951", (58.80, -49.40)), ("carnero19", "J/MNRAS/489/5301", (40.0, -45.0)), ("mohandasan26", "J/A+A/713/A245", (269.7, 66.0))]


def viz(cat, r, d, rad_arcsec):
    time.sleep(0.5)
    b = http_get(VIZ, ctx="vizier_" + cat, timeout=180, tries=3, params={"-source": cat, "-c": "%.6f %+.6f" % (r, d), "-c.rd": "%.6f" % (rad_arcsec / 3600.0), "-out.all": "", "-out.max": "200000"})
    lines = [l for l in b.decode("utf-8", "replace").splitlines() if not l.startswith("#")]; i = 0; tabs = []
    while i < len(lines):
        if i + 2 < len(lines) and lines[i + 2].startswith("---"):
            hdr = lines[i].split("\t"); k = i + 3; rows = []
            while k < len(lines) and lines[k].strip(): rows.append(lines[k].split("\t")); k += 1
            tabs.append(pd.DataFrame([r_ for r_ in rows if len(r_) == len(hdr)], columns=hdr)); i = k
        else: i += 1
    return pd.concat(tabs, ignore_index=True) if tabs else pd.DataFrame()


log = ["recheck of NOT CHECKED VizieR rows, query date (UTC): " + time.strftime("%Y-%m-%d %H:%M", time.gmtime())]
for lab, cat, cpos in VT:
    col = "vizier_%s_3as" % lab; todo = R.index[R[col].astype(str).str.startswith("NOT CHECKED")]
    if not len(todo): continue
    try: n0 = len(viz(cat, cpos[0], cpos[1], 3600))
    except Exception as ex: n0 = 0
    new = {}
    if n0 > 0:
        for i in todo:
            c = P[P.name == R.name[i]].iloc[0]
            try: d = viz(cat, c.ra, c.dec, 3); new[i] = "%d row(s): %s" % (len(d), "; ".join(" ".join(str(v).strip() for v in row[:4]) for row in d.values[:3])) if len(d) else "none"
            except Exception as ex: new[i] = "NOT CHECKED (query failed: %s)" % repr(ex)[:60]
        try: n1 = len(viz(cat, cpos[0], cpos[1], 3600))
        except Exception as ex: n1 = 0
    else: n1 = 0
    ok = n0 > 0 and n1 == n0
    if ok:
        for i, v in new.items(): R.loc[i, col] = v
    log.append("RECHECK CONTROL %s: %s cone of 1 deg at (%.2f, %.2f) -> %d rows before, %d rows after the %d object queries -> %s" % (col, cat, cpos[0], cpos[1], n0, n1, len(todo), "pass" if ok else "FAILED (rows stay NOT CHECKED)"))
    print(log[-1], flush=True)
left = {c: int(R[c].astype(str).str.startswith("NOT CHECKED").sum()) for c in R.columns[1:]}; log.append("rows still NOT CHECKED per column: %s" % {k: v for k, v in left.items() if v})
R.to_csv(pref + ".csv", index=False); open(pref + "_controls.txt", "a").write("\n".join(log) + "\n"); print(log[-1])
