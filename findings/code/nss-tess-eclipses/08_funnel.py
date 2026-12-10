"""Step 8: funnel. Joins flagged.csv + known_bulk.csv, (stage 'cands') writes the not-yet-known stars for vetting,
(stage 'apply') applies the vetting criteria to vet.csv (+ diff.csv) and writes survivors.csv and funnel.json.
Criteria were written down on 2026-12-09 20:18 EST, after a 12-star test of the vetting code on known
eclipsing binaries and before any unknown candidate had been vetted:
  V1 >= 3 measured eclipse epochs, and >= 80 per cent of measured epochs show a > 3 sigma dip
  V2 QLP box depth / error >= 10
  V3 first-half and second-half depths each >= 4 sigma, ratio within [0.5, 2]
  V4 odd and even epochs each >= 4 sigma
  V5 independent reduction (TESS-SPOC / SPOC light curve; if none exists, our own TESSCut aperture photometry):
     depth >= 5 sigma and within [0.5, 2] x the QLP depth
  V6 difference image: peak >= 5 x the null-image scatter and centroid <= 1.0 TESS pixel (21 arcsec) from the target
  V7 box duration / period <= 0.2
"""
import csv, sys, json, collections, os
class _F(float):
    """float whose division by zero gives nan, so a missing or zero error fails a criterion instead of crashing"""
    def __truediv__(self, o):
        try: return _F(float(self) / float(o))
        except ZeroDivisionError: return _F("nan")
def f(r, k):
    try: return _F(r[k])
    except Exception: return _F("nan")
stage = sys.argv[1]
fl = {r["tic"]: r for r in csv.DictReader(open("flagged.csv")) if r["which"] == "real"}
kb = {r["tic"]: r for r in csv.DictReader(open("known_bulk.csv"))}
samp = {}
for r in csv.DictReader(open("sample.csv")):
    if r["tic"] and r["tic"] not in samp: samp[r["tic"]] = r
