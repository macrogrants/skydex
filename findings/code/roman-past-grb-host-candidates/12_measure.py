"""Track B measurement: what the Roman coadds show at the position of each past burst.

Per target (rules R1-R5 of work/grb/trackB_predictions.txt, fixed before any cutout was opened):
  1 every visit-coadd cutout is background-subtracted (sigma-clipped median mesh, 7 arcsec boxes) and the cutouts of
    one filter are averaged with inverse-variance weights (robust pixel rms of each cutout);
  2 a detection image (sum of the filter stacks in units of their rms, divided by sqrt(n)) is segmented
    (2.5 px Gaussian smoothing, 1.5 sigma per pixel over >= 10 px, deblended);
  3 the stack is tied to Gaia DR3 (positions moved to the Roman epoch with the proper motions), unsaturated matches;
  4 sources within r_search of the burst position are listed with offset, half-light radius, Kron and 0.5 arcsec
    aperture magnitudes per filter (errors from the scatter of the same aperture on empty sky), star/galaxy flag from
    the half-light radius relative to the Gaia stars of the same stack, and the chance probability
    P_cc = 1 - exp(-pi r_e^2 sigma(<m)) with sigma(<m) counted in the same stack;
  5 the same search at 500 random positions and at 8 positions 15 arcsec away gives the false-association rate;
  6 forced 0.3 arcsec-radius aperture photometry at the burst position gives the flux or 3 sigma limit per filter.
Inputs : work/grb/cut/<name>/, work/grb/trackB_targets.csv, trackB_positions_all.csv; Gaia DR3 by cone from the CfA VizieR mirror
Outputs: work/grb/meas/<name>/{sources.csv, near.csv, forced.csv, controls.json, summary.json, stack_<filter>.npz, sheet.png}
Run    : sh code/grb/gate.sh .venv/bin/python code/grb/12_measure.py <name> [...]
"""
import os, sys, io, json, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cells import *
warnings.filterwarnings("ignore")
from astropy.stats import sigma_clipped_stats, SigmaClip
from astropy.convolution import convolve, Gaussian2DKernel
from photutils.background import Background2D, MedianBackground
from photutils.segmentation import detect_sources, deblend_sources, SourceCatalog
from photutils.aperture import CircularAperture, aperture_photometry
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

PIX = 0.055; EPOCH = 2026.83
WL = dict(f062=0.62, f087=0.87, f106=1.06, f129=1.29, f146=1.46, f158=1.58, f184=1.84, f213=2.13)
# A_lambda / E(B-V) for R_V = 3.1 (Fitzpatrick 1999 curve at the filter pivot wavelengths; Schlafly & Finkbeiner 2011 scale)
AEBV = dict(f062=2.29, f087=1.41, f106=1.02, f129=0.74, f146=0.60, f158=0.52, f184=0.40, f213=0.31)


def ab(f): return 31.4 - 2.5 * np.log10(f) if f > 0 else np.nan


def gaia(ra, dec, rad_as):
    f = os.path.join(W, "gaia", "%.5f_%.5f_%d.tsv" % (ra, dec, rad_as)); os.makedirs(os.path.dirname(f), exist_ok=True)
    if not os.path.exists(f):
        r = requests.get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", params={"-source": "I/355/gaiadr3", "-c": "%.6f %+.6f" % (ra, dec), "-c.rs": "%d" % rad_as, "-out.max": "9999",
                         "-out": "RA_ICRS,DE_ICRS,pmRA,pmDE,Gmag,RPmag,Plx,RUWE"}, headers={"User-Agent": "astro-research-script/1.0"}, timeout=120)
        open(f, "w").write(r.text)
    L = [l for l in open(f) if l.strip() and not l.startswith("#")]
    if len(L) < 4: return pd.DataFrame(columns=["ra", "dec", "G"])
    g = pd.read_csv(io.StringIO("".join(L[:1] + L[3:])), sep="\t"); g.columns = [c.strip() for c in g.columns]
    for c in g.columns: g[c] = pd.to_numeric(g[c], errors="coerce")
    dt = EPOCH - 2016.0; pmra = g.pmRA.fillna(0); pmde = g.pmDE.fillna(0)
    g["dec"] = g.DE_ICRS + pmde * dt / 3.6e6; g["ra"] = g.RA_ICRS + pmra * dt / 3.6e6 / np.cos(np.radians(g.DE_ICRS)); g["G"] = g.Gmag
    return g


