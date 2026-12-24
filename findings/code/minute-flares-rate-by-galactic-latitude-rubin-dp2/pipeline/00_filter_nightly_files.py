"""Filter the nightly dp2_diasource files for the short-flash search.
Usage: python3 -I flash_filter.py IN_DIR OUT_DIR [--ids IDS.npy]   needs: pyarrow, numpy
Pass 1 (no --ids), for each night:
  OUT_DIR/good_NIGHT.parquet   positive, not dipole, not a known solar system object, reliability >= 0.3
  OUT_DIR/expo_NIGHT.parquet   one row per visit+detector: counts, centre, typical flux error (coverage and depth)
  OUT_DIR/ctx_NIGHT.parquet    every row, no quality cut, in and around objects with 2+ good rows > 20 s apart (all within 5 arcsec)
  OUT_DIR/obj_NIGHT.parquet    every diaObjectId seen that night, with row count and highest abs(snr) (history of each spot)
Pass 2, optional (--ids, sorted int64 array of diaObjectId): OUT_DIR/all_NIGHT.parquet = every row, no quality cut, of those objects.
Finished nights are skipped, so it can be restarted."""
import sys, os, glob, time, shutil
import numpy as np, pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
a = sys.argv[1:]; ids = None
if '--ids' in a:
    k = a.index('--ids'); ids = np.load(a[k+1]); del a[k:k+2]
src, out = a; os.makedirs(out, exist_ok=True)
KEEP = ['diaSourceId','visit','detector','band','midpointMjdTai','ra','dec','raErr','decErr','snr','psfFlux',
        'psfFluxErr','reliability','isDipole','trailLength','ssObjectId','diaObjectId','psfMag']
F32 = {'snr','trailLength','psfMag'}
CELL = 5/3600.

def cell(ra, de):
    j = np.floor((de+90)/CELL).astype(np.int64)
    c = np.cos(np.radians((j+0.5)*CELL-90))
    last = np.maximum(np.floor(360*c/CELL)-1, 0)   # the narrow leftover cell before RA 360 joins its neighbour
    return j*400_000 + np.minimum(np.floor(np.mod(ra, 360)*c/CELL), last).astype(np.int64)

def isin(x, ref):
    if len(ref) == 0: return np.zeros(len(x), bool)
    return ref[np.minimum(np.searchsorted(ref, x), len(ref)-1)] == x

def oid(t): return pc.fill_null(t['diaObjectId'], 0).to_numpy()

def batches(f):
    # streamed column reads: a night can be one huge row group
    for b in pq.ParquetFile(f, buffer_size=1 << 20, pre_buffer=False).iter_batches(batch_size=500_000, columns=KEEP, use_threads=False):
        yield pa.Table.from_batches([b])

NB = 16   # per-object rows are spilled to NB small files on disk, so memory does not grow with the night
ROW = np.dtype([('o', '<i8'), ('s', '<u2')])

def spill(tmp, o, snr):
    x = np.empty(len(o), ROW); x['o'] = o; x['s'] = np.minimum(snr, 65535)
    b = o % NB
    for i in range(NB):
        with open(os.path.join(tmp, str(i)), 'ab') as h: x[b == i].tofile(h)

def write_obj(tmp, path):
    sch = pa.schema([('diaObjectId', pa.int64()), ('n', pa.uint16()), ('maxsnr', pa.uint16())])
    with pq.ParquetWriter(path, sch, compression='zstd', use_dictionary=False, column_encoding={'diaObjectId': 'DELTA_BINARY_PACKED'}) as w:
        for i in range(NB):
            q = os.path.join(tmp, str(i))
            if not os.path.exists(q) or not os.path.getsize(q): continue
            x = np.fromfile(q, ROW); x = x[np.argsort(x['o'], kind='stable')]
            st = np.flatnonzero(np.r_[True, x['o'][1:] != x['o'][:-1]])
            w.write_table(pa.table({'diaObjectId': x['o'][st], 'n': np.minimum(np.diff(np.r_[st, len(x)]), 65535).astype('u2'),
                                    'maxsnr': np.maximum.reduceat(x['s'], st)}, schema=sch))

