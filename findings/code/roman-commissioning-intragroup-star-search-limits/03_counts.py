import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
try:
    import pyarrow as pa; pa.set_cpu_count(1); pa.set_io_thread_count(1)
except Exception:
    pass
sys.path.insert(0, "code/muse_intragroupstars")
from igs_lib import tangent_arcsec

STEP = 4.0
TIERS = ["all", "blue", "mid", "red"]

def geom(is_abell):
    if is_abell:
        bins = [(0,30),(30,60),(60,100),(100,150),(150,210),(210,280),(280,360),(360,450)]
        ap = (60.0, 360.0); ann = (550.0, 700.0); doff = 560.0; rgrid = 1250.0
    else:
        bins = [(0,15),(15,30),(30,50),(50,75),(75,105),(105,140),(140,180),(180,230),(230,290)]
        ap = (30.0, 180.0); ann = (320.0, 450.0); doff = 360.0; rgrid = 850.0
    return bins, ap, ann, doff, rgrid

class ProgData:
    def __init__(self, prog):
        self.prog = prog
        P = pd.read_parquet(f"work/muse_intragroupstars/sample/point_{prog}.parquet")
        self.P = P
        self.E = pd.read_parquet(f"work/muse_intragroupstars/sample/extended_{prog}.parquet")
        self.M = pd.read_parquet(f"work/muse_intragroupstars/sample/mergedpos_{prog}.parquet")
        self.tiermask = {t: np.ones(len(P), bool) for t in TIERS}
        for t in ("blue", "mid", "red"):
            self.tiermask[t] = (P.tier.values == t)

