"""Gaia archive (ESA) TAP upload cross-match: Gaia FPR lens tables and Gaia DR4 galaxy/QSO candidate tables.
Control rows of each table are appended to the upload list; a zero counts only if the controls come back."""
import sys,os,io,csv,json,time,requests,warnings
warnings.filterwarnings('ignore')
sys.path.insert(0,os.path.dirname(__file__)); import vz
TAP='https://gea.esac.esa.int/tap-server/tap/sync'
cat=vz.load()
def q(adql,upload=None):
    data={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':adql}
    files=None
    if upload is not None:
        data['UPLOAD']='c,param:c'; files={'c':('c.vot',upload,'application/x-votable+xml')}
    r=requests.post(TAP,data=data,files=files,headers=vz.H,timeout=600)
    if r.status_code!=200 or r.text.lstrip().startswith('<'): raise RuntimeError('bad reply %s %s'%(r.status_code,r.text[:300]))
    return list(csv.DictReader(io.StringIO(r.text)))
def vot(pts):
    s=['<?xml version="1.0"?><VOTABLE version="1.3"><RESOURCE><TABLE><FIELD name="idx" datatype="int"/><FIELD name="ra" datatype="double" unit="deg"/><FIELD name="dec" datatype="double" unit="deg"/><DATA><TABLEDATA>']
    s+=['<TR><TD>%d</TD><TD>%.6f</TD><TD>%.6f</TD></TR>'%(i,a,d) for i,a,d in pts]
    s.append('</TABLEDATA></DATA></TABLE></RESOURCE></VOTABLE>'); return '\n'.join(s)
R=30/3600.
jobs={
 'GaiaFPR_lens_observation':("SELECT TOP 2 ra_obs AS ra,dec_obs AS dec FROM gaiafpr.lens_observation","SELECT c.idx,o.source_id,o.component_id,o.ra_obs AS ra,o.dec_obs AS dec,o.g_mag_obs FROM tap_upload.c AS c JOIN gaiafpr.lens_observation AS o ON 1=CONTAINS(POINT('ICRS',o.ra_obs,o.dec_obs),CIRCLE('ICRS',c.ra,c.dec,%f))"%R),
 'GaiaFPR_lens_candidates':("SELECT TOP 2 ra_component AS ra,dec_component AS dec FROM gaiafpr.lens_candidates","SELECT c.idx,o.source_id,o.name,o.ra_component AS ra,o.dec_component AS dec,o.g_mag_component FROM tap_upload.c AS c JOIN gaiafpr.lens_candidates AS o ON 1=CONTAINS(POINT('ICRS',o.ra_component,o.dec_component),CIRCLE('ICRS',c.ra,c.dec,%f))"%R),
 'GaiaFPR_lens_outlier':("SELECT TOP 2 ra_obs AS ra,dec_obs AS dec FROM gaiafpr.lens_outlier","SELECT c.idx,o.source_id,o.ra_obs AS ra,o.dec_obs AS dec,o.g_mag_obs FROM tap_upload.c AS c JOIN gaiafpr.lens_outlier AS o ON 1=CONTAINS(POINT('ICRS',o.ra_obs,o.dec_obs),CIRCLE('ICRS',c.ra,c.dec,%f))"%R),
 'GaiaDR4_galaxy_candidates':("SELECT TOP 2 s.ra,s.dec FROM gaiadr4.galaxy_candidates AS g JOIN gaiadr4.gaia_source AS s ON s.source_id=g.source_id WHERE g.classprob_dsc_combmod_galaxy>0.9","SELECT c.idx,s.source_id,s.ra,s.dec,s.phot_g_mean_mag,g.classprob_dsc_combmod_galaxy,g.classlabel_dsc_joint,g.classlabel_oa,g.redshift_ugc FROM tap_upload.c AS c JOIN gaiadr4.gaia_source AS s ON 1=CONTAINS(POINT('ICRS',s.ra,s.dec),CIRCLE('ICRS',c.ra,c.dec,%f)) JOIN gaiadr4.galaxy_candidates AS g ON g.source_id=s.source_id"%R),
 'GaiaDR4_qso_candidates':("SELECT TOP 2 s.ra,s.dec FROM gaiadr4.qso_candidates AS g JOIN gaiadr4.gaia_source AS s ON s.source_id=g.source_id WHERE g.classprob_dsc_combmod_quasar>0.9","SELECT c.idx,s.source_id,s.ra,s.dec,s.phot_g_mean_mag,g.classprob_dsc_combmod_quasar,g.classlabel_dsc_joint,g.redshift_qsoc FROM tap_upload.c AS c JOIN gaiadr4.gaia_source AS s ON 1=CONTAINS(POINT('ICRS',s.ra,s.dec),CIRCLE('ICRS',c.ra,c.dec,%f)) JOIN gaiadr4.qso_candidates AS g ON g.source_id=s.source_id"%R),
}
only=sys.argv[1:] 
for name,(cq,mq) in jobs.items():
    if only and name not in only: continue
    res={'name':name,'radius':30,'date':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'query':mq}
    try:
        ctrl=[(float(r['ra']),float(r['dec'])) for r in q(cq)]
        res['controls']=ctrl
        pts=[(i,float(x['RA_gal']),float(x['Dec_gal'])) for i,x in enumerate(cat)]+[(9000+k,a,d) for k,(a,d) in enumerate(ctrl)]
        rows=q(mq,vot(pts))
        got=set(int(r['idx']) for r in rows)
        res['ctrl_ok']=all((9000+k) in got for k in range(len(ctrl))) and len(ctrl)>0
        res['nrows_total']=len(rows)
        res['rows']=[dict(r,_idx=int(r['idx'])) for r in rows if int(r['idx'])<9000]
        for r in res['rows']:
            x=cat[r['_idx']]; r['_sep_gal']=round(vz.sep(float(r['ra']),float(r['dec']),float(x['RA_gal']),float(x['Dec_gal'])),1)
    except Exception as e:
        res['error']=repr(e)[:300]
    json.dump(res,open(os.path.join(vz.W,'out','res',name+'.json'),'w'))
    print(name,'ctrl_ok',res.get('ctrl_ok'),'rows',len(res.get('rows',[])),'total',res.get('nrows_total'),res.get('error',''),flush=True)
