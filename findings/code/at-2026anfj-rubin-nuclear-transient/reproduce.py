"""AT 2026anfj (Rubin diaObject 171303964721020940): recompute every number in the Skydex entry.

Needs: Python 3.9+, numpy, pandas (network access to the public archives below; no login).
  python3 findings/code/at-2026anfj-rubin-nuclear-transient/reproduce.py [--write-csv]
  (--write-csv rewrites detections.csv and nightly.csv beside this script)

Sources (all public, anonymous):
  ALeRCE LSST API  : Rubin alert-stream detections (diaSources) for the object
  ANTARES          : locus record (newest alert) and cone searches for earlier Rubin alerts
  NOIRLab Data Lab : Legacy Surveys DR10 Tractor (host) and LS DR8 photo-z
Magnitudes are AB, from difference-image PSF fluxes in nJy: m = 31.4 - 2.5 log10(flux).
"""
import io
import json
import math
import os
import sys
import time
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

OID = "171303964721020940"
LOCUS = "ANT2026xga75teacsyt"
BANDS = {6: "u", 1: "g", 2: "r", 3: "i", 4: "z", 5: "y"}
ORDER = ["u", "g", "r", "i", "z"]
UA = {"User-Agent": "skydex-reproduce/1.0"}


def get(url, data=None, tries=4, timeout=180):
    for t in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=UA)
            return urllib.request.urlopen(req, timeout=timeout).read().decode()
        except Exception as e:  # noqa: BLE001
            print(f"  retry {t + 1}: {e}", file=sys.stderr)
            time.sleep(5 * (t + 1))
    raise RuntimeError("failed: " + url)


def tap(query):
    body = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query}).encode()
    for t in range(10):  # the Data Lab TAP service sometimes answers with a connection-pool error; wait and retry
        try:
            txt = get("https://datalab.noirlab.edu/tap/sync", data=body, tries=2)
        except RuntimeError:
            txt = "<error"
        if not txt.lstrip().startswith("<"):
            return pd.read_csv(io.StringIO(txt))
        print("  Data Lab TAP error, retrying", file=sys.stderr)
        time.sleep(15 * (t + 1))
    raise RuntimeError("Data Lab TAP kept failing")


def mag(f):
    return 31.4 - 2.5 * np.log10(f)


def iso(mjd):
    return (pd.Timestamp("1858-11-17") + pd.to_timedelta(mjd, unit="D")).strftime("%Y-%m-%d %H:%M:%S")


def sep_arcsec(ra1, dec1, ra2, dec2):
    return math.hypot((ra1 - ra2) * math.cos(math.radians(dec2)), dec1 - dec2) * 3600


def dist_mod(z, h0=70.0, om=0.3):
    """Flat Lambda-CDM distance modulus (trapezoid integral)."""
    zz = np.linspace(0, z, 20001)
    dc = 299792.458 / h0 * np.trapezoid(1 / np.sqrt(om * (1 + zz) ** 3 + 1 - om), zz)
    return 5 * math.log10(dc * (1 + z) * 1e6 / 10)


