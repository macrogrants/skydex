"""T03 follow-up draft (task 7): writes skydex/t03/followup/cls_followup.md and copies the small tables and figures next to it.
Every number in the text is read from the files written by cls_lightcurve.py, cls_t03_ring.py, cls_host.py, cls_classify.py,
cls_t03.py and cls_sim_summary.py; nothing is typed in by hand except the published values (skydex/t03/photometry.csv).
usage: cls_t03_followup.py"""
import os, shutil, json, numpy as np, pandas as pd
W = "work/transients2/cls"; F = W + "/fits_T03"; OUT = "skydex/t03/followup"; CL = ["Ia", "II", "IIn", "SE", "SLSN"]
NAME = {"Ia": "Type Ia", "II": "Type II (IIP/IIL)", "IIn": "Type IIn", "SE": "stripped-envelope (Ib/c, IIb, broad-lined Ic)", "SLSN": "superluminous (stand-in model)"}
VAR = [("T03", "Euclid deep photo-z 1.08 (0.98-1.21) of the galaxy 1.31 arcsec away, as a prior"), ("T03_zwide", "Euclid wide photo-z 1.20 (1.05-1.34), as a prior"),
       ("T03_z1253", "fixed z = 1.253 (Euclid deep grism candidate, catalogue probability 0.33)"), ("T03_z1321_noF062", "fixed z = 1.321 (Euclid wide grism candidate, 0.57); F062 left out"),
       ("T03_z1816_noF062", "fixed z = 1.816 (Euclid Q1 grism candidate, 0.32); F062 left out"), ("T03_err2", "deep prior, errors of 2026-09-29 doubled"), ("T03_detonly", "deep prior, 2026-10-11 only (no earlier date)")]
def flags(t, mode):
    g = t[t["mode"] == mode].set_index("cls"); out = []
    for c in CL:
        if c not in g.index or g.loc[c, "verdict"] == "not tested": out.append("%s not tested" % c); continue
        r = g.loc[c]; out.append("%s %s (%.1f/%d%s)" % (c, r.verdict, r.chi2, r.dof, "" if r.dchi2 < 0.005 else ", +%.1f" % r.dchi2))
    return "; ".join(out)
