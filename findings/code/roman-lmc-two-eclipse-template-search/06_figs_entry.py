import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
"""Figures, verdicts, tables bundle and entry text for muse_lmcebls.
Pixel visual verdicts: work/muse_lmcebls/pixel_verdicts.csv (det,sid,
pixel_verdict,note) if present overrides the auto rule in 04 measurements."""
import sys, json, re, warnings
sys.path.insert(0, "code/muse_lmcebls")
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import blslib2 as B
from common2 import *

ID = "roman-lmc-two-eclipse-template-search"
S = os.path.join(ROOT, "skydex", "muse_lmcebls", ID)
os.makedirs(S, exist_ok=True)
counts = json.load(open(os.path.join(W, "counts_bls.json")))
s1 = json.load(open(os.path.join(W, "s1.json")))
fin = pd.read_csv(os.path.join(W, "finalists_E.csv")) if os.path.exists(os.path.join(W, "finalists_E.csv")) else pd.DataFrame()
scr = pd.read_csv(os.path.join(W, "scramble_results.csv")) if os.path.exists(os.path.join(W, "scramble_results.csv")) else pd.DataFrame()
pix = pd.read_csv(os.path.join(W, "pixel_measurements.csv")) if os.path.exists(os.path.join(W, "pixel_measurements.csv")) else pd.DataFrame()
gaiac = pd.read_csv(os.path.join(W, "gaia_checks.csv")) if os.path.exists(os.path.join(W, "gaia_checks.csv")) else pd.DataFrame()
simb = pd.read_csv(os.path.join(W, "simbad_checks.csv")) if os.path.exists(os.path.join(W, "simbad_checks.csv")) else pd.DataFrame()
skytext = open(os.path.join(W, "skydex_checks.txt")).read() if os.path.exists(os.path.join(W, "skydex_checks.txt")) else ""
eff = pd.read_csv(os.path.join(W, "efficiency.csv")) if os.path.exists(os.path.join(W, "efficiency.csv")) else pd.DataFrame()
inj = pd.read_csv(os.path.join(W, "injections.csv")) if os.path.exists(os.path.join(W, "injections.csv")) else pd.DataFrame()

def key(d, s): return (str(d), int(s))
f1map = {key(r.det, r.sid): r for r in scr.itertuples()} if len(scr) else {}
pixmap = {}
if len(pix):
    for r in pix.itertuples():
        pixmap[key(r.det, r.sid)] = r
# visual verdicts override
vmap = {}
vfn = os.path.join(W, "pixel_verdicts.csv")
if os.path.exists(vfn):
    pv = pd.read_csv(vfn)
    for r in pv.itertuples():
        vmap[key(r.det, r.sid)] = (str(r.pixel_verdict), str(getattr(r, "note", "")))
def pixel_verdict(det, sid):
    k = key(det, sid)
    if k in vmap: return vmap[k]
    if k not in pixmap: return ("NOT-PIXEL-VETTED-CAP", "")
    r = pixmap[k]
    latent = ("LATENT-RISK" in str(getattr(r, "in_latent", ""))) or ("LATENT-RISK" in str(getattr(r, "out_latent", "")))
    if latent: return ("LATENT-RISK", f"auto: {r.in_latent} | {r.out_latent}")
    if pd.notna(getattr(r, "nn_ref_px", np.nan)) and float(r.nn_ref_px) < 9:
        return ("FAIL", f"auto: neighbour {float(r.nn_ref_px):.1f}px in ref frame")
    ratio = getattr(r, "pix_ratio", np.nan)
    cents = [abs(float(getattr(r, a))) for a in ("in_cent_dx", "in_cent_dy", "out_cent_dx", "out_cent_dy")
             if pd.notna(getattr(r, a, np.nan))]
    if pd.notna(ratio) and 0.3 <= float(ratio) <= 3 and cents and max(cents) <= 1.5 and float(getattr(r, "pix_diff_ap_nJy", 0)) > 0:
        return ("PASS", "auto rule pass (visual inspection in pixel_verdicts.csv if present)")
    return ("UNCLEAR", f"auto: ratio={ratio} cents={cents}")

gmap = {key(r.det, r.sid): r for r in gaiac.itertuples()} if len(gaiac) else {}
smap = {key(r.det, r.sid): r for r in simb.itertuples()} if len(simb) else {}
def skydex_minsep(det, sid):
    m = re.search(rf"=== {re.escape(str(det))} sid {int(sid)} .*?(?=\n=== |\Z)", skytext, re.S)
    if not m: return np.nan, "NOT CHECKED (no section)"
    seps = [float(x) for x in re.findall(r"^\s*query\s+(\d+\.\d+)", m.group(0), re.M)]
    # table rows start with the query id 'query'
    seps2 = [float(x) for x in re.findall(r"query\s+(\d+\.\d+)\s", m.group(0))]
    seps = seps + seps2
    if seps: return min(seps), "ok"
    return np.inf, "ok (0 matches in 10arcsec)"

