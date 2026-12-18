import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob
import io
import json
import time

import numpy as np
import pandas as pd
import requests

OUT = "work/muse_gaiadr4kepstreams"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "sky-gaiadr4kepstreams/1.0"}


def tap_query(adql, label, expect="source_id"):
    last = ""
    for k in range(3):
        try:
            r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL",
                                          "FORMAT": "csv", "QUERY": adql},
                             headers=UA, timeout=180)
            if r.status_code == 200 and expect in r.text[:500]:
                time.sleep(0.6)
                return r.text
            last = "http %s head %r" % (r.status_code, r.text[:200])
        except Exception as e:  # recorded, retried with back-off
            last = repr(e)
        print("canary %s attempt %d failed: %s" % (label, k + 1, last), flush=True)
        time.sleep(5 * (k + 1))
    return None


def canaries(cones):
    res = {}
    txt = tap_query("SELECT TOP 5 source_id,ra,dec,phot_g_mean_mag FROM gaiadr4.gaia_source "
                    "WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',101.287,-16.716,0.1))=1",
                    "sirius")
    res["sirius_ok"] = False
    res["sirius_rows"] = 0
    sid = None
    if txt:
        df = pd.read_csv(io.StringIO(txt))
        res["sirius_rows"] = int(len(df))
        if len(df) > 0:
            sid = int(df["source_id"].iloc[0])
            res["sirius_ok"] = True
    res["roundtrip_ok"] = False
    if sid is not None:
        txt2 = tap_query("SELECT source_id FROM gaiadr4.gaia_source WHERE source_id=%d" % sid,
                         "roundtrip")
        if txt2:
            df2 = pd.read_csv(io.StringIO(txt2))
            res["roundtrip_ok"] = bool(len(df2) > 0 and int(df2["source_id"].iloc[0]) == sid)
    c45 = cones[cones["cone"] == 45].iloc[0]
    res["cone45_centre"] = [float(c45["ra"]), float(c45["dec"])]
    txt3 = tap_query("SELECT COUNT(*) AS n FROM gaiadr4.gaia_source WHERE "
                     "CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.5f,%.5f,0.5))=1"
                     % (float(c45["ra"]), float(c45["dec"])), "cone45count", expect="n\n")
    res["cone45_tap_count"] = None
    if txt3:
        df3 = pd.read_csv(io.StringIO(txt3))
        if len(df3):
            res["cone45_tap_count"] = int(df3["n"].iloc[0])
    return res


