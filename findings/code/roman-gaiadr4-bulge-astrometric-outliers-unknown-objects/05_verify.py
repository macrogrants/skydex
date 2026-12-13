import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import io, time, sys, requests, pandas as pd, numpy as np
UA = {"User-Agent": "sky-gaiadr4bulgepm/1.0"}
SIMBAD_URLS = ["https://simbad.cds.unistra.fr/simbad/sim-tap/sync", "https://simbad.harvard.edu/simbad/sim-tap/sync"]
def tap(url, adql, timeout=120):
    for a in range(2):
        try:
            r = requests.get(url, params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql}, headers=UA, timeout=timeout)
            if r.status_code == 200 and "source_id" not in r.text[:200] and "QUERY_STATUS" not in r.text[:300]:
                return pd.read_csv(io.StringIO(r.text))
            print(f"  tap {url} attempt{a}: HTTP {r.status_code} len {len(r.text)}", flush=True)
        except Exception as e:
            print(f"  tap fail {e!r}", flush=True)
        time.sleep(5)
    return None
def simbad(ra, dec, r=10.0):
    adql = (f"SELECT TOP 5 main_id, otype, ra, dec, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra}, {dec}))*3600 AS sep "
            f"FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {r/3600})) = 1 ORDER BY sep")
    for u in list(SIMBAD_URLS):
        t = tap(u, adql)
        if t is not None:
            return t, u
    return None, None
def fmt(t):
    if t is None: return "NOT CHECKED (SIMBAD TAP failed both endpoints)"
    if len(t) == 0: return "no SIMBAD object within 10 arcsec"
    return "; ".join(f"{r.main_id} [{r.otype}] sep={r.sep:.1f}arcsec" for r in t.itertuples())
