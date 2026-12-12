"""All-fields extension, step 3: Gaia DR3 sources for every field, by sky tile (ESA archive, anonymous asynchronous TAP,
at most two jobs at a time).

For each field the catalogue must reach `pad` arcsec beyond the footprint (PAD_STD for the 15 arcsec search, PAD_WIDE
where the wide mode is run; column `pad_arcsec` of fields_plan.csv).  The sky is cut into 0.25 deg sub-cells of the
1 deg tiles; a tile's query is the bounding box of the sub-cells it needs, split into strips in right ascension when
the density probe predicts more than 1.5 million rows.  Dense fields (`stream` = 1) get one self-contained padded box
per tile, restricted to five- and six-parameter solutions, so that a tile can be searched and its file deleted.  The raw CSV answer is converted to a compact parquet file
(float32 except position and identifier) and deleted; the query log keeps the query, the time and the row count.

Inputs : work/trapezium/allfields/fields_plan.csv (field, pad_arcsec, gaia_per_deg2, run), polys.npz
Outputs: work/trapezium/allfields/gaia/tile_<i>_<j>.parquet + .json (box, rows, queries), gaia_plan.csv
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/33_allfields_gaia.py [plan|run] [field ...]
"""
import os, sys, json, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from allfields import *
import qlog
from concurrent.futures import ThreadPoolExecutor
GD = os.path.join(AF, "gaia"); os.makedirs(GD, exist_ok=True); os.makedirs(os.path.join(qlog.QDIR, "allfields"), exist_ok=True)
MAXREC = 3000000
mode = sys.argv[1] if len(sys.argv) > 1 else "plan"; only = [int(x) for x in sys.argv[2:]]
plan = pd.read_csv(os.path.join(AF, "fields_plan.csv")); plan = plan[plan.run == 1]
z = np.load(os.path.join(AF, "polys.npz"))

