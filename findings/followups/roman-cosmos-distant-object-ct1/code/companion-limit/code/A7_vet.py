"""Part A, last step: (1) per-filter position of the highest peak of any target above threshold (fixed sky predicts a drift of minus the
target's motion between filters, a companion predicts none); (2) CT1 products: stack / residual cut-outs for both nights and the table of
injected-companion recovery. usage: A7_vet.py [sid ...]   (default: targets flagged in A6_summary.csv plus CT1 on both nights)
-> work/satellite/A7_vet.txt, A7_drift.csv, skydex/satellite/ct1-companion-limit/{ct1_companion_stacks.webp, ct1_injection_recovery.csv, ct1_summary.csv}"""
import sys, os, numpy as np, pandas as pd
sys.argv_saved = sys.argv[:]; want = [a for a in sys.argv[1:] if not a.startswith("-")]; sys.argv = ["A3_companions.py", "--sid", "__none__"]; sys.path.insert(0, "code/satellite")
import A3_companions as A
W = "work/satellite"; S = pd.read_csv(W + "/A6_summary.csv"); CT = ["1049_1112_r150_S35_001", "1049_1208_r150_S35_000"]; out = open(W + "/A7_vet.txt", "w")
def say(*a):
    s = " ".join(str(x) for x in a); print(s); out.write(s + "\n")
flag = S[(S.sn_out > S.T1) | (S.sn_in > S.T1in) | (S.zQ > S.T2)]; todo = want or list(dict.fromkeys(list(flag.sid) + CT)); rows = []
def prepare(sid):
    E = A.build(sid); f0 = [A.fitpos(e["O"], e) for e in E]; filt = {}
    for f in sorted(set(e["r"].filt for e in E)):
        ii = [i for i, e in enumerate(E) if e["r"].filt == f and np.isfinite(f0[i][0])]
        if not ii: continue
        w = np.array([1 / E[i]["Ferr"] ** 2 for i in ii]); filt[f] = (float(np.sum(w * np.array([f0[i][0] for i in ii])) / w.sum()), float(1 / np.sqrt(w.sum())))
    E = [e for i, e in enumerate(E) if e["r"].filt in filt and filt[e["r"].filt][0] > 3 * filt[e["r"].filt][1] and np.isfinite(f0[i][0])]
    for e in E: e["Ff"] = filt[e["r"].filt][0]; e["w"] = e["Ff"] / e["so"] ** 2
    imgs, fits, sh, good = A.register([e["O"] for e in E], E); return E, imgs, fits, filt
for sid in todo:
    s = S[S.sid == sid]
    if not len(s): say(sid, "not in A6_summary.csv"); continue
    s = s.iloc[0]; E, imgs, fits, filt = prepare(sid); M = A.model(E); res, R, D, SN, As = A.detect(imgs, E, M); r0 = E[0]["r"]; t = np.array([e["r"].t_h for e in E]); ww = np.array([e["w"] * e["Ff"] for e in E]); tm = np.sum(ww * t) / ww.sum()
    say("\n%s: %d exposures, stack S/N %.0f, rate (%.3f, %.3f) arcsec/h east, north; span %.2f h" % (sid, len(E), s.snr_stack, r0.rateE, r0.rateN, t.max() - t.min()))
    for zone in ("out", "in"):
        v = s["sn_" + zone]; thr = s.T1 if zone == "out" else s.T1in
        if not (v > thr) and sid not in CT: continue
        dE, dN = s["dE_" + zone], s["dN_" + zone]; x0 = int(round(-dE / A.PIX)) + A.NH; y0 = int(round(dN / A.PIX)) + A.NH
        say("  %s zone peak: S/N %.1f (threshold %.1f) at dE %+.2f dN %+.2f arcsec, flux ratio %.3f; halves %.1f / %.1f" % ("outer" if zone == "out" else "inner", v, thr, dE, dN, s["fr_" + zone], s["h1_" + zone], s["h2_" + zone]))
        pts = []
        for f in sorted(filt, key=lambda f: np.mean([e["r"].t_h for e in E if e["r"].filt == f])):
            ii = [i for i, e in enumerate(E) if e["r"].filt == f]
            if not ii: continue
            X = np.array([imgs[i] - res["a"] * E[i]["Ff"] * E[i]["M"] for i in ii]); w = np.array([1 / E[i]["so"] ** 2 for i in ii])[:, None, None]; fin = np.isfinite(X)
            I = np.where(fin, w * X, 0).sum(0) / np.maximum(np.where(fin, w, 0).sum(0), 1e-30); Mf = np.mean([E[i]["M"] for i in ii], axis=0); Dm = A.nanconv(I, Mf[::-1, ::-1]); v_ = Dm[A.OUTER]; sg = 1.4826 * np.median(np.abs(v_ - np.median(v_))); SNf = Dm / sg
            k = 12; sub = SNf[y0 - k:y0 + k + 1, x0 - k:x0 + k + 1]
            if sub.shape != (2 * k + 1, 2 * k + 1): continue
            j = np.unravel_index(np.argmax(sub), sub.shape); tf = float(np.mean(t[ii])); px = dict(sid=sid, zone=zone, filt=f, t_h=tf, nexp=len(ii), sn=float(sub[j]), dE=-(j[1] - k) * A.PIX, dN=(j[0] - k) * A.PIX,
                                                                                             fixed_dE=-r0.rateE * (tf - tm), fixed_dN=-r0.rateN * (tf - tm), flux_ratio=float(Dm[y0 - k + j[0], x0 - k + j[1]] / np.sum(Mf ** 2) / filt[f][0]))
            rows.append(px); pts.append(px); say("    %s t %.2f h: S/N %5.1f at offset (%+.2f, %+.2f) from the stack peak; a fixed source would sit at (%+.2f, %+.2f); flux ratio %.2f" % (f, tf, px["sn"], px["dE"], px["dN"], px["fixed_dE"], px["fixed_dN"], px["flux_ratio"]))
        g = [p for p in pts if p["sn"] >= 4.0]
        if len(g) >= 2:
            c0 = np.mean([[p["dE"] - p["fixed_dE"], p["dN"] - p["fixed_dN"]] for p in g], axis=0); rf = np.sqrt(np.mean([(p["dE"] - p["fixed_dE"] - c0[0]) ** 2 + (p["dN"] - p["fixed_dN"] - c0[1]) ** 2 for p in g]))
            c1 = np.mean([[p["dE"], p["dN"]] for p in g], axis=0); rc = np.sqrt(np.mean([(p["dE"] - c1[0]) ** 2 + (p["dN"] - c1[1]) ** 2 for p in g])); span = np.hypot(r0.rateE, r0.rateN) * (max(p["t_h"] for p in g) - min(p["t_h"] for p in g))
            say("    filters with S/N >= 4: %d; rms about a fixed-sky track %.3f arcsec, about a co-moving point %.3f arcsec (drift expected for a fixed source over these filters: %.2f arcsec) -> %s" % (
                len(g), rf, rc, span, "fixed source" if rf < 0.6 * rc else ("co-moving" if rc < 0.6 * rf and span > 0.15 else "undecided")))
        else: say("    fewer than two filters with S/N >= 4 at this place: no drift test")
