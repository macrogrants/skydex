"""Object list for the classification fits (task 7): joins known_transients.csv with the host/redshift table and decides the
flux mode by rule R0 (free baseline per filter when an extended Roman source lies within 1.0 arcsec or within twice its
semi-major axis; raw fluxes otherwise).  The host redshift prior is used only when the host is adopted (dA < 4), except for
objects listed in FORCE_HOST, where the nearest galaxy's redshift is used and the association is flagged as not secure.
usage: cls_objects.py <out.csv> <tag> [<tag> ...]      (tags searched in order for lc_<id>.csv)"""
import sys, os, json, numpy as np, pandas as pd
FORCE_HOST = {"T03"}; EBV = {1084: 0.0314, 1042: 0.0304, 1062: 0.0057, 1020: 0.0199, 1043: np.nan}      # Schlafly & Finkbeiner, IRSA dust service 2026-12-11
def run(out, tags, cands=None):
    # cands: optional csv (id, ra, dec, prog [, status, note, mwebv]) used instead of the known-transient list, e.g. for new candidates
    K = pd.read_csv(cands or "work/transients2/known/known_transients.csv", dtype=dict(id=str))
    for c, d in (("status", "new" if cands else "known"), ("note", ""), ("mwebv", np.nan)):
        if c not in K.columns: K[c] = d
    Z = pd.read_csv("work/transients2/cls/hostz.csv", dtype=dict(id=str)).set_index("id")
    T = pd.read_csv("work/transients2/cls/tns_fink_mirror_check.csv", dtype=dict(id=str)).drop_duplicates("id").set_index("id"); rows = []
    for k in K.itertuples():
        tag = next((t for t in tags if os.path.exists("work/transients2/cls/%s/lc_%s.csv" % (t, k.id))), None)
        if tag is None: continue
        r = dict(id=k.id, tag=tag, status="own candidate (published 2026-12-11)" if k.id == "T03" else k.status, prog=k.prog, mwebv=k.mwebv if np.isfinite(k.mwebv) else EBV.get(int(k.prog), 0.02), note=k.note, tns=("%s (no type, no redshift)" % T.loc[k.id, "tns"]) if k.id in T.index and str(T.loc[k.id, "tns"]).startswith("AT") else "no entry within 3 arcsec")
        z = Z.loc[k.id] if k.id in Z.index else None
        if z is not None and isinstance(z, pd.DataFrame): z = z[z.tag == tag].iloc[0] if (z.tag == tag).any() else z.iloc[0]
        if z is None or not np.isfinite(z.get("host_sep_arcsec", np.nan)):
            r.update(flux="raw", zkind="none", zsource="no extended Roman source within 12 arcsec", host_secure=False); rows.append(r); continue
        on = (z.host_sep_arcsec < 1.0) or (z.host_sep_arcsec < 2 * z.host_semimajor_arcsec)
        # amendment 4: also when the faintest date of each filter, combined over filters, is itself above 5 sigma (light under the aperture)
        lc = pd.read_csv("work/transients2/cls/%s/lc_%s.csv" % (tag, k.id)); lc = lc[np.isfinite(lc.flux_nJy) & (lc.err_nJy > 0)]; m = lc.loc[lc.groupby("filt").flux_nJy.idxmin()]
        nep = lc.groupby("filt").size().reindex(m.filt).values; m = m[nep >= 2]
        qs = float((m.flux_nJy / m.err_nJy ** 2).sum() / np.sqrt((1 / m.err_nJy ** 2).sum())) if len(m) else 0.0; r["faintest_dates_combined_sigma"] = round(qs, 1)
        on = on or qs > 5
        r.update(flux="baseline" if on else "raw", host_desc="%.6f %+.6f; Kron AB %s" % (z.host_ra, z.host_dec, z.host_kron_ab), host_sep_arcsec=z.host_sep_arcsec, host_dA=z.host_dA, host_secure=bool(z.host_secure))
        use = (bool(z.host_secure) or k.id in FORCE_HOST) and z.zkind in ("phot", "spec")
        if use: r.update(zkind=z.zkind, z=z.z, zlo=z.zlo, zhi=z.zhi, zsource=z.zsource + ("" if z.host_secure else " (host association not secure)"))
        else: r.update(zkind="none", zsource=("nearest galaxy not adopted as host (dA %.1f)" % z.host_dA) if not z.host_secure else str(z.zsource))
        for c in z.index:
            if c.startswith("z_") or c.startswith("q_"): r[c] = z[c]
        rows.append(r)
    t = pd.DataFrame(rows); t.to_csv(out, index=False); return t
if __name__ == "__main__":
    av = [x for x in sys.argv[1:] if not x.startswith("--cands=")]; cf_ = next((x[8:] for x in sys.argv[1:] if x.startswith("--cands=")), None)
    t = run(av[0], av[1:], cf_); pd.set_option("display.width", 250); print(t[[c for c in ("id", "tag", "flux", "mwebv", "host_sep_arcsec", "host_dA", "host_secure", "zkind", "z", "zlo", "zhi", "zsource") if c in t.columns]].to_string(index=False))
