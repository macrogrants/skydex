# Text pieces of the Kepler-field entry that carry numbers of the final run. Executed by make_entry.py (which defines D, C, N, new, ...).
# HAND holds numbers copied from the text outputs of the final run (file named beside each); the rest is computed from the attached tables.
import re
O = "work/pm/kepler1087/"
K = pd.read_csv(D + "kepler_known_checks.csv"); K["published_motion"] = K.published_motion.fillna(""); K["published_motion_agrees"] = K.published_motion_agrees.fillna("")
CA = pd.concat([pd.read_csv(f) for f in sorted(__import__("glob").glob(D + "kepler_confirmed_all_part*.csv"))], ignore_index=True)
LT = pd.read_csv(O + "latent_objects.csv"); PX = pd.read_csv(O + "cut/pixel_check.csv", header=None, names=["name", "idx", "band", "n_gaia", "tieE", "tieN", "scatE", "scatN", "pix_pmE", "pix_pmN", "cat_pmE", "cat_pmN"]).drop_duplicates("name", keep="last")
HAND = dict(
    # plan.txt, depth.txt, first_stats.txt, combine.txt
    area1=None, area2=None, n_ps1=None, base_lo=None, base_hi=None, base_med=None, depth5=None, tie_n=None, tie_rms=None, n_first_matched=None,
    # select.txt
    n_gaia_clean=None, floor_bright=None, floor_mid=None, floor_t1=None, floor_t2=None, floor_t3=None, n_clean_targets=None, n_nogaia=None, n_2p=None,
    rec_all=None, rec_clean=None, rec_ok=None, rec_frac=None, rec_slopeE=None, rec_slopeN=None, rec_scatE=None, rec_scatN=None,
    fm_n=None, fm_all=None, fm_rate=None, ext_all=None, ext_n=None, chance_rate=None, chance_orph=None, chance_exp=None,
    inj_n=None, inj_20=None, inj_30=None, inj_40=None, inj_55=None, inj_40_b=None, inj_40_f=None, clean_frac=None, unclean_pct=None,
    surv=None, surv_single=None, t1_avail=None, t1_pass=None,
    # uhs.txt
    t2_avail=None, t2_pass=None, t2_gaia_pass=None, t2_gaia_n=None, t2_false45=None, t2_wrong_pass=None, t2_wrong_n=None,
    # final.txt
    pr_20=None, pr_50=None, n_two_only=None, n_single=None, n_rej=None,
    # band_controls.txt
    band_fail=None, band_n=None, band_ctl_movers=None, band_ctl_false=None, band_ctl_rej=None,
    # fast.txt
    fast_pairs=None, fast_ctl=None, fast_track=None, fast_ctl_track=None, fast_ctl_all=None, fast_gaia=None, inj_fast=None,
    # latent.txt
    lat_det=None, lat_hits=None, lat_chance=None, lat_note=None,
    # simbad_field.txt, cpm_pairs.txt, judgement
    simbad_field=None, wd_cost=None, cpm_text=None, false_exp=None, gap_pct=None, wd_kilic=None, ucd_d=None)
exec(open(D + "hand_numbers.py").read())            # fills HAND from the final run
cl = lambda s: int((C["class"] == s).sum()); fmt = lambda v: "%+.1f" % v
NUM = dict(HAND)
NUM.update(n_list=N, n_slow=int((C.channel == "slow").sum()), n_fast=int((C.channel == "fast").sum()), n_conf_all=len(CA), n_wd=cl("white dwarf candidate"), n_wds=cl("white dwarf or extreme subdwarf candidate"),
           n_halo=cl("halo subdwarf candidate"), n_ucd=cl("ultracool dwarf candidate"), n_disc=cl("disc dwarf"), fast_listed=int((C.channel == "fast").sum()),
           f146_lo="%.1f" % C.F146_AB.quantile(0.05), f146_hi="%.1f" % C.F146_AB.quantile(0.95), i_lo="%.1f" % C.iMeanPSFMag[C.iMeanPSFMag > 0].quantile(0.05), i_hi="%.1f" % C.iMeanPSFMag[C.iMeanPSFMag > 0].quantile(0.95),
           err_med="%.1f" % np.median(np.hypot(C.err_pmE, C.err_pmN) / np.sqrt(2)), n_list_nogaia=int((C.gaia_dr3_status == "no source").sum()), n_list_2p=int((C.gaia_dr3_status != "no source").sum()))