def verdict_of(r):
    k = key(r.det, r.sid)
    if not bool(r.Epass):
        return "APER-FAIL"
    if k not in f1map:
        return "NOT-FAP-CHECKED-CAP"
    if not bool(f1map[k].F1):
        return "SCRAMBLE-FAIL"
    pv_, _note = pixel_verdict(r.det, r.sid)
    if pv_ == "FAIL": return "PIXEL-FAIL"
    if pv_ == "UNCLEAR": return "PIXEL-UNCLEAR"
    if pv_ == "LATENT-RISK": return "LATENT-RISK"
    if pv_ != "PASS": return "NOT-PIXEL-VETTED-CAP"
    g = gmap.get(k)
    if g is None: return "NOT-CHECKED-GAIA"
    if str(g.gaia_status).startswith("NOT CHECKED"): return "NOT-CHECKED-GAIA"
    if str(getattr(g, "vari", "")).strip(): return "KNOWN-VARIABLE-GAIA"
    s_ = smap.get(k)
    if s_ is None: return "NOT-CHECKED-SIMBAD"
    if str(s_.simbad_status).startswith("NOT CHECKED"): return "NOT-CHECKED-SIMBAD"
    if str(getattr(s_, "var_hit2", "")).strip(): return "KNOWN-VARIABLE-SIMBAD"
    sep, st = skydex_minsep(r.det, r.sid)
    if st.startswith("NOT CHECKED"): return "NOT-CHECKED-SKYDEX"
    if sep <= 5: return "REPEAT-SKYDEX"
    if not s1.get("S1", False): return "S1-POPULATION-FAIL"
    return "UNKNOWN"

fin = fin.copy()
fin["verdict"] = [verdict_of(r) for r in fin.itertuples()] if len(fin) else []
fin["pixel_verdict"] = [pixel_verdict(r.det, r.sid)[0] for r in fin.itertuples()] if len(fin) else []
fin["p_emp"] = [float(f1map[key(r.det, r.sid)].p_emp) if key(r.det, r.sid) in f1map else np.nan for r in fin.itertuples()] if len(fin) else []
fin.to_csv(os.path.join(W, "verdicts.csv"), index=False)
unknown = fin[fin.verdict == "UNKNOWN"] if len(fin) else fin
print("UNKNOWN rows:", len(unknown), flush=True)
if len(fin): print(fin.verdict.value_counts().to_string(), flush=True)

# alias families for Epass rows
al_rows = []
for r in fin[fin.Epass].itertuples() if len(fin) else []:
    f = float(r.f_best); T = 0.8836
    al = [f"f{kk:+d}/d={f + kk:.4f}" for kk in range(-3, 4)] + [f"f+-{mm}/Tspan={f + mm / T:.4f}" for mm in range(-3, 4) if mm]
    al_rows.append(dict(det=str(r.det), sid=int(r.sid), f_best=f, P_best=float(r.P_best),
                        alias_family="; ".join(al), harmonic_Pdiv2=float(r.P_best) / 2, harmonic_2P=float(r.P_best) * 2,
                        flag="ALIAS_FAMILY"))
pd.DataFrame(al_rows).to_csv(os.path.join(W, "alias_families.csv"), index=False)

tot_search = int(sum(c["searched"] for c in counts.values()))
tot_sr = int(sum(c["SRge20"] for c in counts.values()))
tot_E1 = int(sum(c["E1"] for c in counts.values()))
tot_E1236 = int(sum(c["E1236"] for c in counts.values()))
tot_Epre = int(sum(c["Epreaper"] for c in counts.values()))
tot_Epass = int(fin.Epass.sum()) if len(fin) else 0
f1pass_n = int(scr.F1.sum()) if len(scr) else 0
pixpass_n = int(sum(1 for r in fin.itertuples() if pixel_verdict(r.det, r.sid)[0] == "PASS")) if len(fin) else 0

# ---------- figures
def close_enough(fn):
    p = os.path.join(S, fn)
    if os.path.exists(p) and os.path.getsize(p) > 150000:
        # recompress via PIL
        from PIL import Image
        im = Image.open(p).convert("RGB"); im.save(p, optimize=True, quality=82)
    return p

labels = ["searched", "SR2>=20 exact", "E1", "E1+E2+E3+E6", "+E4 split", "+E5 aper (Epass)", "F1 pass", "pixel PASS", "UNKNOWN"]
vals = [tot_search, tot_sr, tot_E1, tot_E1236, tot_Epre, tot_Epass, f1pass_n, pixpass_n, len(unknown)]
fig, ax = plt.subplots(figsize=(8, 3.6))
ax.bar(range(len(vals)), [max(v, 0.4) for v in vals], color="#2166ac")
ax.set_yscale("log"); ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels, rotation=25, ha="right", fontsize=8)
for i, v in enumerate(vals): ax.text(i, max(v, 0.4) * 1.25, str(v), ha="center", fontsize=8)
ax.set_title(f"LMC two-eclipse template funnel (1018 date B, {tot_search:,} searched)")
ax.grid(alpha=0.3); fig.tight_layout(); fig.savefig(os.path.join(S, "fig_funnel.png"), dpi=120); plt.close(fig); close_enough("fig_funnel.png")