def context(night, good, f, tmp):
    """obj_ and ctx_ files, made after the good rows of the night are known."""
    write_obj(tmp, os.path.join(out, f'obj_{night}.parquet')); shutil.rmtree(tmp)
    g = pq.read_table(good, columns=['diaObjectId','midpointMjdTai','ra','dec'])
    go, gm = oid(g), g['midpointMjdTai'].to_numpy()
    i = np.lexsort((gm, go)); go, gm, ra, de = go[i], gm[i], g['ra'].to_numpy()[i], g['dec'].to_numpy()[i]
    cells = np.zeros(0, np.int64)
    if len(go):
        st = np.flatnonzero(np.r_[True, go[1:] != go[:-1]]); en = np.r_[st[1:], len(go)]
        hit = (gm[en-1]-gm[st] > 20/86400) & (go[st] != 0)
        ra, de = ra[st[hit]], de[st[hit]]; k = np.cos(np.radians(de))
        cells = np.unique(np.concatenate([cell(ra+dx*CELL/k, de+dy*CELL) for dx in (-1,-.5,0,.5,1) for dy in (-1,-.5,0,.5,1)]))
    w = None; path = os.path.join(out, f'ctx_{night}.parquet')
    for t in batches(f):
        x = slim(t.filter(pa.array(isin(cell(t['ra'].to_numpy(), t['dec'].to_numpy()), cells))))
        if w is None: w = pq.ParquetWriter(path, x.schema, compression='zstd')
        if len(x): w.write_table(x)
    if w: w.close()


def slim(t):
    return pa.table({c: (t[c].cast(pa.float32()) if c in F32 else t[c].cast(pa.string()) if c == 'band' else t[c]) for c in KEEP})

def num(t, c, fill):
    return t[c].combine_chunks().cast(pa.float64()).fill_null(fill).to_numpy(zero_copy_only=False)

for f in sorted(glob.glob(os.path.join(src, 'dp2_diasource_*.parquet'))):
    night = os.path.basename(f)[14:22]; tag = 'good' if ids is None else 'all'
    done = os.path.join(out, f'{tag}_{night}.parquet')
    if os.path.exists(done): continue
    t0 = time.time(); w = None; ex = []; n = k = 0; tmp = os.path.join(out, f'tmp_{night}')
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    for t in batches(f):
        n += len(t)
        if ids is None:
            flux, rel, snr, ferr = (num(t, c, np.nan) for c in ('psfFlux','reliability','snr','psfFluxErr'))
            dip = t['isDipole'].combine_chunks().fill_null(True).to_numpy(zero_copy_only=False).astype(bool)
            sso = pc.fill_null(t['ssObjectId'], 0).to_numpy() != 0
            m = (flux > 0) & (rel >= 0.3) & ~dip & ~sso
            spill(tmp, oid(t), np.abs(np.nan_to_num(snr)))
            # coverage table, built from every row
            key = t['visit'].to_numpy()*1000 + t['detector'].to_numpy()
            u, i0, inv = np.unique(key, return_index=True, return_inverse=True)
            S = lambda x: np.bincount(inv, weights=x, minlength=len(u))
            ra, de = np.radians(t['ra'].to_numpy()), np.radians(t['dec'].to_numpy())
            q = (~dip & (np.abs(snr) < 10) & (ferr > 0)).astype(float)
            ex.append(pa.table({'key': u, 'mjd': t['midpointMjdTai'].to_numpy()[i0],
                'band': t['band'].cast(pa.string()).take(pa.array(i0)), 'n': S(np.ones(len(inv))), 'n_good': S(m.astype(float)),
                'n_sso': S(sso.astype(float)), 'n_hirel': S((rel >= 0.3).astype(float)),
                'x': S(np.cos(de)*np.cos(ra)), 'y': S(np.cos(de)*np.sin(ra)), 'z': S(np.sin(de)),
                'nq': S(q), 'lnerr': S(q*np.log(np.where(ferr > 0, ferr, 1)))}))
        else:
            m = isin(oid(t), ids)
        s = slim(t.filter(pa.array(m))); k += len(s)
        if w is None: w = pq.ParquetWriter(done+'.part', s.schema, compression='zstd')
        if len(s): w.write_table(s)
    if ex:
        e = pa.concat_tables(ex).group_by('key', use_threads=False).aggregate(
            [('mjd','min'),('band','first')]+[(c,'sum') for c in ('n','n_good','n_sso','n_hirel','x','y','z','nq','lnerr')])
        pq.write_table(e, os.path.join(out, f'expo_{night}.parquet'), compression='zstd')
    if w:
        w.close()
        if ids is None: context(night, done+'.part', f, tmp)
        os.replace(done+'.part', done)
    shutil.rmtree(tmp, ignore_errors=True)
    print(night, 'rows', n, 'kept', k, f'{time.time()-t0:.0f}s', flush=True)