def empty_ap_sigma(img, segmask, r_px, n=1500, seed=1):
    """robust scatter of sums in apertures of radius r_px placed on source-free sky"""
    rng = np.random.default_rng(seed); ny, nx = img.shape; pos = []
    yy, xx = np.mgrid[-int(r_px) - 1:int(r_px) + 2, -int(r_px) - 1:int(r_px) + 2]; m = (xx ** 2 + yy ** 2) <= r_px ** 2; k = int(r_px) + 1; sums = []
    for _ in range(n * 6):
        x = rng.integers(k, nx - k); y = rng.integers(k, ny - k); st = img[y - k:y + k + 1, x - k:x + k + 1]; sm = segmask[y - k:y + k + 1, x - k:x + k + 1]
        if np.isfinite(st[m]).all() and not sm[m].any(): sums.append(st[m].sum())
        if len(sums) >= n: break
    if len(sums) < 50: return np.nan
    s = np.array(sums); return 1.4826 * np.median(np.abs(s - np.median(s)))


def run(name):
    T = pd.read_csv(os.path.join(W, "trackB_targets.csv"), dtype={"grb": str}); t = T[T.grb == name].iloc[0]
    PA = pd.read_csv(os.path.join(W, "trackB_positions_all.csv"), dtype={"grb": str}); PA = PA[PA.grb == name]
    cd = os.path.join(W, "cut", name); od = os.path.join(W, "meas", name); os.makedirs(od, exist_ok=True)
    I = pd.read_csv(os.path.join(cd, "index.csv")); I = I[I.status == "ok"]
    if not len(I): print(name, "no cutouts"); return
    cell = I.cell.value_counts().index[0]; I = I[I.cell == cell]; c0 = I.iloc[0]
    C = dict(x0=c0.x0p, y0=c0.y0p, rac=c0.rac, decc=c0.decc)
    stacks = {}; info = {}; origin = None
    for filt, g in I.groupby("filt"):
        num = None; den = None; texp = 0.0; nv = 0
        for r in g.itertuples():
            z = np.load(os.path.join(cd, r.file)); d = z["data"].astype("f8"); origin = (int(z["x0"]), int(z["y0"]))
            d[d == 0] = np.nan; ok = np.isfinite(d)
            if ok.sum() < 0.05 * d.size: continue
            try:
                bkg = Background2D(d, 128, filter_size=3, sigma_clip=SigmaClip(3.0), bkg_estimator=MedianBackground(), mask=~ok, exclude_percentile=60.0); d = d - bkg.background
            except Exception:
                d = d - np.nanmedian(d)
            _, _, sd = sigma_clipped_stats(d[ok], sigma=3.0, maxiters=5); w = np.where(ok, 1.0 / sd ** 2, 0.0)
            num = np.nan_to_num(d) * w if num is None else num + np.nan_to_num(d) * w; den = w if den is None else den + w; texp += r.exptime_on_position; nv += 1
        if num is None: continue
        with np.errstate(invalid="ignore", divide="ignore"): s = np.where(den > 0, num / den, np.nan)
        _, _, sd = sigma_clipped_stats(s[np.isfinite(s)], sigma=3.0, maxiters=5); stacks[filt] = s; info[filt] = dict(rms_pix=float(sd), exptime_on_position=float(texp), n_visits=nv, mjd=float(np.nanmean(g.mjd_mean)))
    filts = sorted(stacks, key=lambda f: WL[f]); ny, nx = stacks[filts[0]].shape
    det = np.zeros((ny, nx)); nn = np.zeros((ny, nx))
    for f in filts:
        ok = np.isfinite(stacks[f]); det[ok] += stacks[f][ok] / info[f]["rms_pix"]; nn[ok] += 1
    with np.errstate(invalid="ignore", divide="ignore"): det = np.where(nn > 0, det / np.sqrt(nn), np.nan)
    valid = np.isfinite(det); sm = convolve(np.nan_to_num(det), Gaussian2DKernel(2.5 / 2.355), normalize_kernel=True)
    _, _, sds = sigma_clipped_stats(sm[valid], sigma=3.0); segm = detect_sources(sm, 1.5 * sds * 2.2, npixels=10, mask=~valid)      # smoothing lowers the rms; 2.2 keeps about 1.5 sigma per original pixel summed over the kernel
    segm = deblend_sources(sm, segm, npixels=10, nlevels=32, contrast=0.005, progress_bar=False)
    dcat = SourceCatalog(np.nan_to_num(det), segm, convolved_data=sm)
    S = pd.DataFrame(dict(label=dcat.labels, x=dcat.xcentroid, y=dcat.ycentroid, npix=dcat.area.value, rh_det=np.array(dcat.fluxfrac_radius(0.5).value) * PIX,
                          ell=np.array(dcat.ellipticity.value), theta=np.array(dcat.orientation.value), a_as=np.array(dcat.semimajor_sigma.value) * PIX, snr_det=np.array(dcat.segment_flux) / np.sqrt(np.array(dcat.area.value))))
    S["ra"], S["dec"] = pix2sky(C, S.x + origin[0], S.y + origin[1]); segmask = segm.data > 0
    for f in filts:
        img = np.nan_to_num(stacks[f]); cat = SourceCatalog(img, segm, detection_cat=dcat)
        S["kron_" + f] = np.array(cat.kron_flux); S["rh_" + f] = np.array(cat.fluxfrac_radius(0.5).value) * PIX
        kr = np.array(cat.kron_radius.value) * np.sqrt(np.array(dcat.semimajor_sigma.value) * np.array(dcat.semiminor_sigma.value))       # equivalent circular Kron radius, px
        for rn, ras in (("05", 0.5), ("03", 0.3)):
            ph = aperture_photometry(img, CircularAperture(np.c_[S.x, S.y], ras / PIX)); S["ap%s_%s" % (rn, f)] = np.array(ph["aperture_sum"])
            info[f]["sig_ap" + rn] = float(empty_ap_sigma(stacks[f], segmask, ras / PIX))
        S["ekron_" + f] = info[f]["sig_ap05"] * np.clip(kr / (0.5 / PIX), 1.0, None) ** 1.3         # empty-aperture noise grows faster than sqrt(area) on correlated coadds: exponent 1.3 on radius ratio = area^0.65
        S["mag_" + f] = [ab(v) for v in S["kron_" + f]]
    ref = "f146" if "f146" in filts else ("f158" if "f158" in filts else filts[-1]); S["mref"] = S["mag_" + ref]
    # ---- Gaia tie
    g = gaia(float(t.ra), float(t.dec), 65); tie = dict(n=0)
    if len(g):
        gx, gy = sky2pix(C, g.ra.values, g.dec.values); gx = gx - origin[0]; gy = gy - origin[1]; g["x"] = gx; g["y"] = gy
        inb = (gx > 5) & (gx < nx - 5) & (gy > 5) & (gy < ny - 5); g = g[inb].reset_index(drop=True)
        if len(g) and len(S):
            tr = cKDTree(np.c_[S.x, S.y]); d, j = tr.query(np.c_[g.x, g.y]); g["d_px"] = d; g["j"] = j
            m = g[(g.d_px < 12) & (g.G > 17.0) & (g.G < 21.0)]
            if len(m) >= 3:
                dx = S.x.values[m.j] - m.x.values; dy = S.y.values[m.j] - m.y.values; mdx, mdy = np.median(dx), np.median(dy); keep = np.hypot(dx - mdx, dy - mdy) < 3.0
                if keep.sum() >= 3:
                    mdx, mdy = np.mean(dx[keep]), np.mean(dy[keep])
                    tie = dict(n=int(keep.sum()), dx_mas=float(-mdx * PIX * 1e3), dy_mas=float(mdy * PIX * 1e3), rms_mas=float(np.sqrt(np.mean((dx[keep] - mdx) ** 2 + (dy[keep] - mdy) ** 2)) * PIX * 1e3),
                               err_mean_mas=float(np.sqrt(np.mean((dx[keep] - mdx) ** 2 + (dy[keep] - mdy) ** 2) / keep.sum()) * PIX * 1e3), dx_px=float(mdx), dy_px=float(mdy))
                    S["star_gaia"] = False; S.loc[m.j.values[keep], "star_gaia"] = True
    sx, sy = tie.get("dx_px", 0.0), tie.get("dy_px", 0.0)
    if "star_gaia" not in S: S["star_gaia"] = False
    S["gaia_G"] = np.nan
    if len(g) and "j" in g:
        gg = g[g.d_px < 12]; S.loc[gg.j.values, "gaia_G"] = gg.G.values
    rh_star = float(np.nanmedian(S.loc[S.star_gaia, "rh_det"])) if S.star_gaia.sum() >= 3 else np.nan
    S["compact"] = S.rh_det < 1.25 * rh_star if np.isfinite(rh_star) else False
    area = valid.sum() * PIX ** 2                                    # arcsec^2
    okS = S[np.isfinite(S.mref)].copy(); ms = np.sort(okS.mref.values)
    S["extended"] = (~S.compact.astype(bool)) & (~S.star_gaia.astype(bool)); okS["extended"] = S.loc[okS.index, "extended"]
    ms_ext = np.sort(okS[okS.extended & (okS.snr_det >= 5)].mref.values)          # amendment R2a (2026-12-12): galaxies only

    def sigma_lt(m): return np.searchsorted(ms, m, side="right") / area

    def sigma_ext(m): return np.searchsorted(ms_ext, m, side="right") / area

    def search(px, py, rerr90, rsearch):
        """sources within rsearch arcsec of pixel (px, py): offset, P_cc"""
        d = np.hypot(okS.x - px, okS.y - py) * PIX; n = okS[(d < rsearch) & (okS.snr_det >= 5)].copy(); n["offset_as"] = d[n.index]
        sig1 = rerr90 / 1.5
        n["r_e"] = np.maximum(2 * sig1, np.sqrt(n.offset_as ** 2 + 4 * n.rh_det ** 2)); n["P_cc_all"] = 1 - np.exp(-np.pi * n.r_e ** 2 * np.array([sigma_lt(m) for m in n.mref]))
        n["P_cc"] = 1 - np.exp(-np.pi * n.r_e ** 2 * np.array([sigma_ext(m) for m in n.mref]))       # P_cc_ext (R2a)
        return n.sort_values("P_cc")

    tra, tdec, terr = float(t.ra), float(t.dec), float(t.err_arcsec); tiemas = np.hypot(tie.get("rms_mas", 100.0), 0.0)
    rerr = float(np.hypot(terr, 1.5 * tiemas / 1e3)); rsearch = max(3.0, 1.5 * rerr)
    px, py = sky2pix(C, tra, tdec); px = float(px) - origin[0] + sx; py = float(py) - origin[1] + sy
    near = search(px, py, rerr, rsearch); near["dE_as"] = -(near.x - px) * PIX; near["dN_as"] = (near.y - py) * PIX
    wide = search(px, py, rerr, 10.0); wide["dE_as"] = -(wide.x - px) * PIX; wide["dN_as"] = (wide.y - py) * PIX
    # ---- controls
    rng = np.random.default_rng(20261212); nr = 0; nhost = 0; nposs = 0; nany = 0; pmin = []; pmin_all = []
    while nr < 500:
        x = rng.uniform(60, nx - 60); y = rng.uniform(60, ny - 60)
        if not valid[int(y), int(x)] or np.hypot(x - px, y - py) * PIX < 12: continue
        n = search(x, y, rerr, rsearch); nr += 1; nany += len(n) > 0; nhost += (n.P_cc < 0.05).any(); nposs += (n.P_cc < 0.2).any(); pmin.append(float(n.P_cc.min()) if len(n) else 1.0); pmin_all.append(float(n.P_cc_all.min()) if len(n) else 1.0)
    off = []
    for k in range(8):
        x = px + 15 / PIX * np.cos(k * np.pi / 4); y = py + 15 / PIX * np.sin(k * np.pi / 4)
        if 0 <= int(y) < ny and 0 <= int(x) < nx and valid[int(y), int(x)]:
            n = search(x, y, rerr, rsearch); off.append(float(n.P_cc.min()) if len(n) else 1.0)
    ctrl = dict(n_random=nr, frac_any_source=nany / nr, frac_probable_host=nhost / nr, frac_possible_host=nposs / nr, offset15_Pcc_min=off, n_offset=len(off), n_offset_probable=int(np.sum(np.array(off) < 0.05)),
                real_Pcc_min=float(near.P_cc.min()) if len(near) else 1.0, frac_random_Pcc_le_real=float(np.mean(np.array(pmin) <= (near.P_cc.min() if len(near) else 1.0))),
                real_Pcc_all_min=float(near.P_cc_all.min()) if len(near) else 1.0, frac_random_Pcc_all_lt005=float(np.mean(np.array(pmin_all) < 0.05)),
                frac_random_Pcc_all_le_real=float(np.mean(np.array(pmin_all) <= (near.P_cc_all.min() if len(near) else 1.0))), n_extended_sources=int(len(ms_ext)))
    # ---- forced photometry at the burst position
    fr = []
    for f in filts:
        ph = aperture_photometry(np.nan_to_num(stacks[f]), CircularAperture([(px, py)], 0.3 / PIX)); fl = float(ph["aperture_sum"][0]); sg = info[f]["sig_ap03"]
        cov = bool(np.isfinite(stacks[f][int(round(py)) - 6:int(round(py)) + 7, int(round(px)) - 6:int(round(px)) + 7]).all()) if (6 <= py < ny - 6 and 6 <= px < nx - 6) else False
        fr.append(dict(filt=f, flux_nJy=fl, sigma_nJy=sg, snr=fl / sg if sg > 0 else np.nan, mag=ab(fl) if fl > 3 * sg else np.nan, lim3=ab(3 * sg), lim5_point=ab(5 * sg / 0.85), covered=cov, **info[f]))
    FR = pd.DataFrame(fr)
    S.to_csv(os.path.join(od, "sources.csv"), index=False); near.to_csv(os.path.join(od, "near.csv"), index=False); wide.to_csv(os.path.join(od, "near10.csv"), index=False); FR.to_csv(os.path.join(od, "forced.csv"), index=False)
    summ = dict(name=name, ra=tra, dec=tdec, err90_arcsec=terr, cell=cell, filters=filts, x=px, y=py, origin=origin, tie=tie, r_err_used=rerr, r_search=rsearch, n_sources=int(len(S)), area_arcmin2=area / 3600.0,
                rh_star_arcsec=rh_star, ref_filter=ref, n_near=int(len(near)), controls=ctrl, cellwcs=C)
    json.dump(summ, open(os.path.join(od, "summary.json"), "w"), indent=1, default=float); json.dump(ctrl, open(os.path.join(od, "controls.json"), "w"), indent=1)
    for f in filts: np.savez_compressed(os.path.join(od, "stack_%s.npz" % f), data=stacks[f].astype("f4"))
    np.savez_compressed(os.path.join(od, "segm.npz"), segm=segm.data.astype("i4"))
    # ---- sheet
    h = int(8 / PIX); nf = len(filts); fig, axs = plt.subplots(2, max(nf, 2), figsize=(max(3.1 * max(nf, 2), 9.5), 6.6), squeeze=False)
    for k, f in enumerate(filts):
        for row, hh in ((0, h), (1, int(30 / PIX))):
            a = axs[row][k]; y0 = int(round(py)) - hh; x0 = int(round(px)) - hh; st = np.full((2 * hh + 1, 2 * hh + 1), np.nan)
            ya, yb = max(0, y0), min(ny, y0 + 2 * hh + 1); xa, xb = max(0, x0), min(nx, x0 + 2 * hh + 1)
            if ya < yb and xa < xb: st[ya - y0:yb - y0, xa - x0:xb - x0] = stacks[f][ya:yb, xa:xb]
            sd = info[f]["rms_pix"]; a.imshow(np.arcsinh(st / (3 * sd)), origin="lower", cmap="gray_r", vmin=-1, vmax=np.arcsinh(40 if row == 0 else 80), extent=[hh * PIX, -hh * PIX, -hh * PIX, hh * PIX])
            a.add_patch(plt.Circle((0, 0), terr, fill=False, color="#d62728", lw=1.0)); a.set_title("%s  %.0f s" % (f.upper(), info[f]["exptime_on_position"]) if row == 0 else "60 arcsec", fontsize=9)
            for q in PA.itertuples():
                qx, qy = sky2pix(C, q.ra, q.dec); a.plot(-(float(qx) - origin[0] + sx - px) * PIX, (float(qy) - origin[1] + sy - py) * PIX, "+", color="#1f77b4", ms=5, mew=0.6)
            a.tick_params(labelsize=6)
    for k in range(nf, max(nf, 2)): axs[0][k].axis("off"); axs[1][k].axis("off")
    fig.suptitle("GRB %s   RA %.5f Dec %+.5f (90%% radius %.2f arcsec, red circle; blue crosses: other published positions)   north up, east left; offsets in arcsec" % (name, tra, tdec, terr), fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(od, "sheet.png"), dpi=110); plt.close(fig)
    print("==", name, "filters", filts, "| Gaia tie", {k: (round(v, 1) if isinstance(v, float) else v) for k, v in tie.items()}, "| stellar rh %.3f" % rh_star, "| sources", len(S), "area %.2f arcmin2" % (area / 3600))
    print("   r_err %.2f r_search %.2f; sources within r_search: %d" % (rerr, rsearch, len(near)))
    cols = ["label", "offset_as", "dE_as", "dN_as", "rh_det", "compact", "gaia_G", "snr_det", "mref", "P_cc", "P_cc_all"] + ["mag_" + f for f in filts]
    if len(wide): print(wide[cols].head(8).round(3).to_string(index=False))
    print("   controls:", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in ctrl.items() if k != "offset15_Pcc_min"})
    print(FR[["filt", "flux_nJy", "sigma_nJy", "snr", "mag", "lim3", "lim5_point", "exptime_on_position", "n_visits", "covered"]].round(2).to_string(index=False))


if __name__ == "__main__":
    for n in sys.argv[1:]:
        try: run(n)
        except Exception as e:
            import traceback; traceback.print_exc(); print("FAILED", n, repr(e))
