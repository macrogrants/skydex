"""Rebuild skymapper_offsets.csv for WD J0445-3855 (RBS 582) from the public SkyMapper DR4 TAP service.

Run:  uv run --with pandas --with numpy --with requests python skymapper_photometry.py [outdir]

What it does
  1. Finds the target (Gaia DR4 4818044770206932864, RA 71.461491 Dec -38.927271) in dr4.master.
  2. Takes every dr4.photometry row of the target joined to dr4.images, plus the photometry of isolated,
     unflagged field stars within 0.5 deg in exactly those images.
  3. Per image and band: zero-point offset = 3-sigma-clipped mean of (comparison mag_psf - its dr4.master mean
     mag) over comparison stars within 1.0 mag of the target in that band; target differential magnitude =
     target mag_psf - offset (positive = fainter).
  4. Windows by year = 2000 + (mjd - 51544.5)/365.25: pre2017 (< 2017.5), 2018-19, 2020-21.
     Statistics: 2020-21 minus 2018-19 and 2018-19 minus pre2017, for all images and per exposure type
     (ms = main survey 100 s, fs = shallow survey 5-40 s). Each comparison star is put through the same
     statistic (leave-one-out zero point, same images, at least min(2, n) images in each window) to give
     the null; its standard deviation (null_sd) is the error to quote, not phot_err.
  5. Control: three hot stars 0.8-1.3 deg away get the same treatment (all images and main-survey only).
  Output: one 'image' row per target image (used=0 marks flagged target measurements, left out of every
  statistic) and one 'summary' row per star, band, selection and statistic.
Only public identifiers and coordinates are sent; User-Agent is generic.
"""
import io
import sys
import time

import numpy as np
import pandas as pd
import requests

TAP = "https://api.skymapper.nci.org.au/public/tap/sync"
UA = {"User-Agent": "astro-research-script"}
TARGET = dict(label="target", ra=71.461491, dec=-38.927271)
CONTROLS = [  # hot, blue stars near the target (SkyMapper u-g < 0, isolated enough in u/v)
    dict(label="control_18482199", ra=72.322191, dec=-38.756850),  # u 16.30 g 16.68 i 17.48: near-twin in colour and brightness
    dict(label="control_18490248", ra=73.088107, dec=-39.293392),  # u 13.42 g 13.56 i 14.28
    dict(label="control_18467829", ra=70.468551, dec=-39.197379),  # u 17.68 g 17.86 i 18.54; shares the target's images
]
BANDS = ["u", "v", "g", "r", "i", "z"]
RADIUS = 0.5      # deg, comparison-star field
DMAG = 1.0        # comparison stars within this many mag of the star, per band
EMAX = 0.1        # per-image mag error limit for comparison stars


def tap(adql):
    for k in range(4):
        try:
            r = requests.post(TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=adql), headers=UA, timeout=900)
            r.raise_for_status()
            if r.text.lstrip().startswith("<"):
                raise RuntimeError(r.text[:500])
            return pd.read_csv(io.StringIO(r.text))
        except Exception as e:  # noqa: BLE001
            print("TAP retry", k, e, file=sys.stderr)
            time.sleep(10)
    raise RuntimeError("TAP query failed")


