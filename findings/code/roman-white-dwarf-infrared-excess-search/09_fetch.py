"""Fetch the L4 per-exposure catalogues named by the plan, extract what the search needs, delete the raw file.
usage: 09_fetch.py <k> <n> [maxexp=16] [maxexp_crowded=1] [plan file]   (worker k of n; a catalogue belongs to worker hash(exp,det) % n)
Selection of exposures (fixed before any photometry was read): per white dwarf and filter at most <maxexp> exposures, taken round-robin over
visits in time order; in the crowded programs (mean catalogue size > 4 MB: LMC, bulge, plane, M13) at most <maxexp_crowded>.
Outputs, in work/wd/phot/shard_<k>_<i>.{match,local,stars,meta}.parquet :
  match : one row per white dwarf x exposure x detector: predicted position and pixel, nearest catalogue source within 0.30 arcsec (rule P1),
          counts of sources within 1 and 3 arcsec
  local : every catalogue source within 60 arcsec of the predicted position (offsets in arcsec east, north)
  stars : sources with psf S/N > 50 over the whole detector (not for crowded programs)
  meta  : exposure metadata of each catalogue (times, flux conversion and its stated uncertainty, footprint, number of sources)"""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd, pyarrow as pa, pyarrow.parquet as pq, zlib, warnings
warnings.simplefilter("ignore"); pa.set_cpu_count(1); pa.set_io_thread_count(1)
K, N = int(sys.argv[1]), int(sys.argv[2]); MAXEXP = int(sys.argv[3]) if len(sys.argv) > 3 else 16; MAXC = int(sys.argv[4]) if len(sys.argv) > 4 else 1
SUB = tuple(map(int, os.environ.get("WD_SUB", "0,1").split(",")))      # optional subdivision of a worker's share: WD_SUB=j,m
KT = "%d" % K if SUB[1] == 1 else "%ds%d" % (K, SUB[0])
PLAN = sys.argv[5] if len(sys.argv) > 5 else "plan.parquet"; TAG = "" if PLAN == "plan.parquet" else "x"      # optional 5th argument: another plan file (rule S2 additions); its shards are named shardx_*
CROWDED = {1006, 1008, 1018, 1019, 1028, 1029, 1032, 1041, 1047, 1053, 1054, 1055, 1059, 1060}
COLS = ["label", "x_psf", "y_psf", "ra", "dec", "ra_psf", "dec_psf", "ra_psf_err", "dec_psf_err", "psf_flux", "psf_flux_err", "aper01_flux", "aper02_flux", "aper02_flux_err", "aper04_flux", "aper04_flux_err",
        "aper08_flux", "aper08_flux_err", "aper16_flux", "aper_bkg_flux", "segment_flux", "kron_flux", "fwhm", "semimajor", "semiminor", "ellipticity", "sharpness", "roundness1", "is_extended",
        "fluxfrac_radius_50", "nn_distance", "det_significance", "segment_area", "warning_flags", "image_flags", "psf_flags", "psf_gof", "psf_cfit"]
import io
def get_mem(key, retries=5, timeout=300):
    import wdlib
    for a in range(retries):
        try: r = wdlib._s.get(wdlib.BUCKET + key, timeout=timeout); r.raise_for_status(); return r.content
        except Exception:
            if a == retries - 1: raise
def select_plan():
    pl = pd.read_parquet(W + "/" + PLAN); keep = []
    pl = pl[pl.prog != 1006]      # amendment A3: program 1006 (LMC, catalogues of ~50 MB each, same field as 1008) is not fetched
    # amendment A5: in the crowded programs only the reddest filter that covers the white dwarf is fetched (it is the one rule S4 uses)
    order = {x: i for i, x in enumerate(FILTS)}; fo = pl.filt.map(order); red = fo.groupby([pl.iwd, pl.prog]).transform("max"); pl = pl[~pl.prog.isin(CROWDED) | (fo == red)]
    for (wd, filt, prog), t in pl.groupby(["iwd", "filt", "prog"]):
        cap = MAXC if prog in CROWDED else MAXEXP; t = t.sort_values(["jyear", "exp", "det"])
        if len(t) > cap:
            t = t.assign(rank=t.groupby("visit").cumcount()).sort_values(["rank", "jyear"]).head(cap)
        keep.append(t.index.values)
    return pl.loc[np.concatenate(keep)].copy()
