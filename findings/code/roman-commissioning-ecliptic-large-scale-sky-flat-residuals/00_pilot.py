"""Pilot mechanics check: new clipped()/float32 block_grid vs the original
muse_skyflat implementations on ONE frame. PASS iff grids identical
(primary) to within median|dG|/a < 1e-9 and corr > 0.999999. No group
statistic computed. Also reports per-frame seconds."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, io, time
sys.path.insert(0, "code/muse_eclipticskyflat")
import numpy as np, pandas as pd, requests, pyarrow.parquet as pq
import l3io
import importlib.util
spec = importlib.util.spec_from_file_location("m02", "code/muse_eclipticskyflat/02_measure.py")
m02 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m02)
SB = m02.SB


def clipped_old(data, usable0):
    usable = usable0.copy()
    for _ in range(2):
        if int(usable.sum()) == 0:
            break
        vals = data[usable]
        med = float(np.median(vals)); mad = float(np.median(np.abs(vals - med)))
        sig = 1.4826 * mad
        if sig <= 0 or not np.isfinite(sig):
            break
        new = usable & (data >= med - 5 * sig) & (data <= med + 5 * sig)
        if int(new.sum()) == int(usable.sum()):
            usable = new; break
        usable = new
    return usable


def main():
    man = pd.read_csv("work/muse_eclipticskyflat/sample.csv", dtype={"exp": str})
    r0 = man.iloc[0]
    prog, exp, filt, det = int(r0.prog), str(r0.exp), str(r0.filt), "wfi01"
    fl = filt.lower()
    key = f"roman/public/{prog}/L2/{exp}_{det}_{fl}_cal.asdf"
    hdr = l3io.header(key)
    data = l3io.read_array(key, "data", hdr=hdr).astype(np.float32)
    dq = l3io.read_array(key, "dq", hdr=hdr)
    try:
        dq2 = l3io.read_array(key, "dq2", hdr=hdr)
    except Exception:
        dq2 = np.zeros_like(dq)
    resp = requests.get("https://stpubdata.s3.amazonaws.com/" + f"roman/public/{prog}/L4/{exp}_{det}_{fl}_cat.parquet", timeout=180)
    resp.raise_for_status()
    cat = pq.read_table(io.BytesIO(resp.content))
    base = np.isfinite(data) & (dq == 0) & (dq2 == 0)
    cmask = m02.catalogue_mask(data.shape, cat, bright=False)
    u_old = clipped_old(data, base & (~cmask))
    G_old, _ = m02.block_grid(data.astype(np.float64), u_old)
    G_old = G_old * SB
    r = dict(prog=prog, filt=filt, texp_class=str(r0.texp_class), unit_id=str(r0.unit_id),
             unit_type=str(r0.unit_type), epoch_count=int(r0.epoch_count), date=str(r0.date),
             exp=exp, start=str(r0.start), mjd_mid=float(r0.mjd_mid), exptime=float(r0.exptime),
             roll_ref=float(r0.roll_ref), dither=str(r0.dither), det=det)
    t0 = time.time(); row = m02.measure_one(r); dt = time.time() - t0
    z = np.load(f"work/muse_eclipticskyflat/grids/{exp}_{det}_{fl}.npz")
    G_new = z["G"]
    m = np.isfinite(G_old) & np.isfinite(G_new)
    a = row["plane_a_njy_as2"]
    corr = float(np.corrcoef(G_old[m], G_new[m])[0, 1]) if m.sum() > 2 else np.nan
    medreldiff = float(np.median(np.abs(G_new[m] - G_old[m])) / abs(a)) if m.sum() else np.nan
    same_mask = bool(np.array_equal(np.isfinite(G_old), np.isfinite(G_new)))
    ok = bool(corr > 0.999999 and medreldiff < 1e-9 and same_mask)
    txt = (f"pilot {prog} {exp} {det} {filt}: measure_one {dt:.1f}s nblocks={row['nblocks']} "
           f"corr_old_vs_new={corr:.9f} median|dG|/a={medreldiff:.3e} same_finite_mask={same_mask} "
           f"verdict={'PASS' if ok else 'FAIL'}\n")
    open("work/muse_eclipticskyflat/pilot_report.txt", "w").write(txt)
    print(txt, end="")


if __name__ == "__main__":
    main()
