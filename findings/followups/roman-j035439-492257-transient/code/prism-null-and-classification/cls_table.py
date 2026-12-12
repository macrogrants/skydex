"""Final classification table (task 7): joins the per-object fit rows (cls_classify.py), the host/redshift table
(cls_hostz.py) and the object list into work/transients2/cls/classification_table.csv and .md.
Class flags: A allowed, D disfavoured, X excluded, P poor fit (nothing in the library fits), - not tested, in the order
Ia / II / IIn / SE / SLSN; given once with the host-redshift prior and once with free redshift.
Also writes class_table.csv (shorter column set, with plain lists of allowed / disfavoured / excluded classes) and class_table.txt.
usage: cls_table.py <objects.csv> [--fits dir1,dir2,...] [--out work/transients2/cls/classification_table]"""
import sys, os, json, argparse, numpy as np, pandas as pd
FLAG = {"allowed": "A", "disfavoured": "D", "excluded": "X", "poor fit": "P", "not tested": "-", "no host z": "."}
CL = ["Ia", "II", "IIn", "SE", "SLSN"]
def g(r, k, d=""):
    v = r.get(k, d); return d if (v is None or (isinstance(v, float) and not np.isfinite(v))) else v
def pm(v, e, f="%.2f"):
    if v == "": return ""
    return (f % v) + ((" +- " + f % e) if (e != "" and np.isfinite(e) and e > 0.005) else "")
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("objects"); ap.add_argument("--fits", default="work/transients2/cls/fits"); ap.add_argument("--out", default="work/transients2/cls/classification_table"); a = ap.parse_args()
    O = pd.read_csv(a.objects, dtype=dict(id=str)); rows = []
    for _, o in O.iterrows():
        ff = [x for x in ["%s/%s_row.json" % (d, o["id"]) for d in a.fits.split(",")] if os.path.exists(x)]; r = json.load(open(ff[0])) if ff else {}
        mode = "host" if g(r, "Ia_host", "no host z") != "no host z" and "best_class_host" in r else "free"
        row = dict(object=o["id"], status=o["status"], host=g(o, "host_desc"), host_offset_arcsec=g(o, "host_sep_arcsec"), host_dA=g(o, "host_dA"), host_secure=g(o, "host_secure"),
                   z_host=g(o, "z"), z_lo=g(o, "zlo"), z_hi=g(o, "zhi"), z_kind=o["zkind"], z_source=g(o, "zsource"), n_epochs=g(r, "n_epochs"), n_filters=g(r, "n_filters"), n_points=g(r, "n_points"), n_det_epochs=g(r, "n_det_epochs"),
                   flux_mode=g(r, "flux_mode"), best_class_host_z=g(r, "best_class_host"), best_class_free_z=g(r, "best_class_free"))
        for m in ("host", "free"):
            for c in CL: row["%s_%s_z" % (c, m)] = g(r, "%s_%s" % (c, m), "not fitted")
            row["flags_%s_z" % m] = "/".join(FLAG.get(g(r, "%s_%s" % (c, m), ""), "?") for c in CL) if r else ""
            row["Ia_chi2_dof_%s_z" % m] = g(r, "Ia_%s_chi2_dof" % m); row["Ia_dchi2_%s_z" % m] = g(r, "Ia_%s_dchi2" % m); row["best_alternative_%s_z" % m] = g(r, "best_alt_" + m); row["best_alternative_chi2_dof_%s_z" % m] = g(r, "best_alt_chi2_dof_" + m)
            for c in CL[1:]: row["%s_dchi2_%s_z" % (c, m)] = g(r, "%s_%s_dchi2" % (c, m)); row["%s_chi2_dof_%s_z" % (c, m)] = g(r, "%s_%s_chi2_dof" % (c, m))
        row.update(Ia_fit_mode=mode if r else "", Ia_z=g(r, "Ia_z_" + mode), Ia_z_err=g(r, "Ia_z_err_" + mode), Ia_t0_mjd=g(r, "Ia_t0_" + mode), Ia_t0_err=g(r, "Ia_t0_err_" + mode), Ia_x1=g(r, "Ia_x1_" + mode), Ia_x1_err=g(r, "Ia_x1_err_" + mode),
                   Ia_c=g(r, "Ia_c_" + mode), Ia_c_err=g(r, "Ia_c_err_" + mode), Ia_x1_c_normal=g(r, "Ia_x1c_normal_" + mode), Ia_peak_MB=g(r, "Ia_MB_" + mode), Ia_peak_MB_if_luminosity_free=g(r, "Ia_MB_shape_only_" + mode),
                   best_class_peak_MB=g(r, "best_MB_" + mode), label=g(r, "label", "not fitted"), confidence=g(r, "confidence", "none"), label_note=g(r, "label_note"), dispersed_light_coverage="", tns_fink_mirror=g(o, "tns"), note=g(o, "note"))
        for m in ("host", "free"):                      # plain lists: allowed / disfavoured / excluded with the delta chi-square and dof of the class fit
            if not r or g(r, "Ia_%s" % m, "no host z") == "no host z": row["allowed_%s_z" % m] = row["excluded_%s_z" % m] = row["disfavoured_%s_z" % m] = "" if r else "not fitted"; continue
            for name, vv in (("allowed", ("allowed",)), ("disfavoured", ("disfavoured", "poor fit")), ("excluded", ("excluded",))):
                row["%s_%s_z" % (name, m)] = ", ".join(c if name == "allowed" else "%s (dchi2 %.1f; chi2/dof %s%s)" % (c, g(r, "%s_%s_dchi2" % (c, m), np.nan), g(r, "%s_%s_chi2_dof" % (c, m)), "; poor fit" if g(r, "%s_%s" % (c, m)) == "poor fit" else "") for c in CL if g(r, "%s_%s" % (c, m)) in vv)
            row["not_tested_%s_z" % m] = ", ".join(c for c in CL if g(r, "%s_%s" % (c, m)) == "not tested")
        bd = str(g(r, "best_chi2_dof_" + mode, "0/1")); nodof = bool(r) and int(bd.split("/")[1]) <= 0
        if nodof: row["label"] = "unclassified (too few points for the free parameters)"; row["confidence"] = "none"; row["label_note"] = "best class has dof <= 0: 'allowed' carries no weight; an exclusion means the class cannot reproduce the points at all"
        al = [c for c in CL if g(r, "%s_%s" % (c, mode)) == "allowed"] if r else []
        row["separation"] = ("" if not r else "no test possible (no degrees of freedom); listed as allowed: %s" % " / ".join(al) if nodof else "cannot separate %s" % " / ".join(al) if len(al) > 1 else ("only %s allowed" % al[0] if len(al) == 1 else "no class fits"))
        if g(o, "separation_override") != "": row["separation"] = o["separation_override"]
        try:                                             # dates from the light-curve file (a date can straddle midnight)
            lcf = pd.read_csv(r["lc"]); lcf = lcf[np.isfinite(lcf.flux_nJy)]
            if "epoch" in lcf.columns: row["n_epochs"] = int(lcf.epoch.astype(str).str.slice(0, 10).nunique()) if lcf.epoch.astype(str).str.slice(0, 10).nunique() < row["n_epochs"] else row["n_epochs"]
        except Exception: pass
        rows.append(row)
    T = pd.DataFrame(rows); T.to_csv(a.out + ".csv", index=False)
    short = ["object", "status", "host", "host_offset_arcsec", "host_dA", "host_secure", "z_host", "z_lo", "z_hi", "z_kind", "z_source", "n_epochs", "n_filters", "n_points", "n_det_epochs", "flux_mode", "best_class_host_z", "best_class_free_z",
             "Ia_chi2_dof_host_z", "Ia_chi2_dof_free_z", "best_alternative_host_z", "best_alternative_chi2_dof_host_z", "best_alternative_free_z", "best_alternative_chi2_dof_free_z", "allowed_host_z", "disfavoured_host_z", "excluded_host_z", "not_tested_host_z",
             "allowed_free_z", "disfavoured_free_z", "excluded_free_z", "not_tested_free_z", "separation", "best_class_peak_MB", "Ia_fit_mode", "Ia_z", "Ia_z_err", "Ia_x1", "Ia_x1_err", "Ia_c", "Ia_c_err", "Ia_x1_c_normal", "Ia_peak_MB", "label", "confidence", "label_note", "dispersed_light_coverage", "tns_fink_mirror", "note"]
    cdir = os.path.dirname(a.out); T[[c for c in short if c in T.columns]].to_csv(cdir + "/class_table.csv", index=False)
    with open(cdir + "/class_table.txt", "w") as fh:
        fh.write("Classification table, task 7 (rules: RULES_classification.txt; every verdict given with the host-redshift prior and with free redshift).\n"
                 "'excluded' = delta chi-square >= 11.8 against the best class and p < 0.01; 'disfavoured' = delta chi-square >= 6.2; everything else is allowed.\n"
                 "Known objects are controls or follow-up, not discoveries.  A label is never a spectroscopic classification.\n\n")
        for st in list(dict.fromkeys(x["status"] for x in rows)):
            fh.write("==== %s ====\n" % st)
            for r in [x for x in rows if x["status"] == st]:
                z = ("%.3f (%.2f-%.2f) %s" % (r["z_host"], r["z_lo"], r["z_hi"], r["z_source"]) if r["z_kind"] == "phot" else ("%.4f %s" % (r["z_host"], r["z_source"]) if r["z_kind"] not in ("none", "") else "none (%s)" % r["z_source"]))
                ho = ("%s; offset %.2f arcsec, dA %.1f%s" % (r["host"], r["host_offset_arcsec"], r["host_dA"], "" if str(r["host_secure"]) == "True" else ", NOT secure")) if r["host_offset_arcsec"] != "" else "no host found"
                fh.write("%s\n  host: %s\n  redshift: %s\n  data: %s epochs, %s filters, %s points (%s)\n" % (r["object"], ho, z, r["n_epochs"], r["n_filters"], r["n_points"], r["flux_mode"]))
                for m in ("host", "free"):
                    if r.get("allowed_%s_z" % m, "") == "" and r.get("excluded_%s_z" % m, "") == "" and r.get("disfavoured_%s_z" % m, "") == "": fh.write("  %s z: %s\n" % (m, "no host redshift" if m == "host" else "not fitted")); continue
                    fh.write("  %s z: allowed %s | disfavoured %s | excluded %s%s\n        Ia chi2/dof %s; best alternative %s %s\n" % (m, r["allowed_%s_z" % m] or "none", r["disfavoured_%s_z" % m] or "none", r["excluded_%s_z" % m] or "none",
                             (" | not tested %s" % r["not_tested_%s_z" % m]) if r.get("not_tested_%s_z" % m) else "", r["Ia_chi2_dof_%s_z" % m] or "-", r["best_alternative_%s_z" % m], r["best_alternative_chi2_dof_%s_z" % m]))
                if r["Ia_z"] != "": fh.write("  Ia fit (%s z): z %s, x1 %s, c %s, peak M_B %s%s\n" % (r["Ia_fit_mode"], pm(r["Ia_z"], r["Ia_z_err"]), pm(r["Ia_x1"], r["Ia_x1_err"]), pm(r["Ia_c"], r["Ia_c_err"], "%.3f"), r["Ia_peak_MB"], "" if str(r["Ia_x1_c_normal"]) == "True" else " (x1 or c at a bound: not normal)"))
                fh.write("  verdict: %s; %s; confidence %s%s\n\n" % (r["label"], r["separation"], r["confidence"], ("  [" + str(r["note"]) + "]") if r["note"] != "" else ""))
    with open(a.out + ".md", "w") as fh:
        fh.write("| Object | Status | Host offset (arcsec; dA) | Redshift (source) | Epochs / filters / points | Classes, host z (Ia/II/IIn/SE/SLSN) | Classes, free z | Best class (host z; free z) | Ia chi2/dof (host; free) | Best alternative chi2/dof | Ia fit: z, x1, c | Ia peak M_B | Label | Confidence | Dispersed light |\n")
        fh.write("|" + "---|" * 15 + "\n")
        for r in rows:
            z = ("%.3f (%.2f-%.2f), %s" % (r["z_host"], r["z_lo"], r["z_hi"], r["z_source"]) if r["z_kind"] == "phot" else ("%.4f, %s" % (r["z_host"], r["z_source"]) if r["z_kind"] not in ("none", "") else "none"))
            ho = ("%.2f; %.1f%s" % (r["host_offset_arcsec"], r["host_dA"], "" if str(r["host_secure"]) == "True" else " (not secure)")) if r["host_offset_arcsec"] != "" else "no host found"
            ia = "z %s, x1 %s, c %s (%s z)%s" % (pm(r["Ia_z"], r["Ia_z_err"]), pm(r["Ia_x1"], r["Ia_x1_err"]), pm(r["Ia_c"], r["Ia_c_err"], "%.3f"), r["Ia_fit_mode"], "" if str(r["Ia_x1_c_normal"]) == "True" else "; x1/c not normal") if r["Ia_z"] != "" else ""
            m = r["Ia_fit_mode"] or "free"
            fh.write("| %s | %s | %s | %s | %s / %s / %s | %s | %s | %s; %s | %s; %s | %s %s | %s | %s | %s | %s | |\n" % (r["object"], r["status"], ho, z, r["n_epochs"], r["n_filters"], r["n_points"], r["flags_host_z"] if "." not in r["flags_host_z"] else "no host z", r["flags_free_z"],
                     r["best_class_host_z"] or "-", r["best_class_free_z"] or "-", r["Ia_chi2_dof_host_z"] or "-", r["Ia_chi2_dof_free_z"] or "-", r["best_alternative_%s_z" % m], r["best_alternative_chi2_dof_%s_z" % m], ia, r["Ia_peak_MB"], r["label"], r["confidence"]))
        fh.write("\nFlags: A allowed, D disfavoured, X excluded, P poor fit, - not tested. Rules: RULES_classification.txt. Dispersed-light column is left for the spectra task.\n")
    print(open(a.out + ".md").read())