def fetch(ra, dec):
    mcols = ("object_id, raj2000, dej2000, flags, flags_psf, nimaflags, class_star, self_dist1, cnt_gaia_dr3_15, "
             + ", ".join(f"{b}_psf, {b}_ngood" for b in BANDS) + ", u_mmvar, v_mmvar, g_mmvar, r_mmvar, i_mmvar, z_mmvar")
    m = tap(f"SELECT {mcols} FROM dr4.master WHERE 1=CONTAINS(POINT('ICRS',raj2000,dej2000),CIRCLE('ICRS',{ra},{dec},{RADIUS}))")
    d = np.hypot((m.raj2000 - ra) * np.cos(np.radians(dec)), m.dej2000 - dec) * 3600
    if d.min() > 2:
        raise RuntimeError("star not found in dr4.master")
    oid = int(m.object_id[d.idxmin()])
    img = tap("SELECT i.image_id, i.date, i.night_mjd, i.filter, i.image_type, i.exp_time, i.airmass, i.fwhm_mean, i.img_qual "
              f"FROM dr4.images i JOIN dr4.photometry p ON p.image_id=i.image_id WHERE p.object_id={oid}")
    m["comp_ok"] = ((m["flags"] == 0) & (m.flags_psf == 0) & (m.class_star > 0.8) & (m.self_dist1 >= 15)
                    & (m.cnt_gaia_dr3_15 == 1) & (m.nimaflags == 0) & (m.object_id != oid))
    ids = sorted(set(m.loc[m.comp_ok, "object_id"]) | {oid})
    iid = ",".join(str(x) for x in img.image_id)
    pcols = ("p.object_id, p.image_id, p.filter, p.ccd, p.mag_psf, p.e_mag_psf, p.flags, p.imaflags, p.nimaflags, "
             "p.use_in_clipped")
    ph = pd.concat([tap(f"SELECT {pcols} FROM dr4.photometry p WHERE p.image_id IN ({iid}) AND p.object_id IN "
                        f"({','.join(str(x) for x in ids[k:k + 150])})") for k in range(0, len(ids), 150)])
    img["year"] = 2000 + (img.date - 51544.5) / 365.25
    img["window"] = np.select([img.year < 2017.5, (img.year >= 2018) & (img.year < 2020), (img.year >= 2020) & (img.year < 2022)],
                              ["pre2017", "2018-19", "2020-21"], "other")
    ph = ph.merge(img, on=["image_id", "filter"])
    return oid, m, ph


def clipped_mean(x):
    x = np.asarray(x, float)
    keep = np.isfinite(x)
    for _ in range(3):
        med = np.median(x[keep])
        s = max(1.4826 * np.median(np.abs(x[keep] - med)), 0.005)
        keep &= np.abs(x - med) < 3 * s
    n = keep.sum()
    return np.mean(x[keep]), (np.std(x[keep], ddof=1) / np.sqrt(n) if n > 1 else np.nan), n


def good(d):
    return (d["flags"] == 0) & (d.imaflags == 0) & (d.nimaflags == 0) & (d.e_mag_psf < EMAX) & d.mag_psf.notna()


def comps_for(m, oid, band):
    t = m.set_index("object_id").loc[oid, f"{band}_psf"]
    s = m.comp_ok & (abs(m[f"{band}_psf"] - t) < DMAG) & (m[f"{band}_ngood"] >= 3) & ~(m[f"{band}_mmvar"] > 0.3)
    return m.loc[s, "object_id"].tolist()


def light_curve(m, ph, band, star, comps):
    ref = m.set_index("object_id")[f"{band}_psf"]
    c = ph[(ph["filter"] == band) & ph.object_id.isin([x for x in comps if x != star]) & good(ph)].copy()
    c["delta"] = c.mag_psf - c.object_id.map(ref)
    zp = c.groupby("image_id")["delta"].apply(lambda x: pd.Series(clipped_mean(x.values), index=["zp_offset", "zp_err", "n_comp"])).unstack()
    s = ph[(ph.object_id == star) & (ph["filter"] == band)].set_index("image_id").join(zp, how="inner")
    s["dmag"] = s.mag_psf - s.zp_offset
    s["err"] = np.hypot(s.e_mag_psf, s.zp_err)
    s["used"] = ((s["flags"] == 0) & (s.imaflags == 0) & (s.e_mag_psf < EMAX) & s.dmag.notna()).astype(int)
    return s.reset_index().sort_values("date")


def diff(lc, wa, wb):
    a, b = lc[(lc.window == wa) & (lc.used == 1)], lc[(lc.window == wb) & (lc.used == 1)]
    if len(a) == 0 or len(b) == 0:
        return np.nan, np.nan, len(a), len(b), a.night_mjd.nunique(), b.night_mjd.nunique()
    return (b.dmag.mean() - a.dmag.mean(), np.sqrt((a.err ** 2).sum() / len(a) ** 2 + (b.err ** 2).sum() / len(b) ** 2),
            len(a), len(b), a.night_mjd.nunique(), b.night_mjd.nunique())