# SR vs P sample from exact parquets
pts = []
for det in DETS:
    fn = os.path.join(W, f"exact_{det}.parquet")
    if os.path.exists(fn):
        d = pd.read_parquet(fn, columns=["P_best", "SR2"])
        if len(d) > 3000: d = d.sample(3000, random_state=1)
        pts.append(d)
pts = pd.concat(pts) if pts else pd.DataFrame(columns=["P_best", "SR2"])
fig, ax = plt.subplots(figsize=(7.5, 4.2))
if len(pts): ax.scatter(pts.P_best, np.maximum(pts.SR2, 0.1), s=2, alpha=0.5)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("P_best (d)"); ax.set_ylabel("coarse two-box SR2")
ax.set_title(f"Coarse SR2 vs period, exact-measured sources (sample n={len(pts):,}; periods are alias families)")
ax.grid(alpha=0.3, which="both"); fig.tight_layout(); fig.savefig(os.path.join(S, "fig_sr_period.png"), dpi=95); plt.close(fig); close_enough("fig_sr_period.png")

# folded vetted
vetkeys = list(pixmap.keys())[:8]
if vetkeys:
    fig, axs = plt.subplots(len(vetkeys), 1, figsize=(8, 2.2 * len(vetkeys)), squeeze=False)
    for axx, k in zip(axs[:, 0], vetkeys):
        r = fin[(fin.det.astype(str) == k[0]) & (fin.sid == k[1])]
        if not len(r): continue
        r = r.iloc[0]; det = k[0]; sid = k[1]
        mjd, good = load_meta(det, 1); rmm = load_r(det, 1)
        Y = to_mag(np.asarray(rmm[sid], dtype=np.float64)); v = good & np.isfinite(Y)
        ph = ((mjd.astype(float) * float(r.f_best)) - float(r.startbin) / B.NB) % 1.0
        axx.scatter(ph[v], Y[v], s=3, alpha=0.6)
        sf = float(r.startbin) / B.NB; q = float(r.q)
        for st0 in (sf, (sf + 0.5) % 1.0):
            # shade window in phase-of-cycle coords (startfrac already subtracted below)
            pass
        axx.axvspan(0, q, color="red", alpha=0.25); axx.axvspan(0.5, 0.5 + q, color="orange", alpha=0.25)
        axx.set_title(f"{det} sid {sid} P={float(r.P_best):.4f}d D1={float(r.D1):.2f} D2={float(r.D2):.2f} verdict={r.verdict}", fontsize=8)
        axx.set_xlabel("phase - startfrac (primary window 0-q red, secondary 0.5 orange)"); axx.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(os.path.join(S, "fig_folded.png"), dpi=58); plt.close(fig); close_enough("fig_folded.png")

# planted example: first host, D1=0.60 ratio 0.7 P=0.35 q=0.12
hosts = json.load(open(os.path.join(W, "inject_hosts.json")))
if hosts and len(inj):
    det, sid = hosts[0]
    mjd, good = load_meta(det, 1); t = mjd.astype(float); rmm = load_r(det, 1)
    Y0 = to_mag(np.asarray(rmm[sid], dtype=np.float64)); v = good & np.isfinite(Y0)
    f = 1 / 0.35; ph = (t * f) % 1.0
    m1 = (((ph - 0.13) % 1.0) < 0.12) & v; m2 = (((ph - 0.13 - 0.5) % 1.0) < 0.12) & v
    Y1 = Y0.copy(); Y1[m1] += 0.60; Y1[m2] += 0.42
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.4))
    axs[0].plot(t[v] - t.min(), Y0[v], ".", ms=3, alpha=0.6, label="quiet host")
    axs[0].plot(t[v] - t.min(), Y1[v], ".", ms=3, alpha=0.6, label="host + planted two-eclipse box")
    axs[0].set_xlabel("days from start"); axs[0].legend(fontsize=8); axs[0].grid(alpha=0.3)
    ph2 = ((t * f) - 0.13) % 1.0
    axs[1].scatter(ph2[v], Y1[v], s=3, alpha=0.6)
    axs[1].axvspan(0, 0.12, color="red", alpha=0.25); axs[1].axvspan(0.5, 0.62, color="orange", alpha=0.25)
    axs[1].set_xlabel("folded phase - 0.13"); axs[1].grid(alpha=0.3)
    fig.suptitle(f"Planted two-eclipse box: {det} sid {sid}, D1=0.60 D2=0.42, P=0.35d, q=0.12")
    fig.tight_layout(); fig.savefig(os.path.join(S, "fig_planted.png"), dpi=120); plt.close(fig); close_enough("fig_planted.png")

