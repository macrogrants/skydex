"""VizieR access through the ASU (viz-bin/asu-tsv) interface, logged through qlog.

On 2026-12-11 the CDS Strasbourg hosts (vizier.cds.unistra.fr -> "Page unavailable - CDS", HTTP 404; TAPVizieR ->
connection time-out) could not be used, so the official VizieR mirror at IDIA (vizier.idia.ac.za, VizieR 7.6.1) is the
default host.  Set HOSTS to try CDS first; whichever host answered is recorded in the query log with the full URL.

Inputs : none (library).  Outputs: raw TSV responses under work/trapezium/queries/.  Run: not run directly.
"""
import os, sys, io, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qlog
import pandas as pd

HOSTS = ["https://vizier.idia.ac.za/viz-bin/asu-tsv"]


def parse_tsv(text):
    """Split an asu-tsv response into {table_name: DataFrame (all columns as str)} and a list of INFO/Error lines."""
    tables = {}; info = []
    name = None; header = None; rows = []; state = 0

    def flush():
        nonlocal header, rows
        if name is not None and header is not None:
            df = pd.DataFrame(rows, columns=header) if rows else pd.DataFrame(columns=header)
            tables[name] = pd.concat([tables[name], df]) if name in tables else df
        header = None; rows = []

    for line in text.split("\n"):
        if line.startswith("#"):
            if line.startswith("#Name:"):
                flush(); name = line.split(":", 1)[1].strip(); state = 0
            elif line.startswith("#INFO") or line.startswith("#++++") or "rror" in line:
                info.append(line.strip())
            continue
        if not line.strip():
            if header is not None and state == 3:
                flush(); state = 0
            continue
        if name is None:
            continue
        if state == 0:
            header = line.split("\t"); state = 1          # column names
        elif state == 1:
            state = 2                                      # units
        elif state == 2:
            state = 3                                      # dashes
        else:
            rows.append((line.split("\t") + [""] * len(header))[:len(header)])
    flush()
    return tables, info


def cone(source, ra, dec, radius_arcsec, tag, extra=None, force=False):
    """Cone search on a VizieR catalogue or table; all columns; unlimited rows.  Returns (tables, info, path)."""
    params = {"-source": source, "-c": "%.6f %+.6f" % (ra, dec), "-c.rs": "%.2f" % radius_arcsec, "-out.max": "unlimited",
              "-out.all": "1", "-out.add": "_r,_RAJ2000,_DEJ2000", "-sort": "_r", "-c.eq": "J2000"}
    if extra:
        params.update(extra)
    p = qlog.http_get(HOSTS[0], tag, "tsv", params=params, timeout=600, force=force,
                      count=lambda t: sum(len(v) for v in parse_tsv(t)[0].values()))
    text = open(p, encoding="utf8", errors="replace").read()
    tables, info = parse_tsv(text)
    return tables, info, p


def meta(source, tag):
    p = qlog.http_get(HOSTS[0], tag, "tsv", params={"-source": source, "-meta.all": "1"}, timeout=120)
    return open(p, encoding="utf8", errors="replace").read()
