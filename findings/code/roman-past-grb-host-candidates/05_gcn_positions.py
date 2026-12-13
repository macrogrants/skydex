"""Pull every sky position out of the text of every GCN circular (1997 to 2026-12-11) and test it against the Roman
imaging footprint.  This catches bursts and fast X-ray transients that the Swift table does not hold (Einstein Probe,
SVOM, optical afterglow positions, pre-Swift bursts) at the cost of false pairs (comparison stars, catalogued
sources), which is harmless: a pair near the footprint only nominates its event for a manual read.

Position grammar (see parse_positions): labelled RA ... Dec pairs in sexagesimal or decimal degrees, and unlabelled
sexagesimal pairs "hh:mm:ss.s +dd:mm:ss".  An uncertainty is looked for in the 250 characters after the pair.
Control (printed): circular 21513 (GW170817 optical counterpart SSS17a, RA 13:09:48.09 Dec -23:22:53.3) must parse.

Inputs : work/grb/gcn_circulars.jsonl, footprint (fp.py)
Outputs: work/grb/gcn_positions.csv (every pair), gcn_positions_near.csv (pairs within 20 arcmin of an imaging outline)
Run    : .venv/bin/python code/grb/05_gcn_positions.py
"""
import os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fp import *

NUM = r"\d+(?:\.\d+)?"
SEX_RA = r"(?P<h>[0-2]?\d)\s*(?:h|:|\s)\s*(?P<m>[0-5]?\d)\s*(?:m|:|\s)\s*(?P<s>[0-5]?\d(?:\.\d+)?)\s*s?"
SEX_DE = r"(?P<sg>[+\-−]?)\s*(?P<d>\d{1,2})\s*(?:d|deg|°|:|\s)\s*(?P<am>[0-5]?\d)\s*(?:m|'|′|:|\s)\s*(?P<as>[0-5]?\d(?:\.\d+)?)"
RA_LAB = r"(?:R\.?\s?A\.?|Right\s+Ascension|alpha)\s*(?:\(?\s*J?2000(?:\.0)?\s*\)?)?\s*(?:\(deg\)|\[deg\])?\s*[:=]?\s*"
DE_LAB = r"(?:Dec(?:l(?:ination)?)?\.?|DEC|delta)\s*(?:\(?\s*J?2000(?:\.0)?\s*\)?)?\s*(?:\(deg\)|\[deg\])?\s*[:=]?\s*"
P_LAB_SEX = re.compile(RA_LAB + SEX_RA + r"[^\n]{0,40}?\n?[^\n]{0,40}?" + DE_LAB + SEX_DE, re.I)
P_LAB_DEC = re.compile(RA_LAB + r"(?P<ra>\d{1,3}\.\d+)\s*(?:d|deg|degrees|°)?[^\n\d]{0,40}?\n?[^\n\d+\-]{0,40}?" + DE_LAB + r"(?P<de>[+\-−]?\s?\d{1,2}\.\d+)", re.I)
P_PAIR_DEC = re.compile(r"(?:R\.?A\.?\s*[,/]\s*Dec(?:l)?\.?|\(?RA\s*,\s*DEC\)?)[^\n\d]{0,30}?[:=]?\s*\(?\s*(?P<ra>\d{1,3}\.\d+)\s*(?:d|deg)?\s*[, ]\s*(?P<de>[+\-−]?\s?\d{1,2}\.\d+)", re.I)
P_PAIR_SEX = re.compile(r"(?<![\d:.])(?P<h>[0-2]\d)[:h ]\s?(?P<m>[0-5]\d)[:m ]\s?(?P<s>[0-5]\d(?:\.\d+)?)s?\s*[, ]\s*(?P<sg>[+\-−])\s?(?P<d>\d\d)[:d ]\s?(?P<am>[0-5]\d)[:m' ]\s?(?P<as>[0-5]\d(?:\.\d+)?)(?![\d:])")
P_ERR = re.compile(r"(?:uncertaint\w*|error(?:\s+radius)?|radius|accura\w+|\+/-|±)[^\n]{0,40}?(" + NUM + r")\s*(arcsec\w*|arc-sec\w*|\"|''|arcmin\w*|arc-min\w*|'|deg\w*)", re.I)


def _sex(m):
    ra = 15.0 * (float(m.group("h")) + float(m.group("m")) / 60 + float(m.group("s")) / 3600)
    de = (float(m.group("d")) + float(m.group("am")) / 60 + float(m.group("as")) / 3600) * (-1 if m.group("sg") in ("-", "−") else 1)
    return ra, de


def parse_positions(text):
    out = []; seen = set()
    for pat, kind in ((P_LAB_SEX, "lab_sex"), (P_PAIR_SEX, "pair_sex"), (P_LAB_DEC, "lab_dec"), (P_PAIR_DEC, "pair_dec")):
        for m in pat.finditer(text):
            try:
                if kind.endswith("sex"): ra, de = _sex(m)
                else: ra, de = float(m.group("ra")), float(m.group("de").replace("−", "-").replace(" ", ""))
            except Exception: continue
            if not (0 <= ra < 360 and -90 <= de <= 90): continue
            k = (round(ra, 4), round(de, 4))
            if k in seen: continue
            seen.add(k); err = np.nan; tail = text[m.end(): m.end() + 250]; e = P_ERR.search(tail)
            if e:
                v = float(e.group(1)); un = e.group(2).lower()
                err = v * (1.0 if (un.startswith("arcs") or un.startswith("arc-s") or un in ('"', "''")) else 60.0 if (un.startswith("arcm") or un.startswith("arc-m") or un == "'") else 3600.0)
            out.append((kind, ra, de, err, m.start()))
    return out


if __name__ == "__main__":
    rows = [json.loads(l) for l in open(os.path.join(W, "gcn_circulars.jsonl"))]
    by = {r["id"]: r for r in rows}
    c = by.get(21513) or by.get(21529)
    print("control: circular", c["id"], c["subject"][:70], [(k, round(a, 4), round(d, 4)) for k, a, d, e, s in parse_positions(c["body"])][:4])
    P = []
    for r in rows:
        for kind, ra, de, err, pos in parse_positions(r["body"]):
            P.append((r["id"], r["t"], r["event"], r["subject"][:120], kind, ra, de, err))
    P = pd.DataFrame(P, columns=["circ", "t", "event", "subject", "kind", "ra", "dec", "err_arcsec"])
    P.to_csv(os.path.join(W, "gcn_positions.csv"), index=False)
    print(len(P), "pairs from", P.circ.nunique(), "of", len(rows), "circulars;", P.event.nunique(), "events")
    F = Footprint(imaging_only=True)
    # nearest detector centre for every pair (cheap), then the exact depth for the near ones
    d, j = F.tree.query(unit(P.ra.values, P.dec.values)); P["cen_sep_deg"] = np.degrees(2 * np.arcsin(d / 2))
    N = P[P.cen_sep_deg < 0.45].copy(); dep = []; nexp = []
    for r in N.itertuples():
        cv = F.cover(r.ra, r.dec, margin=-1200.0)
        dep.append(max([x[2] for x in cv]) if cv else np.nan); nexp.append(sum(1 for x in cv if x[2] >= 0))
    N["depth_arcsec"] = dep; N["n_exp_inside"] = nexp
    N.to_csv(os.path.join(W, "gcn_positions_near.csv"), index=False)
    print(len(N), "pairs within 0.45 deg of a detector centre;", (N.n_exp_inside > 0).sum(), "inside an imaging outline;", N[N.n_exp_inside > 0].event.nunique(), "events,", N[N.n_exp_inside > 0].circ.nunique(), "circulars")
