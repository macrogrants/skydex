"""Variable galaxy nuclei: rules V4-V6 and the description columns of work/tde/RULES_variable_nuclei_2026-12-12.txt.
usage: 31_var_list.py <field> [...]     (after 30_var_select.py, 12_classify.py, x01_external.py on the new positions, 23_pixtest.py)
Output: work/tde/summary/variable_nuclei.csv (no catalogue flag: the candidates), variable_nuclei_flagged.csv (catalogued active nuclei that
pass the same rules: the positive control), variable_nuclei_cutflow.csv (real and control counts per field)."""
import sys, re, glob, tdelib as L
from tdelib import np, pd, os
from astropy.cosmology import FlatLambdaCDM
cosmo = FlatLambdaCDM(H0=70, Om0=0.3); out = []; flows = []
def block(txt, name):
    m = re.search(r"^== %s.*?\n(.*?)(?=^== |\Z)" % re.escape(name), txt, re.S | re.M); return m.group(1) if m else ""
def val(b, key):
    m = re.search(r"^%s\s+(\S+)" % re.escape(key), b, re.M)
    try: return float(m.group(1)) if m else np.nan
    except ValueError: return np.nan
KEEP = ("nuclear change", "nuclear variable", "change in a point-like core", "variable long-lived", "nuclear brightening")
DROP = ("transient", "artefact", "single-pixel", "moving object", "calibration error")
for f in sys.argv[1:]:
    D = L.field_dir(f); flows.append(pd.read_csv(D + "/var_cutflow.csv"))
    if os.path.getsize(D + "/var_list.csv") < 5: continue
    V = pd.read_csv(D + "/var_list.csv"); C = pd.read_csv(D + "/classification.csv").set_index("oid"); A = pd.read_parquet(D + "/sample_agn.parquet").set_index("oid")
    X = pd.concat([pd.read_csv(p) for p in [D + "/ext/external_summary.csv", D + "/ext/var/external_summary.csv"] if os.path.exists(p)]); PT = pd.read_csv(D + "/pixtest_summary.csv").set_index("oid") if os.path.exists(D + "/pixtest_summary.csv") else None
    for r in V.itertuples():
        i = "%s_%d" % (f, r.oid); d = r._asdict(); d.pop("Index"); d["id"] = i; v = C.verdict.get(r.oid, ""); v = v if isinstance(v, str) else ""; d["tde_search_verdict"] = v
        d["V5_keep"] = bool(v == "" or v.startswith(KEEP) or not any(k in v for k in DROP))
        d["behaviour"] = "both signs" if r.both_signs else ("single brightening: transient not excluded" if r.sign_primary > 0 else "single fading: transient not excluded")
        for k in ("xray", "mq", "wise_agn", "radio"): d["flag_" + k] = bool(A[k].get(r.oid, False)) if k in A else False
        x = X[X.id == i].set_index("catalogue"); st = lambda pat: "; ".join("%s: %s" % (k, "NOT CHECKED" if "NOT CHECKED" in str(x.control.get(k, "")) or str(x.status[k]).startswith("FAILED") else x.status[k]) for k in x.index if re.search(pat, k))
        d["check_xray"] = st("Chandra|XMM|eROSITA|ROSAT"); d["check_radio"] = st("VLA|VLASS|NVSS|FIRST|RACS"); d["check_milliquas"] = st("Milliquas"); d["check_spectra"] = st("DESI|zCOSMOS|SDSS"); d["simbad_ned"] = st("SIMBAD|NED")
        p = [q for q in (D + "/ext/%s_external.txt" % i, D + "/ext/var/%s_external.txt" % i) if os.path.exists(q)]; txt = open(p[0]).read() if p else ""
        b = block(txt, "CatWISE2020"); w1, w2, e1, e2 = val(b, "W1mproPM"), val(b, "W2mproPM"), val(b, "e_W1mproPM"), val(b, "e_W2mproPM"); d["w1_w2_vega"] = w1 - w2; d["w1_w2_err"] = np.hypot(e1, e2); d["catwise_sep_arcsec"] = val(b, "_r"); d["w1_vega"] = w1
        sb = block(txt, "SIMBAD cone"); nb = block(txt, "NED cone"); agn = re.compile(r"\b(QSO|AGN|Sy1|Sy2|SyG|Seyfert|BLL|Bla|LIN|LINER|rG|AG\?|Q\?)\b")
        near = lambda bl: [ln for ln in bl.strip().split("\n")[1:] if ln.strip() and float(ln.split()[-1]) <= 2.0]      # rows within 2 arcsec (last column: separation)
        try: d["simbad_ned_within_2arcsec"] = "; ".join(" ".join(ln.split()) for ln in near(sb) + near(nb))[:300]; d["simbad_ned_agn_type_within_2arcsec"] = bool(any(agn.search(ln) for ln in near(sb) + near(nb)))
        except ValueError: d["simbad_ned_within_2arcsec"] = "not parsed"; d["simbad_ned_agn_type_within_2arcsec"] = None
        b = block(txt, "COSMOS2020 Classic"); z, zs, mass = val(b, "lpzPDF"), "COSMOS2020 LePhare photometric", val(b, "loglpMassmed"); ze = (val(b, "B_lpzPDF") - val(b, "b_lpzPDF")) / 2
        if not np.isfinite(z) or z <= 0:
            for nm in ("Legacy Surveys DR8 photo-z (Duncan 2022)", "Legacy Surveys DR8 photo-z south"):
                b = block(txt, nm)
                if np.isfinite(val(b, "zphot")): z, ze, zs, mass = val(b, "zphot"), val(b, "e_zphot"), "Legacy Surveys DR8 photometric", np.nan; break
        d.update(z_phot=z if np.isfinite(z) and z > 0 else np.nan, z_err=ze, z_source=zs if np.isfinite(z) and z > 0 else "", log_stellar_mass=mass)
        if np.isfinite(d["z_phot"]):
            dl = cosmo.luminosity_distance(z).to("pc").value; lam = {"f158": 1.58, "f129": 1.29, "f146": 1.46}[L.FIELDS[f]["ref"]]; d["M_AB_red_filter"] = r.mkron - 5 * np.log10(dl / 10) + 2.5 * np.log10(1 + z)
            d["nuLnu_red_filter_erg_s"] = 4 * np.pi * (dl * 3.0857e18) ** 2 * (2.99792458e14 / lam) * 10 ** (-0.4 * (r.mkron - 31.4)) * 1e-32; d["rest_um"] = lam / (1 + z)
            d["low_mass_host"] = bool(mass < 9.5) if np.isfinite(mass) and mass > 0 else bool(d["M_AB_red_filter"] > -19.0); d["low_mass_basis"] = "catalogue stellar mass" if np.isfinite(mass) and mass > 0 else "luminosity proxy (M_AB fainter than -19.0)"
        else: d["low_mass_host"] = None; d["low_mass_basis"] = "no photometric redshift"
        d["amplitude_gt_1"] = bool(r.max_abs_frac > 1); d["catwise_agn_colour"] = bool(np.isfinite(d["w1_w2_vega"]) and d["w1_w2_vega"] >= 0.8)   # description added by [V-1]
        d["pixtest"] = PT.pixtest.get(r.oid, "") if PT is not None else ""; d["V6_artefact"] = bool(isinstance(d["pixtest"], str) and d["pixtest"].startswith("ARTEFACT"))   # verdict text of 23_pixtest.py
        out.append(d)