def main():
    os.makedirs(OUT, exist_ok=True)
    cones = pd.read_csv("work/pm/kepler1087/cones.csv")
    ra0 = float(cones["ra"].median())
    dec0 = float(cones["dec"].median())
    print("tile centre ra0=%.5f dec0=%.5f cones=%d" % (ra0, dec0, len(cones)), flush=True)

    can = canaries(cones)
    print("CANARY", json.dumps(can), flush=True)
    if not (can["sirius_ok"] and can["roundtrip_ok"]):
        # Amendment A2 (2026-12-14, before ranking): ESA TAP returned its
        # "Temporarily unavailable" HTML page on every attempt (service
        # down; verified title in log). No live bulk query is planned in
        # any case (cached cones only). Proceed only if the on-disk
        # predecessor canaries for this exact cache pass; the live
        # canary failure and the cone45 spot-check are recorded as
        # NOT CHECKED in audit/entry.
        pred = {}
        for fn, needle in [("work/muse_kepxp4/canary_verdict.txt", "PASS"),
                           ("work/muse_kepgaia4new/dr4cones.out", "DR4-CONE CONTROL PASS")]:
            try:
                txt = open(fn).read()
                pred[fn] = needle in txt
            except Exception as e:
                pred[fn] = "unreadable %r" % e
        can["predecessor_canaries"] = pred
        can["tap_live_status"] = "DOWN (ESA Temporarily unavailable HTML on all canary attempts)"
        print("PREDECESSOR CANARIES", json.dumps(pred), flush=True)
        if not any(v is True for v in pred.values()):
            with open(os.path.join(OUT, "audit.json"), "w") as f:
                json.dump({"canary": can, "status": "STOP canary failed, ranking NOT CHECKED",
                           "ra0": ra0, "dec0": dec0}, f, indent=1)
            raise SystemExit("canary failed and no predecessor PASS: STOP, ranking NOT CHECKED")
        print("A2: proceeding on cached cones with predecessor canaries; "
              "live canary + cone45 spot-check recorded NOT CHECKED", flush=True)

    cols = ["source_id", "ra", "dec", "ref_epoch", "parallax", "parallax_error",
            "pmra", "pmra_error", "pmdec", "pmdec_error", "phot_g_mean_mag",
            "phot_bp_mean_mag", "phot_rp_mean_mag", "bp_rp", "ruwe"]
    files = sorted(glob.glob("work/muse_kepxp4/gaia/cone_*.csv"))
    print("cone files", len(files), flush=True)
    parts = []
    audit_rows = []
    n_raw_total = 0
    for fn in files:
        cone_id = int(os.path.basename(fn).split("_")[1].split(".")[0])
        d = pd.read_csv(fn, usecols=cols)
        n_raw = len(d)
        n_raw_total += n_raw
        g = pd.to_numeric(d["phot_g_mean_mag"], errors="coerce").values
        pra = pd.to_numeric(d["pmra"], errors="coerce").values
        pre = pd.to_numeric(d["pmra_error"], errors="coerce").values
        pdec = pd.to_numeric(d["pmdec"], errors="coerce").values
        pde = pd.to_numeric(d["pmdec_error"], errors="coerce").values
        ruwe = pd.to_numeric(d["ruwe"], errors="coerce").values
        with np.errstate(invalid="ignore", divide="ignore"):
            mu = np.hypot(pra, pdec)
            pmsnr = np.sqrt((pra / pre) ** 2 + (pdec / pde) ** 2)
        ok = (np.isfinite(d["ra"].values) & np.isfinite(d["dec"].values)
              & np.isfinite(pra) & np.isfinite(pdec)
              & np.isfinite(pre) & (pre > 0) & (pre <= 1.0)
              & np.isfinite(pde) & (pde > 0) & (pde <= 1.0)
              & np.isfinite(g) & (g >= 12.0) & (g <= 20.0)
              & np.isfinite(ruwe) & (ruwe <= 1.4)
              & np.isfinite(mu) & (mu >= 2.0) & np.isfinite(pmsnr) & (pmsnr >= 8.0))
        audit_rows.append(dict(cone=cone_id, file=os.path.basename(fn), n_raw=int(n_raw),
                               n_at_50000=int(n_raw == 50000), n_cuts=int(ok.sum())))
        if ok.sum():
            parts.append(d.loc[ok].copy())
        if cone_id % 50 == 0:
            print("cone", cone_id, "raw", n_raw, "cuts", int(ok.sum()), flush=True)
    audit = pd.DataFrame(audit_rows)
    audit.to_csv(os.path.join(OUT, "cone_counts.csv"), index=False)
    G = pd.concat(parts, ignore_index=True)
    n_after = len(G)
    G = G.drop_duplicates(subset=["source_id"], keep="first").reset_index(drop=True)
    print("raw rows over cones", n_raw_total, "after cuts", n_after,
          "deduped sample", len(G), "cones at 50000:", int(audit["n_at_50000"].sum()), flush=True)
    print("ra range", float(G["ra"].min()), float(G["ra"].max()),
          "dec range", float(G["dec"].min()), float(G["dec"].max()), flush=True)
    print("G range", float(G["phot_g_mean_mag"].min()), float(G["phot_g_mean_mag"].max()),
          "mu median", float(np.median(np.hypot(G["pmra"].values, G["pmdec"].values))), flush=True)

    c45_cached = int(audit.loc[audit["cone"] == 45, "n_raw"].iloc[0]) if (audit["cone"] == 45).any() else None
    spot_frac = None
    if can.get("cone45_tap_count") and c45_cached:
        spot_frac = abs(can["cone45_tap_count"] - c45_cached) / float(c45_cached)
    exclude_cone45 = bool(spot_frac is not None and spot_frac > 0.02)
    print("cone45 cached", c45_cached, "tap", can.get("cone45_tap_count"),
          "fracdiff", spot_frac, "exclude_cone45", exclude_cone45, flush=True)
    if exclude_cone45:
        c45 = cones[cones["cone"] == 45].iloc[0]
        dra = ((G["ra"].values - float(c45["ra"]) + 180) % 360 - 180) * np.cos(np.radians(float(c45["dec"])))
        ddec = G["dec"].values - float(c45["dec"])
        near45 = np.hypot(dra, ddec) < 0.5
        print("excluding cone45 neighbourhood:", int(near45.sum()), "rows", flush=True)
        G = G.loc[~near45].reset_index(drop=True)

    G.to_parquet(os.path.join(OUT, "sample.parquet"), index=False)
    info = dict(canary=can, ra0=ra0, dec0=dec0, n_cone_files=int(len(files)),
                n_raw_total=int(n_raw_total), n_after_cuts=int(n_after),
                n_sample=int(len(G)), cones_at_50000=int(audit["n_at_50000"].sum()),
                cone45_cached=c45_cached, cone45_spot_fracdiff=spot_frac,
                exclude_cone45=exclude_cone45,
                ra_min=float(G["ra"].min()), ra_max=float(G["ra"].max()),
                dec_min=float(G["dec"].min()), dec_max=float(G["dec"].max()),
                status="OK")
    with open(os.path.join(OUT, "audit.json"), "w") as f:
        json.dump(info, f, indent=1)
    print("DONE", json.dumps(info), flush=True)


if __name__ == "__main__":
    main()