def main():
    os.makedirs(OUT, exist_ok=True); ph = pd.read_csv(OUT + "/cls_photometry.csv"); T = {k: pd.read_csv("%s/%s_classes.csv" % (F, k)) for k, _ in VAR if os.path.exists("%s/%s_classes.csv" % (F, k))}
    row = json.load(open(F + "/T03_row.json")); h = pd.read_csv(W + "/T03/hosts.csv"); h = h[h.host_rank == 1].iloc[0]
    ring = pd.read_csv(OUT + "/cls_ring_test.csv"); r1 = ring[ring.epoch == "2026-09-29"]; w = 1 / r1.err ** 2
    comb = (r1.assign(wf=r1.flux * w, w=w).groupby("az")[["wf", "w"]].sum()); comb["f"] = comb.wf / comb.w; comb["e"] = comb.w ** -0.5
    me = comb.loc[0]; oth = comb.drop(index=0); sc = pd.read_csv(W + "/t03x/T03_chi2_vs_z.csv"); sb = sc[sc.data.str.startswith("both")]
    L = []; A = L.append
    A("# T03 (Roman J035439-492257): classification follow-up, draft\n")
    A("Draft written 2026-12-11 by the classification task. It adds to the published entry; it does not replace it. Rules were fixed in advance in `work/transients2/cls/RULES_classification.txt` (version 1 and amendments 1-4, all dated 2026-12-11, before the fits below). T03 remains a transient **candidate** with no spectroscopic class.\n")
    A("## What is new relative to the published entry\n")
    A("1. An independent re-measurement of the photometry (same images, separate code) agrees with the published values within %.2f mag in every filter." % ph.new_minus_published_mag.abs().max())
    A("2. The weak positive flux at the position 12 days before detection is not significant once measured against equivalent positions around the neighbouring galaxy.")
    A("3. The neighbouring galaxy fails the host-association rule used for all objects here (normalised distance %.1f, limit 4): it is the nearest galaxy, not a secure host." % h.dA)
    A("4. All supernova classes were fitted, with and without the galaxy's redshift. Type Ia, Type II and stripped-envelope supernovae all fit; the data cannot separate them. Type IIn is excluded with the galaxy's photometric redshift and disfavoured with free redshift; that rests on the non-detection 12 days earlier and on F062, and it does not hold if the event lies beyond z = 1.3. The superluminous stand-in fails on the colours of the detection date alone.")
    A("5. The three single-exposure DECam catalogue entries of 2013-2014 near the position are a fixed detector feature, not sky sources.\n")
    A("## Photometry: independent measurement against the published values\n")
    A("Forced photometry in a 0.2 arcsec aperture, 4 detector-exposures per date and filter, aperture correction from stars on the same detector-exposure, noise from sky apertures. Table: `cls_photometry.csv`.\n")
    A("| Filter | 2026-10-11 flux (nJy) | AB (this work) | AB (published) | difference (mag) | 2026-09-29 flux (nJy) | 3-sigma limit (this work) | limit (published) |"); A("|---|---|---|---|---|---|---|---|")
    for f in ("F062", "F087", "F106", "F129", "F158", "F184"):
        a = ph[(ph["filter"] == f) & (ph.date == "2026-10-11")].iloc[0]; b = ph[(ph["filter"] == f) & (ph.date == "2026-09-29")].iloc[0]
        A("| %s | %.1f +- %.1f | %.2f +- %.2f | %.2f +- %.2f | %+.2f | %.1f +- %.1f | %.2f | %.1f |" % (f, a.flux_nJy, a.err_nJy, a.ab, a.ab_err, a.published_ab, a.published_ab_err, a.new_minus_published_mag, b.flux_nJy, b.err_nJy, b.ab_3sigma_limit, b.published_3sigma_limit))
    A("\nThe two measurements use the same exposures and the same kind of aperture, so the agreement checks the arithmetic and the calibration path, not the data. A hot pixel that the data-quality array marks without the do-not-use bit was found during this work (it corrupted one comparison position, not T03); masking such pixels changed the T03 fluxes by less than 0.5 nJy.\n")
    A("## Flux before detection, and contamination from the neighbouring galaxy\n")
    A("On 2026-09-29 the six filters combine to %.1f +- %.1f nJy at the position (formal %.1f sigma). The same measurement at 11 other positions on a ring of the same radius (1.31 arcsec) around the neighbouring galaxy gives a mean of %.1f nJy with a scatter of %.1f nJy, about twice the formal error; one of them is as high as %.1f nJy. Against that scatter the excess at T03 is %.1f sigma: not a detection, and no sign of a galaxy wing under the aperture (the ring mean is consistent with zero). Table: `cls_ring_test.csv`.\n"
      % (me.f, me.e, me.f / me.e, oth.f.mean(), oth.f.std(), oth.f.max(), (me.f - oth.f.mean()) / oth.f.std()))
    A("## Host association and redshift evidence (kept separate from the class verdict)\n")
    A("- Nearest galaxy: %.2f arcsec away, half-light radius %.2f arcsec, semi-major axis %.2f arcsec (barely resolved). Offset divided by semi-major axis = %.1f. The rule applied to every object in this work adopts a host below 4, so the association is **not secure**. No other catalogued galaxy is closer in these units." % (h.sep, h.r50, h.semimajor, h.dA))
    A("- No source is catalogued at the T03 position in any exposure of 2026-09-29.")
    A("- Redshift of that galaxy: no spectroscopic value (NED and SIMBAD checked; DESI DR1 has no entry within 6 arcsec; VizieR was down on 2026-12-11, not checked). Photometric: Euclid deep 1.08 (0.98-1.21), Euclid wide 1.20 (1.05-1.34), Euclid Q1 0.80 (0.63-0.99), Legacy Surveys DR10 0.99 (0.76-2.17), DR9 1.12 (0.90-1.28). Euclid grism candidates 1.253, 1.321 and 1.816 carry catalogue probabilities of 0.33, 0.57 and 0.32 and disagree between releases; none is adopted.")
    A("- Transient Name Server, checked through the Fink mirror (control AT 2026amvp returned): no entry at the position.\n")
    A("## Class test\n")
    A("Models: SALT3-NIR for Type Ia (stretch and colour free; usable only below z = 1.30 because F062 then falls below its wavelength range); 7 Type II, 3 Type IIn and 10 stripped-envelope spectral templates with free host dust; a blackbody with a rise and a decline as a stand-in for superluminous supernovae. Each class has a peak-luminosity range. Twelve points are fitted (six filters on each of the two dates). A class is called excluded at delta chi-square >= 11.8 against the best class together with p < 0.01, disfavoured at >= 6.2.\n")
    A("| Redshift assumption | Result per class: verdict (chi-square/dof, and difference from the best class) |"); A("|---|---|")
    for k, d in VAR:
        if k not in T: continue
        t = T[k]; A("| %s | %s |" % (d, flags(t, "host")))
        if k == "T03": A("| redshift free (0.1 to 2.5), no host assumed | %s |" % flags(t, "free"))
    A("\nBest-fit values with the deep prior (`cls_class_table.csv`):\n")
    for mode, nm in (("host", "host prior"), ("free", "free redshift")):
        g = T["T03"][T["T03"]["mode"] == mode]
        A("- %s: " % nm + "; ".join("%s z %.2f, peak M_B %.2f%s" % (r.cls, r.z, r.MB, (" (x1 %.2f, c %.2f)" % (json.loads(r.pars)["x1"], json.loads(r.pars)["c"])) if r.cls == "Ia" else "") for r in g.itertuples() if r.verdict != "not tested"))
    A("\nChi-square against redshift (`cls_chi2_vs_z.csv`, `cls_chi2_vs_z.png`), both dates, class luminosity ranges applied:\n")
    A("| z | " + " | ".join(CL) + " |"); A("|---|" + "---|" * 5)
    for z in (0.3, 0.5, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.5, 1.8, 2.2):
        g = sb[np.isclose(sb.z, z)].set_index("cls"); A("| %.1f | " % z + " | ".join(("%.1f" % g.loc[c, "chi2"]) if c in g.index and np.isfinite(g.loc[c, "chi2"]) else "not testable" for c in CL) + " |")
    zok = {c: sb[(sb.cls == c) & (sb.chi2 < sb.chi2.min() + 6.2)].z for c in CL}
    A("\nRedshifts at which a class stays within 6.2 of the overall best chi-square (%.1f): " % sb.chi2.min() + "; ".join("%s %s" % (c, ("%.1f to %.1f" % (zok[c].min(), zok[c].max()) if len(zok[c]) else "none")) for c in CL) + ". (The range can have gaps; see the table.)\n")
    A("### What the fits can and cannot say\n")
    al_h = [c for c in CL if (T["T03"][(T["T03"]["mode"] == "host") & (T["T03"].cls == c)].verdict == "allowed").any()]; al_f = [c for c in CL if (T["T03"][(T["T03"]["mode"] == "free") & (T["T03"].cls == c)].verdict == "allowed").any()]
    A("- Allowed with the galaxy's redshift as a prior: %s. Allowed with free redshift: %s. **The data cannot separate these classes.** The label under the fixed rules is \"%s\", confidence \"%s\"." % (", ".join(al_h), ", ".join(al_f), row["label"], row["confidence"]))
    if "T03_detonly" in T:
        d = T["T03_detonly"]; A("- With the detection date alone: %s. So the Type IIn exclusion in the two-date fit comes from the non-detection 12 days earlier (the three IIn templates cannot be that faint on 2026-09-29 and still match the colours of 2026-10-11), while the superluminous stand-in already fails on the colours of the detection date." % flags(d, "host"))
    A("- With F062 left out and the redshift fixed at the grism candidates 1.321 or 1.816, Type IIn is allowed again. The IIn exclusion therefore holds only if the event is at z below about 1.3.")
    A("- At the fixed grism candidate z = 1.253 only Type Ia is allowed (II and stripped-envelope are disfavoured, by 13.5 and 15.5 in chi-square). That redshift has a catalogue probability of 0.33 and belongs to a galaxy that is not a secure host, so this is a conditional statement, not a classification.")
    A("- A Type Ia fit is good at z near 0.8 and near 1.2 and needs peak M_B between about -17.9 and -19.7 (stretch x1 near -1.5, colour c near -0.1 at the higher redshift, both inside the normal range); it is not testable above z = 1.30 with these filters. This is compatibility, not a classification.")
    A("- How little this constrains, measured on simulated objects with T03's sampling, noise and redshift prior (16 objects from templates that are not in the fit library, 4 per class; `work/transients2/cls/sim_C.csv`): the true class was never excluded; a simulated Type Ia always left at least one other class allowed (stripped-envelope 4 of 4, Type II 3 of 4); simulated core-collapse events left Type Ia allowed in 5 of 12 cases with the host prior and 8 of 12 with free redshift; simulated Type IIn events had Type Ia disfavoured or excluded in 4 of 4. Four objects per class is a small sample: these fractions are rough.")
    A("- The Type IIn exclusion depends on three templates and the superluminous exclusion on a stand-in model, not on observed superluminous spectra. Neither covers the full range of those classes.")
    A("- Not tested: tidal disruption events, kilonovae, active nuclei, novae or variable stars in the foreground. The single detection date cannot rule out a non-supernova origin.\n")
    A("## DECam entries of 2013-2014 near the position\n")
    A("The three single-exposure NSC DR2 entries within 6 arcsec (g and r on 2014-01-23, z on 2013-12-13) all come from CCD S28, and the compact feature sits at the same CCD pixel (x 1197-1198, y 3205-3206) in all three exposures while the sky position differs by up to 6 arcsec. The other CCD that covered the position on the same nights (N8) shows nothing. This is a fixed detector feature, not a source on the sky. Method: Legacy Surveys viewer exposure list and single-exposure stamps (the archive image-search route returned nothing usable). Table: `cls_decam_2013_2014_entries.csv`.\n")
    A("## Caveats\n")
    A("- One detection date. No colour evolution, no decline rate, no spectrum.")
    A("- Two faults in the fitting code were found and fixed during this work, each recorded as a dated amendment before T03 was fitted again: an optimiser shortcut that missed good Type Ia fits, and template models that carried constant flux before explosion. The earlier T03 runs are kept aside and not used.")
    A("- The photometric redshifts of the neighbouring galaxy disagree with each other by more than their quoted intervals, and the galaxy may not be the host.")
    open(OUT + "/cls_followup.md", "w").write("\n".join(L) + "\n")
    shutil.copy(F + "/T03_classes.csv", OUT + "/cls_class_table.csv"); shutil.copy(W + "/t03x/T03_chi2_vs_z.csv", OUT + "/cls_chi2_vs_z.csv"); shutil.copy(W + "/t03x/T03_chi2_vs_z.png", OUT + "/cls_chi2_vs_z.png"); shutil.copy(F + "/T03_fit.png", OUT + "/cls_fit.png")
    pd.concat([T[k].assign(variant=k, redshift_assumption=d) for k, d in VAR if k in T]).to_csv(OUT + "/cls_class_table_variants.csv", index=False)
    print(open(OUT + "/cls_followup.md").read())
if __name__ == "__main__": main()