# pixel contact sheet
from PIL import Image as PILImage
mons = sorted([os.path.join(W, "stamps", f) for f in os.listdir(os.path.join(W, "stamps")) if f.endswith("_montage.png")]) if os.path.exists(os.path.join(W, "stamps")) else []
if mons:
    thumbs = []
    for fn in mons[:8]:
        im = PILImage.open(fn).convert("RGB"); im.thumbnail((420, 170)); thumbs.append(im)
    Wd = max(t.width for t in thumbs); Ht = sum(t.height for t in thumbs)
    sheet = PILImage.new("RGB", (Wd, Ht), "white"); y = 0
    for t in thumbs:
        sheet.paste(t, (0, y)); y += t.height
    sheet.save(os.path.join(S, "fig_pixel_contact.jpg"), quality=68)
    close_enough("fig_pixel_contact.jpg")

# ---------- tables.txt bundle
def dumpcsv(df, cols=None, maxrows=60):
    if df is None or len(df) == 0: return "(empty)\n"
    d = df[cols].head(maxrows) if cols else df.head(maxrows)
    return d.to_csv(index=False)
diagA = pd.read_csv(os.path.join(W, "diag_dateA.csv")) if os.path.exists(os.path.join(W, "diag_dateA.csv")) else pd.DataFrame()
diag6 = pd.read_csv(os.path.join(W, "diag_1006.csv")) if os.path.exists(os.path.join(W, "diag_1006.csv")) else pd.DataFrame()
ov = pd.read_csv(os.path.join(W, "overlaps.csv")) if os.path.exists(os.path.join(W, "overlaps.csv")) else pd.DataFrame()
al = pd.read_csv(os.path.join(W, "alias_families.csv")) if os.path.exists(os.path.join(W, "alias_families.csv")) else pd.DataFrame()
ql = open(os.path.join(W, "known_queries.log")).read() if os.path.exists(os.path.join(W, "known_queries.log")) else ""
with open(os.path.join(S, "tables.txt"), "w") as g:
    g.write("### counts_bls.json (per-detector)\n" + json.dumps(counts, indent=1) + "\n")
    g.write(f"### funnel totals\nsearched={tot_search} SRge20={tot_sr} E1={tot_E1} E1236={tot_E1236} Epreaper={tot_Epre} Epass={tot_Epass} F1pass={f1pass_n} pixelPASS={pixpass_n} UNKNOWN={len(unknown)}\n")
    g.write("### s1.json\n" + json.dumps(s1, indent=1) + "\n")
    g.write("### verdicts.csv (finalists_E with Epass, pixel_verdict, p_emp, verdict)\n" + dumpcsv(fin, maxrows=200))
    g.write("### scramble_results.csv\n" + dumpcsv(scr, maxrows=200))
    g.write("### pixel_measurements.csv\n" + dumpcsv(pix, maxrows=20))
    vn = os.path.join(W, "pixel_verdicts.csv")
    if os.path.exists(vn): g.write("### pixel_verdicts.csv (visual)\n" + open(vn).read() + "\n")
    g.write("### efficiency.csv\n" + dumpcsv(eff, maxrows=100))
    g.write("### alias_families.csv\n" + dumpcsv(al, maxrows=100))
    g.write("### overlaps.csv (lmcvar EA/EW/eclipse_events, lmc bycatch; 2 arcsec)\n" + dumpcsv(ov, maxrows=50))
    g.write("### diag_dateA.csv\n" + dumpcsv(diagA, maxrows=50))
    g.write("### diag_1006.csv\n" + dumpcsv(diag6, maxrows=50))
    g.write("### gaia_checks.csv\n" + dumpcsv(gaiac, maxrows=50))
    g.write("### simbad_checks.csv\n" + dumpcsv(simb, maxrows=50))
    g.write("### skydex_checks.txt\n" + skytext + "\n")
    g.write("### known_queries.log (canaries + per-target, dated)\n" + ql + "\n")
    g.write("### audit.json\n" + open(os.path.join(W, "audit.json")).read() + "\n")

# sanitize absolute local paths out of the staged tables bundle (mechanics)
_tp = os.path.join(S, "tables.txt")
_txt = open(_tp).read().replace(ROOT + "/", "").replace(ROOT, ".")
open(_tp, "w").write(_txt)

