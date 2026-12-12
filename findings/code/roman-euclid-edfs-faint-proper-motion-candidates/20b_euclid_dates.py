"""Observation dates of the Euclid Q1 observations feeding each MER tile: IRSA's plane table has no time bounds, so the
date is read from the primary header (first 28.8 kB, HTTP range request) of one VIS frame per observation.
usage: 20b_euclid_dates.py <name>   Output: work/pm/ext/euclid_q1_<name>_tiles.csv (tileid, mjd, mjd_min, mjd_max, nobs)"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
name = sys.argv[1]
t = pd.read_csv(W + "/ext/euclid_q1_%s_obs.csv" % name)[["tileid", "observationid"]].drop_duplicates()
rows = {}
for o in sorted(t.observationid.unique()):
    n = int(o.split("_")[0])
    a = tap_sync(IRSA, "SELECT TOP 1 a.uri FROM euclid.artifact_euclid_q1 a JOIN euclid.plane_euclid_q1 p ON p.planeid=a.planeid JOIN euclid.observation_euclid_q1 o ON o.obsid=p.obsid "
                       "WHERE o.observationid='%s' AND a.uri LIKE '%%SWL-DET-%06d-%%'" % (o, n), ctx="eq1_uri_%s" % o, timeout=300)
    url = "https://irsa.ipac.caltech.edu/" + a.uri[0]; t0 = time.time()
    r = requests.get(url, headers=dict(UA, Range="bytes=0-28799"), timeout=120); log_query("euclid_vis_header", url, "", r.status_code, len(r.content), time.time() - t0)
    h = r.content.decode("ascii", "replace"); mjd = np.nan
    for i in range(0, len(h), 80):
        if h[i:i + 8] == "MJD-OBS ": mjd = float(h[i + 10:i + 30]); break
    rows[o] = mjd; print(o, mjd, decyear(mjd), flush=True)
t["mjd_obs"] = t.observationid.map(rows)
t.to_csv(W + "/ext/euclid_q1_%s_obs.csv" % name, index=False)
g = t.groupby("tileid").agg(mjd=("mjd_obs", "mean"), mjd_min=("mjd_obs", "min"), mjd_max=("mjd_obs", "max"), nobs=("observationid", "nunique"))
g.to_csv(W + "/ext/euclid_q1_%s_tiles.csv" % name); print(g.to_string())
