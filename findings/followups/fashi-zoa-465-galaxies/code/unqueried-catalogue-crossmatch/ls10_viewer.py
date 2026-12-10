"""Legacy Surveys DR10 tractor rows around each candidate from the legacysurvey.org viewer (cat.fits box query).
Control: a COSMOS box (inside DR10) fetched every 40 candidates must return rows. Needs astropy."""
import sys,csv,json,time,io,math,urllib.request,ssl,os
from astropy.io import fits
import numpy as np
cat=list(csv.DictReader(open(sys.argv[1]))); out_fn=sys.argv[2]
H={'User-Agent':'Mozilla/5.0 (research script)'}
ctx=ssl.create_default_context()
def box(ra,dec,half):
    d=half/3600.; dr=d/max(0.05,math.cos(math.radians(dec)))
    u='https://www.legacysurvey.org/viewer/ls-dr10/cat.fits?ralo=%.6f&rahi=%.6f&declo=%.6f&dechi=%.6f'%(ra-dr,ra+dr,dec-d,dec+d)
    raw=urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=90,context=ctx).read()
    if raw.startswith(b'No catalog sources'): return []   # the service's explicit empty answer
    if not raw.startswith(b'SIMPLE'): raise RuntimeError('not FITS: %r'%raw[:80])
    h=fits.open(io.BytesIO(raw))
    if len(h)<2 or h[1].data is None: return []
    t=h[1].data; names=[n.lower() for n in t.names]; rows=[]
    for k in range(len(t)):
        r={}
        for n in ('ra','dec','type','brickname','objid','release','flux_g','flux_r','flux_i','flux_z','shape_r','sersic','fracflux_r','maskbits'):
            if n in names:
                v=t[t.names[names.index(n)]][k]
                r[n]=v.decode().strip() if isinstance(v,bytes) else (str(v).strip() if isinstance(v,str) else float(v))
        rows.append(r)
    return rows
out={'name':'LSDR10_viewer_tractor','half_box_arcsec':30,'res':{},'fail':{},'ctrl_log':[]}
if os.path.exists(out_fn): out=json.load(open(out_fn))
for i,x in enumerate(cat):
    k=x['FASHI_DR2']
    if k in out['res']: continue
    if i%40==0:
        try: out['ctrl_log'].append([i,len(box(150.1,2.2,30))])
        except Exception as e: out['ctrl_log'].append([i,'FAIL '+repr(e)[:80]])
    for t in range(3):
        try: out['res'][k]=box(float(x['RA_gal']),float(x['Dec_gal']),30); out['fail'].pop(k,None); break
        except Exception as e: out['fail'][k]=repr(e)[:150]; time.sleep(4*(t+1))
    time.sleep(0.8)
    if i%25==0: json.dump(out,open(out_fn,'w')); print(i,len(out['res']),len(out['fail']),flush=True)
try: out['ctrl_log'].append(['end',len(box(150.1,2.2,30))])
except Exception as e: out['ctrl_log'].append(['end','FAIL '+repr(e)[:80]])
out['date']=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()); json.dump(out,open(out_fn,'w')); print('done',len(out['res']),len(out['fail']),out['ctrl_log'])
