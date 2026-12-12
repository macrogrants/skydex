"""Pixel triage of channel-B and channel-C candidates (RULES amendment 4, item 2).
usage: 09_triage.py <field> B|C [max]
B: forced photometry on the Roman L2 pixels at the archival position in the covering exposures of the filter nearest
   the archival band: aperture radius = r_beam, sky from an annulus r_beam+0.6 .. r_beam+1.4 arcsec.
   stays (B_pix_ok) only if the beam magnitude is at least 1.5 mag fainter than the archival one in every exposure and
   the aperture is not masked (fewer than 20% DO_NOT_USE pixels).
C: forced photometry on archival HiPS images (2MASS, VHS, UKIDSS GCS) at the Roman position; zero point from the
   survey catalogue stars in the cut-out.  stays (C_pix_ok) only if no image shows a source at >= 3 sigma brighter
   than (Roman transformed magnitude + 1.5); images that could not be measured are listed.
Outputs: work/irvar/cand/<field>_<B|C>_triage.csv
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd, cmp, arch, l2cut, hips
from concurrent.futures import ThreadPoolExecutor

field, ch = sys.argv[1], sys.argv[2]; nmax = int(sys.argv[3]) if len(sys.argv) > 3 else 100000
CD = os.path.join(W, "cand")
D = pd.read_csv(os.path.join(CD, "%s_%s.csv" % (field, ch)))
D = D[D.carry].reset_index(drop=True).iloc[:nmax]
print(field, ch, "carried candidates:", len(D), flush=True)
KEY = (lambda d: d.survey.astype(str) + "|" + d.id.astype(str)) if ch == "B" else (lambda d: d.survey.astype(str) + "|" + d.mi.astype(str))
PREV = None; ptri = os.path.join(CD, "%s_%s_triage.csv" % (field, ch))
if os.path.exists(ptri):                       # keep earlier measurements; only new candidates are measured
    PREV = pd.read_csv(ptri); PREV = PREV[KEY(PREV).isin(set(KEY(D)))]
    D = D[~KEY(D).isin(set(KEY(PREV)))].reset_index(drop=True)
    print("already measured:", len(PREV), "new:", len(D), flush=True)
def finish(D):
    return pd.concat([PREV, D], ignore_index=True) if PREV is not None and len(PREV) else D
cals = {}
def cal(sv):
    if sv not in cals: cals[sv] = json.load(open(os.path.join(W, "calib", "%s_%s_calib.json" % (field, sv))))
    return cals[sv]

if ch == "B":
    def one(r):
        sv = r.survey; b = r.band; rb = arch.RBEAM[sv]; f0 = cmp.ONEFILT[field][b]; a0 = cal(sv)["bands"][b]["one"]["a0"]
        cov = [c for c in l2cut.covering(field, r.ra_p, r.dec_p) if c["filt"] == f0][:4]
        mags = []; bad = []; half = int((rb + 1.6) / 0.11) + 3
        for c in cov:
            try:
                cu = l2cut.fetch_cutout(c["key"], c["x"], c["y"], half=half)
            except Exception as e:
                mags.append(np.nan); bad.append(1.0); continue
            x, y = c["x"] - cu["x0"], c["y"] - cu["y0"]
            fl, sky, rms, nbad = l2cut.aper_phot(cu["data"], x, y, rb / 0.11, (rb + 0.6) / 0.11, (rb + 1.4) / 0.11, cu["dq"])
            yy, xx = np.indices(cu["data"].shape); ap = np.hypot(xx - x, yy - y) <= rb / 0.11
            fb = float((((cu["dq"][ap] & 1) > 0) | ~np.isfinite(cu["data"][ap])).mean())
            njy = fl * cu["mjy_sr_per_dn_s"] * cu["pixel_area_sr"] * 1e15
            noise = rms * np.sqrt(ap.sum()) * cu["mjy_sr_per_dn_s"] * cu["pixel_area_sr"] * 1e15
            m = ab(max(njy, 3 * noise)) + a0            # a 3-sigma floor: the limit when nothing is there
            mags.append(float(m)); bad.append(fb)
        mags = np.array(mags); bad = np.array(bad)
        ok = len(mags) >= 2 and np.all(np.isfinite(mags)) and np.all(bad < 0.2) and np.all(mags >= r["m_" + b] + 1.5)
        return dict(n_exp=len(mags), pix_mag_min=float(np.nanmin(mags)) if len(mags) else np.nan, pix_mag_max=float(np.nanmax(mags)) if len(mags) else np.nan,
                    masked_frac_max=float(np.nanmax(bad)) if len(bad) else np.nan, B_pix_ok=bool(ok))
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(one, [r for _, r in D.iterrows()]))
    D = finish(pd.concat([D, pd.DataFrame(res)], axis=1))
    D.to_csv(os.path.join(CD, "%s_B_triage.csv" % field), index=False)
    print("B triage: measured", int((D.n_exp >= 2).sum()), "stay", int(D.B_pix_ok.sum()), "masked>20%:", int((D.masked_frac_max >= 0.2).sum()),
          "source present (catalogue failure):", int(((D.pix_mag_min < D.apply(lambda r: r["m_" + r.band], axis=1) + 1.5) & (D.masked_frac_max < 0.2)).sum()))
else:
    cats = {}
    def catalogue(sv):
        if sv not in cats:
            try: cats[sv] = arch.load(field, sv)
            except Exception: cats[sv] = None
        return cats[sv]
    IMG = [("tmass", "K", 3.0, "tmass"), ("tmass", "H", 3.0, "tmass"), ("tmass", "J", 3.0, "tmass"), ("vhs", "K", 1.5, "vhs"), ("vhs", "J", 1.5, "vhs"),
           ("gcs", "K", 1.5, "gcs"), ("gcs", "H", 1.5, "gcs"), ("gcs", "J", 1.5, "gcs")]
    def one(r):
        out = {}; present = []; measured = 0
        for sv, b, rap, csv_ in IMG:
            ms = r.get("msyn_" + b, np.nan)
            if not np.isfinite(ms): continue
            C = catalogue(csv_)
            if C is None: continue
            near = C[(np.abs(C.ra - r.ra) * np.cos(np.radians(r.dec)) < 0.045) & (np.abs(C.dec - r.dec) < 0.045) & C["ok_" + b] & (C["e_" + b] < 0.07)]
            res = hips.forced(sv, b, r.ra, r.dec, near.ra.values, near.dec.values, near["m_" + b].values, rap, size_arcsec=240.0)
            k = "%s_%s" % (sv, b)
            if "error" in res: out[k + "_note"] = res["error"]; continue
            measured += 1
            out[k + "_mag"] = res["mag"]; out[k + "_snr"] = res["snr"]; out[k + "_lim3"] = res["lim3"]
            if res["snr"] >= 3 and res["mag"] < ms + 1.5: present.append(k)
            if res["lim3"] < ms + 1.5: out[k + "_note"] = "image too shallow to test"
        out["n_img"] = measured; out["present_in"] = ",".join(present); out["C_pix_ok"] = (measured > 0) and (len(present) == 0)
        return out
    with ThreadPoolExecutor(4) as ex:               # at most 4 concurrent requests to the image service
        res = list(ex.map(one, [r for _, r in D.iterrows()]))
    D = finish(pd.concat([D, pd.DataFrame(res)], axis=1))
    D.to_csv(os.path.join(CD, "%s_C_triage.csv" % field), index=False)
    print("C triage: with at least one image", int((D.n_img > 0).sum()), "stay", int(D.C_pix_ok.sum()), "present in an archival image:", int((D.present_in != "").sum()),
          "not checked (no image):", int((D.n_img == 0).sum()))
