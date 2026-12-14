"""Reproduce the measured curves, timing and positions. Run from any directory."""
from pathlib import Path
import numpy as np,pandas as pd,sys,subprocess
root=Path(__file__).resolve().parent

def run(folder,script):
    print(folder.name,script.name,flush=True)
    subprocess.run([sys.executable,'-B',str(script)],cwd=folder,check=True)
def points():
    d=pd.read_csv(root/'31080/light.csv')
    r=pd.read_csv(root/'31080/rates.csv').iloc[1]
    for e,k,c in [('A','Nov 17','#2870c8'),('B','Nov 29-30','#d67028')]:
        v=d[d.epoch.eq(e)].dropna(subset=['flux'])
        p=pd.DataFrame({'phase':((v.t*r.rate-r.peak)/2)%1,'pct':v.flux*100})
        vals=p.groupby(np.floor(p.phase*40)).mean().round(5).values.tolist()
        yield dict(label=k,style='points',color=c,points=vals)
def main():
    for folder in sorted(root.iterdir()):
        if folder.is_dir() and folder.name.isdigit():
            run(folder,root/'check.py')
    for name in ("extra","earlier"):
        run(root/name,root/name/"verify.py")
    print('Folded measurements for 31080 at twice the dominant period',list(points()))
if __name__=='__main__':main()
