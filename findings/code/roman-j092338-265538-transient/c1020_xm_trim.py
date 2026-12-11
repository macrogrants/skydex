"""Per-candidate copy of the cross-match output of 12_crossmatch.py (work/transients2/c1020_t/xmatch_det.json): the controls and
the candidate's own queries, with the long JPL and SkyBoT object lists (every known object in a wide field) cut to the 15 nearest;
the full count is kept as n.  Keeps each attached file small.   usage: c1020_xm_trim.py  (no network)"""
import json
j = json.load(open("work/transients2/c1020_t/xmatch_det.json"))
for cid, c in j["candidates"].items():
    q2 = []
    for q in c["queries"]:
        q = dict(q)
        if q["service"] in ("jpl_sbident", "skybot") and isinstance(q.get("result"), list): q["result_note"] = "nearest 15 of %d objects in the field" % len(q["result"]); q["result"] = q["result"][:15]
        q2.append(q)
    ctl = []
    for q in j["controls"]:
        q = dict(q)
        if isinstance(q.get("result"), list) and len(q["result"]) > 5: q["result_note"] = "first 5 of %d" % len(q["result"]); q["result"] = q["result"][:5]
        ctl.append(q)
    o = dict(query_started=j.get("query_started"), query_finished=j.get("query_finished"), solar_system_epoch_utc="2026-11-01T11:45:00 (geocentric)", controls=ctl, candidate=dict(id=cid, ra=c["ra"], dec=c["dec"], queries=q2))
    json.dump(o, open("work/transients2/c1020_t/%s/xmatch.json" % cid, "w"), indent=1); print(cid, [(q["service"], q["status"], q.get("n")) for q in q2])
