"""Step 4: apply the pre-written detection (D) and planet-like (P) rules of CRITERIA.txt to results.jsonl, for the
real flux and for the sign-flipped control, and test blind recovery of known TOIs / confirmed planets.
Usage: 04_select.py  -> flagged.csv, planetlike.csv, planetlike_ctrl.csv, summary.json"""
import json, csv, math, collections, os
RJ_RSUN = 0.10045
samp = {}
for r in csv.DictReader(open("sample.csv")): samp[r["ID"]] = r
def fl(x):
    try: return float(x)
    except Exception: return float("nan")
def D(a, b):
    """a = searched sign, b = the other sign."""
    if not a: return False
    return a["sde"] >= 9 and a["snr"] >= 10 and a["nep3"] >= 2 and a["snr"] >= 1.5 * max(b["snr"] if b else 0, 0)
def Pfail(a, s):
    why = []
    R, M = fl(s["rad"]), fl(s["mass"]); d = a["depth"]
    if not (d <= 0.06 and R * math.sqrt(max(d, 0)) <= 1.6 * RJ_RSUN): why.append("P1_size")
    if a["d_odd"] == a["d_odd"] and a["d_even"] == a["d_even"]:
        if abs(a["d_odd"] - a["d_even"]) / math.hypot(a["e_odd"], a["e_even"]) >= 3: why.append("P2_oddeven")
    if not (a["sec_snr"] < 4 or a["sec_depth"] < 0.1 * d): why.append("P3_secondary")
    if R == R and M == M and R > 0 and M > 0:
        rho = M / R ** 3; T0 = 13.0 / 24 * (a["P"] / 365.25) ** (1 / 3) * rho ** (-1 / 3)
        if not (0.2 * T0 <= a["dur"] <= 1.5 * T0): why.append("P4_duration")
    else: why.append("P4_no_density")
    if not (a.get("frac_ep_1p5", 0) >= 0.8 and a.get("max_share", 1) <= 0.7): why.append("P5_epochs")
    if not (a["shape"] == a["shape"] and a["shape"] >= 4): why.append("P6_shape")
    return why
st = collections.Counter(); flag, pl, plc = [], [], []; res = {}
pf = collections.Counter(); pfc = collections.Counter()
for l in open("results.jsonl"):
    try: r = json.loads(l)
    except Exception: continue
    st[r["status"]] += 1
    if r["status"] != "ok": continue
    res[r["tic"]] = r; s = samp[r["tic"]]
    for sign, a, b, out, cnt in (("real", r["real"], r["inv"], pl, pf), ("ctrl", r["inv"], r["real"], plc, pfc)):
        if not D(a, b): continue
        st["D_" + sign] += 1
        why = Pfail(a, s); cnt.update(why)
        row = dict(tic=r["tic"], Tmag=s["Tmag"], Teff=s["Teff"], rad=s["rad"], mass=s["mass"], ra=s["ra"], dec=s["dec"], gaia_dr2=s["GAIA"], sig=r["sig"], span=r["span"],
                   **{k: a.get(k, "") for k in ("P", "t0", "dur", "sde", "depth", "err", "snr", "nep3", "nep_meas", "frac_ep_1p5", "max_share", "d_odd", "e_odd", "d_even", "e_even", "sec_snr", "sec_depth", "sec_phase", "shape")},
                   rp_rjup=fl(s["rad"]) * math.sqrt(max(a["depth"], 0)) / RJ_RSUN, pfail="|".join(why), n_common_ephemeris=0)
        if sign == "real": flag.append(row)
        if not why: out.append(row); st["P_" + sign] += 1
# ---- P7 (added 2026-12-10 08:10 UTC after the first 135 stars gave three "planets" with the same period and epoch):
# a detection is a systematic if at least two other stars, real or control, are detected with the same period
# (within 2 per cent) and the same epoch (within 0.15 d). It only removes signals.
det = [(r["tic"], sg, r[sg]["P"], r[sg]["t0"]) for r in res.values() for sg, ot in (("real", "inv"), ("inv", "real")) if D(r[sg], r[ot])]
def common(tic, P, t0):
    n = 0
    for tc, sg, p2, t2 in det:
        if tc == tic or abs(p2 / P - 1) > 0.02: continue
        dt = (t2 - t0 + 0.5 * P) % P - 0.5 * P
        if abs(dt) <= 0.15: n += 1
    return n
for lst, cnt, key in ((pl, pf, "P_real"), (plc, pfc, "P_ctrl")):
    for row in list(lst):
        row["n_common_ephemeris"] = common(row["tic"], row["P"], row["t0"])
        if row["n_common_ephemeris"] >= 2: lst.remove(row); cnt["P7_common_ephemeris"] += 1; st[key] -= 1
for row in flag:
    row["n_common_ephemeris"] = common(row["tic"], row["P"], row["t0"])
    if not row["pfail"] and row["n_common_ephemeris"] >= 2: row["pfail"] = "P7_common_ephemeris"
# ---- blind recovery ----
known = collections.defaultdict(list)
for r in csv.DictReader(open("cats/toi.csv")):
    try: known[r["TIC ID"].strip()].append(("TOI " + r["TOI"], float(r["Period (days)"]), r["TFOPWG Disposition"]))
    except Exception: pass
for r in csv.DictReader(open("cats/nea.csv")):
    if r["tran_flag"] != "1": continue                      # transiting planets only: an RV planet cannot be recovered in photometry
    try: known[r["tic_id"].replace("TIC ", "").strip()].append((r["pl_name"], float(r["pl_orbper"]), "confirmed"))
    except Exception: pass
rec = []
for tic, r in res.items():
    if tic not in known: continue
    span = r["span"]
    for name, P, disp in known[tic]:
        if not (0.6 <= P <= span / 2) or disp in ("FP", "FA"): continue
        a = r["real"]; d = D(a, r["inv"]); pm = bool(a) and any(abs(a["P"] / P - m) < 0.01 * m for m in (1, 0.5, 2))
        rec.append(dict(tic=tic, name=name, P_cat=P, disp=disp, Tmag=samp[tic]["Tmag"], P_found=a["P"] if a else "", snr=a["snr"] if a else "", sde=a["sde"] if a else "", detected=int(d), period_match=int(pm), recovered=int(d and pm)))
seen = {}
for x in rec: seen.setdefault((x["tic"], round(x["P_cat"], 2)), x)      # TOI and confirmed-planet rows of the same signal count once
rec = list(seen.values())
def wr(name, rows):
    if rows:
        w = csv.DictWriter(open(name, "w"), fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    elif os.path.exists(name): os.remove(name)
wr("flagged.csv", flag); wr("planetlike.csv", pl); wr("planetlike_ctrl.csv", plc); wr("recovery.csv", rec)
S = dict(status=dict((k, v) for k, v in st.items() if not k.startswith(("D_", "P_"))), searched=st["ok"], D_real=st["D_real"], D_ctrl=st["D_ctrl"], P_real=st["P_real"], P_ctrl=st["P_ctrl"],
         P_fail_real=dict(pf), P_fail_ctrl=dict(pfc), known_signals_in_range=len(rec), known_detected=sum(x["detected"] for x in rec), known_recovered=sum(x["recovered"] for x in rec),
         known_recovered_planets_not_FP=[x["name"] for x in rec if x["recovered"]])
json.dump(S, open("summary.json", "w"), indent=1); print(json.dumps(S, indent=1))