class Ctx:
    """Tangent-plane subset + grid around one cluster centre."""
    def __init__(self, pd_, ra0, dec0, is_abell):
        self.bins, self.ap, self.ann, self.doff, self.rgrid = geom(is_abell)
        self.ra0, self.dec0, self.is_abell = ra0, dec0, is_abell
        self.pd = pd_
        def subset(df):
            x, y = tangent_arcsec(df.ra.values, df.dec.values, ra0, dec0)
            m = np.hypot(x, y) <= self.rgrid + 60
            return x[m], y[m], np.where(m)[0]
        self.px, self.py, self.pidx = subset(pd_.P)
        self.ex, self.ey, _ = subset(pd_.E)
        er = pd_.E.rmask.values
        _, _, eidx = subset(pd_.E)
        self.ermask = er[eidx]
        mx, my, _ = subset(pd_.M)
        # grid
        ax = np.arange(-self.rgrid, self.rgrid + 1e-9, STEP)
        gx, gy = np.meshgrid(ax, ax)
        gx = gx.ravel(); gy = gy.ravel()
        keep = np.hypot(gx, gy) <= self.rgrid
        self.gx, self.gy = gx[keep], gy[keep]
        mtree = cKDTree(np.column_stack([mx, my]))
        d, _ = mtree.query(np.column_stack([self.gx, self.gy]), k=1)
        covered = d <= 20.0
        masked = np.zeros(len(self.gx), bool)
        if len(self.ex):
            etree = cKDTree(np.column_stack([self.ex, self.ey]))
            balls = etree.query_ball_point(np.column_stack([self.gx, self.gy]), r=12.0)
            exa, eya = self.ex, self.ey
            for i, b in enumerate(balls):
                if b:
                    dd = np.hypot(exa[b] - self.gx[i], eya[b] - self.gy[i])
                    if np.any(dd <= self.ermask[b]):
                        masked[i] = True
        self.usable = covered & ~masked
        self.covered = covered
        self.masked_grid = masked
        # nearest extended to centre
        self.d_ext_nearest = float(np.min(np.hypot(self.ex, self.ey))) if len(self.ex) else np.nan

    def region_grid(self, cx, cy, rlo, rhi):
        r = np.hypot(self.gx - cx, self.gy - cy)
        inr = (r >= rlo) & (r < rhi) if rlo > 0 else (r < rhi)
        geom_area = np.pi * (rhi**2 - rlo**2)
        usable_area = float(self.usable[inr].sum() * STEP**2)
        return usable_area, usable_area / geom_area if geom_area > 0 else np.nan

    def centre_stats(self, cx, cy, tier):
        """Return dict with annulus density, aperture counts/excess, per-bin counts/excess."""
        pd_ = self.pd
        tm = pd_.tiermask[tier][self.pidx]
        dx = self.px - cx; dy = self.py - cy
        r = np.hypot(dx, dy)
        sel = tm
        ann_lo, ann_hi = self.ann
        n_ann = int((sel & (r >= ann_lo) & (r < ann_hi)).sum())
        a_ann, cov_ann = self.region_grid(cx, cy, ann_lo, ann_hi)
        rho = n_ann / a_ann if a_ann > 0 else np.nan
        ap_lo, ap_hi = self.ap
        n_ap = int((sel & (r >= ap_lo) & (r < ap_hi)).sum())
        a_ap, cov_ap = self.region_grid(cx, cy, ap_lo, ap_hi)
        E = n_ap - rho * a_ap if np.isfinite(rho) else np.nan
        valid = bool(cov_ap >= 0.5 and cov_ann >= 0.5 and a_ann > 0 and np.isfinite(E))
        bins_out = []
        for (lo, hi) in self.bins:
            nn = int((sel & (r >= lo) & (r < hi)).sum()) if lo > 0 else int((sel & (r < hi)).sum())
            aa, cc = self.region_grid(cx, cy, lo, hi)
            ee = nn - rho * aa if np.isfinite(rho) else np.nan
            bins_out.append(dict(lo=lo, hi=hi, n=nn, area=a_ap if False else aa, cov=cc, excess=ee))
        # quadrants of aperture
        quads = []
        if ap_lo > 0:
            inq = sel & (r >= ap_lo) & (r < ap_hi)
        else:
            inq = sel & (r < ap_hi)
        theta = (np.degrees(np.arctan2(dx, dy)) + 360.0) % 360.0
        for q in range(4):
            qq = int((inq & (theta >= q * 90) & (theta < (q + 1) * 90)).sum())
            # usable area in quadrant: grid-based
            gr = np.hypot(self.gx - cx, self.gy - cy)
            gth = (np.degrees(np.arctan2(self.gx - cx, self.gy - cy)) + 360.0) % 360.0
            gin = (gr >= ap_lo) & (gr < ap_hi) & (gth >= q * 90) & (gth < (q + 1) * 90)
            qa = float(self.usable[gin].sum() * STEP**2)
            qgeom = np.pi * (ap_hi**2 - ap_lo**2) / 4.0
            qe = qq - rho * qa if np.isfinite(rho) else np.nan
            quads.append(dict(q=q, n=qq, area=qa, cov=qa / qgeom if qgeom else np.nan, excess=qe))
        pois = np.sqrt(max(n_ap, 0) + (n_ann * (a_ap / a_ann) ** 2 if a_ann > 0 else np.nan)) if a_ann > 0 else np.nan
        return dict(n_ap=n_ap, a_ap=a_ap, cov_ap=cov_ap, n_ann=n_ann, a_ann=a_ann, cov_ann=cov_ann,
                    rho=rho, E=E, valid=valid, bins=bins_out, quads=quads, pois_sigma=pois)

def offset_centres(ctx):
    out = []
    for k in range(8):
        th = np.radians(45.0 * k)  # PA east of north
        out.append((ctx.doff * np.sin(th), ctx.doff * np.cos(th)))
    return out