# ---------- entry
nunk = len(unknown)
claim_type = "null-result" if nunk == 0 else "candidate"
short = (f"Two-eclipse template search of 1,462,535 Roman LMC (1018 date B) sources: {nunk} UNKNOWN after frozen gates"[:120])
centre_ra = float(fin.ra.median()) if len(fin) else 80.5
centre_dec = float(fin.dec.median()) if len(fin) else -69.45
def unk_table(df):
    if not len(df): return "| (none) | - | - | - | - | - | - | - | - | - | - | - |"
    lines = []
    for r in df.itertuples():
        lines.append(f"| {r.det}:{int(r.sid)} | {float(r.ra):.5f} | {float(r.dec):.5f} | {float(r.mag):.2f} | {float(r.P_best):.4f} (ALIAS_FAMILY, see tables.txt) | {float(r.q):.2f} | {float(r.D1):.2f} | {float(r.D2):.2f} | {float(r.dchi2):.0f} | {float(r.p_emp):.3f} | {int(r.n_in1)}/{int(r.n_in2)} | {r.verdict} |")
    return "\n".join(lines)
topfin = fin.sort_values("dchi2", ascending=False).head(20) if len(fin) else fin
def fin_table(df):
    if not len(df): return "| (none) | - | - | - | - | - | - | - | - | - |"
    lines = []
    for r in df.itertuples():
        lines.append(f"| {r.det}:{int(r.sid)} | {float(r.ra):.5f} | {float(r.dec):.5f} | {float(r.P_best):.4f} | {float(r.D1):.2f}/{float(r.D2):.2f} | {float(r.dchi2):.0f} | {float(r.p_emp) if pd.notna(r.p_emp) else float('nan'):.3f} | {r.pixel_verdict} | {r.verdict} |")
    return "\n".join(lines)
pts_txt = ""
if len(pts):
    samp = pts.sample(min(150, len(pts)), random_state=2)
    pts_txt = "".join(f"      - [{float(a):.5f}, {float(b):.1f}]\n" for a, b in zip(samp.P_best, samp.SR2))
claim = (f"A frozen two-eclipse template search (primary+secondary boxes at phase separation 0.5, "
         f"frequencies 2.22-25/d, per-eclipse q=0.05/0.10/0.15, exact mean+D1+D2 refits with local frequency refinement) "
         f"was run on all {tot_search:,} lmcvar-searched Roman program-1018 date-B sources (F146, 648 exposures, 2026-11-29/30). "
         f"After frozen gates (primary/secondary depth, coverage of both eclipses, split-half stability, aperture confirmation), "
         f"per-candidate within-series scramble FAP (200 scrambles, p_emp<=0.01), capped pixel vetting (8) with the latent-predecessor "
         f"check, and Gaia DR4 (eclipsing highlighted) / SIMBAD / Skydex dispositions, the UNKNOWN table contains {nunk} row(s). "
         f"Rows are two-eclipse-template candidates with disposition UNKNOWN; no eclipsing-binary class and no unique period is claimed "
         f"(periods are alias families). The population statement S1 requires the real E-pass rate ({s1['real']['Epass_rate']:.2e}) to exceed "
         f"the scrambled global control rate ({s1['control']['Epass_rate']:.2e}); S1 = {s1['S1']}. Program 1006 supplies colours and a diagnostic "
         f"F146 epoch test for finalists (not a gate). Planted-box efficiency is tabulated in tables.txt.")
