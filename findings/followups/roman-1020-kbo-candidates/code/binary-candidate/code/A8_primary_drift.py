"""Does the primary itself move as its track says? For every target, the mean image of each filter (one short block in time) in the frame
of the track, not registered; position of the brightest matched-filter peak within 0.6 arcsec of the track position. A real mover on its
track stays at the centre in every filter (drift fraction k = 0); a source fixed on the sky drifts by minus the track motion (k = 1).
k and its error come from a weighted linear fit  offset = c + k * (fixed-sky prediction)  over the filters with S/N >= 4.
usage: A8_primary_drift.py [--part i/n]  -> work/satellite/A8_primary_drift_<i>_<n>.csv (one row per target), A8_primary_filters_<i>_<n>.csv"""
import sys, numpy as np, pandas as pd
part = sys.argv[sys.argv.index("--part") + 1] if "--part" in sys.argv else "0/1"; pi, pn = [int(v) for v in part.split("/")]
sys.argv = ["A3_companions.py", "--sid", "__none__"]; sys.path.insert(0, "code/satellite")
import A3_companions as A
W = "work/satellite"; S = pd.read_csv(W + "/A6_summary.csv"); rows = []; frows = []; k0 = int(round(0.6 / A.PIX)); NH = A.NH
for sid in sorted(S.sid)[pi::pn]:
    E = A.build(sid)
    if len(E) < 3: continue
    r0 = E[0]["r"]; t = np.array([e["r"].t_h for e in E]); pts = []
    for f in sorted(set(e["r"].filt for e in E)):
        ii = [i for i, e in enumerate(E) if e["r"].filt == f]; X = np.array([E[i]["O"] for i in ii]); w = np.array([1 / E[i]["so"] ** 2 for i in ii])[:, None, None]; fin = np.isfinite(X)
        I = np.where(fin, w * X, 0).sum(0) / np.maximum(np.where(fin, w, 0).sum(0), 1e-30); Mf = np.mean([E[i]["M"] for i in ii], axis=0); Dm = A.nanconv(I, Mf[::-1, ::-1]); v = Dm[A.OUTER]; sg = 1.4826 * np.median(np.abs(v - np.median(v)))
        sub = (Dm / sg)[NH - k0:NH + k0 + 1, NH - k0:NH + k0 + 1]; yy, xx = np.mgrid[-k0:k0 + 1, -k0:k0 + 1]; sub = np.where(np.hypot(yy, xx) <= k0, sub, -np.inf); j = np.unravel_index(np.argmax(sub), sub.shape)
        # parabolic refinement of the peak
        y, x = j; dy = dx = 0.0
        if 0 < y < 2 * k0 and 0 < x < 2 * k0 and np.isfinite(sub[y - 1:y + 2, x - 1:x + 2]).all():
            a, b, c = sub[y, x - 1], sub[y, x], sub[y, x + 1]; dx = 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) != 0 else 0.0; a, c = sub[y - 1, x], sub[y + 1, x]; dy = 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) != 0 else 0.0
        pts.append(dict(sid=sid, filt=f, t_h=float(np.mean(t[ii])), nexp=len(ii), sn=float(sub[j]), dE=-(x - k0 + dx) * A.PIX, dN=(y - k0 + dy) * A.PIX, sn_centre=float((Dm / sg)[NH, NH])))
    g = [p for p in pts if p["sn"] >= 4.0]; frows += pts; row = dict(sid=sid, nfilt=len(pts), nfilt_sn4=len(g), rate=float(np.hypot(r0.rateE, r0.rateN)), k=np.nan, k_err=np.nan, rms_k0=np.nan, rms_k1=np.nan, lever=np.nan)
    if len(g) >= 3:
        tm = np.mean([p["t_h"] for p in g]); pe = np.array([-r0.rateE * (p["t_h"] - tm) for p in g]); pn_ = np.array([-r0.rateN * (p["t_h"] - tm) for p in g]); oe = np.array([p["dE"] for p in g]); on = np.array([p["dN"] for p in g])
        sg_ = np.array([0.12 / p["sn"] * 2.0 + 0.01 for p in g]); wt = 1 / sg_ ** 2                                    # position error ~ FWHM / S/N (FWHM of the filtered peak ~0.24 arcsec)
        oe0 = oe - np.sum(wt * oe) / wt.sum(); on0 = on - np.sum(wt * on) / wt.sum(); pe0 = pe - np.sum(wt * pe) / wt.sum(); pn0 = pn_ - np.sum(wt * pn_) / wt.sum(); den = np.sum(wt * (pe0 ** 2 + pn0 ** 2))
        if den > 0:
            k = np.sum(wt * (oe0 * pe0 + on0 * pn0)) / den; row.update(k=float(k), k_err=float(1 / np.sqrt(den)), rms_k0=float(np.sqrt(np.mean(oe0 ** 2 + on0 ** 2))), rms_k1=float(np.sqrt(np.mean((oe0 - pe0) ** 2 + (on0 - pn0) ** 2))),
                                                                   lever=float(np.hypot(r0.rateE, r0.rateN) * (max(p["t_h"] for p in g) - min(p["t_h"] for p in g))))
    rows.append(row); print("%s filters %d (S/N>=4: %d) lever %.2f\" k = %.2f +- %.2f  rms(k=0) %.3f rms(k=1) %.3f" % (sid, len(pts), len(g), row["lever"], row["k"], row["k_err"], row["rms_k0"], row["rms_k1"]), flush=True)
tag = "%d_%d" % (pi, pn); pd.DataFrame(rows).to_csv("%s/A8_primary_drift_%s.csv" % (W, tag), index=False); pd.DataFrame(frows).to_csv("%s/A8_primary_filters_%s.csv" % (W, tag), index=False)
