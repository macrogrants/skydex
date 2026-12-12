"""Host redshift table (task 7): joins the Roman host candidates (hosts.csv of each light-curve tag) with the external look-ups
   - work/transients2/cls/hostq*/<id>_coverage.csv   (code/archives/coverage.py: Euclid MER + photo-z + grism z, NED, SIMBAD)
   - work/transients2/cls/hostq*/datalab_z.csv       (cls_redshift.py: Legacy Surveys DR10 / DR9 photo-z, DESI DR1)
A catalogue row belongs to the Roman host when its position agrees within 1.0 arcsec (Data Lab rows, which carry
coordinates) or when its distance from the transient equals the host's within 0.35 arcsec (coverage rows, which carry only
the distance).  Adopted prior, in this order: spectroscopic redshift (NED, SIMBAD, DESI with zwarn=0) > Euclid DR1 deep
photo-z > Euclid DR1 wide photo-z > Legacy Surveys DR10 photo-z > DR9 photo-z > Euclid Q1 photo-z.  Euclid NISP grism
redshifts are listed but not adopted (their catalogue probabilities are low and releases disagree for the test case T03).
usage: cls_hostz.py <out.csv> <tag> [<tag> ...]"""
import sys, os, re, glob, numpy as np, pandas as pd
def run(out, tags):
    dls = glob.glob("work/transients2/cls/hostq*/datalab_z.csv")
    dl = pd.concat([pd.read_csv(f) for f in dls], ignore_index=True) if dls else pd.DataFrame(columns=["id", "status"])
    summ = pd.concat([pd.read_csv(f) for f in glob.glob("work/transients2/cls/hostq*/summary.csv")], ignore_index=True) if glob.glob("work/transients2/cls/hostq*/summary.csv") else pd.DataFrame(columns=["pos_id", "archive", "status"])
    rows = []
    for tag in tags:
        hf = "work/transients2/cls/%s/hosts.csv" % tag
        if not os.path.exists(hf): continue
        H = pd.read_csv(hf); H = H[H.host_rank <= 1]
        for h in H.itertuples():
            r = dict(id=h.id, tag=tag)
            if h.host_rank == 0: r.update(host="none within 12 arcsec", host_secure=False); rows.append(r); continue
            mags = {c[5:]: getattr(h, c) for c in H.columns if c.startswith("kron_") and np.isfinite(getattr(h, c))}
            r.update(host_ra=round(h.ra, 6), host_dec=round(h.dec, 6), host_sep_arcsec=round(h.sep, 2), host_semimajor_arcsec=round(h.semimajor, 2), host_r50_arcsec=round(h.r50, 2), host_dA=round(h.dA, 1), host_secure=bool(h.dA < 4),
                     host_kron_ab=";".join("%s=%.2f" % (k.upper(), v) for k, v in sorted(mags.items())))
            cand = []   # (priority, z, lo, hi, kind, source)
            # Data Lab rows
            q = dl[(dl.id == h.id) & (dl.status == "found")].copy()
            for t in sorted(set(dl[dl.id == h.id].table)) if len(dl) else []:
                st = dl[(dl.id == h.id) & (dl.table == t)].status.iloc[0]; r["q_" + t] = st if st != "found" else "rows found, none at host"
            if len(q):
                q["dhost"] = np.hypot((q.ra - h.ra) * np.cos(np.radians(h.dec)), q.dec - h.dec) * 3600; q = q[q.dhost < 1.0].sort_values("dhost")
                for t, g in q.groupby("table"):
                    g = g.iloc[0]
                    if t.startswith("ls_"):
                        r["z_" + t] = "%.3f (%.3f-%.3f)" % (g.z_phot_median, g.z_phot_l68, g.z_phot_u68); r["q_" + t] = "found %.2f arcsec from host, type %s, r=%.2f z=%.2f" % (g.dhost, g.type, g.mag_r, g.mag_z)
                        if g.z_phot_median > 0: cand.append((4 if t == "ls_dr10" else 5, g.z_phot_median, g.z_phot_l68, g.z_phot_u68, "phot", "Legacy Surveys %s photo-z" % t[3:].upper()))
                        if "z_spec" in g and g.z_spec > 0: cand.append((0, g.z_spec, g.z_spec, g.z_spec, "spec", "spec-z listed in Legacy Surveys %s photo-z table" % t[3:].upper()))
                    elif t == "desi_dr1":
                        r["z_desi_dr1"] = "%.4f zwarn=%s %s" % (g.z, g.zwarn, g.spectype); r["q_desi_dr1"] = "found"
                        if g.zwarn == 0: cand.append((0, g.z, g.z, g.z, "spec", "DESI DR1"))
            # coverage rows
            cf_ = [f for f in glob.glob("work/transients2/cls/hostq*/%s_coverage.csv" % h.id)]
            for a in ("irsa_euclid_cat", "ned", "simbad", "vizier"):
                s = summ[(summ.pos_id == h.id) & (summ.archive == a)]
                r["q_" + a] = ("not checked (not queried)" if len(s) == 0 else ("not checked (service failed %s)" % str(s.checked_utc.iloc[0])[:10] if s.status.iloc[0] == "failed" or not str(s.control.iloc[0]).startswith("pass") else s.status.iloc[0] + " (control pass)"))
            if cf_:
                c = pd.read_csv(cf_[0]); c = c[np.abs(c.sep_arcsec - h.sep) < 0.35]
                for g in c.itertuples():
                    note = str(g.note)
                    if g.archive == "irsa_euclid_cat":
                        m = re.search(r"phz_median=([\d.]+e[+-]\d+) \(70% ([\d.]+e[+-]\d+)-([\d.]+e[+-]\d+)", note); rel = "deep" if "deep" in g.survey else ("wide" if "wide" in g.survey else "Q1")
                        if m:
                            z, lo, hi = map(float, m.groups()); r["z_euclid_" + rel] = "%.2f (%.2f-%.2f)" % (z, lo, hi); cand.append(({"deep": 1, "wide": 2, "Q1": 6}[rel], z, lo, hi, "phot", "Euclid %s photo-z" % ("DR1 " + rel if rel != "Q1" else "Q1")))
                        m = re.search(r"spe_z=([\d.]+e[+-]\d+) \+-([\d.]+e[+-]\d+) prob=([\d.]+e[+-]\d+)", note)
                        if m: r["z_euclid_grism_" + rel] = "%.4f (prob %.2f)" % (float(m.group(1)), float(m.group(3)))
                        m = re.search(r"AB: ([^;]+);", note)
                        if m and rel == "deep" or (m and "euclid_ab" not in r): r["euclid_ab"] = m.group(1)
                    elif g.archive in ("ned", "simbad"):
                        m = re.search(r"z\s*=\s*([\d.]+)", note)
                        if m and "no redshift" not in note: r["z_" + g.archive] = "%s (%s)" % (m.group(1), g.ident); cand.append((0, float(m.group(1)), float(m.group(1)), float(m.group(1)), "spec?", "%s %s" % (g.archive.upper(), g.ident)))
            if cand:
                cand.sort(key=lambda v: v[0]); p, z, lo, hi, kind, src = cand[0]; r.update(z=round(z, 4), zlo=round(lo, 4), zhi=round(hi, 4), zkind=kind, zsource=src)
            else: r.update(zkind="none", zsource="no redshift found for the host")
            rows.append(r)
    t = pd.DataFrame(rows); t.to_csv(out, index=False); return t
if __name__ == "__main__":
    t = run(sys.argv[1], sys.argv[2:]); pd.set_option("display.width", 280); pd.set_option("display.max_colwidth", 60)
    print(t[[c for c in ("id", "host_sep_arcsec", "host_dA", "host_secure", "z", "zlo", "zhi", "zkind", "zsource", "z_euclid_deep", "z_euclid_wide", "z_euclid_Q1", "z_ls_dr10", "z_ls_dr9", "z_ned", "z_desi_dr1") if c in t.columns]].to_string(index=False))