need = {}                                   # (i, j) -> dict(sub-cells, density, fields): fields kept as disjoint sub-cells
rows = []
TL = pd.read_csv(os.path.join(AF, "tiles.csv"))
for f in plan.itertuples():
    pad = f.pad_arcsec / 3600.0 + 0.01; PF = z["polys"][z["field"] == f.field]
    if f.stream:                            # dense field: one self-contained padded box per tile, named by field
        for u in TL[TL.field == f.field].itertuples():
            bx = tile_box(u.i, u.j); ra = PF[:, :, 0]; dec = PF[:, :, 1]
            inside = (ra >= bx["ra0"] - 0.3) & (ra <= bx["ra1"] + 0.3) & (dec >= bx["dec0"] - 0.3) & (dec <= bx["dec1"] + 0.3)
            sel = inside.any(1); cd = np.cos(np.radians(bx["decc"]))
            r0 = max(bx["ra0"], ra[sel].min()) - pad / cd; r1 = min(bx["ra1"], ra[sel].max()) + pad / cd
            d0 = max(bx["dec0"], dec[sel].min()) - pad; d1 = min(bx["dec1"], dec[sel].max()) + pad
            area = (r1 - r0) * cd * (d1 - d0)
            rows.append(dict(i=int(u.i), j=int(u.j), ra0=r0, ra1=r1, dec0=d0, dec1=d1, area_deg2=area, expected_rows=area * f.gaia_per_deg2 * (f.gaia_5p_per_deg2 / f.gaia_per_deg2),
                             fields=str(int(f.field)), stream=1, name="field%d_tile_%d_%d" % (f.field, u.i, u.j)))
        continue
    for P in PF:
        d0, d1 = P[:, 1].min() - pad, P[:, 1].max() + pad
        cd = np.cos(np.radians(max(abs(d0), abs(d1)))); ra = P[:, 0].copy()
        if ra.max() - ra.min() > 180: ra[ra < 180] += 360
        r0, r1 = ra.min() - pad / cd, ra.max() + pad / cd
        for i in range(int(np.floor((d0 + 90) / TILE)), int(np.floor((d1 + 90) / TILE)) + 1):
            n = nra(i); w = 360.0 / n
            for b in range(int(1 / SUB)):
                s0 = -90 + i * TILE + b * SUB
                if s0 + SUB <= d0 or s0 >= d1: continue
                for a in range(int(np.floor(r0 / (w * SUB))), int(np.floor(r1 / (w * SUB))) + 1):
                    j = (a // int(1 / SUB)) % n
                    t = need.setdefault((i, j), dict(sub=set(), dens=0.0, fields=set()))
                    t["sub"].add((a % int(1 / SUB), b)); t["dens"] = max(t["dens"], f.gaia_per_deg2); t["fields"].add(int(f.field))
for (i, j), t in sorted(need.items()):
    bx = tile_box(i, j); w = (bx["ra1"] - bx["ra0"]) * SUB
    a0 = min(a for a, b in t["sub"]); a1 = max(a for a, b in t["sub"]); b0 = min(b for a, b in t["sub"]); b1 = max(b for a, b in t["sub"])
    box = (bx["ra0"] + a0 * w, bx["ra0"] + (a1 + 1) * w, bx["dec0"] + b0 * SUB, bx["dec0"] + (b1 + 1) * SUB)
    area = (box[1] - box[0]) * np.cos(np.radians(0.5 * (box[2] + box[3]))) * (box[3] - box[2])
    rows.append(dict(i=i, j=j, ra0=box[0], ra1=box[1], dec0=box[2], dec1=box[3], area_deg2=area, expected_rows=area * t["dens"], fields=" ".join(str(x) for x in sorted(t["fields"])),
                     stream=0, name="tile_%d_%d" % (i, j)))
G = pd.DataFrame(rows); G.to_csv(os.path.join(AF, "gaia_plan.csv"), index=False)
print(len(G), "tile queries; area %.1f deg2; expected rows %.1f million" % (G.area_deg2.sum(), G.expected_rows.sum() / 1e6))
print(G.assign(f=G.fields).groupby("f").agg(tiles=("i", "size"), area=("area_deg2", "sum"), rows_M=("expected_rows", lambda s: s.sum() / 1e6)).round(2).sort_values("rows_M").tail(12).to_string())
if mode != "run": sys.exit()
if only: G = G[[any(int(x) in only for x in s.split()) for s in G.fields]]
GCOLS = [c for c in GCOLS if c != "bp_rp"]
F32 = [c for c in GCOLS if c not in ("source_id", "ra", "dec", "astrometric_params_solved")]
# The archive serves about 0.35 MB/s per connection and does not compress, so the values are rounded in the query to cut the bytes per row
# by half: positions to 1e-8 deg (0.04 mas), parallax, proper motion and their errors to 1e-5 mas, correlations to 1e-4, RUWE and G to 1e-3.
DEC = dict(ra=8, dec=8, parallax=5, parallax_error=5, pmra=5, pmra_error=5, pmdec=5, pmdec_error=5, parallax_pmra_corr=4, parallax_pmdec_corr=4, pmra_pmdec_corr=4, ruwe=3, phot_g_mean_mag=3)
SELECT = ", ".join(("ROUND(%s, %d) AS %s" % (c, DEC[c], c)) if c in DEC else c for c in GCOLS)


def fetch(tag, r0, r1, d0, d1, s1only, depth=0):
    q = "SELECT %s FROM gaiadr3.gaia_source WHERE ra >= %.6f AND ra < %.6f AND dec >= %.6f AND dec < %.6f%s" % (SELECT, r0, r1, d0, d1, " AND astrometric_params_solved > 3" if s1only else "")
    for attempt in range(8):                # the archive refused about half of all requests with HTTP 503 on 2026-12-12
        try:
            p = qlog.tap_async(qlog.GAIA_TAP, q, "allfields/%s_%s" % (tag, time.strftime("%H%M%S", time.gmtime())), maxrec=MAXREC, timeout=7200, poll=10); break
        except Exception as ex:
            if attempt == 7: raise
            time.sleep(30 * (attempt + 1))
    g = pd.read_csv(p); os.remove(p)
    if len(g) >= MAXREC:                    # truncated: halve in right ascension and repeat
        assert depth < 6
        m = 0.5 * (r0 + r1); return fetch(tag + "a", r0, m, d0, d1, s1only, depth + 1) + fetch(tag + "b", m, r1, d0, d1, s1only, depth + 1)
    for c in F32: g[c] = g[c].astype(np.float32)
    g["astrometric_params_solved"] = g["astrometric_params_solved"].astype(np.int16)
    return [g]


def covered(name, r0, r1, d0, d1):
    meta = os.path.join(GD, name + ".json")
    if not os.path.exists(meta): return None
    m = json.load(open(meta))
    return m["rows"] if (m["ra0"] <= r0 + 1e-9 and m["ra1"] >= r1 - 1e-9 and m["dec0"] <= d0 + 1e-9 and m["dec1"] >= d1 - 1e-9) else None


def save(name, g, r0, r1, d0, d1, s1only):
    out = os.path.join(GD, name + ".parquet"); g.to_parquet(out + ".part", compression="zstd"); os.replace(out + ".part", out)
    json.dump(dict(ra0=r0, ra1=r1, dec0=d0, dec1=d1, rows=len(g), s1_only=bool(s1only), utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())), open(os.path.join(GD, name + ".json"), "w"))


