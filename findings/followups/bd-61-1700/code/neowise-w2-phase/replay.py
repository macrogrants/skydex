"""Reproduce the W2 measurements in a disposable directory. Requires numpy and astropy."""
from pathlib import Path
import tempfile,subprocess,sys,shutil,csv,math
here=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as tmp:
    for name in ('analyze.py','retrieve.py','comparison.csv','target.csv'):
        shutil.copy(here/name,tmp)
    subprocess.run([sys.executable,'-B','analyze.py'],cwd=tmp,check=True)
    for name in ('fits.csv','visits.csv','frequencies.csv'):
        with (here/name).open() as a, (Path(tmp)/name).open() as b:
            for x,y in zip(csv.reader(a),csv.reader(b),strict=True):
                for p,q in zip(x,y,strict=True):
                    if p != q:
                        assert math.isclose(float(p),float(q),abs_tol=2e-5), (name,p,q)
        print(name,'matches')
