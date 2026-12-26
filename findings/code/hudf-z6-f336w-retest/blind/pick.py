# pick.py: which exposures are used: guiding flag good, shift found, compact sources neither faint nor trailed compared with the rest
import sys; sys.path.insert(0,'WORK/blind/scripts')
from lib import *
A={}
for f in glob.glob(B+'work/align_u_*.json'): A.update(json.load(open(f)))
amp=np.array([A[e]['ampw'] for e in A]); bx=np.array([A[e]['bxx']+A[e]['byy'] for e in A]); md=lambda v:(np.median(v),1.4826*np.median(abs(v-np.median(v)))); a,b=md(amp),md(bx); keep={}; print('amplitude',a,'blur',b)
for e in EXPS:
    if e not in A: print('missing',e); continue
    fl=json.load(open(B+f'work/{e}.json'))['EXPFLAG']; t=A[e]; why=[]
    if fl!='NORMAL': why.append('flag '+fl)
    if t['peak']<15 or t['n']<60: why.append('no clean match')
    if t['ampw']<a[0]-max(5*a[1],.08): why.append('faint sources')
    if t['bxx']+t['byy']>b[0]+max(5*b[1],.6) or abs(t['bxy'])>.8: why.append('blurred')
    print(e,fl,round(t['peak'],1),t['n'],'shift arcsec',round(t['dx']*.03,3),round(t['dy']*.03,3),'amp',round(t['ampw'],3),'blur',round(t['bxx'],2),round(t['byy'],2),round(t['bxy'],2),'scatter',round(t['rmsx']*.03,4),round(t['rmsy']*.03,4),'OUT: '+', '.join(why) if why else '')
    if not why: keep[e]=t
json.dump(keep,open(B+'work/align_final.json','w'),indent=0); print('kept',len(keep),'mean shift',np.mean([[t['dx']*.03,t['dy']*.03] for t in keep.values()],0))
