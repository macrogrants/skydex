"""Field C step 6: Roman side. Per exposure: per-detector tie to Gaia stars moved to the exposure epoch (second-order
polynomial in pixel coordinates), nearest Roman source within 1.0" of every first-epoch object, neighbour statistics,
orphan lists for the fast channel, and injections (first-epoch position displaced, matching redone) - rules A11.
usage: 43_kepler_roman.py <part> <nparts>
out: work/pm/kepler1087/match/{m,po,ro,inj,ctl,det}_<part>.parquet"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import glob, csv, pyarrow.parquet as pq
from scipy.spatial import cKDTree
from astropy.time import Time
part, npart = int(sys.argv[1]), int(sys.argv[2])
OUT = W + "/" + os.environ.get("PM_FIELD", "kepler1087"); os.makedirs(OUT + "/match", exist_ok=True)
files = sorted((glob.glob(ROOT + "/work/transients2/cat/1087/r*_f146.parquet") if os.environ.get("PM_FIELD", "") != "kepler_test" else []) + glob.glob(OUT + "/roman/r*_f146.parquet"), key=os.path.basename)
P = pd.read_parquet(OUT + "/first.parquet", columns=["raMean", "decMean", "epoch", "gidx"]); pra, pdec, pep, pg = P.raMean.values, P.decMean.values, P.epoch.values, P.gidx.values
G = pd.read_parquet(OUT + "/gaia_all.parquet", columns=["ra", "dec", "pmra", "pmdec", "tie", "phot_g_mean_mag"]); gra, gdec = G.ra.values, G.dec.values
R_M, EDGE, NX = 1.0, 15, 4088
def rnd(idx, k, c): return np.modf(np.abs(np.sin(idx * 12.9898 + k * 78.233 + c) * 43758.5453))[0]
def design(x, y):
    u, v = (x - 2044.) / 2044., (y - 2044.) / 2044.; return np.c_[np.ones(len(u)), u, v, u * u, u * v, v * v]
M, PO, RO, INJ, DET, CT = [], [], [], [], [], []
for ie, f in enumerate(files):
    if ie % npart != part: continue
    exp = os.path.basename(f)[:-len("_f146.parquet")]
    foot = list(csv.reader(open(f.replace(".parquet", ".foot.csv")))); tR = Time(foot[0][3]).decimalyear * 0.5 + Time(foot[0][4]).decimalyear * 0.5
    d = pq.read_table(f, columns=["ra_psf", "dec_psf", "x_psf", "y_psf", "psf_flux", "psf_flux_err", "fwhm", "sharpness", "is_extended", "image_flags", "psf_flags", "det"]).to_pandas()
    d = d[np.isfinite(d.ra_psf) & np.isfinite(d.dec_psf) & (d.psf_flux > 0) & (d.psf_flux >= 5 * d.psf_flux_err)].reset_index(drop=True)
    if len(d) < 100: continue
    ra0, dec0 = float(d.ra_psf.median()), float(d.dec_psf.median()); cd0 = np.cos(np.radians(dec0))
    rx, ry = tan_project(d.ra_psf.values, d.dec_psf.values, ra0, dec0); snr = (d.psf_flux / d.psf_flux_err).values; mag = 31.4 - 2.5 * np.log10(d.psf_flux.values)
    det = d.det.values; x, y = d.x_psf.values.astype(float), d.y_psf.values.astype(float)
    box = lambda a, b, pad: (np.abs(b - dec0) < 0.75 + pad) & (np.abs(((a - ra0 + 180) % 360) - 180) * cd0 < 0.75 + pad)
    gi = np.where(box(gra, gdec, 0))[0]; gdt = tR - 2016.0
    gx0, gy0 = tan_project(gra[gi], gdec[gi], ra0, dec0)                                         # Gaia at 2016.0 (seeds)
    tg = gi[G.tie.values[gi]]
    tx, ty = tan_project(gra[tg] + G.pmra.values[tg] * gdt / 3.6e6 / np.cos(np.radians(gdec[tg])), gdec[tg] + G.pmdec.values[tg] * gdt / 3.6e6, ra0, dec0)
    rt = cKDTree(np.c_[rx, ry]); dn, _ = rt.query(np.c_[rx, ry], k=2); rnn = dn[:, 1]
    cx, cy = rx.copy(), ry.copy(); tn = np.zeros(len(d), np.int16); trms = np.full(len(d), np.nan, np.float32); L = {}
    gtree = cKDTree(np.c_[tx, ty])
    for dd in np.unique(det):
        s = np.where(det == dd)[0]; b = s[(snr[s] >= 20) & (rnn[s] > 1.5)]; n = 0; rms = np.nan; deg = 0
        if len(b) >= 10:
            dist, j = gtree.query(np.c_[rx[b], ry[b]], distance_upper_bound=1.0); ok = np.isfinite(dist)
            if ok.sum() >= 10:
                o = (np.median(tx[j[ok]] - rx[b][ok]), np.median(ty[j[ok]] - ry[b][ok]))
                dist, j = gtree.query(np.c_[rx[b] + o[0], ry[b] + o[1]], distance_upper_bound=0.3); ok = np.isfinite(dist); b = b[ok]; j = j[ok]
                ex, ey = tx[j] - rx[b], ty[j] - ry[b]; use = np.ones(len(b), bool)
                for it in range(4):
                    n = int(use.sum()); deg = 2 if n >= 30 else (1 if n >= 10 else 0)
                    if deg == 0: break
                    A = design(x[b], y[b])[:, :6 if deg == 2 else 3]
                    ca = np.linalg.lstsq(A[use], ex[use], rcond=None)[0]; cb = np.linalg.lstsq(A[use], ey[use], rcond=None)[0]
                    r1, r2 = ex - A @ ca, ey - A @ cb; sg = max(1e-4, 0.5 * (mad_sigma(r1[use]) + mad_sigma(r2[use]))); use = np.hypot(r1, r2) < 3 * 1.5 * sg
                if deg:
                    As = design(x[s], y[s])[:, :len(ca)]; cx[s] = rx[s] + As @ ca; cy[s] = ry[s] + As @ cb; rms = sg * 1000.; n = int(use.sum())
        if not deg: n = 0
        tn[s] = n; trms[s] = rms
        # linear sky -> pixel map of this detector, for the on-detector test of first-epoch objects
        A = np.c_[np.ones(len(s)), rx[s], ry[s]]; L[dd] = (np.linalg.lstsq(A, x[s], rcond=None)[0], np.linalg.lstsq(A, y[s], rcond=None)[0])
        DET.append((ie, exp, int(dd), tR, len(s), n, deg, rms))
    rt = cKDTree(np.c_[cx, cy]); cra, cdec = tan_deproject(cx, cy, ra0, dec0)
    # first-epoch seeds
    pi = np.where(box(pra, pdec, 0))[0]; sx, sy = tan_project(pra[pi], pdec[pi], ra0, dec0)
    ondet = np.zeros(len(pi), np.int8)
    for dd, (a, b) in L.items():
        xx = a[0] + a[1] * sx + a[2] * sy; yy = b[0] + b[1] * sx + b[2] * sy; ondet[(xx > EDGE) & (xx < NX - EDGE) & (yy > EDGE) & (yy < NX - EDGE)] = dd
    def match(qx, qy):
        dist, j = rt.query(np.c_[qx, qy], distance_upper_bound=R_M); ok = np.isfinite(dist); j = np.where(ok, j, 0)
        fr = np.zeros(len(qx), np.float32)
        for a, lst in zip(np.where(ok)[0], rt.query_ball_point(np.c_[cx[j[ok]], cy[j[ok]]], 2.5)):
            if len(lst) > 1: fl = d.psf_flux.values[lst]; fr[a] = np.sort(fl)[-2] / fl.max() if j[a] == lst[int(np.argmax(fl))] else 9.0
        return ok, j, fr
    def rows(ok, j, fr, idx):
        j = j[ok]; return dict(idx=idx[ok].astype(np.int32), ie=np.full(ok.sum(), ie, np.int16), det=det[j].astype(np.int8), rra=cra[j], rdec=cdec[j], mag=mag[j].astype(np.float32),
                               snr=snr[j].astype(np.float32), fwhm=d.fwhm.values[j], sharp=d.sharpness.values[j], ext=d.is_extended.values[j], iflag=d.image_flags.values[j], pflag=d.psf_flags.values[j],
                               x=x[j].astype(np.float32), y=y[j].astype(np.float32), rnn=rnn[j].astype(np.float32), fr25=fr[ok], tn=tn[j], trms=trms[j], tR=np.full(ok.sum(), tR))
    ok, j, fr = match(sx, sy); M.append(pd.DataFrame(rows(ok, j, fr, pi)))
    CT.append(pd.DataFrame(rows(*match(sx, sy + 30.0), pi)))       # chance-match control: every first-epoch position displaced 30" north
    po = (~ok) & (ondet > 0); PO.append(pd.DataFrame(dict(idx=pi[po].astype(np.int32), ie=np.int16(ie), det=ondet[po])))
    # Roman orphans: bright, no first-epoch object (PS1 or Gaia at 2016.0) within 1.0"
    seeds = cKDTree(np.r_[np.c_[sx, sy], np.c_[gx0, gy0]]); br = np.where((mag < 21.5) & (snr >= 20))[0]
    ds, _ = seeds.query(np.c_[cx[br], cy[br]]); ro = br[ds > R_M]
    RO.append(pd.DataFrame(dict(ie=np.int16(ie), det=det[ro].astype(np.int8), rra=cra[ro], rdec=cdec[ro], mag=mag[ro].astype(np.float32), snr=snr[ro].astype(np.float32), fwhm=d.fwhm.values[ro],
                                sharp=d.sharpness.values[ro], ext=d.is_extended.values[ro], x=x[ro].astype(np.float32), y=y[ro].astype(np.float32), rnn=rnn[ro].astype(np.float32), tn=tn[ro], tR=tR)))
    # injections: 2% of seeds, 4 draws each
    q = np.where((pi % 50 == 7) & ok)[0]; pot = cKDTree(np.c_[sx[po], sy[po]]) if po.any() else None; rot = cKDTree(np.c_[cx[ro], cy[ro]]) if len(ro) else None
    for k in range(4):
        mu = 3.0 * 100.0 ** rnd(pi[q], k, 0.1); th = 2 * np.pi * rnd(pi[q], k, 0.7); sh = mu * (tR - pep[pi[q]]) / 1000.
        qx, qy = sx[q] - sh * np.sin(th), sy[q] - sh * np.cos(th); ok2, j2, fr2 = match(qx, qy)
        r = rows(np.ones(len(q), bool), np.where(ok2, j2, j[q]), fr2, pi[q]); r.update(k=np.int8(k), mu=mu.astype(np.float32), th=th.astype(np.float32), matched=ok2, same=ok2 & (j2 == j[q]))
        # fast-channel bookkeeping for the true counterpart j[q]: other seeds within 1.0" of it, other orphans within 4.5"
        dsd, jsd = seeds.query(np.c_[cx[j[q]], cy[j[q]]], k=3); own = np.r_[pi, -gi - 1][jsd]
        mine = (own == pi[q][:, None]) | ((own < 0) & ((-own - 1) == pg[pi[q]][:, None]))
        r["nseed1"] = ((dsd < R_M) & ~mine).sum(1).astype(np.int8)
        r["cr"] = np.array([len(l) for l in rot.query_ball_point(np.c_[qx, qy], 4.5)], np.int16) if rot is not None else np.int16(0)
        r["cp"] = np.array([len(l) for l in pot.query_ball_point(np.c_[cx[j[q]], cy[j[q]]], 4.5)], np.int16) if pot is not None else np.int16(0)
        r["tmag"] = mag[j[q]].astype(np.float32); r["tsnr"] = snr[j[q]].astype(np.float32); r["tra"] = cra[j[q]]; r["tdec"] = cdec[j[q]]
        INJ.append(pd.DataFrame(r))
    if len(M) % 20 == 0: print(part, ie, len(files), flush=True)
for nm, lst in (("m", M), ("po", PO), ("ro", RO), ("inj", INJ), ("ctl", CT)):
    pd.concat(lst, ignore_index=True).to_parquet("%s/match/%s_%02d.parquet" % (OUT, nm, part), compression="zstd")
pd.DataFrame(DET, columns=["ie", "exp", "det", "tR", "nsrc", "tie_n", "tie_deg", "tie_rms_mas"]).to_parquet("%s/match/det_%02d.parquet" % (OUT, part))
print("done", part)
