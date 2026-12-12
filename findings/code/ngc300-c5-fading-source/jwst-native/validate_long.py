import json
from pathlib import Path
import numpy as np
from scene_engine import Frame
R=Path(__file__).parent
qs=[dict(json.loads(p.read_text()),_modeldir='fits_long_v3')for p in sorted((R/'fits_long_v3').glob('*.json'))];cal={q['file']:q for q in json.loads((R/'absolute_calibration.json').read_text())};out=[]
for filt in ['F277W','F300M','F360M']:
 group=[q for q in qs if q['filter']==filt]
 for i,q in enumerate(group):
  f=Frame(q,group[(i+1)%len(group)]);base=f.operator(f.scene);alt=f.operator(f.scene,model=f.alt);extended=f.operator(f.extended_scene());shifts=[]
  for dx,dy in [(0,0),(.15,0),(-.15,0),(0,.15),(0,-.15),(.3,0),(-.3,0),(0,.3),(0,-.3)]:
   s=f.scene.copy();s[0]+=[dx,dy];shifts.append(dict(dx=dx,dy=dy,flux=f.operator(s)['flux']))
  # Correct alternate PSF's relative scale using held-out stars, avoiding own source as standard.
  ratios=[]
  for ref in q['references']:
   xy=f.xy((ref['ra'],ref['dec']));pp=f.peaks[np.linalg.norm(f.peaks-xy,axis=1)<32];pp=pp[np.linalg.norm(pp-xy,axis=1)>2];scene=np.vstack([xy,pp]);m=f.operator(scene);a=f.operator(scene,model=f.alt)
   if m['flux']>0 and a['flux']>0 and m['flux']/m['formal']>10:ratios.append(a['flux']/m['flux'])
  ratio=float(np.median(ratios));c=cal[q['file']]['calibration_factor'];z=dict(file=q['file'],filter=filt,date=q['date'],time=q['time'],main=base['flux'],main_calibrated=base['flux']*c,alternate_raw=alt['flux'],alternate_scale_from_refs=ratio,n_reference_ratios=len(ratios),alternate_calibrated=alt['flux']*c/ratio,extended=extended['flux'],extended_calibrated=extended['flux']*c,n_extended_scene=len(f.extended_scene()),shifts=shifts,calibration_factor=c);out.append(z);print(z,flush=True)
(R/'validation_long.json').write_text(json.dumps(out,indent=2))