md = f"""---
id: {ID}
name: 'Two-eclipse template search of Roman LMC fields (programs 1018+1006): frozen gates, scrambles, pixel vetting, limits'
short_description: '{short}'
claim: '{claim}'
claim_type: {claim_type}
status: candidate
kind: eclipsing-two-template-search-lmc
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-14'
viewer: data-plot
images:
  cutout: null
  cutouts: []
  cutout_label: null
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig_funnel.png
  figure_caption: 'Funnel counts from {tot_search:,} searched sources through the frozen two-eclipse gates, scramble FAP, pixel vetting and the UNKNOWN headline. Other staged figures: coarse SR2 vs period, folded light curves at P_best for vetted objects (primary/secondary windows marked), the planted two-eclipse example, and the pixel in/out/difference contact sheet.'
coords:
  ra_deg: {centre_ra:.6f}
  dec_deg: {centre_dec:.6f}
  epoch_mjd: 61374.40000
identifiers:
- Roman program 1018 (LMC, F146), date B 648 exposures 2026-11-29/30, plus program 1006 colours/diagnostic for finalists
- Sibling lmcvar detrended date-B cache (read-only reuse, documented in RULES.md); aperture series from work/lmc/lc
summary_rows:
- label: Parent sources searched (two-eclipse template)
  value: '{tot_search:,}'
  dim: 'lmcvar searched date-B stars; coarse SR2>=20 exact-measured: {tot_sr:,}'
- label: E1+E2+E3+E6 / +E4 split / Epass (+E5 aperture)
  value: '{tot_E1236} / {tot_Epre} / {tot_Epass}'
  dim: 'frozen primary+secondary depth, both-eclipse coverage, split-half and aperture gates'
- label: Scramble FAP pass (F1 of 200, p_emp<=0.01, cap 100)
  value: '{f1pass_n} of {len(scr)} run'
  dim: 'within-series permutations, full coarse screen per scramble; global control Epass: {s1["control"]["Epass"]} of {s1["control"]["searched"]} scrambled (rate statement S1={s1["S1"]})'
- label: UNKNOWN two-eclipse-template candidates (headline)
  value: {nunk}
  dim: 'all frozen gates + pixel PASS + no Gaia DR4 vari + no SIMBAD variable (2arcsec) + no Skydex (5arcsec); S1 = {s1["S1"]}'
- label: Planted two-eclipse recovery (alias family)
  value: 'see tables.txt'
  dim: '3,600 injections: D1 0.15/0.30/0.60 mag x D2/D1 0.3/0.7 x P 0.06/0.15/0.35 d x q 0.05/0.12 on quiet hosts (catalogue level)'
viewer_data:
  export_pill: 'Roman LMC two-eclipse template search: {nunk} UNKNOWN candidates; frozen gates, scramble FAP and planted limits'
  plot:
    mode: scatter
    x_label: P_best (days, log)
    y_label: coarse two-box SR2 (log)
    legend_pos: top-right
    series:
    - label: exact-measured sources (sample)
      color: '#2166ac'
      style: points
      points:
{pts_txt}reproduce:
  command: sh findings/code/{ID}/run_all.sh
  files:
  - path: findings/code/{ID}/RULES.md
    label: 'Frozen two-eclipse gates, controls, injections, pixel/latent, 1006/date-A diagnostics, dispositions, dated amendments'
  - path: findings/code/{ID}/HANDOFF.md
    label: 'Handover note: status, dedup, reuse, machine gates, what failed or was not checked'
  - path: findings/code/{ID}/run_all.sh
    label: 'Commands in order with the <40 / never >=48 load gate (1 worker, kurn)'
  - path: findings/code/{ID}/00_audit.py
    label: 'Sibling-cache audit, dedup globs, counts (no survivors printed)'
  - path: findings/code/{ID}/common2.py
    label: 'Loaders for the lmcvar/lmc caches; aperture common-mode helpers'
  - path: findings/code/{ID}/blslib2.py
    label: 'Coarse two-box screen + exact two-depth fits (adapted from muse_1043ebls/blslib.py)'
  - path: findings/code/{ID}/01_bls.py
    label: 'Main two-eclipse search, exact gates E1/E2/E3/E6 and split E4'
  - path: findings/code/{ID}/02_scramble.py
    label: 'E5 aperture confirmation, F1 scrambles (cap 100) and the global control'
  - path: findings/code/{ID}/03_inject.py
    label: 'Planted two-eclipse boxes (3,600) and efficiency table'
  - path: findings/code/{ID}/04_pixel.py
    label: 'Capped (8) in-primary/out L2 F146 stamps, aperture photometry, latent catalogue check'
  - path: findings/code/{ID}/05_known.py
    label: 'Gaia DR4 vari (eclipsing highlighted) + SIMBAD + Skydex, canaries first'
  - path: findings/code/{ID}/05b_diag.py
    label: 'lmcvar/bycatch overlap flags, date-A test, program-1006 colours and F146 epoch test (diagnostics)'
  - path: findings/code/{ID}/06_figs_entry.py
    label: 'Figures, verdicts, tables bundle and this entry text'
  - path: findings/code/{ID}/tables.txt
    label: 'Counts, verdicts, scrambles, pixel measurements/verdicts, alias families, planted efficiency, control, overlap/date-A/1006 diagnostics, Gaia/SIMBAD/Skydex extracts and query logs'
  - path: findings/assets/{ID}/fig_folded.png
    label: 'Figure fig_folded.png'
  - path: findings/assets/{ID}/fig_funnel.png
    label: 'Figure fig_funnel.png'
  - path: findings/assets/{ID}/fig_pixel_contact.jpg
    label: 'Figure fig_pixel_contact.jpg'
  - path: findings/assets/{ID}/fig_planted.png
    label: 'Figure fig_planted.png'
  - path: findings/assets/{ID}/fig_sr_period.png
    label: 'Figure fig_sr_period.png'
  repo: null
  data_inputs: 'Roman program 1018 public products via the sibling lmcvar detrended cache (date-B F146 clusters) and work/lmc/lc aperture matrices (read-only reuse documented in RULES.md, rebuilt by the sibling scripts); program 1006 F146 L4 catalogues and lmcvar colours for finalist diagnostics; L2 _cal.asdf stamps streamed from the public bucket for vetted objects only (never retained); Gaia DR4 TAP (canary first); SIMBAD TAP Harvard mirror (Vega canary first); Skydex index via code/skydex/match.py.'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1018 and 1006 (LMC fields, imaging), public products via STScI; Gaia DR4 (ESA); SIMBAD (CDS)'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman WFI commissioning (public release); Gaia DR4; SIMBAD
  release: programs 1018/1006 L2/L4 as listed 2026-12-14 (sibling caches); Gaia DR4 as served on the query dates in tables.txt
  usage_rules: Public NASA mission data via STScI; Gaia data via ESA/COSMOS - cite the mission and the archive
known_check:
  date: '2026-12-14'
  sources:
  - 'See tables.txt (gaia_checks.csv / simbad_checks.csv extracts, skydex_checks.txt, known_queries.log with canary outcomes and query dates, per vetted finalist)'
  result: 'Per-finalist Gaia DR4 vari, SIMBAD and Skydex dispositions are in the finalist table and tables.txt; a Gaia DR4 vari hit (vari_eclipsing_binary highlighted) or a SIMBAD variable type within 2 arcsec removes a row from UNKNOWN. Query failures are recorded as NOT CHECKED with the reason, never as no-match.'
reported_to: not yet
---

## Evidence
**Search.** All {tot_search:,} lmcvar-searched date-B sources (F146, 648 exposures over 0.884 d, 2026-11-29/30) were searched with a frozen two-eclipse template: coarse grid f = 2.22-25/d (P = 0.040-0.450 d, step 1/(6*Tspan)), NB = 20 phase bins, per-eclipse q = 0.05/0.10/0.15, primary window plus the window half a cycle later, both required faintward; then exact mean+D1+D2 fits with local frequency refinement for every source with coarse SR2 >= 20. This is deliberately NOT the single-box BLS of the ebls series and NOT the sine/dip search of lmcvar: the secondary-depth gate E2 (D2 >= 0.05 mag at >=3 sigma, D2 <= 2.5*D1) is the template-distinct requirement. The funnel (fig_funnel.png) runs searched -> exact-measured -> E1 (dchi2 >= 50, D1 >= 0.15 mag, >=6 sigma) -> E2 (secondary) -> E3 (both eclipses, >=4 points and >=2 cycles each) -> E6 -> E4 (split-half stability) -> E5 (aperture02 depths) -> F1 scramble FAP -> pixel PASS -> UNKNOWN. Counts are in tables.txt.

**Controls.** Per-candidate F1 uses 200 within-series permutations refit with the full coarse grid (p_emp <= 0.01 required, cap 100 by dchi2). The global control scrambles a ~2,000-source searched subsample once each and applies the same E gates: {s1["control"]["Epass"]} E-pass of {s1["control"]["searched"]} against {tot_Epass} real of {tot_search:,}; the population statement is on RATES (S1 = {s1["S1"]}). Per-gate real-vs-control counts are in tables.txt (control_counts.json via s1.json).

**Planted boxes.** 3,600 injections (D1 = 0.15/0.30/0.60 mag x D2/D1 = 0.3/0.7 x P = 0.06/0.15/0.35 d x q = 0.05/0.12, added to PSF and aperture magnitudes alike) on 100 quiet hosts through the identical pipeline quantify recovery at the frozen gates, with "recovered" requiring an alias-family frequency match; the efficiency table by cell is in tables.txt, with one planted example folded/unfolded in fig_planted.png. Injections are catalogue-level; no pixel-level injection efficiency is claimed.

**Pixel vetting.** Up to 8 finalists (UNKNOWN candidates first by dchi2, then near-misses labelled diagnostic) received primary-in-eclipse vs out-of-eclipse L2 F146 stamps: faintest primary-in point vs brightest out point, aperture r=4 px minus annulus, centroid, neighbour and catalogue-level latent-predecessor checks (same detector pixel +-3 px in the two preceding exposures; a predecessor brighter than AB 17.5 flags LATENT-RISK). Montages are in fig_pixel_contact.jpg; measurements and verdicts are in tables.txt. Stamps were streamed from the public bucket and never retained beyond the cutouts.

**Program 1006 and date A (diagnostics, not gates).** For E-pass finalists (cap 20 by dchi2): 1006 median colours (sibling lmcvar colours), a 1006 F146 fixed-frequency epoch test with phase re-scanned (labelled CONFIRMS/CONTRADICTS/INCONCLUSIVE per finalist), and a date-A fixed-frequency test on the matched date-A star. Extrapolating a short-period ephemeris over 4-13 d is alias-prone, so these are reported verbatim diagnostics in tables.txt and cannot create or rescue a headline row.

**Dedup.** The ebls series (single-box BLS, other fields), lmcvar (sine LS + dip filter on this field), the lmc season by-catch and muse_lmcebsat (PR1346: a two-epoch measurement of KNOWN OGLE eclipsing binaries, no new candidates) overlaps are flagged per candidate in tables.txt (exact (det,sid) or 2 arcsec against the lmcebsat matched OGLE-ECL table and lmcvar EA/EW/eclipse_events and lmc bycatch_eclipses). No muse_lmcvarnative folder exists on this host (varnative = 1007/1061/Kepler only): row-level dedup against any LMC varnative list is NOT CHECKED (stated in RULES.md and below). A source appearing in both this search and a sibling catalogue is reported, not hidden.

## UNKNOWN-OBJECTS table
| det:sid | RA | Dec | F146 mag | P_best d | q | D1 mag | D2 mag | dchi2 | p_emp | n_in1/n_in2 | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
{unk_table(unknown)}

Rows are two-eclipse-template candidates, disposition UNKNOWN: they pass every frozen gate above, were pixel-verified in primary-in/out stamps, and have no Gaia DR4 variable hit (eclipsing highlighted), no SIMBAD variable within 2 arcsec, and no Skydex hit within 5 arcsec in the catalogues actually queried. No eclipsing-binary class is asserted and P_best is a grid best fit within its alias family (tables.txt: alias_families.csv).

## Finalists (Epreaper rows, top 20 by dchi2)
| det:sid | RA | Dec | P_best d | D1/D2 | dchi2 | p_emp | pixel | verdict |
|---|---|---|---|---|---|---|---|---|
{fin_table(topfin)}

## Measured
- Searched {tot_search:,}; coarse grid {counts.get("wfi01", {}).get("nfreq", "") if counts else ""} frequencies per detector (f step from the 0.884 d span); exact-measured (SR2>=20): {tot_sr:,}.
- E1: {tot_E1}; E1+E2+E3+E6: {tot_E1236}; +E4 split: {tot_Epre}; Epass after E5 aperture: {tot_Epass}.
- F1 scramble pass: {f1pass_n} of {len(scr)} run (cap 100); global control (scrambled subsample): Epass {s1["control"]["Epass"]} of {s1["control"]["searched"]}.
- Pixel cap 8 vetted primary-in/out; visual verdicts, aperture ratios, centroids, neighbours and latent checks in tables.txt.
- Planted: efficiency by cell in tables.txt (3,600 injections, 100 quiet hosts, catalogue level).

## Inferred
- An UNKNOWN row is a Roman point source with a gated periodic two-box dip (both eclipses), pixel-verified, without a variable counterpart in the catalogues queried — nothing more. Periods are reported as alias families; with a single 0.884 d night the >=2-cycle coverage requirement restricts the headline to P < 0.45 d by construction.
- If the headline table is empty, the result is a sensitivity statement at the frozen (D1, D2/D1, q, P) grid: the planted table says which two-eclipse templates would have been recovered, and the control says how many false E-passes the same gates produce on scrambled data.

## Confidence
High that the stated gates were applied as frozen (single pipeline for real, scramble, control and injected data; canary-first catalogue queries). The main judgement risks are the frozen computing triggers (SR2>=20 for exact measurement; F1 cap of 100), the single-night headline (date B only), the simpler aperture detrend, phase-extrapolation diagnostics, and catalogue incompleteness (below).

## Left out
- Row-level dedup against any LMC varnative list: no such folder exists on this host (NOT CHECKED; observable + Skydex + lmcvar/bycatch/lmcebsat-OGLE-ECL dedup only, each flagged per candidate).
- Periods outside (0.040, 0.450) d, per-eclipse q outside {{0.05, 0.10, 0.15}}, depths below the frozen floors, and eccentric secondaries not at phase 0.5 (outside the frozen template; the planted table quantifies the inside).
- Gaia DR4 vari coverage is incomplete for faint/red sources: a non-hit means "no DR4 variable", not "not variable". SIMBAD parsing is by returned type strings; any query failure is NOT CHECKED with its reason in tables.txt. Pixel cap 8, F1 cap 100, 1006/date-A diagnostic cap 20: further E-passers are listed with their cap verdicts.
- Latent predecessors in other programs/filters on the same pixel within 72 min are not checked (1018 lc cache only, preceding two exposures). No spectroscopy.

## Open questions
- Do any UNKNOWN rows repeat in the lmcebsat or lmcvarnative lists once those lists are on a shared host? (Different observables; a repeat would be reported, not hidden.)
- A linked two-night (date A + date B) two-eclipse search would reach longer periods but needs a frozen alias treatment for the 12.3 d gap; that is a different frozen search, not an amendment to this one.

## Reproduce
Code and rules are staged under findings/code/{ID}/ (run_all.sh lists the commands in order, with the <40 / never >=48 load gate, 1 worker, on kurn; RULES.md is the dated frozen rule set; HANDOFF.md is the running handover). Inputs: the sibling lmcvar detrended F146 cache and work/lmc/lc aperture matrices for program 1018 (read-only reuse, rebuilt by the sibling scripts named there), program-1006 F146 catalogues/colours for finalist diagnostics, L2 _cal.asdf stamps streamed for vetted objects only, Gaia DR4 TAP, SIMBAD TAP, and the Skydex index. Python 3.12 with numpy, pandas, matplotlib, Pillow, asdf, requests and astropy. Raw L2/L4 files are not staged.

## Corrections
None yet.
"""
open(os.path.join(S, f"{ID}.md"), "w").write(md)
print("entry written", os.path.join(S, f"{ID}.md"), "short len", len(short), flush=True)
