"""Track A burst table: one row per event of 2026-08-15 .. 2026-12-08 with localisation class, duration class,
redshift, afterglow flags and relation to the Roman footprint.  Fields are pulled from circular text by pattern and
are a reading aid, not a catalogue: the rows closest to the footprint were read by hand (trackA_notes.txt).

  loc_class   arcsec (stated uncertainty <= 10 arcsec), arcmin (<= 20 arcmin), degree (larger or none stated)
  duration    'short' if any circular of the event calls it a short burst/GRB, else 'long' if a T90 > 2 s is quoted or
              a circular calls it long, else ''
  z           first value in a circular whose subject mentions redshift
  ag          X = an X-ray afterglow/counterpart circular (XRT, FXT, MXT, Chandra) without 'upper limit';
              O = optical/NIR detection subject (afterglow, counterpart, detection) without 'upper limit';  R = radio detection
  edge_deg    distance from the best position to the nearest Roman imaging outline (deg); overlap = edge < error radius
Inputs : work/grb/gcn_circulars.jsonl, gcn_positions.csv, trackA_events.csv
Outputs: work/grb/trackA_bursts.csv, trackA_bursts_summary.json
Run    : .venv/bin/python code/grb/07b_trackA_table.py
"""
import os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fp import *
E = pd.read_csv(os.path.join(W, "trackA_events.csv")); P = pd.read_csv(os.path.join(W, "gcn_positions.csv"))
by = {}
for l in open(os.path.join(W, "gcn_circulars.jsonl")):
    r = json.loads(l)
    if r["id"] >= 45300: by[r["id"]] = r
F = Footprint(imaging_only=True); rows = []
for e in E.itertuples():
    ids = [int(x) for x in str(e.circs).split()]; cs = [by[i] for i in ids if i in by]; subj = " | ".join(c["subject"] for c in cs); body = "\n".join(c["body"] for c in cs)
    kind = "GRB" if e.event.startswith("GRB") else "EP" if e.event.startswith("EP") or "EP-WXT" in e.event or "EP " in e.event else "IceCube" if "IceCube" in e.event else "other"
    p = P[P.circ.isin(ids)].copy(); rec = dict(event=e.event, kind=kind, date=e.date, n_circ=len(ids), circulars=" ".join(str(i) for i in ids))
    if re.search(r"is not a GRB|not astrophysical|retracted|flaring star|stellar flare|is likely a|cataclysmic", subj, re.I): rec["note"] = "not a burst (per circular)"
    if len(p):
        q = p.assign(e=p.err_arcsec.fillna(1e9)).sort_values(["e", "circ"]).iloc[0]; err = q.err_arcsec
        rec.update(ra=q.ra, dec=q.dec, err_arcsec=err, pos_circ=int(q.circ), loc_class="arcsec" if err <= 10 else "arcmin" if err <= 1200 else "degree")
        d, j = F.tree.query(unit(q.ra, q.dec)); cs_ = float(np.degrees(2 * np.arcsin(d / 2)))
        if cs_ < 1.0:
            cv = F.cover(q.ra, q.dec, margin=-3600.0); rec["edge_deg"] = -max(x[2] for x in cv) / 3600.0 if cv else cs_
        else: rec["edge_deg"] = cs_ - 0.09           # centre separation minus the detector half-diagonal: a lower bound good to 0.1 deg
        rec["overlap"] = bool(np.isfinite(err) and rec["edge_deg"] < err / 3600.0)
    else: rec["loc_class"] = "none parsed"
    m = re.search(r"T90[^\n]{0,80}?(?:is|of|=|~|about)\s*(?:about|~)?\s*(\d+(?:\.\d+)?)\s*(?:\+/-|\+-|±)?\s*[\d.]*\s*(?:s\b|sec)", body); t90 = float(m.group(1)) if m else np.nan; rec["t90_s"] = t90
    rec["duration"] = "short" if re.search(r"short[- ](?:duration |hard )?(?:burst|GRB)|short GRB", subj + body, re.I) else "long" if (t90 > 2 or re.search(r"long[- ](?:duration )?(?:burst|GRB)|long GRB", subj, re.I)) else ""
    zc = [c for c in cs if re.search(r"redshift", c["subject"], re.I)]; z = ""
    for c in zc:
        m = re.search(r"z\s*(?:=|~|of)\s*(\d\.\d+)", c["subject"] + " " + c["body"])
        if m: z = m.group(1); rec["z_circ"] = c["id"]; break
    rec["z"] = z; ag = ""
    for c in cs:
        s = c["subject"]
        if re.search(r"upper limit|limits|non-detection|no (?:optical|counterpart)", s, re.I): continue
        if re.search(r"XRT|FXT|MXT|Chandra|X-ray (?:afterglow|counterpart)", s) and "X" not in ag: ag += "X"
        if re.search(r"optical (?:afterglow|counterpart|detection|observation)|afterglow (?:detection|confirmation|candidate)|UVOT [Dd]etection|VT (?:detection|observation)|NIR (?:afterglow|detection)|redshift|photometry", s, re.I) and "O" not in ag: ag += "O"
        if re.search(r"(?:VLA|ATCA|MeerKAT|radio|ALMA|NOEMA|AMI|uGMRT)[^|]*(?:detection|afterglow)", s, re.I) and "R" not in ag: ag += "R"
    rec["ag"] = ag; rec["first_subject"] = cs[0]["subject"][:90] if cs else ""; rows.append(rec)
D = pd.DataFrame(rows); D.to_csv(os.path.join(W, "trackA_bursts.csv"), index=False)
G = D[D.note.isna()] if "note" in D else D
S = dict(n_events=len(D), n_flagged_not_a_burst=int(D.note.notna().sum()) if "note" in D else 0, by_kind=G.kind.value_counts().to_dict(), by_loc_class=G.loc_class.value_counts().to_dict(),
         grb_ep_by_loc_class=G[G.kind.isin(["GRB", "EP"])].loc_class.value_counts().to_dict(), n_short=int((G.duration == "short").sum()), n_with_z=int((G.z != "").sum()),
         n_arcsec_or_arcmin_overlapping_footprint=int(G[G.loc_class.isin(["arcsec", "arcmin"])].overlap.sum()),
         nearest_arcsec_arcmin=G[G.loc_class.isin(["arcsec", "arcmin"])].sort_values("edge_deg").head(8)[["event", "date", "ra", "dec", "err_arcsec", "edge_deg", "pos_circ"]].round(4).to_dict("records"),
         degree_class_overlapping=G[(G.loc_class == "degree") & (G.overlap == True)][["event", "date", "ra", "dec", "err_arcsec", "edge_deg", "pos_circ"]].round(3).to_dict("records"))
json.dump(S, open(os.path.join(W, "trackA_bursts_summary.json"), "w"), indent=1); print(json.dumps(S, indent=1))