O = pd.DataFrame(out); S = L.WORK + "/summary"; F = pd.concat(flows); F.to_csv(S + "/variable_nuclei_cutflow.csv", index=False)
cand = O[~O.flagged & O.V5_keep & ~O.V6_artefact]; known = O[O.flagged]; cand.to_csv(S + "/variable_nuclei.csv", index=False); known.to_csv(S + "/variable_nuclei_flagged.csv", index=False); O[~O.flagged & ~(O.V5_keep & ~O.V6_artefact)].to_csv(S + "/variable_nuclei_removed.csv", index=False)
pd.set_option("display.width", 330); pd.set_option("display.max_columns", 40); pd.set_option("display.max_colwidth", 45); pd.set_option("display.max_rows", 200)
print(F[["field", "kind", "V0_galaxies_measured", "V0_flagged", "V2_primary", "V3_confirmed", "V3_flagged", "V3_unflagged", "recovery_flagged", "rate_unflagged"]].to_string(index=False))
print("candidates %d (low-mass flag %d), flagged positive controls %d, removed by V5/V6 %d" % (len(cand), int((cand.low_mass_host == True).sum()), len(known), len(O) - len(cand) - len(known)))
print(cand[["id", "ra", "dec", "primary_filt", "primary_z", "max_abs_frac", "behaviour", "m04", "z_phot", "log_stellar_mass", "M_AB_red_filter", "low_mass_host", "w1_w2_vega", "tde_search_verdict"]].round(3).to_string(index=False))
