"""Step 4: apply the detection rule to results.jsonl, on the real and on the sign-flipped (control) run,
and measure blind recovery of TESS EB catalogue (Prsa+ 2022) members that are in the sample.
Rule (fixed 2026-12-09 before any candidate was inspected; thresholds picked from a 25-star smoke test):
  S(sign) = largest box depth S/N among {blind chunked BLS, fold near Gaia P x (0.5,1,2)} with >= 2 eclipse epochs
  flag    = S(real) >= 12 and S(real) >= 2 * S(control)
  control flag = the same with the signs swapped.
Usage: 04_select.py [pmax] [tier]   -> flagged.csv, summary.json"""
import json, sys, csv, numpy as np
SNR, RATIO = 12.0, 2.0
def S(side):
    best = (0.0, None, None)
    for k in ("bls", "gaia"):
        r = side.get(k)
        if r and r["ntr"] >= 2 and r["snr"] > best[0]: best = (r["snr"], k, r)
    return best
def main(pmax=1e9, write=True, tier=None):
    # tier="simbad": only stars whose TIC came from SIMBAD identifiers (the first, frozen tranche of the sample)
    how = {r["tic"]: r["tic_how"] for r in csv.DictReader(open("sample.csv")) if r["tic"]} if tier else {}
    prsa = {}
    for l in open("cats/prsa22.tsv"):
        p = l.rstrip("\n").split("\t")
        if len(p) >= 4 and p[0].strip().isdigit(): prsa[str(int(p[0]))] = (float(p[2]) if p[2].strip() else np.nan, float(p[3]) if p[3].strip() else np.nan)
    n = dict(searched=0, nodata=0, error=0, flag_real=0, flag_ctrl=0, prsa_in=0, prsa_rec=0, prsa_det_in=0, prsa_det_rec=0, prsa_pmatch=0)
    out = []; missed = []; lastP = 0
    for l in open("results.jsonl"):
        r = json.loads(l)
        if r["Pg"] > pmax: continue
        if tier and how.get(r["tic"]) != tier: continue
        lastP = max(lastP, r["Pg"])
        if r["status"] != "ok":
            n["nodata" if r["status"] == "nodata" else "error"] += 1; continue
        n["searched"] += 1
        sr, kr, br = S(r["real"]); si, ki, bi = S(r["inv"])
        fr = sr >= SNR and sr >= RATIO * si
        fc = si >= SNR and si >= RATIO * sr
        n["flag_real"] += fr; n["flag_ctrl"] += fc
        inp = r["tic"] in prsa
        if inp:
            n["prsa_in"] += 1; n["prsa_rec"] += fr
            Pc, morph = prsa[r["tic"]]
            if morph < 0.5: n["prsa_det_in"] += 1; n["prsa_det_rec"] += fr
            if fr:
                q = br["P"] / Pc
                n["prsa_pmatch"] += any(abs(q - k) < 0.02 * k for k in (0.5, 1, 2, 1/3, 3, 0.25, 4))
            else: missed.append((r["tic"], Pc, morph, round(sr, 1), round(si, 1)))
        if fr or fc:
            b = br if fr else bi
            out.append(dict(tic=r["tic"], source_id=r["source_id"], type=r["type"], Pg=r["Pg"], which="real" if fr else "control",
                            via=kr if fr else ki, P=b["P"], t0=b["t0"], dur=b["dur"], depth=b["depth"], snr=b["snr"], ntr=b["ntr"],
                            fac=b.get("fac", ""), s_real=sr, s_ctrl=si, ndip_real=r["real"]["ndip"], ndip_ctrl=r["inv"]["ndip"],
                            sig=r["real"]["sig"], nsec=len(r["sectors"]), in_prsa22=int(inp)))
    n["max_Pg_done"] = lastP
    if write:
        w = csv.DictWriter(open("flagged.csv", "w"), fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
        json.dump(dict(counts=n, rule=dict(snr=SNR, ratio=RATIO), prsa_missed=missed), open("summary.json", "w"), indent=1)
    return n, out, missed
if __name__ == "__main__":
    n, out, missed = main(float(sys.argv[1]) if len(sys.argv) > 1 else 1e9, tier=sys.argv[2] if len(sys.argv) > 2 else None)
    print(json.dumps(n, indent=1)); print("missed Prsa (tic, P, morph, S_real, S_ctrl):", missed[:40])