pd.DataFrame(rows).to_csv(W + "/A7_drift.csv", index=False)
# CT1 products
od = "skydex/satellite/ct1-companion-limit"; os.makedirs(od, exist_ok=True)
try:
    from PIL import Image
    tiles = []
    for sid in CT:
        z = np.load("%s/A3/%s.npz" % (W, sid)); St = z["S"].astype(float); Rr = z["R"].astype(float)
        for im in (St, Rr):
            v = im[np.isfinite(im)]; far = 1.4826 * np.median(np.abs(v - np.median(v))); a = np.arcsinh((np.nan_to_num(im) - np.median(v)) / (3 * far)); lo, hi = -1.0, np.arcsinh(np.nanmax(St) / (3 * far) * 0.6)
            g = np.clip((a - lo) / (hi - lo), 0, 1)[::-1]                              # north up (row 0 = north), east left
            tiles.append(Image.fromarray((255 * g).astype(np.uint8)).resize((256, 256), Image.NEAREST))
    canvas = Image.new("L", (512, 512)); [canvas.paste(tl, ((i % 2) * 256, (i // 2) * 256)) for i, tl in enumerate(tiles)]; canvas.save(od + "/ct1_companion_stacks.webp", quality=82); say("\nwrote", od + "/ct1_companion_stacks.webp", os.path.getsize(od + "/ct1_companion_stacks.webp"), "bytes (top: 2026-11-12, bottom: 2026-12-08; left: stack in the object's frame, right: after subtracting the scaled PSF model; 6.7 arcsec on a side, N up, E left)")
except Exception as e: say("cut-out image FAILED:", repr(e)[:200])
import glob
I = pd.concat([pd.read_csv(f) for f in glob.glob(W + "/A3/inject_*.csv")]); I = I[I.sid.isin(CT)].merge(S[["sid", "T1", "T1in", "T2", "zref", "fq_med", "fq_mad"]], on="sid")
I["recovered"] = np.where(I.kind == "wide", I.sn_at >= np.where(I.sep < 0.5, I.T1in, I.T1), (I.Q - I.fq_med) / I.fq_mad.clip(lower=0.01) > np.maximum(I.T2, I.zref))
tab = I.groupby(["sid", "kind", "sep", "dm"]).agg(trials=("recovered", "size"), recovered_fraction=("recovered", "mean"), median_sn=("sn_at", "median"), median_Q=("Q", "median")).reset_index()
tab["night"] = tab.sid.map({CT[0]: "2026-11-12", CT[1]: "2026-12-08"}); tab["test"] = tab.kind.map({"wide": "resolved (detection map)", "close": "blended (single-PSF chi-square)"})
tab[["night", "test", "sep", "dm", "trials", "recovered_fraction", "median_sn", "median_Q"]].round(3).to_csv(od + "/ct1_injection_recovery.csv", index=False)
S[S.sid.isin(CT)].round(4).to_csv(od + "/ct1_summary.csv", index=False); say("wrote", od + "/ct1_injection_recovery.csv", "and ct1_summary.csv")