if stage == "ctrl":
    rows = []
    for r in csv.DictReader(open("flagged.csv")):
        if r["which"] == "control": r["ra"] = samp[r["tic"]]["ra"]; r["dec"] = samp[r["tic"]]["dec"]; rows.append(r)
    w = csv.DictWriter(open("cands_ctrl.csv", "w"), fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print("control hits ->cands_ctrl.csv", len(rows))
elif stage == "cands":
    rows = []
    for tic, r in fl.items():
        k = kb.get(tic)
        if k is None or k["lookup_error"] == "1" or k["known"]: continue
        d = dict(r); d["ra"] = samp[tic]["ra"]; d["dec"] = samp[tic]["dec"]; rows.append(d)
    w = csv.DictWriter(open("cands.csv", "w"), fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print("flagged", len(fl), "checked", len(kb), "unknown ->cands.csv", len(rows))
else:
    vetfile = sys.argv[2] if len(sys.argv) > 2 else "vet.csv"
    # vet files are caches and may hold stars outside the current selection: keep only the current candidates
    cur = {r["tic"] for r in csv.DictReader(open("cands.csv" if vetfile == "vet.csv" else "cands_ctrl.csv"))}
    vet = {r["tic"]: r for r in csv.DictReader(open(vetfile)) if r["tic"] in cur}
    if vetfile != "vet.csv":      # control run: only count how many pass the light-curve criteria
        import math
        npass = 0; kbc = {r["tic"]: r for r in csv.DictReader(open("known_bulk_ctrl.csv"))} if os.path.exists("known_bulk_ctrl.csv") else {}
        rows = []
        for tic, v in vet.items():
            if v["status"] != "ok": continue
            nm, n3 = f(v, "n_ep_meas"), f(v, "n_ep_3sig"); h1, h2 = f(v, "depth_h1"), f(v, "depth_h2")
            ok = (nm >= 3 and n3 >= 0.8 * nm) and f(v, "depth") / f(v, "depth_err") >= 10 and (h1 / f(v, "err_h1") >= 4 and h2 / f(v, "err_h2") >= 4 and 0.5 <= h1 / h2 <= 2) \
                 and (f(v, "depth_odd") / f(v, "err_odd") >= 4 and f(v, "depth_even") / f(v, "err_even") >= 4) and f(v, "dur") / f(v, "P") <= 0.2
            npass += bool(ok)
            if ok and tic in kbc and not kbc[tic]["known"]:
                v["ra"] = samp[tic]["ra"]; v["dec"] = samp[tic]["dec"]; rows.append(v)
        keys = []
        for r in rows:
            for k in r:
                if k not in keys: keys.append(k)
        if rows:
            w = csv.DictWriter(open("pre_survivors_ctrl.csv", "w"), fieldnames=keys); w.writeheader(); w.writerows(rows)
        json.dump(dict(control_vetted=len(vet), control_pass_lc=npass, control_pass_lc_and_not_in_first_pass_catalogues=len(rows)), open("funnel_control.json", "w"))
        print("control vetted", len(vet), "pass LC criteria", npass, "of which not catalogued at first pass", len(rows)); sys.exit()
    try: dif = {r["tic"]: r for r in csv.DictReader(open("diff.csv"))}
    except FileNotFoundError: dif = {}
    fails = collections.Counter(); out = []; pre = []
    for tic, v in vet.items():
        why = []
        if v["status"] != "ok": why.append("no_data")
        else:
            nm, n3 = f(v, "n_ep_meas"), f(v, "n_ep_3sig")
            if not (nm >= 3 and n3 >= 0.8 * nm): why.append("V1")
            if not f(v, "depth") / f(v, "depth_err") >= 10: why.append("V2")
            h1, h2 = f(v, "depth_h1"), f(v, "depth_h2")
            if not (h1 / f(v, "err_h1") >= 4 and h2 / f(v, "err_h2") >= 4 and 0.5 <= h1 / h2 <= 2): why.append("V3")
            if not (f(v, "depth_odd") / f(v, "err_odd") >= 4 and f(v, "depth_even") / f(v, "err_even") >= 4): why.append("V4")
            if not f(v, "dur") / f(v, "P") <= 0.2: why.append("V7")
        v["fail_lc"] = "|".join(why)
        if not why: pre.append(v)
        d = dif.get(tic)
        if not why and dif:
            if d is None: why.append("V6_missing")
            else:
                sd, se = f(v, "spoc_depth"), f(v, "spoc_err"); src = "SPOC-family light curve"
                if not sd == sd: sd, se = f(d, "cut_depth"), f(d, "cut_err"); src = "TESSCut 3x3 aperture (this work)"
                v["second_depth"], v["second_err"], v["second_src"] = sd, se, src
                if not (sd / se >= 5 and 0.5 <= sd / f(v, "depth") <= 2): why.append("V5")
                if d.get("di_status") != "ok": why.append("V6_" + d.get("di_status", "none").split()[0])
                elif not (f(d, "di_peak_snr") >= 5 and f(d, "di_off_pix") <= 1.0): why.append("V6")
                v.update({k: d[k] for k in d if k != "tic"})
        v["fail"] = "|".join(why)
        for x in why: fails[x] += 1
        if not why and dif: out.append(v)
    keys = []
    for r in pre:
        for k in r:
            if k not in keys: keys.append(k)
    for r in pre: r["ra"] = samp[r["tic"]]["ra"]; r["dec"] = samp[r["tic"]]["dec"]
    w = csv.DictWriter(open("pre_survivors.csv", "w"), fieldnames=keys + ["ra", "dec"], extrasaction="ignore"); w.writeheader(); w.writerows(pre)
    if out:
        keys = []
        for r in out:
            for k in r:
                if k not in keys: keys.append(k)
        w = csv.DictWriter(open("survivors.csv", "w"), fieldnames=keys, extrasaction="ignore"); w.writeheader(); w.writerows(out)
    json.dump(dict(vetted=len(vet), pass_lc=len(pre), pass_all=len(out), fail_counts=dict(fails)), open("funnel.json", "w"), indent=1)
    print("vetted", len(vet), "pass LC criteria", len(pre), "pass all", len(out), dict(fails))