b = C[C.third_epoch == "T1+T2"]; NUM.update(n_t1t2=len(b), t1t2_diff="%.1f" % np.median(np.hypot(b.gaia_to_roman_pmE - b.pmE_masyr, b.gaia_to_roman_pmN - b.pmN_masyr)))
pp = PX.assign(d=np.hypot(PX.pix_pmE - PX.cat_pmE, PX.pix_pmN - PX.cat_pmN)); NUM["pix_summary"] = "the pixel and catalogue motions differ by %.1f to %.1f mas/yr for motions of %d to %d mas/yr (`pixel_check.csv`)" % (pp.d.min(), pp.d.max(), np.hypot(pp.cat_pmE, pp.cat_pmN).min(), np.hypot(pp.cat_pmE, pp.cat_pmN).max())
# table of selected objects: every white-dwarf candidate, then the fastest of the other classes
third = lambda t: {"T1": "G", "T2": "U", "T1+T2": "G, U", "T1 track": "G", "T2 track": "U", "T1+T2 track": "G, U"}.get(t, t)
sel = pd.concat([C[C["class"] == "white dwarf candidate"].sort_values("pm_masyr", ascending=False), C[C["class"] != "white dwarf candidate"].sort_values("pm_masyr", ascending=False).head(12)])
rows = ["| Object | F146 | r | i | motion E, N | ± | total | third epoch | class | published motion |", "|---|---|---|---|---|---|---|---|---|---|"]
for _, r in sel.iterrows():
    rows.append("| %s | %.2f | %s | %s | %s, %s | %.1f | %.1f | %s | %s | %s |" % (r["name"], r.F146_AB, "%.2f" % r.rMeanPSFMag if r.rMeanPSFMag > 0 else "", "%.2f" % r.iMeanPSFMag if r.iMeanPSFMag > 0 else "", fmt(r.pmE_masyr), fmt(r.pmN_masyr),
                                                                   np.hypot(r.err_pmE, r.err_pmN) / np.sqrt(2), r.pm_masyr, third(r.third_epoch), r["class"].replace(" candidate", ""), r.published_motion if isinstance(r.published_motion, str) and r.published_motion else "none found"))
NUM["table"] = "\n".join(rows)
# known and new
src = {k: int(K.published_motion.str.split(",").apply(lambda x: k in x).sum()) for k in ("SIMBAD", "GPS1", "PPMXL", "USNO-B", "KIC", "CatWISE", "MWDD")}; npub = int((C.new == "no").sum()); nag = int((K.published_motion_agrees != "").sum()); nunk = int(C.new.astype(str).str.startswith("unknown").sum())
bycl = ", ".join("%d of %d %s" % (((C["class"] == s) & (C.new == "yes")).sum(), (C["class"] == s).sum(), lab) for s, lab in (("white dwarf candidate", "white-dwarf candidates"), ("white dwarf or extreme subdwarf candidate", "white-dwarf or extreme-subdwarf candidates"),
                                                                                                                             ("halo subdwarf candidate", "halo-subdwarf candidates"), ("ultracool dwarf candidate", "ultracool-dwarf candidates"), ("disc dwarf", "disc dwarfs")))
NUM["known_text"] = ("**%d of the %d have no published proper motion** in any catalogue checked (%s); %d have one and are confirmations%s. Sources of the published motions (an object can be in several): SIMBAD %d, GPS1 %d, PPMXL %d, USNO-B1.0 %d, Kepler Input Catalog %d, CatWISE2020 at 3 sigma or more %d, Montreal White Dwarf Database %d. "
                     "The count is conservative: any catalogue entry inside the search cone counts, and for only %d of the %d does the catalogued motion agree with the measured one to within 50%%; the rest are chance neighbours or catalogue motions that this measurement does not support. Fast channel: %d of %d new.") % (
    new, N, bycl, npub, (" and %d are unknown because a service did not answer" % nunk) if nunk else "", src["SIMBAD"], src["GPS1"], src["PPMXL"], src["USNO-B"], src["KIC"], src["CatWISE"], src["MWDD"], nag, npub, int(((C.channel == "fast") & (C.new == "yes")).sum()), int((C.channel == "fast").sum()))
miss = [k for k, v in NUM.items() if v is None]; assert not miss, "numbers not filled: %s" % miss
summary_rows = [
    dict(label="area and baseline", value="%s deg2, %s yr" % (NUM["area1"], NUM["base_med"]), dim="988 F146 exposures of 28 s; Pan-STARRS1 mean epoch about 2012.1 to Roman 2026.8"),
    dict(label="noise floor", value="%s to %s mas/yr" % (NUM["floor_bright"], NUM["floor_t3"]), dim="per axis; Gaia stars at the bright end, targets with 32 to 48 mas Pan-STARRS1 errors at the faint end"),
    dict(label="threshold", value="6 sigma and 20 mas/yr", dim="table of this entry: 40 mas/yr or more, plus white-dwarf candidates"),
    dict(label="Gaia movers recovered blind", value="%s of clean" % NUM["rec_frac"], dim="G 19 or fainter; slope %s and %s" % (NUM["rec_slopeE"], NUM["rec_slopeN"])),
    dict(label="false movers among static Gaia stars", value=str(NUM["fm_rate"]), dim="two epochs; none passes the third epoch"),
    dict(label="listed", value="%d (%d with no published motion)" % (N, new), dim="%d white-dwarf candidates, %d white dwarf or extreme subdwarf, %d halo subdwarfs, %d ultracool, %d disc" % (NUM["n_wd"], NUM["n_wds"], NUM["n_halo"], NUM["n_ucd"], NUM["n_disc"]))]
