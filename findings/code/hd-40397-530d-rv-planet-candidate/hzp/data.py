"""Load public RV catalogues, match targets to Gaia DR3 (≤30 pc), build per-star nightly-binned datasets."""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from astropy.table import Table

from .rvmodel import Data

ROOT = Path(os.environ.get("HZP_ROOT", Path.home() / "data/hz-planets"))
RAW = ROOT / "raw"
HARPS_FIBRE = 2457161.5      # HARPS fibre upgrade (2015-05-29)
HIRES_UPGRADE = 2453237.0    # HIRES CCD upgrade (Aug 2004)
CARMENES_FIX = 2458002.5     # CARMENES VIS hardware fix (2017-09-06)


def read_psv(path):
    """VizieR '|' TSV: header line, units line, dashes line, then rows (comment lines start with #)."""
    lines = [l for l in Path(path).read_text().splitlines() if l and not l.startswith("#")]
    head = [h.strip() for h in lines[0].split("|")]
    start = 1
    while start < len(lines) and (set(lines[start].replace("|", "").strip()) <= set("-") or lines[start].startswith(" |")):
        start += 1
    rows = [[c.strip() for c in l.split("|")] for l in lines[start:]]
    rows = [r for r in rows if len(r) == len(head)]
    df = pd.DataFrame(rows, columns=head)
    for c in df.columns:
        conv = pd.to_numeric(df[c], errors="coerce")
        if conv.notna().sum() == (df[c] != "").sum():  # numeric only if every non-empty value is a number
            df[c] = conv
    return df


def sexa_to_deg(ra, dec):
    from astropy.coordinates import SkyCoord
    import astropy.units as u
    c = SkyCoord(list(ra), list(dec), unit=(u.hourangle, u.deg))
    return c.ra.deg, c.dec.deg


def gaia_nearby():
    g = Table.read(RAW / "gaia_dr3_31mas.ecsv").to_pandas()
    g = g[g.parallax > 33.3].reset_index(drop=True)
    # propagate 2016.0 -> 2000.0 (small-angle; fine for matching)
    dt = -16.0
    cosd = np.cos(np.radians(g.dec))
    g["ra2000"] = g.ra + (g.pmra.fillna(0) / 3.6e6) * dt / cosd
    g["dec2000"] = g.dec + (g.pmdec.fillna(0) / 3.6e6) * dt
    return g


def match_gaia(ra, dec, g, radius_arcsec=3.0):
    """Nearest Gaia source within radius at ANY epoch 1990-2026 along its proper-motion track (catalogue positions
    come at mixed epochs: J2000 for SIMBAD-based lists, observation epochs for RVBank). Returns index array (-1: none)."""
    from astropy.coordinates import SkyCoord
    import astropy.units as u
    ra, dec = np.asarray(ra, float), np.asarray(dec, float)
    ok = np.isfinite(ra) & np.isfinite(dec)
    out = np.full(len(ra), -1)
    best = np.full(len(ra), np.inf)
    if ok.sum() == 0:
        return out
    c1 = SkyCoord(ra[ok] * u.deg, dec[ok] * u.deg)
    cosd = np.cos(np.radians(g.dec.values))
    for ep in np.arange(1990.0, 2026.01, 0.5):
        dt = ep - 2016.0
        r2 = g.ra.values + (g.pmra.fillna(0).values / 3.6e6) * dt / cosd
        d2 = g.dec.values + (g.pmdec.fillna(0).values / 3.6e6) * dt
        idx, sep, _ = c1.match_to_catalog_sky(SkyCoord(r2 * u.deg, d2 * u.deg))
        sa = sep.arcsec
        sub_best = best[ok]
        sub_out = out[ok]
        better = sa < sub_best
        sub_best[better] = sa[better]
        sub_out[better] = idx[better]
        best[ok] = sub_best
        out[ok] = sub_out
    out[best > radius_arcsec] = -1
    return out


SIMBAD_CACHE = ROOT / "simbad_gaia.json"


def simbad_gaia(names):
    """Resolve star names to Gaia DR3 source_ids via the SIMBAD sim-id script (Harvard mirror). Cached."""
    import re, time, urllib.parse, urllib.request
    cache = json.loads(SIMBAD_CACHE.read_text()) if SIMBAD_CACHE.exists() else {}
    for n in names:
        n = str(n).strip()
        if not n or n in cache:
            continue
        sid = None
        for host in ("https://simbad.harvard.edu", "https://simbad.cds.unistra.fr"):
            try:
                q = urllib.parse.urlencode({"Ident": n, "output.format": "ascii"})
                txt = urllib.request.urlopen(f"{host}/simbad/sim-id?{q}", timeout=60).read().decode("utf-8", "replace")
                m = re.search(r"Gaia DR3 (\d+)", txt)
                sid = int(m.group(1)) if m else -1
                break
            except Exception:
                time.sleep(2)
        cache[n] = sid
        time.sleep(0.2)
        if len(cache) % 50 == 0:
            SIMBAD_CACHE.write_text(json.dumps(cache))
    SIMBAD_CACHE.write_text(json.dumps(cache))
    return {k: v for k, v in cache.items()}


