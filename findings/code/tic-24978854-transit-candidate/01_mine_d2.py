"""D9 step 1: re-read D2's sector-97 results.jsonl (read-only) and list detections that fail at most the
out-of-transit shape rule P6 (the rule that removes rotational variables), for real and sign-flipped flux."""
import json, csv, math, sys, collections
D2 = "../d2mdwarf/"
RJ = 0.10045
samp = {r["ID"]: r for r in csv.DictReader(open(D2 + "sample.csv"))}
def fl(x):
    try: return float(x)
    except Exception: return float("nan")
def D(a, b): return bool(a) and a["sde"] >= 9 and a["snr"] >= 10 and a["nep3"] >= 2 and a["snr"] >= 1.5 * max(b["snr"] if b else 0, 0)
def Pfail(a, s):
    why = []; R, M = fl(s["rad"]), fl(s["mass"]); d = a["depth"]
    if not (d <= 0.06 and R * math.sqrt(max(d, 0)) <= 1.6 * RJ): why.append("P1")
    if a["d_odd"] == a["d_odd"] and a["d_even"] == a["d_even"] and abs(a["d_odd"] - a["d_even"]) / math.hypot(a["e_odd"], a["e_even"]) >= 3: why.append("P2")
    if not (a["sec_snr"] < 4 or a["sec_depth"] < 0.1 * d): why.append("P3")
    if R > 0 and M > 0:
        T0 = 13.0 / 24 * (a["P"] / 365.25) ** (1 / 3) * (M / R ** 3) ** (-1 / 3); a["durratio"] = a["dur"] / T0
        if not (0.2 * T0 <= a["dur"] <= 1.5 * T0): why.append("P4")
    else: why.append("P4n")
    if not (a.get("frac_ep_1p5", 0) >= 0.8 and a.get("max_share", 1) <= 0.7): why.append("P5")
    if not (a["shape"] == a["shape"] and a["shape"] >= 4): why.append("P6")
    return why
res = {}
for l in open(D2 + "results.jsonl"):
    try: r = json.loads(l)
    except Exception: continue
    if r.get("status") == "ok": res[r["tic"]] = r
det = [(r["tic"], r[sg]["P"], r[sg]["t0"]) for r in res.values() for sg, ot in (("real", "inv"), ("inv", "real")) if D(r[sg], r[ot])]
def common(tic, P, t0): return sum(1 for tc, p2, t2 in det if tc != tic and abs(p2 / P - 1) <= 0.02 and abs((t2 - t0 + 0.5 * P) % P - 0.5 * P) <= 0.15)
out = []; cnt = collections.Counter()
for r in res.values():
    for sign, a, b in (("real", r["real"], r["inv"]), ("ctrl", r["inv"], r["real"])):
        if not D(a, b): continue
        why = Pfail(a, samp[r["tic"]]); nc = common(r["tic"], a["P"], a["t0"])
        cnt[sign + ":" + "|".join(why)] += 1
        if set(why) <= {"P6"} and nc < 2 and (why or sign == "real"):
            s = samp[r["tic"]]
            out.append(dict(sign=sign, tic=r["tic"], Tmag=s["Tmag"], Teff=s["Teff"], rad=s["rad"], mass=s["mass"], ra=s["ra"], dec=s["dec"], gaia_dr2=s["GAIA"], P=a["P"], t0=a["t0"], dur=a["dur"], depth=a["depth"], snr=a["snr"], sde=a["sde"],
                            nep=a["nep3"], shape=a["shape"], sec_snr=a["sec_snr"], durratio=a.get("durratio"), max_share=a["max_share"], pfail="|".join(why), ncommon=nc))
print(len(res), "stars;", {k: v for k, v in cnt.items() if k.endswith(":") or k.endswith(":P6")})
w = csv.DictWriter(open("d2_s97_p6only.csv", "w"), fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
for o in sorted(out, key=lambda o: (o["sign"], float(o["Tmag"]))):
    print(o["sign"], o["tic"], o["Tmag"], "P=%.3f d=%.2fppt snr=%.1f sde=%.0f nep=%d shape=%.1f sec=%.1f dr=%.2f ms=%.2f %s" % (o["P"], 1e3 * o["depth"], o["snr"], o["sde"], o["nep"], o["shape"], o["sec_snr"], o["durratio"], o["max_share"], o["pfail"]))
