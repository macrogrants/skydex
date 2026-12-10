"""Step 11: final assembly. Applies V5 (independent reduction) and V6 (difference image) to the stars that are
still unknown after both known-object passes, runs the remaining per-candidate lookups (Gaia neighbours, arXiv,
live VSX, Kostov+ 2025 through VizieR if reachable), and writes catalog.csv, dropped.csv, counts.json and the
flagship phase curve. Every number quoted in the finding comes from counts.json.
Usage: 11_assemble.py <pmax or 'all'>"""
import csv, sys, os, json, math, time, re, collections, datetime, requests, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tap import tap, GAIA, UA
import importlib
def F(r, k):
    try: return float(r[k])
    except Exception: return float("nan")
def jload(p, d=None):
    return json.load(open(p)) if os.path.exists(p) else (d if d is not None else {})
samp = {}
for r in csv.DictReader(open("sample.csv")):
    if r["tic"] and r["tic"] not in samp: samp[r["tic"]] = r
fl = {r["tic"]: r for r in csv.DictReader(open("flagged.csv")) if r["which"] == "real"}
unk = list(csv.DictReader(open("unknown2.csv")))
dif = {r["tic"]: r for r in csv.DictReader(open("diff.csv"))}
k2 = {r["tic"]: r for r in csv.DictReader(open("known2.csv"))}
kb = {r["tic"]: r for r in csv.DictReader(open("known_bulk.csv"))}
C = collections.OrderedDict(); C["assembled_utc"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
S = jload("summary.json"); C["search"] = S["counts"]; C["detection_rule"] = S["rule"]
C["sample_rows"] = sum(1 for _ in open("sample_gaia.csv")) - 1
C["sample_sources"] = len({r["source_id"] for r in csv.DictReader(open("sample_gaia.csv"))})
C["sample_sources_in_frozen_tranche"] = len({r["source_id"] for r in csv.DictReader(open("sample.csv")) if r["tic"] and r["tic_how"] == "simbad"})
C["sample_sources_in_frozen_tranche_within_pmax"] = len({r["source_id"] for r in csv.DictReader(open("sample.csv")) if r["tic"] and r["tic_how"] == "simbad" and float(r["period"]) <= (1e9 if sys.argv[1] == "all" else float(sys.argv[1]))})
C["known_first_pass"] = dict(flagged=len(kb), known=sum(1 for r in kb.values() if r["known"]), unknown=sum(1 for r in kb.values() if not r["known"]),
                             by_source=dict(collections.Counter(s for r in kb.values() for s in r["known"].split("|") if s)))
C["vetting"] = jload("funnel.json"); C["control_vetting"] = jload("funnel_control.json")
if os.path.exists("known2_ctrl.csv"):
    kc = list(csv.DictReader(open("known2_ctrl.csv"))); pc_ = {r["tic"]: r for r in csv.DictReader(open("pre_survivors_ctrl.csv"))}
    cu = [r for r in kc if not r["known2"] and not r["lookup_errors"]]
    # V5 on the control: the sign-flipped box must also be present in the sign-flipped SPOC-family light curve
    def v5(r):
        v = pc_[r["tic"]]; sd, se = F(v, "spoc_depth"), F(v, "spoc_err")
        return (sd != sd) or (se > 0 and sd / se >= 5 and 0.5 <= sd / F(v, "depth") <= 2)     # no SPOC product: not testable, counted as passing
    C["control_second_pass"] = dict(checked=len(kc), known=sum(1 for r in kc if r["known2"]), errors=sum(1 for r in kc if r["lookup_errors"]), unknown=len(cu),
                                    unknown_passing_V5_where_testable=sum(1 for r in cu if v5(r)))
C["known_second_pass"] = dict(checked=len(k2), known=sum(1 for r in k2.values() if r["known2"]), errors=sum(1 for r in k2.values() if r["lookup_errors"]), unknown=len(unk),
                              by_source=dict(collections.Counter(s for r in k2.values() for s in r["known2"].split("|") if s)))
# ---- V5 / V6 ----
keep, drop = [], []
for v in unk:
    d = dif.get(v["tic"]); why = []
    if d is None or d.get("di_status") != "ok": why.append("V6_no_difference_image")
    else:
        sd, se = F(v, "spoc_depth"), F(v, "spoc_err"); src = "SPOC-family light curve (MAST)"
        if not sd == sd: sd, se, src = F(d, "cut_depth"), F(d, "cut_err"), "TESSCut 3x3-pixel aperture (this work)"
        v["second_depth"], v["second_err"], v["second_src"] = sd, se, src
        if not (se > 0 and sd / se >= 5 and 0.5 <= sd / F(v, "depth") <= 2): why.append("V5_second_reduction")
        if not (F(d, "di_peak_snr") >= 5 and F(d, "di_off_pix") <= 1.0): why.append("V6_difference_image")
        v.update({k: d[k] for k in d if k != "tic"})
    v["drop_reason"] = "|".join(why); (drop if why else keep).append(v)
C["V5_V6"] = dict(input=len(unk), passed=len(keep), failed=dict(collections.Counter(x for v in drop for x in v["drop_reason"].split("|"))))
# ---- period class against the Gaia orbit ----
for v in keep:
    s = samp[v["tic"]]; Pg = float(s["period"]); q = F(v, "P") / Pg; cls = "differs from Gaia period"
    for m, nm in ((1, "equals Gaia period"), (0.5, "half the Gaia period"), (2, "twice the Gaia period")):
        if abs(q - m) < 0.01 * m: cls = nm
    v["period_class"], v["P_ratio"] = cls, q
# ---- Gaia DR3 neighbours able to produce the depth ----
nc = jload("neigh_cache.json")
for v in keep:
    if v["tic"] in nc: continue
    s = samp[v["tic"]]; ra, dec, G = float(s["ra"]), float(s["dec"]), float(s["phot_g_mean_mag"])
    try:
        t = tap(GAIA, f"SELECT source_id, phot_g_mean_mag, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra}, {dec}))*3600 AS d FROM gaiadr3.gaia_source "
                      f"WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {42/3600.0})) AND phot_g_mean_mag < {G + 8}", tries=3)
        nc[v["tic"]] = [(str(r["source_id"]), float(r["phot_g_mean_mag"]), float(r["d"])) for r in t if str(r["source_id"]) != v["source_id"]]
    except Exception as e:
        nc[v["tic"]] = "error"
    json.dump(nc, open("neigh_cache.json", "w"))
for v in keep:
    s = samp[v["tic"]]; G = float(s["phot_g_mean_mag"]); n = nc[v["tic"]]
    if n == "error": v["neigh_status"] = "error"; continue
    cap = []
    for sid, g, d in n:
        fr = 10 ** (-0.4 * (g - G))                       # neighbour / target flux
        if fr / (1 + fr) >= F(v, "depth"): cap.append((d, g))
    v["neigh_status"] = "ok"; v["n_blend_capable_42as"] = len(cap); v["n_blend_capable_21as"] = sum(1 for d, g in cap if d <= 21)
    v["nearest_blend_capable"] = "" if not cap else "%.1f arcsec, G=%.1f" % min(cap)
# rule added 2026-12-09 21:10 EST, before any final candidate had been looked at: a star whose eclipse period does not
# match the Gaia orbit is kept only if no Gaia source able to produce the depth lies within one TESS pixel (21 arcsec)
k3 = []
for v in keep:
    if v.get("neigh_status") != "ok": v["drop_reason"] = "neighbour_lookup_error"; drop.append(v)
    elif v["period_class"] == "differs from Gaia period" and v["n_blend_capable_21as"] > 0: v["drop_reason"] = "blend_capable_neighbour_within_21as_and_period_mismatch"; drop.append(v)
    else: k3.append(v)
C["blend_rule"] = dict(input=len(keep), passed=len(k3)); keep = k3
# ---- arXiv by identifier ----
ax = jload("arxiv_cache.json")
def arxiv(q):
    try:
        r = requests.get("https://export.arxiv.org/api/query", params={"search_query": q, "max_results": 5}, headers=UA, timeout=40)
        if r.status_code != 200 or "<feed" not in r.text: return ["error", f"HTTP {r.status_code}"]
        tt = re.findall(r"<entry>.*?<id>(.*?)</id>.*?<title>(.*?)</title>", r.text, re.S)
        return ["match" if tt else "no_match", "; ".join(f"{a.split('/')[-1]} {' '.join(b.split())[:70]}" for a, b in tt)]
    except Exception as e:
        return ["error", repr(e)[:80]]
ctrl = arxiv('all:"TIC 470710327"'); time.sleep(3.2); ctrl0 = arxiv('all:"TIC 999999999999"'); time.sleep(3.2)
C["arxiv_controls"] = dict(positive_TIC_470710327=ctrl, negative=ctrl0); ax_ok = ctrl[0] == "match" and ctrl0[0] == "no_match"
for v in keep:
    if not ax_ok: v["arxiv_status"], v["arxiv"] = "error", "control failed"; continue
    if ax.get(v["tic"], ["error"])[0] == "error":
        ax[v["tic"]] = arxiv(f'all:"TIC {v["tic"]}" OR all:"Gaia DR3 {v["source_id"]}"'); time.sleep(3.2)
        json.dump(ax, open("arxiv_cache.json", "w"))
    v["arxiv_status"], v["arxiv"] = ax[v["tic"]]
# ---- live VSX (the API answered ~160 requests, then put up a bot challenge; we only try politely, never work around it) ----
vx = jload("vsxlive_cache.json")
def vsx_live(ra, dec, rad=10.0):
    try:
        r = requests.get("https://vsx.aavso.org/index.php", params=dict(view="api.list", ra=ra, dec=dec, radius=rad / 3600.0, format="json"), headers=UA, timeout=40)
        if r.status_code != 200 or not r.text.lstrip().startswith("{"): return ["error", "bot challenge / HTTP %s" % r.status_code]
        o = r.json()["VSXObjects"]
        if not o: return ["no_match", ""]
        o = o["VSXObject"]; o = o if isinstance(o, list) else [o]
        return ["match", "; ".join(f"{x.get('Name')} [{x.get('VariabilityType')}] P={x.get('Period')}" for x in o)]
    except Exception as e:
        return ["error", repr(e)[:80]]
pc = vsx_live(116.54204006622017, -16.10076483889331); C["vsx_live_positive_control_FU_Pup"] = pc
for v in keep:
    if pc[0] != "match": v["vsx_live_status"], v["vsx_live"] = "error", "live API unavailable to this client (bot challenge); snapshot 2026-10-18 used"; continue
    if vx.get(v["tic"], ["error"])[0] == "error":
        vx[v["tic"]] = vsx_live(float(samp[v["tic"]]["ra"]), float(samp[v["tic"]]["dec"])); time.sleep(5)
        json.dump(vx, open("vsxlive_cache.json", "w"))
    v["vsx_live_status"], v["vsx_live"] = vx[v["tic"]]
k4 = []
for v in keep:
    if v["arxiv_status"] == "match": v["drop_reason"] = "arXiv_identifier_match: " + v["arxiv"]; drop.append(v)
    elif v["vsx_live_status"] == "match": v["drop_reason"] = "VSX_live: " + v["vsx_live"]; drop.append(v)
    else: k4.append(v)
C["arxiv_vsx_live"] = dict(input=len(keep), passed=len(k4), arxiv_errors=sum(1 for v in k4 if v["arxiv_status"] == "error"), vsx_live_errors=sum(1 for v in k4 if v["vsx_live_status"] == "error")); keep = k4
# ---- Kostov+ 2025 (ApJS 279, 50) through VizieR, if any host answers ----
kst = "error: VizieR unreachable"
for host in ("vizier.cds.unistra.fr", "vizier.cfa.harvard.edu"):
    try:
        r = requests.get(f"https://{host}/viz-bin/asu-tsv", params={"-source": "J/ApJS/279/50", "-out.max": "3"}, headers=UA, timeout=50)
        if r.status_code == 200 and "rror" not in r.text[:3000] and "#Column" in r.text: kst = "reachable:" + host; break
    except Exception: pass
C["kostov2025_vizier"] = kst
# ---- outputs ----
keep.sort(key=lambda v: float(samp[v["tic"]]["period"]))
cat = []
for v in keep:
    s = samp[v["tic"]]; k = k2[v["tic"]]
    cat.append(collections.OrderedDict(
        tic=v["tic"], gaia_dr3_source_id=v["source_id"], ra_deg=s["ra"], dec_deg=s["dec"], phot_g_mean_mag=s["phot_g_mean_mag"], bp_rp=s["bp_rp"],
        nss_solution_type=s["nss_solution_type"], gaia_period_d=s["period"], gaia_period_error_d=s["period_error"], gaia_eccentricity=s["eccentricity"],
        gaia_k1_kms=s["semi_amplitude_primary"], gaia_nss_significance=s["significance"],
        tess_period_d="%.6f" % F(v, "P"), tess_t0_btjd="%.4f" % F(v, "t0"), box_duration_h="%.2f" % (24 * F(v, "dur")), period_ratio_tess_over_gaia="%.5f" % v["P_ratio"], period_class=v["period_class"],
        depth_ppt="%.3f" % (1e3 * F(v, "depth")), depth_err_ppt="%.3f" % (1e3 * F(v, "depth_err")), n_epochs=v["n_ep_meas"], n_epochs_3sigma=v["n_ep_3sig"],
        depth_odd_ppt="%.3f" % (1e3 * F(v, "depth_odd")), depth_even_ppt="%.3f" % (1e3 * F(v, "depth_even")),
        depth_first_half_ppt="%.3f" % (1e3 * F(v, "depth_h1")), depth_second_half_ppt="%.3f" % (1e3 * F(v, "depth_h2")),
        secondary_snr="%.1f" % F(v, "sec_snr"), secondary_depth_ppt="%.3f" % (1e3 * F(v, "sec_depth")), secondary_phase="%.3f" % F(v, "sec_phase"),
        second_reduction=v["second_src"], second_depth_ppt="%.3f" % (1e3 * v["second_depth"]), second_err_ppt="%.3f" % (1e3 * v["second_err"]),
        diffimg_sector=v["di_sector"], diffimg_epochs=v["di_epochs"], diffimg_offset_arcsec=v["di_off_arcsec"], diffimg_peak_snr=v["di_peak_snr"],
        n_blend_capable_gaia_within_21as=v["n_blend_capable_21as"], n_blend_capable_gaia_within_42as=v["n_blend_capable_42as"], nearest_blend_capable=v["nearest_blend_capable"],
        qlp_sectors=v["qlp_sectors"], spoc_sectors=v.get("spoc_sectors", ""), sigma_30min_ppt="%.3f" % (1e3 * F(v, "sigma_30min")),
        simbad=k["simbad_objects"], simbad_nrefs=k["simbad_nrefs"], gaia_dr4_class=k.get("dr4_class", ""), gaia_dr4_nss=k.get("dr4_nss", ""),
        vsx_2026_10_18="none within 10 arcsec", vsx_live=v["vsx_live_status"], villanova_live=k["villanova_live"], arxiv=v["arxiv_status"], status="candidate"))
if cat:
    w = csv.DictWriter(open("catalog.csv", "w"), fieldnames=list(cat[0].keys())); w.writeheader(); w.writerows(cat)
dk = ["tic", "source_id", "drop_reason", "P", "depth", "depth_err"]
w = csv.DictWriter(open("dropped_after_vetting.csv", "w"), fieldnames=dk, extrasaction="ignore"); w.writeheader(); w.writerows(drop)
C["final_candidates"] = len(cat); C["final_by_period_class"] = dict(collections.Counter(c["period_class"] for c in cat)); C["final_by_nss_type"] = dict(collections.Counter(c["nss_solution_type"] for c in cat))
C["final_second_reduction"] = dict(collections.Counter(c["second_reduction"] for c in cat))
if cat:
    dd = sorted(float(c["depth_ppt"]) for c in cat); C["final_depth_ppt_min_median_max"] = [dd[0], dd[len(dd) // 2], dd[-1]]
    oo = sorted(float(c["diffimg_offset_arcsec"]) for c in cat); C["final_diffimg_offset_arcsec_median_max"] = [oo[len(oo) // 2], oo[-1]]
    # flagship: period equal to the Gaia period, SPOC second reduction, no blend-capable neighbour, highest depth S/N
    pool = [v for v in keep if v["period_class"] == "equals Gaia period" and v["second_src"].startswith("SPOC") and v["n_blend_capable_42as"] == 0] or keep
    fs = max(pool, key=lambda v: F(v, "depth") / F(v, "depth_err")); C["flagship_tic"] = fs["tic"]
    V = importlib.import_module("06_vet")
    prod = collections.defaultdict(list)
    for r in csv.DictReader(open("products.csv")):
        if r["tic"] == fs["tic"] and r["provenance"] == "QLP": prod["QLP"].append((int(r["sector"]), r["uri"]))
    t, y, sq, _ = V.load(requests.Session(), prod["QLP"], 24)
    P, t0 = F(fs, "P"), F(fs, "t0"); ph = ((t - t0) / P + 0.5) % 1.0 - 0.5
    nb = 120; b = np.floor((ph + 0.5) * nb).astype(int).clip(0, nb - 1); pts = []
    for i in range(nb):
        m = b == i
        if m.sum() >= 3: pts.append([round((i + 0.5) / nb - 0.5, 4), round(float(1e3 * np.median(y[m])), 3), round(float(1e3 * 1.4826 * np.median(np.abs(y[m] - np.median(y[m]))) / math.sqrt(m.sum())), 3)])
    json.dump(dict(tic=fs["tic"], P=P, t0=t0, sectors=sq, points=pts), open("flagship_phase.json", "w"))
json.dump(C, open("counts.json", "w"), indent=1)
print(json.dumps(C, indent=1)[:6000])