def resolve(names, ra, dec, g):
    """Gaia index per target: PM-track match within 3", else (if within 60" of a nearby star's track) SIMBAD name."""
    names = list(names)
    idx = match_gaia(ra, dec, g, 3.0)
    loose = match_gaia(ra, dec, g, 60.0)
    todo = [n for n, i, l in zip(names, idx, loose) if i < 0 and l >= 0]
    if todo:
        res = simbad_gaia(todo)
        pos = {s: k for k, s in enumerate(g.source_id.values)}
        idx = np.array([i if i >= 0 else pos.get(res.get(str(n).strip(), -1) or -1, -1) for n, i in zip(names, idx)])
    return idx


def load_points():
    """All RV points with a Gaia source_id, columns: sid, inst, bjd, rv, err, + indicators."""
    g = gaia_nearby()
    out = []

    # HARPS RVBank v2
    h = read_psv(RAW / "rvbank2_rv.psv")
    gaps = RAW / "rvbank2_rv_gaps.psv"   # rows the mirror only serves without BIS (see fetch_gaps.py)
    if gaps.exists():
        h = pd.concat([h, read_psv(gaps)], ignore_index=True)
    tg = h.groupby("Target")[["RAJ2000", "DEJ2000"]].median()
    idx = resolve(tg.index, tg.RAJ2000, tg.DEJ2000, g)
    sid = dict(zip(tg.index, [g.source_id[i] if i >= 0 else -1 for i in idx]))
    h["sid"] = h.Target.map(lambda n: sid.get(n, -1)).astype(np.int64)
    h = h[(h.sid > 0) & np.isfinite(h.DRVmlcnzp) & np.isfinite(h.e_DRVmlcnzp)]
    h = h[(h.Flag.fillna(0) == 0)]
    hp = pd.DataFrame(dict(sid=h.sid, name=h.Target, bjd=h.BJD, rv=h.DRVmlcnzp, err=h.e_DRVmlcnzp,
                           inst=np.where(h.BJD < HARPS_FIBRE, "HARPS-pre", "HARPS-post"),
                           fwhm=h.FWHMDRS * 1000, bis=h.BIS * 1000, crx=h.CRX, dlw=h.dLW, halpha=h.Halpha,
                           rhk=h.RHKp))
    out.append(hp)

    # HIRES: Teklu+2025 (J/A+A/702/A68; NZP-corrected RVcor, S, H-alpha, R'HK). Supersedes Butler 2017 / Tal-Or 2019.
    t = read_psv(RAW / "teklu_hires_rv.psv")
    tg = t.groupby("Name")[["RAJ2000", "DEJ2000"]].first()
    if tg.RAJ2000.dtype == object:
        ra, dec = sexa_to_deg(tg.RAJ2000, tg.DEJ2000)
    else:
        ra, dec = tg.RAJ2000.values, tg.DEJ2000.values
    idx = resolve(tg.index, ra, dec, g)
    sid = dict(zip(tg.index, [g.source_id[i] if i >= 0 else -1 for i in idx]))
    t["sid"] = t.Name.map(lambda n: sid.get(n, -1)).astype(np.int64)
    t = t[(t.sid > 0) & np.isfinite(t.RVcor) & np.isfinite(t.e_RVcor)]
    tp = pd.DataFrame(dict(sid=t.sid, name=t.Name, bjd=t.BJD, rv=t.RVcor, err=t.e_RVcor,
                           inst=np.where(t.BJD < HIRES_UPGRADE, "HIRES-pre", "HIRES-post"), sval=t["S-value"],
                           hidx=t["H-alpha"], rhk=t.RHKp))
    out.append(tp)
    hires_sids = set(tp.sid)

    # California Legacy Survey: APF and Lick always; its HIRES only for stars Teklu lacks (same photons otherwise)
    cs = read_psv(RAW / "cls_stars.tsv")
    idx = resolve(cs.SimbadName if "SimbadName" in cs else cs.CPS, cs._RA, cs._DE, g)
    sid = dict(zip(cs.CPS, [g.source_id[i] if i >= 0 else -1 for i in idx]))
    c = read_psv(RAW / "cls_rv.tsv")
    c["sid"] = c.CPS.map(lambda n: sid.get(n, -1)).astype(np.int64)
    c = c[(c.sid > 0) & np.isfinite(c.RVel) & np.isfinite(c.e_RVel)]
    instmap = {"j": "HIRES-post", "k": "HIRES-pre", "apf": "APF", "lick": "Lick"}
    c["inst"] = c.Inst.str.strip().map(instmap)
    c = c[~(c.inst.str.startswith("HIRES") & c.sid.isin(hires_sids))]
    cp = pd.DataFrame(dict(sid=c.sid, name=c.CPS, bjd=c.BJD, rv=c.RVel, err=c.e_RVel, inst=c.inst, sval=c.SVal))
    out.append(cp)

    # CARMENES DR1 (Ribas+2023): AVC = NZP-corrected SERVAL RV; split at the 2017-09-06 hardware fix
    cst = read_psv(RAW / "carmenes_dr1_stars.tsv")
    idx = resolve(cst.Name, cst._RA, cst._DE, g)
    sid = dict(zip(cst.Karmn.astype(str).str.strip(), [g.source_id[i] if i >= 0 else -1 for i in idx]))
    cpts = []
    for f in sorted((RAW / "carmenes").glob("*.csv")):
        k = f.stem
        if sid.get(k, -1) <= 0:
            continue
        x = pd.read_csv(f, usecols=["BJD", "AVC", "E_AVC", "CRX", "DLW", "CCF_FWHM", "CCF_BIS", "HALPHA", "CAIRT1"])
        x = x[np.isfinite(x.AVC) & np.isfinite(x.E_AVC)]
        cpts.append(pd.DataFrame(dict(sid=sid[k], name=k, bjd=x.BJD, rv=x.AVC, err=x.E_AVC,
                                      inst=np.where(x.BJD < CARMENES_FIX, "CARM-pre", "CARM-post"), crx=x.CRX, dlw=x.DLW,
                                      fwhm=x.CCF_FWHM * 1000, bis=x.CCF_BIS * 1000, halpha=x.HALPHA, cairt=x.CAIRT1)))
    if cpts:
        out.append(pd.concat(cpts))

    pts = pd.concat(out, ignore_index=True)
    pts = pts[pts.err > 0]
    return pts, g


