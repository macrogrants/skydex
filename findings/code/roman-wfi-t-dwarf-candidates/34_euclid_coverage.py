"""Which fields have Euclid catalogue coverage: for every field centre, a cone of 0.1 deg against the Euclid Q1 MER catalogue
and the DR1 wide-survey and deep-survey MER catalogues at IRSA (TOP 5 rows each; a returned row means coverage).
usage: 34_euclid_coverage.py     Output: work/ucd/ext/euclid_coverage.csv"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
Fd = pd.read_csv(W + "/fields.csv"); rows = []
for _, f in Fd.iterrows():
    rec = dict(field=f.field)
    for lab, tab in (("q1", "euclid_q1_mer_catalogue"), ("dr1_wide", "euclid_dr1_mer_catalogue_wide_survey"), ("dr1_deep", "euclid_dr1_mer_catalogue_deep_survey")):
        try:
            d = tap_sync(IRSA, "SELECT TOP 5 object_id, ra, dec FROM %s WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.5f, %.5f, 0.1)) = 1" % (tab, f.ra, f.dec), ctx="euclid_coverage", timeout=180, tries=2)
            rec[lab] = len(d)
        except Exception as ex:
            rec[lab] = "NOT CHECKED: " + repr(ex)[:80]
    rows.append(rec); print(rec, flush=True); pd.DataFrame(rows).to_csv(W + "/ext/euclid_coverage.csv", index=False)