def analyse_cluster(pd_, crow):
    is_abell = bool(crow.is_abell) if isinstance(crow.is_abell, bool) else str(crow.is_abell).lower() in ("true", "1")
    ctx = Ctx(pd_, float(crow.ra), float(crow.dec), is_abell)
    offs = offset_centres(ctx)
    rows, binrows = [], []
    for tier in TIERS:
        real = ctx.centre_stats(0.0, 0.0, tier)
        off_stats = [ctx.centre_stats(cx, cy, tier) for (cx, cy) in offs]
        valid_off = [o for o in off_stats if o["valid"]]
        nvoff = len(valid_off)
        Es = np.array([o["E"] for o in valid_off], float) if nvoff else np.array([])
        sig = float(np.std(Es, ddof=1)) if nvoff >= 2 else np.nan
        E_real = real["E"]
        z = E_real / sig if sig and np.isfinite(sig) and sig > 0 else np.nan
        # criterion 2
        n_inner2 = 0
        for bi, b in enumerate(real["bins"]):
            if b["hi"] <= (360 if is_abell else 180) and b["cov"] >= 0.5:
                bEs = np.array([o["bins"][bi]["excess"] for o in valid_off], float) if nvoff else np.array([])
                bsig = float(np.std(bEs, ddof=1)) if nvoff >= 2 else np.nan
                if np.isfinite(bsig) and bsig > 0 and b["excess"] > 2 * bsig:
                    n_inner2 += 1
        # criterion 3
        vq = [q for q in real["quads"] if q["cov"] >= 0.5]
        nq_pos = int(sum(1 for q in vq if q["excess"] > 0))
        c3 = bool(len(vq) >= 3 and nq_pos >= 3)
        c1 = bool(real["valid"] and nvoff >= 4 and np.isfinite(sig) and sig > 0 and E_real > 3 * sig)
        c2 = bool(n_inner2 >= 2)
        c4 = bool(nvoff >= 4 and np.isfinite(sig) and sig > 0 and np.isfinite(E_real) and
                  (E_real - float(np.mean(Es))) > 2 * sig)
        passed = bool(c1 and c2 and c3 and c4)
        fexc = E_real / real["n_ap"] if real["n_ap"] > 0 else np.nan
        E95 = (max(E_real, 0.0) + 1.64 * sig) if np.isfinite(sig) else np.nan
        f95 = E95 / real["n_ap"] if real["n_ap"] > 0 and np.isfinite(E95) else np.nan
        rows.append(dict(prog=pd_.prog, name=crow.name, is_abell=is_abell, tier=tier,
                         ra=float(crow.ra), dec=float(crow.dec),
                         ap_lo=ctx.ap[0], ap_hi=ctx.ap[1],
                         n_ap=real["n_ap"], a_ap=real["a_ap"], cov_ap=real["cov_ap"],
                         n_ann=real["n_ann"], a_ann=real["a_ann"], cov_ann=real["cov_ann"],
                         rho_ann=real["rho"], E_real=E_real, n_valid_off=nvoff,
                         off_mean=float(np.mean(Es)) if nvoff else np.nan,
                         off_sd=sig, off_max=float(np.max(Es)) if nvoff else np.nan,
                         off_Es=";".join(f"{v:.1f}" for v in Es),
                         z_scatter=z, pois_sigma=real["pois_sigma"],
                         z_pois=(E_real / real["pois_sigma"] if real["pois_sigma"] and real["pois_sigma"] > 0 else np.nan),
                         n_inner_2s=n_inner2, c1=c1, c2=c2, c3=c3, c4=c4, PASS=passed,
                         n_quad_pos=nq_pos, n_quad_valid=len(vq),
                         quad_Es=";".join(f"{q['excess']:.1f}" for q in real["quads"]),
                         frac_exc=fexc, E95=E95, f95=f95, real_valid=real["valid"],
                         d_ext_nearest=ctx.d_ext_nearest))
        for bi, b in enumerate(real["bins"]):
            bEs = np.array([o["bins"][bi]["excess"] for o in valid_off], float) if nvoff else np.array([])
            binrows.append(dict(prog=pd_.prog, name=crow.name, tier=tier, bin_lo=b["lo"], bin_hi=b["hi"],
                                n=b["n"], area=b["area"], cov=b["cov"], excess=b["excess"],
                                off_sd=float(np.std(bEs, ddof=1)) if nvoff >= 2 else np.nan,
                                off_mean=float(np.mean(bEs)) if nvoff else np.nan, n_valid_off=nvoff))
    return rows, binrows, ctx

def main():
    C = pd.read_csv("work/muse_intragroupstars/results/centres19.csv")
    allrows, allbins = [], []
    progs = sys.argv[1:] or sorted(C.prog.astype(str).unique())
    for prog in progs:
        sub = C[C.prog.astype(str) == str(prog)]
        if not len(sub):
            continue
        pd_ = ProgData(str(prog))
        print(prog, "point", len(pd_.P), "clusters", len(sub), flush=True)
        for crow in sub.itertuples():
            rows, binrows, _ = analyse_cluster(pd_, crow)
            allrows += rows; allbins += binrows
            print(prog, crow.name, "done", flush=True)
        del pd_
    R = pd.DataFrame(allrows); B = pd.DataFrame(allbins)
    os.makedirs("work/muse_intragroupstars/results", exist_ok=True)
    R.to_csv("work/muse_intragroupstars/results/summary_tiers.csv", index=False)
    B.to_csv("work/muse_intragroupstars/results/profiles_tiers.csv", index=False)
    print(R.groupby("tier").PASS.sum().to_dict())
    print("rows", len(R))

if __name__ == "__main__":
    main()