IND_COLS = ["fwhm", "bis", "crx", "dlw", "halpha", "rhk", "sval", "hidx", "cairt"]


def clean_and_bin(df):
    """Per-instrument cleaning (PREREG) and nightly binning. df: points of one star. Returns Data or None."""
    parts = []
    for inst, s in df.groupby("inst"):
        s = s.copy()
        s = s[s.err <= 3 * s.err.median()]
        med = s.rv.median()
        mad = 1.4826 * np.median(np.abs(s.rv - med))
        if mad > 0:
            s = s[np.abs(s.rv - med) <= 5 * max(mad, np.median(s.err))]
        s["night"] = np.floor(s.bjd).astype(int)  # JD changes at UT noon: one night = one integer JD at both sites
        rows = []
        for _, n in s.groupby("night"):
            w = 1 / n.err ** 2
            r = dict(bjd=np.sum(w * n.bjd) / w.sum(), rv=np.sum(w * n.rv) / w.sum(), err=1 / np.sqrt(w.sum()), inst=inst)
            for k in IND_COLS:
                if k in n and np.isfinite(n[k]).any():
                    r[k] = np.nanmean(n[k])
                else:
                    r[k] = np.nan
            rows.append(r)
        parts.append(pd.DataFrame(rows))
    b = pd.concat(parts, ignore_index=True)
    return b


def to_data(b, min_per_inst=5):
    keep = b.groupby("inst").bjd.transform("size") >= min_per_inst
    b = b[keep]
    if len(b) == 0:
        return None
    names = sorted(b.inst.unique())
    inst = b.inst.map({n: i for i, n in enumerate(names)}).values
    ind = {k: b[k].values.astype(float) for k in IND_COLS if k in b}
    return Data(b.bjd.values.astype(float), b.rv.values.astype(float), b.err.values.astype(float), inst, names, ind)


def build_sample():
    pts, g = load_points()
    ROOT.mkdir(exist_ok=True)
    (ROOT / "stars").mkdir(exist_ok=True)
    rows = []
    gi = g.set_index("source_id")
    for sid, df in pts.groupby("sid"):
        b = clean_and_bin(df)
        if len(b) < 30:
            continue
        T = b.bjd.max() - b.bjd.min()
        if T < 300:
            continue
        if np.std(b.rv - b.groupby("inst").rv.transform("median")) > 1000:
            rows.append(dict(sid=int(sid), drop="SB"))
            continue
        b.to_csv(ROOT / "stars" / f"{sid}.csv", index=False)
        gg = gi.loc[sid]
        rows.append(dict(sid=int(sid), names=";".join(sorted(set(df.name.astype(str).str.strip()))), n=len(b), T=T,
                         insts=";".join(sorted(b.inst.unique())), plx=gg.parallax, G=gg.phot_g_mean_mag, bp_rp=gg.bp_rp,
                         teff_gaia=gg.teff_gspphot, ra=gg.ra, dec=gg.dec, ruwe=gg.ruwe, drop=""))
    s = pd.DataFrame(rows)
    s.to_csv(ROOT / "sample.csv", index=False)
    return s


if __name__ == "__main__":
    s = build_sample()
    print(len(s), "stars;", (s["drop"] == "").sum(), "kept")
