"""Program title and PI as written in the metadata of one calibrated image per program (first 300 kB of the file: the ASDF
tree). usage: 09b_program_info.py      Output: work/ucd/ext/program_info.csv"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pixlib import *
from pixlib import _rng
import re
rows = []
for prog, key in (("1062", None), ("1020", None), ("1012", None), ("1015", None), ("1089", None), ("1084", None)):
    f = {"1062": "edfs1062", "1020": "s1020_p00", "1012": "nep_p00", "1015": "nep_p00", "1089": "n1089_p00", "1084": "p1084_p00"}[prog]
    E = pd.read_csv(W + "/%s/exposures.csv" % f); e = E[E.prog.astype(str) == prog] if "prog" in E and (E.prog.astype(str) == prog).any() else E
    e = e.iloc[0]; key = "roman/public/%s/L2/%s_wfi01_%s_cal.asdf" % (prog, e.exp, e.filt)
    try:
        t = _rng(key, 0, 299999).decode("latin1")
        def g(k):
            m = re.search(r"\b%s:\s*'([^']*)'" % k, t, re.S) or re.search(r"\b%s:\s*([^,}\n]+)" % k, t)
            return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""
        rows.append(dict(program=prog, file=key.split("/")[-1], title=g("title"), pi_name=g("pi_name"), category=g("category"), subcategory=g("subcategory")))
    except Exception as ex:
        rows.append(dict(program=prog, file=key.split("/")[-1], title="NOT READ: " + repr(ex)[:80]))
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv(W + "/ext/program_info.csv", index=False)
