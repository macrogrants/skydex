"""Pointing/time index of EVERY visit in the Roman public release (all programs, all optical elements), from L2 *_wcs.asdf headers.
For each visit (first 20 characters of the exposure name) the FIRST and the LAST exposure (by name) are read, one detector each
(the lowest-numbered available). The files are streamed into memory and not kept; only the metadata row is stored.
Also lists, per program, the number of visits/exposures/optical elements (from the bucket listing data/index/keys.tsv).
usage: 41_roman_visit_index.py [keys_wcs.tsv]  -> work/transients/followup/third/roman_visit_index.csv"""
import sys, os, io, re, types, warnings, numpy as np, pandas as pd, requests
warnings.simplefilter("ignore")
import asdf
from astropy.time import Time
from concurrent.futures import ProcessPoolExecutor
out = "work/transients/followup/third"; os.makedirs(out, exist_ok=True)
src = sys.argv[1] if len(sys.argv) > 1 else out + "/keys_wcs.tsv"       # grep '_wcs.asdf' data/index/keys.tsv
B = "https://stpubdata.s3.amazonaws.com/"; UA = {"User-Agent": "python-requests"}
rows = []
for l in open(src):
    k = l.split("\t")[0]; m = re.match(r"roman/public/(\d+)/L2/(r\d{19})_(\d{4})_wfi(\d\d)_([a-z0-9]+)_wcs\.asdf$", k)
    if m: rows.append((m.group(1), m.group(2), m.group(3), int(m.group(4)), m.group(5), k))
K = pd.DataFrame(rows, columns=["prog", "visit", "expnum", "det", "filt", "key"]); K["exp"] = K.visit + "_" + K.expnum
print("wcs keys: %d; programs %d; visits %d; exposures (name, element) %d" % (len(K), K.prog.nunique(), K.visit.nunique(), len(K.drop_duplicates(["exp", "filt"]))))
E = K.sort_values(["exp", "filt", "det"]).drop_duplicates(["exp", "filt"]); pick = pd.concat([E.groupby("visit").head(1), E.groupby("visit").tail(1)]).drop_duplicates("key")
OUT = out + "/roman_visit_index.csv"; done = pd.read_csv(OUT, dtype={"prog": str}) if os.path.exists(OUT) else pd.DataFrame(columns=["key"]); todo = pick[~pick.key.isin(set(done.key))]
print("to read: %d headers (%d already cached)" % (len(todo), len(done)), flush=True)
def one(r):
    for attempt in range(4):
        try:
            x = requests.get(B + r.key, headers=UA, timeout=120); x.raise_for_status()
            with asdf.open(io.BytesIO(x.content)) as af:
                m = af["roman"]["meta"]; e = m["ephemeris"]; t0 = Time(str(m["exposure"]["start_time"]), scale="utc"); t1 = Time(str(m["exposure"]["end_time"]), scale="utc"); g = lambda d, k: (float(d[k]) if d.get(k) is not None else np.nan)
                return dict(key=r.key, prog=r.prog, visit=r.visit, exp=r.exp, filt=r.filt, det=r.det, mjd_mid=(t0.mjd + t1.mjd) / 2, start=str(m["exposure"]["start_time"]), exptime=g(m["exposure"], "effective_exposure_time"),
                            exposure_type=str(m["exposure"].get("type", "")), ra_ref=g(m["wcsinfo"], "ra_ref"), dec_ref=g(m["wcsinfo"], "dec_ref"), roll_ref=g(m["wcsinfo"], "roll_ref"), target_ra=g(m["pointing"], "target_ra"), target_dec=g(m["pointing"], "target_dec"),
                            eph_time=g(e, "time"), rx=g(e, "spatial_x"), ry=g(e, "spatial_y"), rz=g(e, "spatial_z"), vx=g(e, "velocity_x"), vy=g(e, "velocity_y"), vz=g(e, "velocity_z"), error="")
        except Exception as ex_:
            err = repr(ex_)[:120]
    return dict(key=r.key, prog=r.prog, visit=r.visit, exp=r.exp, filt=r.filt, det=r.det, error=err)
res = []
with ProcessPoolExecutor(5) as pool:
    for i, d in enumerate(pool.map(one, [types.SimpleNamespace(**d_) for d_ in todo.to_dict("records")], chunksize=20)):
        res.append(d)
        if (i + 1) % 500 == 0:
            print("  %d / %d" % (i + 1, len(todo)), flush=True); pd.concat([done, pd.DataFrame(res)], ignore_index=True).to_csv(OUT, index=False)
D = pd.concat([done, pd.DataFrame(res)], ignore_index=True); D.to_csv(OUT, index=False)
ok = D[D.error.fillna("") == ""]
print("headers read: %d ok, %d failed; visits with at least one header: %d of %d" % (len(ok), len(D) - len(ok), ok.visit.nunique(), K.visit.nunique()))
s = K.drop_duplicates(["exp", "filt"]).groupby("prog").agg(visits=("visit", "nunique"), exposures=("exp", "count"), elements=("filt", lambda v: ",".join(sorted(set(v))))).reset_index()
t = ok.groupby("prog").agg(first=("start", "min"), last=("start", "max"), ra_min=("ra_ref", "min"), ra_max=("ra_ref", "max"), dec_min=("dec_ref", "min"), dec_max=("dec_ref", "max")).reset_index()
s = s.merge(t, on="prog", how="left"); s.to_csv(out + "/roman_program_summary.csv", index=False); pd.set_option("display.width", 250); print(s.to_string(index=False))
