import sys,os,json,time,csv,io,requests,warnings
warnings.filterwarnings('ignore')
sys.path.insert(0,os.path.dirname(__file__))
import vz
H=vz.H
cat=vz.load()
def ned(ra,dec,r):
    q="SELECT prefname,ra,dec,prefphytype,z,zflag,z_bibcode,pos_bibcode,n_crosref,type_key FROM NEDTAP.objdir WHERE 1=CONTAINS(POINT('J2000',ra,dec),CIRCLE('J2000',%f,%f,%f))"%(ra,dec,r/3600)
    x=requests.post('https://ned.ipac.caltech.edu/tap/sync',data={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':q},headers=H,timeout=90)
    if x.status_code!=200 or not x.text.startswith('prefname'): raise RuntimeError('bad reply %s %s'%(x.status_code,x.text[:100]))
    return list(csv.DictReader(io.StringIO(x.text)))
def dl(sql):
    x=requests.get('https://datalab.noirlab.edu/query/query',params={'sql':sql,'ofmt':'csv','async':'false'},headers={**H,'X-DL-AuthToken':'anonymous.0.0.anon_access'},timeout=120)
    if x.status_code!=200: raise RuntimeError('bad reply %s %s'%(x.status_code,x.text[:200]))
    return list(csv.DictReader(io.StringIO(x.text)))
def ls10(ra,dec,r):
    return dl("SELECT t.ls_id,t.ra,t.dec,t.type,t.mag_g,t.mag_r,t.mag_z,t.shape_r,p.z_phot_mean,p.z_phot_std,p.z_spec FROM ls_dr10.tractor AS t LEFT JOIN ls_dr10.photo_z AS p ON t.ls_id=p.ls_id WHERE q3c_radial_query(t.ra,t.dec,%f,%f,%f)"%(ra,dec,r/3600))
def run(name,fn,r,ctrl,every=40):
    out={'name':name,'radius':r,'control':ctrl,'res':{},'fail':{},'ctrl_log':[]}
    fnout=os.path.join(vz.W,'out','res',name+'.json')
    if os.path.exists(fnout): out=json.load(open(fnout))
    for i,x in enumerate(cat):
        k=x['FASHI_DR2']
        if k in out['res']: continue
        if i%every==0:
            try: n=len(fn(ctrl[0],ctrl[1],r)); out['ctrl_log'].append([i,n])
            except Exception as e: out['ctrl_log'].append([i,'FAIL '+repr(e)[:80]])
        for t in range(3):
            try:
                out['res'][k]=fn(float(x['RA_gal']),float(x['Dec_gal']),r); out['fail'].pop(k,None); break
            except Exception as e:
                out['fail'][k]=repr(e)[:150]; time.sleep(3*(t+1))
        time.sleep(0.25)
        if i%50==0: json.dump(out,open(fnout,'w')); print(name,i,len(out['res']),len(out['fail']),flush=True)
    try: n=len(fn(ctrl[0],ctrl[1],r)); out['ctrl_log'].append(['end',n])
    except Exception as e: out['ctrl_log'].append(['end','FAIL '+repr(e)[:80]])
    out['date']=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
    json.dump(out,open(fnout,'w')); print(name,'done',len(out['res']),len(out['fail']),out['ctrl_log'],flush=True)
if __name__=='__main__':
    if sys.argv[1]=='ned': run('NED_objdir',ned,90,(39.14779,59.65488))   # control: Maffei 1
    if sys.argv[1]=='ls10': run('LSDR10_tractor_photoz',ls10,30,(150.1,2.2))  # control: COSMOS field, inside DR10
    if sys.argv[1]=='test':
        print(ned(39.14779,59.65488,30)[:3]); print(ls10(150.1,2.2,20)[:2])
