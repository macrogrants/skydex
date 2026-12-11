"""vet every candidate in results/candidates.json (resumable, 2 parallel) and apply rules -> results/triage.json"""
import json, os, subprocess, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
B='/workspace/k2-search'
OD=sys.argv[1] if len(sys.argv)>1 else 'results/stars'; TAG=sys.argv[2] if len(sys.argv)>2 else ''
C=json.load(open(f'{B}/results/candidates{TAG}.json'))
env=dict(os.environ,PYTHONPATH='/workspace/exo-search/scripts')
def vet(c):
    vf=f'{B}/vet{TAG}/{c["epic"]}_{c["kind"]}.json'; os.makedirs(f'{B}/vet{TAG}',exist_ok=True)
    if os.path.exists(vf): return
    forced=json.dumps(dict(kind=c['kind'],P=c.get('P'),t0=c['t0'],D=c['D'],depth=c['depth'],snr=c['snr']))
    p=subprocess.run(['/workspace/exo-search/venv/bin/python',f'{B}/scripts/07_vet.py',str(c['epic']),OD,forced],capture_output=True,text=True,env=env,timeout=900)
    if os.path.exists(f'{B}/vet/{c["epic"]}.json'):
        os.replace(f'{B}/vet/{c["epic"]}.json',vf)
        if os.path.exists(f'{B}/figs/EPIC{c["epic"]}.png'): os.replace(f'{B}/figs/EPIC{c["epic"]}.png',f'{B}/figs/EPIC{c["epic"]}_{c["kind"]}.png')
    else:
        json.dump(dict(err=p.stderr[-500:]),open(vf,'w'))
with ThreadPoolExecutor(2) as ex: list(ex.map(vet,C))
med=lambda a: float(np.nanmedian(np.array([x if x is not None else np.nan for x in a],float))) if a else np.nan
def robust(a):
    # inverse-variance-free robust mean of per-epoch depths; median when >=5 epochs
    a=np.array([x for x in (a or []) if x is not None and np.isfinite(x)],float)
    if len(a)==0: return np.nan
    if len(a)>=5:
        m=np.median(a); s=1.4826*np.median(np.abs(a-m)); a=a[np.abs(a-m)<=3*max(s,1e-12)]
        return float(np.mean(a))
    return float(np.median(a))
out=[]
for c in C:
    v=json.load(open(f'{B}/vet{TAG}/{c["epic"]}_{c["kind"]}.json'))
    why=[]; note=[]
    if 'err' in v: why.append('vet_error')
    else:
        d=c['depth']
        if v['nep']==0: why.append('no_epochs')
        gd=np.array(v.get('gap_dist_d') or [9.])
        if (c['kind']=='single' and gd.min()<0.1) or np.mean(gd<0.1)>0.5: why.append('near_gap')
        fr=(v['fraw_folded_ppm']/1e6/d) if v.get('fraw_folded_ppm') is not None else robust(v['fraw_depths_ppm'])/1e6/d
        if not fr>=0.4: why.append(f'raw_weak({fr:.2f})')
        if v.get('k2sff_depths_ppm'):
            sf=robust(v['k2sff_depths_ppm'])/1e6/d
            if v['nep']<=3 and v.get('k2sff_folded_ppm') is not None: sf=v['k2sff_folded_ppm']/1e6/d
            if not sf>=0.4 and not fr>=0.4: why.append(f'k2sff_weak({sf:.2f})')
            elif not sf>=0.4: note.append(f'k2sff_weak({sf:.2f})')
        if c['kind']=='single':
            s_ = v.get('k2sff_folded_ppm')
            if s_ is not None and np.isfinite(s_) and not s_/1e6/d>=0.4: why.append(f'single_k2sff_weak({s_/1e6/d:.2f})')
            if v.get('n_low_cad') is not None and v['n_low_cad']<3: why.append(f"single_short({v['n_low_cad']})")
        if robust(v['bump_ratio'])>1.0: why.append('bump')
        if v.get('oot_rms_rel') is not None and v['oot_rms_rel']>0.2 and v['oot_rms_over_noise']>3: why.append(f"variability({v['oot_rms_rel']:.2f})")
        if any(len(x) for x in v.get('skybot',[])): why.append('asteroid')
        cs=[x for x in v.get('centroid',[]) if 'sig' in x and np.isfinite(x['ex']) and np.isfinite(x['ey']) and x['ex']>1e-4 and x['ey']>1e-4 and np.hypot(x['dx'],x['dy'])<5]
        if cs:
            dx=np.median([x['dx'] for x in cs]); dy=np.median([x['dy'] for x in cs])
            ex=1.2533*np.median([x['ex'] for x in cs])/np.sqrt(len(cs)); ey=1.2533*np.median([x['ey'] for x in cs])/np.sqrt(len(cs))
            sg=np.hypot(dx/ex,dy/ey); off=np.hypot(dx,dy)/d
            if sg>5 and off>1.5: why.append(f'centroid({sg:.0f}sig,{off:.1f}px)')
        if v.get('red_snr') is not None and v['red_snr']<7: why.append(f'red_noise({v["red_snr"]:.1f})')
        if c['kind']!='single' and v['nep']>=3:
            de=np.array(v['ep_depths_ppm']); 
            if np.sum(de>0.3*d*1e6)<0.6*len(de): why.append('inconsistent_epochs')
    out.append(dict(c,reject=why,notes=note,vet=f'vet{TAG}/{c["epic"]}_{c["kind"]}.json',fig=f'figs/EPIC{c["epic"]}_{c["kind"]}.png'))
json.dump(out,open(f'{B}/results/triage{TAG}.json','w'))
surv=[o for o in out if not o['reject']]
import collections
print('candidates',len(out),'survivors',len(surv))
print(collections.Counter(w.split('(')[0] for o in out for w in o['reject']))
for o in surv: print('SURVIVOR',o['epic'],o['kind'],o.get('P'),round(o['t0'],3),round(o['depth']*1e6),round(o['snr'],1),o['kp'],o['rad'],o['fig'])