def main():
    G = pd.read_parquet("work/muse_gaiadr4bulgepm/tables/gaia_matched.parquet")
    # Tier definitions identical to RULES
    prim = G.tier_match.values == "PRIMARY"
    with np.errstate(all="ignore"):
        pm_snr_ok = np.isfinite(G.pm_snr.values) & (G.pm_snr.values >= 5)
    a_pass = prim & np.isfinite(G.pmtot.values) & (G.pmtot.values > 100) & pm_snr_ok
    b_pass = prim & np.isfinite(G.ruwe.values) & (G.ruwe.values > 1.4)
    def tier1_a(idx):
        r = G.loc[idx]
        return bool(r.crowd_ok) and bool(r.flux_plausible) and str(r.plx_tier) == ">=5" and pd.notna(r.parallax) and r.parallax > 0
    def tier1_b(idx):
        r = G.loc[idx]
        pmok = (not np.isfinite(r.pm_snr)) or (r.pm_snr >= 5)
        return bool(r.ruwe > 2.0) and bool(r.crowd_ok) and bool(r.flux_plausible) and bool(pmok)
    rows = []
    for cls, mask in (("a_highPM", a_pass), ("b_highRUWE", b_pass)):
        for idx in G.index[mask]:
            r = G.loc[idx]
            t1 = tier1_a(idx) if cls == "a_highPM" else tier1_b(idx)
            rows.append(dict(cls=cls, tier1=bool(t1), source_id=int(r.source_id),
                             ra_prop=float(r.ra_prop), dec_prop=float(r.dec_prop), ra=float(r.ra), dec=float(r.dec),
                             pmtot=float(r.pmtot) if pd.notna(r.pmtot) else np.nan, ruwe=float(r.ruwe) if pd.notna(r.ruwe) else np.nan,
                             plx=float(r.parallax) if pd.notna(r.parallax) else np.nan, plx_snr=float(r.plx_snr) if pd.notna(r.plx_snr) else np.nan,
                             Gmag=float(r.phot_g_mean_mag) if pd.notna(r.phot_g_mean_mag) else np.nan,
                             bp_rp=float(r.phot_bp_mean_mag - r.phot_rp_mean_mag) if pd.notna(r.phot_bp_mean_mag) and pd.notna(r.phot_rp_mean_mag) else np.nan,
                             d_prop=float(r.d_near_arcsec), nn_d=float(r.nn_d) if pd.notna(r.nn_d) else np.nan,
                             ref_F213=float(r.roman_ref_F213) if pd.notna(r.roman_ref_F213) else np.nan,
                             ref_F184=float(r.roman_ref_F184) if pd.notna(r.roman_ref_F184) else np.nan,
                             ref_F062=float(r.roman_ref_F062) if pd.notna(r.roman_ref_F062) else np.nan,
                             ref_F146=float(r.roman_ref_F146) if pd.notna(r.roman_ref_F146) else np.nan,
                             n_filters=int(r.n_roman_filters), flux_plausible=bool(r.flux_plausible), crowd_ok=bool(r.crowd_ok)))
    V = pd.DataFrame(rows)
    # HEADLINE subset (Amendment A6) + ranked caps
    V["headline"] = False; V["headline_capped"] = False
    if len(V):
        ma = (V.cls == "a_highPM") & (V.tier1 == True) & (V.Gmag <= 19) & (V.plx >= 1) & (V.plx <= 100) & (V.n_filters >= 2) & (V.d_prop <= 0.5)
        mb = (V.cls == "b_highRUWE") & (V.tier1 == True) & (V.ruwe > 3) & (V.Gmag <= 18) & (V.n_filters >= 2)
        V.loc[ma | mb, "headline"] = True
        keep_idx = []
        for cls_, key in (("a_highPM", "pmtot"), ("b_highRUWE", "ruwe")):
            keep_idx.extend(V[V.headline & (V.cls == cls_)].sort_values(key, ascending=False).head(50).index.tolist())
        if keep_idx: V.loc[keep_idx, "headline_capped"] = True
        print(f"headline a={int(ma.sum())} b={int(mb.sum())} capped={int(V.headline_capped.sum())}", flush=True)
    V.to_csv("work/muse_gaiadr4bulgepm/tables/candidates_precheck.csv", index=False)
    print(f"candidates a={int(a_pass.sum())} b={int(b_pass.sum())} tier1={(V.tier1).sum() if len(V) else 0}", flush=True)
    # SIMBAD control: a known object position must return rows
    ctrl, u = simbad(266.15201, -29.0055, 10.0)
    ctrl_ok = ctrl is not None and len(ctrl) > 0
    print(f"SIMBAD control ok={ctrl_ok} endpoint={u} result=\n{fmt(ctrl)}", flush=True)
    # SIMBAD + Skydex for Tier1 only (frozen scope), plus Tier1 counts
    t1 = V[V.headline_capped].copy() if len(V) and "headline_capped" in V.columns else V
    simbad_txt, skydex_txt = [], []
    for r in t1.itertuples():
        s, _u = (simbad(r.ra_prop, r.dec_prop, 10.0) if ctrl_ok else (None, None))
        simbad_txt.append(fmt(s) if ctrl_ok else "NOT CHECKED (SIMBAD control failed)")
        print(f"{r.cls} sid={r.source_id} simbad: {simbad_txt[-1]}", flush=True)
        time.sleep(1)
    t1["simbad"] = simbad_txt
    t1.to_csv("work/muse_gaiadr4bulgepm/tables/candidates_tier1_simbad.csv", index=False)
    # Skydex via match.py --csv on Tier1 propagated positions
    if len(t1):
        t1[["source_id","cls","ra_prop","dec_prop"]].rename(columns={"ra_prop":"ra","dec_prop":"dec"}).to_csv(
            "work/muse_gaiadr4bulgepm/tables/tier1_for_skydex.csv", index=False)
        import subprocess
        cmd = [".venv/bin/python", "code/skydex/match.py", "--csv", "work/muse_gaiadr4bulgepm/tables/tier1_for_skydex.csv",
               "--id-col", "source_id", "--radius", "10", "--out", "work/muse_gaiadr4bulgepm/tables/tier1_skydex_matches.csv"]
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        open("work/muse_gaiadr4bulgepm/tables/tier1_skydex_stdout.txt", "w").write(out.stdout + "\nSTDERR\n" + out.stderr)
        print(out.stdout[-2000:], flush=True)
    # (c) no-counterpart capped list: in-footprint NONE tier, brightest G first, cap 50 for entry (full in work)
    c = G[(G.tier_match.values == "NONE") & G.in_footprint.values].copy()
    c = c.sort_values("phot_g_mean_mag")
    c.to_csv("work/muse_gaiadr4bulgepm/tables/no_counterpart_full.csv", index=False)
    cols = ["source_id","ra","dec","ra_prop","dec_prop","phot_g_mean_mag","pmtot","ruwe","parallax","plx_snr","subsets","d_near_arcsec"]
    c[cols].head(50).to_csv("work/muse_gaiadr4bulgepm/tables/no_counterpart_entry50.csv", index=False)
    print(f"(c) no-counterpart in-footprint total={len(c)} head50 G range {c.phot_g_mean_mag.iloc[0] if len(c) else None}..{c.phot_g_mean_mag.iloc[49] if len(c)>49 else None}", flush=True)
    # counts context
    ctx = {}
    for th in (50, 100, 200):
        ctx[f"pmtot>{th}_primary_pmsnr5"] = int((prim & (G.pmtot.values > th) & pm_snr_ok).sum())
    ctx["a_pass"] = int(a_pass.sum()); ctx["b_pass"] = int(b_pass.sum())
    ctx["a_tier1"] = int(((V.cls=="a_highPM") & V.tier1).sum()) if len(V) else 0
    ctx["b_tier1"] = int(((V.cls=="b_highRUWE") & V.tier1).sum()) if len(V) else 0
    ctx["a_headline"] = int(((V.cls=="a_highPM") & V.headline).sum()) if len(V) and "headline" in V else 0
    ctx["b_headline"] = int(((V.cls=="b_highRUWE") & V.headline).sum()) if len(V) and "headline" in V else 0
    ctx["a_headline_capped"] = int(((V.cls=="a_highPM") & V.headline_capped).sum()) if len(V) and "headline_capped" in V else 0
    ctx["b_headline_capped"] = int(((V.cls=="b_highRUWE") & V.headline_capped).sum()) if len(V) and "headline_capped" in V else 0
    import json; json.dump(ctx, open("work/muse_gaiadr4bulgepm/tables/candidate_counts.json","w"), indent=1)
    print(ctx, flush=True)
    print("VERIFY DONE", flush=True)
if __name__ == "__main__":
    main()