def main():
    write_csv = "--write-csv" in sys.argv
    print(f"AT 2026anfj = Rubin diaObject {OID}   (run {pd.Timestamp.now('UTC'):%Y-%m-%d %H:%M} UTC)\n")

    # ---- 1. Rubin detections (ALeRCE) ----
    det = pd.DataFrame(json.loads(get(f"https://api-lsst.alerce.online/lightcurve_api/detections?oid={OID}&survey_id=lsst")))
    det["b"] = det.band.map(BANDS)
    det = det.sort_values("mjd").reset_index(drop=True)
    det["night"] = np.floor(det.mjd - 0.5).astype(int)  # Chile nights
    print("1. Rubin alert detections (ALeRCE LSST)")
    print(f"   detections {len(det)}, nights {det.night.nunique()}, bands {''.join(b for b in ORDER if b in set(det.b))}")
    print(f"   first {iso(det.mjd.iloc[0])} UTC (MJD {det.mjd.iloc[0]:.5f}), last {iso(det.mjd.iloc[-1])} UTC (MJD {det.mjd.iloc[-1]:.5f})")
    f0 = det.iloc[0]
    print(f"   first detection: {f0.b} = {mag(f0.psfFlux):.2f} +- {1.0857 * f0.psfFluxErr / f0.psfFlux:.2f} "
          f"(PSF flux {f0.psfFlux:.0f} +- {f0.psfFluxErr:.0f} nJy)")
    print(f"   reliability median {det.reliability.median():.2f}, min {det.reliability.min():.2f}; "
          f"dipoles {int(det.isDipole.astype(bool).sum())}; negative {int(det.isNegative.astype(bool).sum())}; "
          f"S/N median {det.snr.median():.1f}")
    for b in ORDER:
        g = det[det.b == b]
        if len(g):
            print(f"   first {b}: {iso(g.mjd.iloc[0])}  {mag(g.psfFlux.iloc[0]):.2f} +- {1.0857 * g.psfFluxErr.iloc[0] / g.psfFlux.iloc[0]:.2f}")

    # error-weighted mean position (raErr/decErr in deg)
    wra, wde = 1 / det.raErr ** 2, 1 / det.decErr ** 2
    ra = float(np.sum(wra * det.ra) / np.sum(wra))
    dec = float(np.sum(wde * det.dec) / np.sum(wde))
    e_ra = float(1 / np.sqrt(np.sum(wra))) * 3600 * math.cos(math.radians(dec))
    e_dec = float(1 / np.sqrt(np.sum(wde))) * 3600
    scat = np.hypot((det.ra - ra) * math.cos(math.radians(dec)), det.dec - dec) * 3600
    print(f"   mean position RA {ra:.6f} Dec {dec:+.6f}  (+- {e_ra:.3f}, {e_dec:.3f} arcsec; "
          f"scatter of single detections {np.median(scat):.2f} arcsec median)")

    # nightly weighted means per band
    rows = []
    for (n, b), g in det.groupby(["night", "b"]):
        w = 1 / g.psfFluxErr ** 2
        f = float(np.sum(w * g.psfFlux) / np.sum(w)); e = float(1 / np.sqrt(np.sum(w)))
        rows.append(dict(night=n, band=b, mjd=float(g.mjd.mean()), n=len(g), flux=f, flux_err=e,
                         mag=float(mag(f)), mag_err=1.0857 * e / f))
    nt = pd.DataFrame(rows)
    nt["date"] = [iso(m)[:10] for m in nt.mjd]
    t0 = det.mjd.iloc[0]
    nt["days"] = nt.mjd - t0
    print("\n   Nightly weighted means (difference-image flux):")
    print("   date        band  n   days   mag     err")
    for _, r in nt.sort_values(["night", "band"], key=lambda s: s.map({b: i for i, b in enumerate(ORDER)}) if s.name == "band" else s).iterrows():
        print(f"   {r.date}  {r.band}   {r.n:3d}  {r.days:5.2f}  {r.mag:6.2f}  {r.mag_err:.2f}")
    print("\n   Colours from nightly means (same night):")
    for n, g in nt.groupby("night"):
        m = dict(zip(g.band, g.mag)); e = dict(zip(g.band, g.mag_err)); d = g.date.iloc[0]
        out = []
        for a, b in [("u", "g"), ("g", "r"), ("r", "i")]:
            if a in m and b in m:
                out.append(f"{a}-{b} = {m[a] - m[b]:+.2f} +- {math.hypot(e[a], e[b]):.2f}")
        print(f"   {d}: " + "; ".join(out))
    for b in ["u", "g", "r"]:
        g = nt[nt.band == b].sort_values("mjd")
        if len(g) > 1:
            print(f"   {b}: {g.mag.iloc[0]:.2f} -> {g.mag.iloc[-1]:.2f} over {g.mjd.iloc[-1] - g.mjd.iloc[0]:.1f} d "
                  f"(change {g.mag.iloc[-1] - g.mag.iloc[0]:+.2f} mag)")

    # ---- 2. newest alert per ANTARES ----
    loc = json.loads(get(f"https://api.antares.noirlab.edu/v1/loci/{LOCUS}"))["data"]["attributes"]
    p = loc["properties"]
    print(f"\n2. ANTARES locus {LOCUS}: {p['num_alerts']} alerts, newest {iso(p['newest_alert_observation_time'])} UTC; "
          f"catalogue matches {loc['catalogs'] or 'none'}; tags {', '.join(loc['tags'])}")

    # ---- 3. host galaxy (Legacy Surveys DR10) ----
    r_deg = 2.0 / 3600
    h = tap("SELECT ls_id, ra, dec, ra_ivar, dec_ivar, type, shape_r, mag_g, mag_r, mag_i, mag_z, "
            "mag_w1, mag_w2, snr_w1, snr_w2, fracflux_r FROM ls_dr10.tractor "
            f"WHERE 't' = q3c_radial_query(ra, dec, {ra:.7f}, {dec:.7f}, {r_deg:.7f})")
    h["sep"] = [sep_arcsec(a, d, ra, dec) for a, d in zip(h.ra, h.dec)]
    h = h.sort_values("sep")
    host = h.iloc[0]
    e_h = 3600 / np.sqrt([host.ra_ivar, host.dec_ivar])
    dra = (host.ra - ra) * math.cos(math.radians(dec)) * 3600
    dde = (host.dec - dec) * 3600
    chi = math.hypot(dra / math.hypot(e_h[0], e_ra), dde / math.hypot(e_h[1], e_dec))
    print("\n3. Host galaxy, Legacy Surveys DR10 Tractor (nearest source within 2 arcsec)")
    print(f"   ls_id {host.ls_id}, type {host.type}, offset {host.sep:.3f} arcsec "
          f"(dRA {dra:+.3f}, dDec {dde:+.3f}); host centroid error {e_h[0]:.3f}/{e_h[1]:.3f} arcsec")
    print(f"   offset / formal statistical error = {chi:.1f} (excludes any Rubin-to-Legacy-Surveys frame offset); "
          f"offset / median single-detection scatter = {host.sep / np.median(scat):.2f}")
    print(f"   g {host.mag_g:.2f}, r {host.mag_r:.2f}, i {host.mag_i:.2f}, z {host.mag_z:.2f}; g-r {host.mag_g - host.mag_r:.2f}; "
          f"fracflux_r {host.fracflux_r:.3f}; shape_r {host.shape_r:.2f} arcsec")
    print(f"   W1 S/N {host.snr_w1:.1f}, W2 S/N {host.snr_w2:.1f}; W1-W2 (AB) {host.mag_w1 - host.mag_w2:+.2f}, "
          f"(Vega) {host.mag_w1 - host.mag_w2 + 0.64:+.2f}  [AGN cut: Vega >= 0.8, Stern et al. 2012]")
    print(f"   other DR10 sources within 2 arcsec: {len(h) - 1}")
    for b in ("g", "r", "z"):
        hf = host[f"mag_{b}"]
        tf = nt[nt.band == b].mag
        if len(tf) and np.isfinite(hf):
            print(f"   transient / host flux in {b}: {10 ** (-0.4 * (tf.min() - hf)):.1f} (peak nightly {b} {tf.min():.2f} vs host {hf:.2f})")

    # ---- 4. photometric redshift (LS DR8) and absolute magnitudes ----
    z = tap("SELECT t.ls_id, t.ra, t.dec, t.type, p.z_phot_mean, p.z_phot_median, p.z_phot_std, p.z_phot_l68, p.z_phot_u68 "
            "FROM ls_dr8.tractor t JOIN ls_dr8.photo_z p ON t.ls_id = p.ls_id "
            f"WHERE 't' = q3c_radial_query(t.ra, t.dec, {ra:.7f}, {dec:.7f}, {r_deg:.7f})")
    z["sep"] = [sep_arcsec(a, d, ra, dec) for a, d in zip(z.ra, z.dec)]
    z = z.sort_values("sep").iloc[0]
    print("\n4. LS DR8 photometric redshift of the host")
    print(f"   DR8 type {z.type}, offset {z.sep:.2f} arcsec; z_phot median {z.z_phot_median:.2f} "
          f"(68%: {z.z_phot_l68:.2f}-{z.z_phot_u68:.2f}), mean {z.z_phot_mean:.2f}")
    gpk = nt[nt.band == "g"].mag.min()
    for zz in (z.z_phot_l68, z.z_phot_median, z.z_phot_u68):
        mu = dist_mod(zz)
        k = -2.5 * math.log10(1 + zz)  # flat-f_nu K-correction
        print(f"   z = {zz:.2f}: distance modulus {mu:.2f}; transient M_g ~ {gpk - mu - k:.1f}; host M_r ~ {host.mag_r - mu - k:.1f} "
              "(flat LCDM H0=70, Om=0.3; K = -2.5 log10(1+z), no dust)")

    # ---- 5. earlier Rubin alerts near the position (ANTARES; ALeRCE) ----
    hms = "%02dh%02dm%06.3fs %+03dd%02dm%05.2fs" % (
        int(ra / 15), int(ra / 15 * 60) % 60, (ra / 15 * 3600) % 60,
        int(dec), int(abs(dec) * 60) % 60, (abs(dec) * 3600) % 60)
    def antares(radius_as, before):
        f = [{"sky_distance": {"radius": f"{radius_as / 3600:.6f} degree", "location": hms}}]
        if before:
            f.append({"range": {"properties.oldest_alert_observation_time": {"lt": before}}})
        url = "https://api.antares.noirlab.edu/v2/loci?" + urllib.parse.urlencode(
            {"limit": 500, "elasticsearch_query": json.dumps({"query": {"bool": {"filter": f}}})})
        out = []
        while url:
            d = json.loads(get(url))
            for it in d["data"]:
                L = it["locus"]; pp = L["properties"]
                out.append(dict(locus=L["locus_id"], sep=sep_arcsec(L["ra"], L["dec"], ra, dec), n=pp.get("num_alerts", 0),
                                first_id=str(pp.get("oldest_alert_id")), first=pp.get("oldest_alert_observation_time")))
            url = d.get("links", {}).get("next")
        return pd.DataFrame(out)
    near = antares(5.0, None)
    print("\n5. Earlier alerts near the position")
    print(f"   ANTARES loci within 5 arcsec (any survey): {len(near)}: " +
          "; ".join(f"{r.locus} at {r.sep:.2f} arcsec, first alert {iso(r.first)} UTC" for r in near.itertuples()))
    old = antares(300.0, t0 - 0.5)  # first alerted on an earlier night
    old = old[old.first_id.str.startswith("lsst:")]  # first alert from Rubin, not ZTF
    print(f"   Rubin alert loci within 5 arcmin first alerted before {iso(t0)[:10]}: {len(old)} "
          f"({iso(old.first.min())[:10]} to {iso(old.first.max())[:10]}); nearest of them {old.sep.min():.0f} arcsec")
    late = old[old.first > 61150].sort_values("first", ascending=False)
    print("   latest of these (date UTC, distance):")
    for r in late.head(6).itertuples():
        print(f"     {iso(r.first)}  {r.sep:5.0f} arcsec  {r.locus}")
    q = urllib.parse.urlencode(dict(ra=ra, dec=dec, radius=300, survey="lsst", page_size=200, page=1,
                                    order_by="firstmjd", order_mode="DESC"))
    al = pd.DataFrame(json.loads(get("https://api-lsst.alerce.online/object_api/list_objects?" + q))["items"])
    al = al[al.firstmjd < t0 - 0.5].drop_duplicates("oid").sort_values("firstmjd", ascending=False)
    al["sep"] = [sep_arcsec(a, d, ra, dec) for a, d in zip(al.meanra, al.meandec)]
    print("   ALeRCE LSST objects within 5 arcmin, latest first detections before the event:")
    for r in al.head(3).itertuples():
        print(f"     {iso(r.firstmjd)}  {r.sep:5.0f} arcsec  diaObject {r.oid}")

    if write_csv:
        cols = ["diaObjectId", "measurement_id", "mjd", "b", "psfFlux", "psfFluxErr", "scienceFlux", "templateFlux",
                "ra", "dec", "raErr", "decErr", "snr", "reliability", "extendedness", "isDipole", "visit", "detector"]
        out = det[cols].rename(columns={"b": "band", "measurement_id": "diaSourceId"})
        out.insert(4, "mag", mag(out.psfFlux).round(4))
        here = os.path.dirname(os.path.abspath(__file__))
        out.to_csv(os.path.join(here, "detections.csv"), index=False, float_format="%.10g")
        nt[["date", "band", "n", "mjd", "days", "flux", "flux_err", "mag", "mag_err"]].to_csv(
            os.path.join(here, "nightly.csv"), index=False, float_format="%.8g")
        print("\nwrote detections.csv and nightly.csv next to this script")


if __name__ == "__main__":
    main()