known_check = dict(date="2026-12-12", sources=KNOWN_SOURCES, result="%d of the %d listed objects have no published proper motion in the catalogues checked; %d have one. None has a Gaia DR3 proper motion (%d have no Gaia source, %d a source without a motion). Literature not indexed by these services was not searched." % (
    new, N, npub, NUM["n_list_nogaia"], NUM["n_list_2p"]))
files = [("kepler_candidates.csv", "The %d listed objects: positions at both epochs, motions and errors, photometry, third-epoch motions, classes, published-motion and latent-test columns" % N),
         ("kepler_known_checks.csv", "Answer of each catalogue for each listed object, and for the control star")] + \
        [(os.path.basename(f), "Every confirmed object at 20 mas/yr or more (part %d): position, motion, error, F146, i, third epoch, class" % (k + 1)) for k, f in enumerate(sorted(__import__("glob").glob(D + "kepler_confirmed_all_part*.csv")))] + \
        [("final.txt", "Final counts by status, motion bin and class"), ("select.txt", "Noise bins, false movers, blind recovery of Gaia stars, injections, chance-match control, two-epoch survivors"),
         ("noise_bins.csv", "Noise per axis against Pan-STARRS1 position error"), ("uhs.txt", "UKIRT third epoch: frame, noise, controls, results"), ("fast.txt", "Fast channel: pairs, displaced controls, third epoch on the track, Gaia control, injections"),
         ("band_controls.txt", "Band test on the list and on three control samples"), ("latent.txt", "Latent-image test of every Roman detection, with controls and the positive control from Gaia stars"),
         ("list_known.txt", "Known-object checks: counts and the control of each path"), ("simbad_field.txt", "SIMBAD objects of the target classes in the field and what the search did with them"),
         ("cpm_pairs.csv", "Common-proper-motion pairs among the confirmed objects and with Gaia stars"), ("pixel_check.csv", "Pixel-level first-epoch check for the eight objects shown (name, row, band, Gaia stars used, frame offset E and N in mas, their scatter, pixel motion E and N, catalogue motion E and N)"),
         ("depth.txt", "Depth of the Roman catalogues"), ("minor_tables.txt", "Minor tables in one file: footprint plan, first-epoch statistics, combine statistics, star loci, UHS noise, main-sequence relation, pair counts, fast-channel rows, Skydex index match, overlap with the ultracool search, query counts"),
         ("RULES_preregistered_2026-12-11.txt", "Rules written before any motion was measured, with dated amendments (field C: A11 to A11h)"), ("cut_cmds.sh", "Commands that made the cutouts and pixel checks"),
         ("run_all.sh", "Command sequence (field C part at the end)"), ("make_tables.py", "Tables and plot of this page"), ("make_entry.py", "Assembles this entry"), ("entry_text.py", "Text pieces with numbers"), ("hand_numbers.py", "Numbers copied from the text outputs")] + \
        [(f, l) for f, l in [("pmlib.py", "Shared helpers"), ("gated.sh", "Runs one job when the machine load allows"), ("38_kepler_plan.py", "Footprints, coverage, cones"), ("39_fetch_ps1.py", "Pan-STARRS1 DR2 mean objects"), ("40_fetch_gaia.py", "Gaia DR3"),
                             ("41_fetch_roman.py", "Roman per-exposure catalogues"), ("42_kepler_first.py", "First-epoch table, Gaia classes, local tie"), ("43_kepler_roman.py", "Per-exposure tie and matching, orphans, injections, chance control"),
                             ("44_kepler_combine.py", "One row per object"), ("45_kepler_select.py", "Cleaning, noise, threshold, controls, survivors"), ("46_fetch_uhs.py", "UKIRT Hemisphere Survey J sources"), ("47_kepler_uhs.py", "UKIRT third epoch"),
                             ("48_kepler_fast.py", "Fast channel"), ("49_kepler_band.py", "Band test"), ("50_kepler_final.py", "Final table and classes"), ("51_kepler_cutouts.py", "Cutouts and pixel check"), ("52_kepler_known.py", "Known-object checks"),
                             ("53_kepler_pipeline.sh", "Runs 42 to 50 under the load gate"), ("54_kepler_bandctl.py", "Band test with controls"), ("55_kepler_pairs.py", "Common-proper-motion pairs"), ("56_kepler_simbad_field.py", "SIMBAD field recovery"),
                             ("57_kepler_depth.py", "Depth"), ("58_kepler_latent.py", "Latent-image test"), ("59_kepler_wrapup.py", "Overlap with the ultracool search, query counts")]]
