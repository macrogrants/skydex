import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
"""Tier-2 native pixel verification for Tier-1 D finalists (RULES.md),
grouped by cell: the exact L3 coadd per distinct finalist cell is fetched
ONCE (one at a time, deleted after loading into memory), all finalists in
the cell are measured from that frame, then a second-visit-token coadd
for the cell (if keys.tsv has one) is fetched once and the smoothed
sigma=3 arcsec excess at each position is measured (same MAD-sigma
construction as the detection stage, on the 1.1-arcsec-binned crop).
Writes tier2.csv. Execution grouping only; cuts are the frozen ones."""
import sys, subprocess, time
sys.path.insert(0, "code/muse_lmcsmooth")
import numpy as np, pandas as pd, requests, asdf
from astropy.coordinates import SkyCoord
import astropy.units as u
from PIL import Image, ImageDraw
from scipy import ndimage
from lmclib import near_sources, loadgate, SB_FACTOR, BIN_AS

OUT = "work/muse_lmcsmooth"
os.makedirs(f"{OUT}/stamps", exist_ok=True)
os.makedirs(f"{OUT}/dl", exist_ok=True)
if loadgate() >= 35:
    print("LOAD GATE >=35 abort"); sys.exit(2)
surv = pd.read_csv(f"{OUT}/survivors.csv")
fin = surv[surv.class_tier1 == "D"].reset_index(drop=True)
print(f"Tier-1 D finalists: {len(fin)} in {fin.cell.nunique()} cells load={loadgate():.1f}", flush=True)
B = "https://stpubdata.s3.amazonaws.com/"
H = {"User-Agent": "muse-lmcsmooth-search/1.0 (public-data research)"}
TMP = f"{OUT}/dl/current.asdf"
PS = 0.05495286556586298