def summarise(label, m, ph, oid, band, comps, lc, sel, wa, wb, with_null=True):
    l = lc if sel == "all" else lc[lc.image_type == sel]
    v, e, na, nb, nna, nnb = diff(l, wa, wb)
    row = dict(row_type="summary", star=label, band=band, selection=sel, statistic=f"{wb} minus {wa}", value=v, phot_err=e,
               n_images_a=na, n_images_b=nb, n_nights_a=nna, n_nights_b=nnb, n_comp_stars=len(comps),
               dates_a=" ".join(sorted(set(pd.to_datetime(l[(l.window == wa) & (l.used == 1)].date - 40587, unit="D").dt.strftime("%Y-%m-%d")))),
               dates_b=" ".join(sorted(set(pd.to_datetime(l[(l.window == wb) & (l.used == 1)].date - 40587, unit="D").dt.strftime("%Y-%m-%d")))))
    if with_null and np.isfinite(v):
        ims = l[l.used == 1].image_id.tolist()
        nulls = []
        for c in comps:
            cl = light_curve(m, ph[ph.image_id.isin(ims)], band, c, comps)
            cl = cl[good(cl)]
            cl["used"] = 1
            if (cl.window == wa).sum() >= min(2, na) and (cl.window == wb).sum() >= min(2, nb):
                nulls.append(diff(cl, wa, wb)[0])
        nulls = np.array(nulls)
        row.update(null_n=len(nulls), null_mean=nulls.mean() if len(nulls) else np.nan,
                   null_sd=nulls.std(ddof=1) if len(nulls) > 2 else np.nan,
                   null_n_as_large=int((np.abs(nulls) >= abs(v)).sum()) if len(nulls) else np.nan)
    return row


def main(outdir="."):
    rows, summ = [], []
    oid, m, ph = fetch(TARGET["ra"], TARGET["dec"])
    print("target object_id", oid)
    for band in BANDS:
        comps = comps_for(m, oid, band)
        lc = light_curve(m, ph, band, oid, comps)
        for _, r in lc.iterrows():
            rows.append(dict(row_type="image", star="target", band=band, window=r.window,
                             date_utc=pd.to_datetime(r.date - 40587, unit="D").strftime("%Y-%m-%d %H:%M"), mjd=r.date, year=r.year,
                             image_id=r.image_id, image_type=r.image_type, exp_time=r.exp_time, airmass=r.airmass,
                             seeing_arcsec=r.fwhm_mean, img_qual=r.img_qual, ccd=r.ccd, target_flags=r["flags"],
                             target_imaflags=r.imaflags, use_in_clipped=r.use_in_clipped, mag_psf=r.mag_psf,
                             e_mag_psf=r.e_mag_psf, zp_offset=r.zp_offset, zp_err=r.zp_err, n_comp=r.n_comp,
                             dmag=r.dmag, err=r.err, used=r.used))
        for sel in ("all", "ms", "fs"):
            for wa, wb in (("2018-19", "2020-21"), ("pre2017", "2018-19"), ("pre2017", "2020-21")):
                s = summarise("target", m, ph, oid, band, comps, lc, sel, wa, wb, with_null=(wb != "2020-21" or wa != "pre2017"))
                if np.isfinite(s["value"]):
                    summ.append(s)
    for ctl in CONTROLS:
        coid, cm, cph = fetch(ctl["ra"], ctl["dec"])
        for band in ("u", "v", "g", "i", "z"):
            comps = comps_for(cm, coid, band)
            lc = light_curve(cm, cph, band, coid, comps)
            for sel in ("all", "ms"):
                s = summarise(ctl["label"], cm, cph, coid, band, comps, lc, sel, "2018-19", "2020-21")
                if np.isfinite(s["value"]):
                    summ.append(s)
    out = pd.concat([pd.DataFrame(rows), pd.DataFrame(summ)], ignore_index=True)
    num = out.select_dtypes("float").columns
    out[num] = out[num].round(4)
    for c in ("image_id", "img_qual", "ccd", "target_flags", "target_imaflags", "use_in_clipped", "n_comp", "used",
              "n_images_a", "n_images_b", "n_nights_a", "n_nights_b", "n_comp_stars", "null_n", "null_n_as_large"):
        out[c] = out[c].round().astype("Int64")
    out.to_csv(f"{outdir}/skymapper_offsets.csv", index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_rows", 500)
    print(pd.DataFrame(summ)[["star", "band", "selection", "statistic", "value", "phot_err", "null_n", "null_sd", "null_n_as_large",
                              "n_images_a", "n_images_b", "n_nights_a", "n_nights_b", "dates_a", "dates_b"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
