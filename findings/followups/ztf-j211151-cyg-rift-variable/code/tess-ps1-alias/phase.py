"""Audit the parent chart coordinates and independent PS1 phase at the printed clock."""
from pathlib import Path
import json,sys
import numpy as np
from ps1check import observations

def harmonic(phase,mag,bands,sigma):
    angle=2*np.pi*phase
    A=np.column_stack([np.cos(angle),np.sin(angle),*[bands==b for b in np.unique(bands)]])
    c,s=np.linalg.lstsq(A/sigma[:,None],mag/sigma,rcond=None)[0][:2]
    print('samples, phase of faintest harmonic, semiamplitude',len(mag),
          np.arctan2(s,c)/(2*np.pi),np.hypot(c,s))

parent=Path('findings/ztf-j211151-cyg-rift-variable.md')
for line in parent.read_text(encoding='utf8').splitlines():
    if line.strip().startswith('points: [['):
        x,y=np.array(json.loads(line.split('points: ')[1])).T
        keep=(x>=0)&(x<1)
        harmonic(x[keep],y[keep],np.ones(keep.sum()),np.ones(keep.sum()))
t,b,m,e=observations(Path(sys.argv[1]) if len(sys.argv)>1 else None)
harmonic((t-58218.5966)/.1441422,m,b,e)