def one(job):
    """job: list of plan rows.  A dense-field tile is one self-contained box.  Other tiles come in runs of adjacent tiles of one
    declination band: one query for the bounding box of the run (in strips), split afterwards into one file per tile."""
    r = job[0]
    if r.stream:
        n = covered(r.name, r.ra0, r.ra1, r.dec0, r.dec1)
        if n is not None: return r.name, n, "kept"
        k = max(1, int(np.ceil(r.expected_rows / 1.2e6))); ed = np.linspace(r.ra0, r.ra1, k + 1); parts = []
        for s_ in range(k): parts += fetch("gaia_%s_p%02dof%02d" % (r.name, s_ + 1, k), ed[s_], ed[s_ + 1], r.dec0, r.dec1, True)
        g = pd.concat(parts, ignore_index=True); save(r.name, g, r.ra0, r.ra1, r.dec0, r.dec1, True); return r.name, len(g), "downloaded"
    r0 = min(x.ra0 for x in job); r1 = max(x.ra1 for x in job); d0 = min(x.dec0 for x in job); d1 = max(x.dec1 for x in job)
    have = [covered(x.name, max(r0, tile_box(x.i, x.j)["ra0"]), min(r1, tile_box(x.i, x.j)["ra1"]), d0, d1) for x in job]
    name = "band%d_tiles%d-%d" % (r.i, job[0].j, job[-1].j)
    if all(h is not None for h in have): return name, sum(have), "kept"
    exp = sum(x.expected_rows for x in job) * (r1 - r0) * (d1 - d0) / max(1e-9, sum((x.ra1 - x.ra0) * (x.dec1 - x.dec0) for x in job))
    k = max(1, int(np.ceil(exp / 1.2e6))); ed = np.linspace(r0, r1, k + 1); parts = []
    for s_ in range(k): parts += fetch("gaia_%s_p%02dof%02d" % (name, s_ + 1, k), ed[s_], ed[s_ + 1], d0, d1, False)
    g = pd.concat(parts, ignore_index=True); ti, tj = tile_of(g.ra.values, g.dec.values)
    for x in job:
        b = tile_box(x.i, x.j); save(x.name, g[(ti == x.i) & (tj == x.j)].reset_index(drop=True), max(r0, b["ra0"]), min(r1, b["ra1"]), d0, d1, False)
    return name, len(g), "downloaded"


jobs = [[r] for r in G[G.stream == 1].itertuples(index=False)]
run_ = []
for r in G[G.stream == 0].sort_values(["i", "j"]).itertuples(index=False):
    if run_ and run_[-1].i == r.i and r.j == run_[-1].j + 1 and len(run_) < 12: run_.append(r)
    else:
        if run_: jobs.append(run_)
        run_ = [r]
if run_: jobs.append(run_)
def prio(j):                               # the Kepler mosaic first, then small fields, then the dense ones
    f = j[0].fields.split(); n = sum(x.expected_rows for x in j)
    return (0 if "1" in f else (3 if j[0].stream else (2 if n > 6e5 else 1)), n)
jobs.sort(key=prio)
print(len(jobs), "queries (before splitting into strips)", flush=True)
t0 = time.time(); tot = 0
with ThreadPoolExecutor(2) as ex:
    for n, (name, nr, what) in enumerate(ex.map(one, jobs)):
        tot += nr; print("%d/%d %s %s rows %d  total %.2fM  %.0fs" % (n + 1, len(jobs), name, what, nr, tot / 1e6, time.time() - t0), flush=True)
qlog.note("allfields_gaia_raw_deleted", "The raw CSV answers of the allfields/gaia_tile_* queries were converted to work/trapezium/allfields/gaia/tile_<i>_<j>.parquet "
          "(float32 except source_id, ra, dec) and deleted to stay inside the disk limit; the log rows keep query, time and row count.")