def fetch_load(key):
    t0 = time.time()
    with requests.get(B + key, headers=H, timeout=900, stream=True) as r:
        r.raise_for_status()
        with open(TMP, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    with asdf.open(TMP, lazy_load=True) as af:
        m = af.tree["roman"]
        data = np.array(m.data, dtype=np.float64)
        # force gwcs evaluation inside the open context
        w = m.meta.wcs
        _ = w.world_to_array_index(SkyCoord(80.5 * u.deg, -69.5 * u.deg))
    if os.path.exists(TMP):
        os.remove(TMP)
    print(f"  fetched {key.split('/')[-1]} in {time.time()-t0:.0f}s", flush=True)
    return data, w

def measure_one(data, w, ra, dec, nearest_sep, do_stamp_pid=None, sn=None):
    ny, nx = data.shape
    yy, xx = w.world_to_array_index(SkyCoord(float(ra) * u.deg, float(dec) * u.deg))
    cx, cy = int(round(float(xx))), int(round(float(yy)))
    half = int(30.0 / PS)
    y0, y1 = max(cy - half, 0), min(cy + half, ny)
    x0, x1 = max(cx - half, 0), min(cx + half, nx)
    crop = data[y0:y1, x0:x1] * SB_FACTOR
    usable = np.isfinite(crop) & (crop <= 50.0 * SB_FACTOR)
    yy2, xx2 = np.mgrid[y0:y1, x0:x1]
    rr = np.hypot(xx2 - cx, yy2 - cy) * PS
    ann = usable & (rr >= 18) & (rr < 30)
    bg = float(np.median(crop[ann])) if ann.sum() > 100 else 0.0
    exs = crop - bg
    def ring(lo, hi):
        mm = usable & (rr >= lo) & (rr < hi)
        return float(np.mean(exs[mm])) if mm.sum() > 20 else np.nan
    out = dict(nat_r0_055=ring(0, 0.55), nat_r055_1=ring(0.55, 1), nat_r1_3=ring(1, 3),
               nat_r3_6=ring(3, 6), nat_r6_12=ring(6, 12), nat_bg=bg, nat_cx=cx, nat_cy=cy)
    near20 = [n for n in near_sources(ra, dec, 30.0) if n[1] < 20.0]
    gt = go = np.nan
    if near20:
        yy3, xx3 = w.world_to_array_index(SkyCoord(near20[0][2] * u.deg, near20[0][3] * u.deg))
        sang = float(np.arctan2(float(yy3) - cy, float(xx3) - cx))
        ang = np.arctan2(yy2 - cy, xx2 - cx)
        ann36 = usable & (rr >= 3) & (rr < 6)
        dang = np.abs((ang - sang + np.pi) % (2 * np.pi) - np.pi)
        mt = ann36 & (dang < np.pi / 4); mo = ann36 & (np.abs(dang - np.pi) < np.pi / 4)
        if mt.sum() > 20: gt = float(np.mean(exs[mt]))
        if mo.sum() > 20: go = float(np.mean(exs[mo]))
    out["nat_grad_toward"] = gt; out["nat_grad_opp"] = go
    out["nat_nearest20_sep"] = near20[0][0] if near20 else np.nan
    out["tier2_core_fail"] = bool(np.isfinite(out["nat_r0_055"]) and np.isfinite(out["nat_r3_6"]) and out["nat_r3_6"] > 0
                                  and out["nat_r0_055"] / out["nat_r3_6"] > 6 and np.isfinite(nearest_sep) and nearest_sep < 2.2)
    out["tier2_wing_fail"] = bool(np.isfinite(gt) and np.isfinite(go) and go > 0 and gt / go > 2)
    out["tier2_decline"] = bool(np.isfinite(out["nat_r1_3"]) and np.isfinite(out["nat_r6_12"]) and out["nat_r1_3"] > out["nat_r6_12"])
    out["tier2_profile_pass"] = bool(out["tier2_decline"] and not out["tier2_core_fail"] and not out["tier2_wing_fail"])
    if do_stamp_pid:
        ex = np.where(usable, exs, np.nan)
        h, wd = ex.shape
        h4, w4 = (h // 8) * 8, (wd // 8) * 8
        b = np.nanmean(ex[:h4, :w4].reshape(h4 // 8, 8, w4 // 8, 8), axis=(1, 3))
        lo, hi = np.nanpercentile(b, [2, 99.5]) if np.isfinite(b).sum() > 100 else (-10, 100)
        im = np.clip(np.sqrt(np.clip(b - lo, 0, None)) / np.sqrt(max(hi - lo, 1e-9)) * 255, 0, 255)
        img = Image.fromarray(np.nan_to_num(im).astype(np.uint8)).convert("RGB")
        d = ImageDraw.Draw(img); hh, ww = img.size
        d.line([(ww // 2 - 6, hh // 2), (ww // 2 + 6, hh // 2)], fill=(255, 0, 0), width=2)
        d.line([(ww // 2, hh // 2 - 6), (ww // 2, hh // 2 + 6)], fill=(255, 0, 0), width=2)
        d.text((4, 4), f"{do_stamp_pid} SN={sn:.1f}", fill=(255, 255, 0))
        img.save(f"{OUT}/stamps/{do_stamp_pid}.png")
        out["stamp"] = f"stamps/{do_stamp_pid}.png"
    return out

def second_excess(data, w, ra, dec):
    """Smoothed (sigma=3 arcsec) MAD-sigma excess at position, on the
    1.1-arcsec-binned second-exposure crop (20x20 native bins)."""
    ny, nx = data.shape
    yy, xx = w.world_to_array_index(SkyCoord(float(ra) * u.deg, float(dec) * u.deg))
    cx, cy = int(round(float(xx))), int(round(float(yy)))
    half = int(30.0 / PS)
    y0, y1 = max(cy - half, 0), min(cy + half, ny)
    x0, x1 = max(cx - half, 0), min(cx + half, nx)
    # align crop origin to 20-pixel grid relative to centre for clean binning
    oy = cy - int(round((cy - y0) / 20)) * 20; ox = cx - int(round((cx - x0) / 20)) * 20
    crop = data[oy:y1, ox:x1]
    h, wd = (crop.shape[0] // 20) * 20, (crop.shape[1] // 20) * 20
    if h < 200 or wd < 200:
        return np.nan
    c = crop[:h, :wd]
    usable_pix = np.isfinite(c) & (c <= 50.0)
    ssum = np.where(usable_pix, c, 0.0).reshape(h // 20, 20, wd // 20, 20).sum(axis=(1, 3))
    cnt = usable_pix.reshape(h // 20, 20, wd // 20, 20).sum(axis=(1, 3))
    with np.errstate(invalid="ignore", divide="ignore"):
        sb = np.where(cnt > 0, ssum / np.maximum(cnt, 1), np.nan) * SB_FACTOR
    wb = (cnt > 0).astype(float)
    yy2, xx2 = np.mgrid[0:sb.shape[0], 0:sb.shape[1]]
    # centre bin: centre pixel (cx,cy) in crop coords
    ccx = int(round((cx - ox) / 20)); ccy = int(round((cy - oy) / 20))
    rr = np.hypot(xx2 - ccx, yy2 - ccy) * BIN_AS
    ann = (wb > 0) & (rr >= 18) & (rr < 30)
    bg = float(np.median(sb[ann])) if ann.sum() > 20 else 0.0
    resid = np.where(wb > 0, sb - bg, 0.0)
    sp = 3.0 / BIN_AS
    den = ndimage.gaussian_filter(wb, sp, mode="constant")
    num = ndimage.gaussian_filter(resid * wb, sp, mode="constant")
    sm = np.where(den > 0.05, num / np.maximum(den, 1e-12), 0.0)
    edge = np.zeros_like(wb, bool); edge[:3, :] = edge[-3:, :] = True; edge[:, :3] = edge[:, -3:] = True
    vals = sm[(wb > 0) & (~edge)]
    if vals.size < 100:
        return np.nan
    med = np.median(vals); mad = np.median(np.abs(vals - med))
    sig = 1.4826 * mad
    if not (sig > 0):
        return np.nan
    return float(sm[ccy, ccx] / sig)

rows = []
for cell, grp in fin.groupby("cell", sort=True):
    if loadgate() >= 40:
        print("LOAD >=40 stop before cell", cell, flush=True); break
    grp = grp.reset_index(drop=True)
    key0 = grp.key.iloc[0]
    print(f"cell {cell} nfinalists={len(grp)} key={key0.split('/')[-1]}", flush=True)
    try:
        data, w = fetch_load(key0)
    except Exception as e:
        import traceback; traceback.print_exc()
        for _, r in grp.iterrows():
            rows.append(dict(pid=r.pid, tier2_profile_pass=False, tier2_pass=False, tier2_error=repr(e)[:200]))
        continue
    # second token for this cell
    second_key = None; nkeys = 0
    try:
        out = subprocess.run(["grep", "-m", "40", f"{cell}_f146_coadd.asdf", "data/index/keys.tsv"],
                             capture_output=True, text=True, timeout=180).stdout
        ks = []
        for line in out.splitlines():
            k = line.split("\t")[0].strip()
            if "_coadd.asdf" in k and k != key0:
                ks.append(k)
        nkeys = len(ks)
        if ks:
            second_key = ks[0]
    except Exception as e:
        print(" grep fail", e, flush=True)
    data2 = w2 = None
    if second_key:
        try:
            data2, w2 = fetch_load(second_key)
        except Exception as e:
            print(" second fetch fail", repr(e), flush=True)
            data2 = None
    for _, r in grp.iterrows():
        rec = dict(pid=r.pid, cell=cell, visit=r.visit, key=r.key, ra=r.ra, dec=r.dec,
                   second_keys_found=int(nkeys), second_key=second_key or "")
        try:
            rec.update(measure_one(data, w, r.ra, r.dec, r.nearest_sep, do_stamp_pid=r.pid, sn=r.sn_dedup))
        except Exception as e:
            rec["tier2_profile_pass"] = False; rec["tier2_error"] = repr(e)[:200]
        if data2 is not None:
            try:
                ex = second_excess(data2, w2, r.ra, r.dec)
                rec["second_excess_sigma3"] = ex
                rec["second_pass"] = bool(np.isfinite(ex) and ex >= 2.5)
            except Exception as e:
                rec["second_pass"] = False; rec["second_error"] = repr(e)[:200]
        else:
            rec["second_pass"] = False
            rec["second_note"] = "no other visit token" if second_key is None else "second fetch failed"
        rec["tier2_pass"] = bool(rec.get("tier2_profile_pass") and rec.get("second_pass"))
        rows.append(rec)
    del data
    if data2 is not None:
        del data2
    print(f" cell {cell} done load={loadgate():.1f}", flush=True)
    # checkpoint
    pd.DataFrame(rows).to_csv(f"{OUT}/tier2.csv", index=False)

pd.DataFrame(rows).to_csv(f"{OUT}/tier2.csv", index=False)
print("tier2 done", len(rows), "profile_pass", sum(1 for x in rows if x.get("tier2_profile_pass")),
      "second_pass", sum(1 for x in rows if x.get("second_pass")), "pass", sum(1 for x in rows if x.get("tier2_pass")))
