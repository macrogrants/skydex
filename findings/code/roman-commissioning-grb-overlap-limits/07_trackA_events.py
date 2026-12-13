"""Track A: every high-energy transient event with a circular between 2026-08-10 and 2026-12-11.

For each event (GCN event name; circulars without one are grouped by subject) list the circulars, every position the
parser found with its stated uncertainty, the most precise one, and its relation to the Roman imaging footprint:
distance to the nearest outline, and the Roman exposures of that sky position before and after the burst.
Event date is taken from the name (GRB yymmddX, EPyymmddx, sbyymmddnn) or else from the first circular.
Inputs : work/grb/gcn_circulars.jsonl, gcn_positions.csv
Outputs: work/grb/trackA_events.csv, trackA_events_nopos.csv
Run    : .venv/bin/python code/grb/07_trackA_events.py
"""
import os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fp import *
from astropy.time import Time
rows = [json.loads(l) for l in open(os.path.join(W, "gcn_circulars.jsonl"))]
C = pd.DataFrame([dict(circ=r["id"], t=r["t"], event=r["event"] or "", subject=r["subject"]) for r in rows if "2026-08-10" <= r["t"] < "2026-12-12"])
C["key"] = np.where(C.event != "", C.event, C.subject.str.replace(r"[:,].*", "", regex=True).str.strip().str[:60])


def evdate(k, t):
    m = re.search(r"(?:GRB|EP|sb|SVOM|XRF|FXT|AT)\s*-?\s*(\d\d)(\d\d)(\d\d)", k)
    if m and 1 <= int(m.group(2)) <= 12 and 1 <= int(m.group(3)) <= 31: return "20%s-%s-%s" % m.groups()
    return t[:10]


P = pd.read_csv(os.path.join(W, "gcn_positions.csv")); P = P[P.circ.isin(C.circ)].merge(C[["circ", "key"]], on="circ")
F = Footprint(imaging_only=True); out = []
for k, g in C.groupby("key"):
    p = P[P.key == k]; d0 = evdate(k, g.t.min())
    rec = dict(event=k, date=d0, n_circ=len(g), circs=" ".join(str(x) for x in sorted(g.circ)), first_subject=g.sort_values("circ").subject.iloc[0][:100], n_pos=len(p))
    if len(p):
        q = p.assign(e=p.err_arcsec.fillna(1e9)).sort_values(["e", "circ"]).iloc[0]
        d, j = F.tree.query(unit(q.ra, q.dec)); cs = float(np.degrees(2 * np.arcsin(d / 2)))
        rec.update(ra=q.ra, dec=q.dec, err_arcsec=q.err_arcsec, pos_circ=int(q.circ), cen_sep_deg=cs)
        # all positions of the event: the closest approach of any of them to the footprint
        dd, jj = F.tree.query(unit(p.ra.values, p.dec.values)); rec["min_cen_sep_deg_anypos"] = float(np.degrees(2 * np.arcsin(dd.min() / 2)))
        cv = F.cover(q.ra, q.dec, margin=-3600.0) if cs < 1.2 else []
        rec["edge_dist_arcsec"] = -max([x[2] for x in cv]) if cv else np.nan      # negative = inside
        ins = sorted(set(x[0] for x in cv if x[2] >= 0)); rec["n_exp_inside"] = len(ins)
    out.append(rec)
E = pd.DataFrame(out).sort_values(["date", "event"]); E = E[(E.date >= "2026-08-15") & (E.date <= "2026-12-08")]
E.to_csv(os.path.join(W, "trackA_events.csv"), index=False)
print(len(E), "events dated 2026-08-15 to 2026-12-08;", (E.n_pos > 0).sum(), "with a parsed position;", (E.n_exp_inside > 0).sum(), "with the best position inside an imaging outline")
print("class counts:", E.event.str.extract(r"^([A-Za-z]+)")[0].value_counts().to_dict())
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400); pd.set_option("display.max_colwidth", 60)
print("closest to the footprint:"); print(E.sort_values("min_cen_sep_deg_anypos").head(15)[["event", "date", "n_circ", "ra", "dec", "err_arcsec", "cen_sep_deg", "min_cen_sep_deg_anypos", "edge_dist_arcsec"]].to_string(index=False))
N = E[E.n_pos == 0]; N.to_csv(os.path.join(W, "trackA_events_nopos.csv"), index=False)
print("no parsed position:", len(N)); print(N[["event", "date", "n_circ", "circs", "first_subject"]].to_string(index=False))
