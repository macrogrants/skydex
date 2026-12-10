"""VizieR multi-target cone search with a proven-zero control in every request.
Each request = chunk of candidate positions + control positions taken from the table itself.
A chunk's empty answers count as 'no entry' only if (a) the server acknowledged every target
(#Constraint blocks == targets sent), (b) every control position returned >=1 row, (c) no error/truncation.
"""
import requests, time, re, os, io, csv, math, json, warnings, sys
warnings.filterwarnings('ignore')
W=os.environ.get('XMATCH_WORKDIR',os.path.join(os.getcwd(),'xmatch_work'))   # working directory for raw answers and tables
CAT=os.environ.get('FASHI_CATALOG','findings/code/fashi-zoa-465-galaxies/catalog.csv')   # the parent's 465-row table
MIRRORS={'idia':'https://vizier.idia.ac.za/viz-bin/asu-tsv','cfa':'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv','cds':'https://vizier.cds.unistra.fr/viz-bin/asu-tsv'}
H={'User-Agent':'Mozilla/5.0 (research script)'}

def load():
    return list(csv.DictReader(open(CAT)))

def sep(ra1,de1,ra2,de2):
    r=math.radians
    a=math.sin(r(de2-de1)/2)**2+math.cos(r(de1))*math.cos(r(de2))*math.sin(r(ra2-ra1)/2)**2
    return math.degrees(2*math.asin(min(1,math.sqrt(a))))*3600

def parse(text):
    """return (rows(list of dict), n_constraint, errors)"""
    rows=[]; ncon=0; errs=[]
    lines=text.split('\n'); i=0; hdr=None
    while i<len(lines):
        L=lines[i]
        if L.startswith('#Constraint'): ncon+=1
        if 'Error' in L and L.startswith('#INFO'): errs.append(L.strip())
        if L.startswith('#') and ('truncated' in L.lower() or 'overflow' in L.lower()): errs.append(L.strip())
        if L.startswith('#') or L.strip()=='':
            hdr=None if L.strip()=='' else hdr; i+=1; continue
        if hdr is None:
            hdr=L.split('\t'); i+=3; continue   # header, units, dashes
        v=L.split('\t')
        if len(v)==len(hdr): rows.append({k:x.strip() for k,x in zip(hdr,v)})
        i+=1
    return rows,ncon,errs

def post(table,pts,radius,mirror='idia',extra_out=None,timeout=240,tries=3):
    body=['-oc.form=D.','-c.r=%g'%radius,'-c.u=arcsec','-c.geom=r','-out.max=1000000','-source='+table,
          '-out.add=_q','-out.add=_r','-out.add=_RAJ','-out.add=_DEJ']
    body+=['-out='+o for o in (extra_out or ['**'])]
    body.append('-c=<<====L')
    body+=['%.6f %+.6f'%(a,d) for a,d in pts]
    body.append('====L')
    last=None
    for t in range(tries):
        try:
            r=requests.post(MIRRORS[mirror],data='\n'.join(body)+'\n',headers=H,timeout=timeout)
            if r.status_code==200 and 'VizieR' in r.text[:300]: return r.text
            last='HTTP %s'%r.status_code
        except Exception as e:
            last=repr(e)[:200]
        time.sleep(5*(t+1))
    raise RuntimeError('query failed: '+str(last))

def controls(table,mirror='idia',n=2,seed_pos=None):
    """positions of rows of the table itself"""
    p={'-source':table,'-out.max':str(n*3),'-out':'_RAJ,_DEJ'}
    if seed_pos: p.update({'-c':'%f %+f'%seed_pos[:2],'-c.rm':str(seed_pos[2])})
    r=requests.get(MIRRORS[mirror],params=p,headers=H,timeout=240)
    rows,_,errs=parse(r.text)
    out=[]
    for x in rows:
        try: out.append((float(x['_RAJ2000']),float(x['_DEJ2000'])))
        except Exception: pass
    return out[:n],errs

def run(table,pts,radius,mirror='idia',chunk=80,ctrl=None,label=None,extra_out=None,pause=1.0,seed_pos=None):
    """pts: list of (ra,dec). returns dict with rows (q index into pts), status per target"""
    label=label or table.replace('/','_')
    rawdir=os.path.join(W,'out','raw',label+'_'+mirror); os.makedirs(rawdir,exist_ok=True)
    if ctrl is None:
        ctrl,errs=controls(table,mirror,seed_pos=seed_pos)
    res={'table':table,'mirror':mirror,'radius':radius,'n_targets':len(pts),'controls':ctrl,'rows':[], 'ok':[False]*len(pts),'chunks':[]}
    if not ctrl:
        res['error']='no control rows obtained (table not served or empty reply)'; return res
    for c0 in range(0,len(pts),chunk):
        sub=pts[c0:c0+chunk]; send=sub+ctrl
        info={'start':c0,'n':len(sub)}
        try:
            txt=post(table,send,radius,mirror,extra_out)
            open(os.path.join(rawdir,'chunk%04d.tsv'%c0),'w').write(txt)
            rows,ncon,errs=parse(txt)
            cq=set(range(len(sub)+1,len(send)+1))
            got=set(int(r['_q']) for r in rows)
            ctrl_ok=cq<=got
            ack= (ncon==len(send))
            info.update({'ncon':ncon,'ctrl_ok':ctrl_ok,'ack':ack,'errs':errs,'nrows':len(rows)})
            if ctrl_ok and ack and not errs:
                for k in range(len(sub)): res['ok'][c0+k]=True
            for r in rows:
                q=int(r['_q'])
                if q<=len(sub):
                    r['_idx']=c0+q-1; res['rows'].append(r)
        except Exception as e:
            info['fail']=repr(e)[:200]
        res['chunks'].append(info)
        time.sleep(pause)
    res['n_ok']=sum(res['ok'])
    return res

if __name__=='__main__':
    cat=load()
    pts=[(float(x['RA_gal']),float(x['Dec_gal'])) for x in cat][:40]
    r=run(sys.argv[1],pts,float(sys.argv[2]),mirror=sys.argv[3] if len(sys.argv)>3 else 'idia')
    print({k:v for k,v in r.items() if k not in('rows','ok')}); print(r['rows'][:3])
