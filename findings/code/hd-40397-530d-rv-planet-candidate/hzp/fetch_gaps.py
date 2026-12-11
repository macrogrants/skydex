"""RVBank v2 rows the CfA mirror will not serve with all columns (4 recno ranges, 1,306 rows): fetch the needed columns only."""
import urllib.parse, urllib.request
from .data import RAW
COLS = "recno,Target,RAJ2000,DEJ2000,BJD,DRVmlcnzp,e_DRVmlcnzp,CRX,dLW,Halpha,Flag,FWHMDRS,RHKp"  # BIS breaks the server for these rows: left out
RANGES = ["50539..50880", "122833..123155", "157361..157690", "206760..207070"]
if __name__ == "__main__":
    header, rows = None, []
    for r in RANGES:
        q = urllib.parse.urlencode({"-source": "J/A+A/683/A125/table4", "recno": r, "-out": COLS, "-out.max": "5000", "-out.form": "|"})
        txt = urllib.request.urlopen(f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?{q}", timeout=600).read().decode("utf-8", "replace")
        lines = [l for l in txt.splitlines() if l and not l.startswith("#")]
        header = header or lines[0]
        got = [l for l in lines[3:] if l.strip() and l.split("|")[0].strip().isdigit()]
        print(r, len(got))
        rows += got
    (RAW / "rvbank2_rv_gaps.psv").write_text(header + "\n" + "\n".join(rows) + "\n")
