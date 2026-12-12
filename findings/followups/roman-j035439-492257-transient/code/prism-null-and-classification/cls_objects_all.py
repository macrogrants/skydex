"""Combined object list for the final table (task 7): new candidates first, then T03, then the known objects and the
sensitivity variants.  usage: cls_objects_all.py   ->  work/transients2/cls/objects_all.csv"""
import pandas as pd, numpy as np
W = "work/transients2/cls/"
new = pd.read_csv(W + "objects_new.csv", dtype=dict(id=str)); known = pd.read_csv(W + "objects.csv", dtype=dict(id=str))
tns = {"G1089_T01": "no entry within 3 arcsec", "C1020_T14": "no entry within 3 arcsec", "S1009_F01": "no entry within 3 arcsec", "H1062_F18": "no entry within 3 arcsec", "C1020_T16": "no entry within 3 arcsec",
       "AT2026akgk": "AT 2026akgk (LSST; no type, no redshift)", "AT2026ajoc": "AT 2026ajoc (LSST; no type, no redshift)"}
new["tns"] = new.id.map(tns)
new.loc[new.id == "G1089_T01", "note"] = new.loc[new.id == "G1089_T01", "note"].astype(str) + "; host-z verdict: every template class is excluded at the galaxy's distance (too faint by 8 mag or more); Type Ia is not run by the fitter there (F213 lies outside the SALT3-NIR range) but fails the same luminosity argument; 'SLSN allowed' at that distance is an artefact of the stand-in model (amendment 5), not a finding"
new.loc[new.id == "AT2026ajoc", "note"] = new.loc[new.id == "AT2026ajoc", "note"].astype(str) + "; still rising 45 days after first detection in both filters"
t03 = pd.read_csv(W + "objects_T03.csv", dtype=dict(id=str)); t03 = t03[t03.id == "T03"].copy(); z = pd.read_csv(W + "hostz.csv", dtype=dict(id=str)); z = z[z.id == "T03"].iloc[0]
t03["host_desc"] = "%.6f %+.6f; Kron AB %s" % (z.host_ra, z.host_dec, z.host_kron_ab); t03["host_sep_arcsec"] = z.host_sep_arcsec; t03["host_dA"] = z.host_dA; t03["host_secure"] = False
t03["tns"] = "no entry at the position"; t03["note"] = "published as skydex.org/roman-j035439-492257-transient; one detection date (2026-10-11), limits 12 days earlier; variants in skydex/t03/followup/cls_class_table_variants.csv"
var = pd.concat([pd.read_csv(W + f, dtype=dict(id=str)) for f in ("objects_amvp_variant.csv", "objects_P01old.csv", "objects_HE_variant.csv")], ignore_index=True); var["status"] = "known (sensitivity variant)"
new["separation_override"] = ""; new.loc[new.id == "G1089_T01", "separation_override"] = "if in NGC 1433: no supernova class fits (far too faint; the SLSN flag is a model artefact); if a background event: cannot separate Ia / II / IIn / SE / SLSN"
a = pd.concat([new[new.status == "new"], t03, known, new[new.status != "new"], var], ignore_index=True); a.to_csv(W + "objects_all.csv", index=False)
print(a[["id", "status", "flux", "zkind", "z"]].to_string(index=False))