def main():
    pl = select_plan(); pl["key"] = pl.exp + "_wfi" + pl.det.map("{:02d}".format) + "_" + pl.filt
    h = np.array([zlib.crc32(k.encode()) for k in pl.key]); pl = pl[(h % N == K) & ((h // N) % SUB[1] == SUB[0])]
    # amendment A5: order of work = non-crowded multi-filter programs, then crowded programs, then the single-filter Kepler-field tile (1087)
    pri = lambda g: (2 if int(g[1].prog.iloc[0]) == 1087 else (1 if int(g[1].prog.iloc[0]) in CROWDED else 0), g[0])
    groups = sorted(pl.groupby("key"), key=pri); os.makedirs(W + "/phot", exist_ok=True); os.makedirs(W + "/tmp", exist_ok=True)
    done = set()
    for f in os.listdir(W + "/phot"):
        if f.startswith("shard" + TAG + "_") and f.endswith(".meta.parquet"): mt = pd.read_parquet(W + "/phot/" + f, columns=["key", "status"]); done |= set(mt.key[mt.status == "OK"])
    ish = 1 + max([int(f.split("_")[2].split(".")[0]) for f in os.listdir(W + "/phot") if f.startswith("shard%s_%s_" % (TAG, KT))] + [-1])
    print("worker", KT, "catalogues", len(groups), "of which done", sum(1 for g in groups if g[0] in done), flush=True)
    M, L, S, E = [], [], [], []; nd = 0
    def flush():
        nonlocal M, L, S, E, ish
        if not E: return
        for nm, x in (("match", M), ("local", L), ("stars", S)):
            if x: pd.concat(x, ignore_index=True).to_parquet(W + "/phot/shard%s_%s_%d.%s.parquet" % (TAG, KT, ish, nm), compression="zstd")
        pd.DataFrame(E).to_parquet(W + "/phot/shard%s_%s_%d.meta.parquet" % (TAG, KT, ish)); M, L, S, E = [], [], [], []; ish += 1
    for key, t in groups:
        if key in done: continue
        prog = int(t.prog.iloc[0]); raw = W + "/tmp/%s_cat.parquet" % key
        try:
            tab = pq.read_table(io.BytesIO(get_mem("roman/public/%d/L4/%s_cat.parquet" % (prog, key)))); md = tab.schema.metadata; c = tab.select([x for x in COLS if x in tab.schema.names]).to_pandas()      # in memory: the idle I/O class starves disk writes on this shared machine
        except Exception as ex:
            E.append(dict(key=key, prog=prog, status="FAILED %r" % ex)); print("FAILED", key, ex, flush=True); continue
        g = lambda k: md.get(("roman.meta." + k).encode(), b"").decode()
        c["sn"] = c.psf_flux / c.psf_flux_err
        E.append(dict(key=key, prog=prog, status="OK", exp=t.exp.iloc[0], det=int(t.det.iloc[0]), filt=t.filt.iloc[0], start=g("exposure.start_time"), end=g("exposure.end_time"), exptime=float(g("exposure.effective_exposure_time") or "nan"),
                      ma_table=g("exposure.ma_table_name"), conv_mjy=float(g("photometry.conversion_megajanskys") or "nan"), conv_mjy_unc=float(g("photometry.conversion_megajanskys_uncertainty") or "nan"),
                      s_region=g("wcsinfo.s_region"), nsrc=len(c), nsn50=int((c.sn > 50).sum()), quality=g("exposure.engineering_quality")))
        ra = c.ra_psf.values; dec = c.dec_psf.values
        for r in t.itertuples():
            xi, eta = tan_project(ra, dec, r.ra_ep, r.dec_ep); d = np.hypot(xi, eta); row = dict(key=key, prog=prog, visit=r.visit, exp=r.exp, det=r.det, filt=r.filt, iwd=r.iwd, wd=r.wd, ra_ep=r.ra_ep, dec_ep=r.dec_ep, jyear=r.jyear, inside5=r.inside5)
            near = d < 150; ok = near & (c.sn.values > 10) & np.isfinite(c.x_psf.values)
            if ok.sum() < 8: ok = (c.sn.values > 10) & np.isfinite(c.x_psf.values) & (d < 400)
            if ok.sum() >= 8:
                A = np.c_[np.ones(ok.sum()), xi[ok], eta[ok]]; row["x_pred"] = float(np.linalg.lstsq(A, c.x_psf.values[ok], rcond=None)[0][0]); row["y_pred"] = float(np.linalg.lstsq(A, c.y_psf.values[ok], rcond=None)[0][0]); row["nfit"] = int(ok.sum())
            else: row["x_pred"] = row["y_pred"] = np.nan; row["nfit"] = int(ok.sum())
            row["n03"] = int((d < 0.3).sum()); row["n1"] = int((d < 1.0).sum()); row["n3"] = int((d < 3.0).sum())
            if row["n03"]:
                j = int(np.nanargmin(d)); row["sep"] = float(d[j]); row["dxi"] = float(xi[j]); row["deta"] = float(eta[j])
                for col in c.columns: row[col] = c[col].values[j]
            M.append(pd.DataFrame([row]))
            m = d < 60
            if m.any():
                loc = c.loc[m, [x for x in ("label", "x_psf", "y_psf", "psf_flux", "psf_flux_err", "aper02_flux", "aper04_flux", "aper08_flux", "fwhm", "sharpness", "is_extended", "ellipticity", "image_flags", "psf_flags", "warning_flags", "det_significance", "nn_distance") if x in c.columns]].copy()
                loc.insert(0, "dxi", xi[m].astype("float32")); loc.insert(1, "deta", eta[m].astype("float32")); loc.insert(0, "iwd", r.iwd); loc.insert(0, "key", key); L.append(loc)
        if prog not in CROWDED:
            s = c[c.sn > 50].drop(columns=["label", "ra", "dec", "segment_flux", "kron_flux", "semimajor", "semiminor", "segment_area", "ra_psf_err", "dec_psf_err"], errors="ignore").copy(); s.insert(0, "key", key); S.append(s)
        nd += 1
        if nd % 100 == 0: flush(); print(nd, key, flush=True)
    flush(); print("worker", K, "finished", nd, flush=True)
if __name__ == "__main__": main()
