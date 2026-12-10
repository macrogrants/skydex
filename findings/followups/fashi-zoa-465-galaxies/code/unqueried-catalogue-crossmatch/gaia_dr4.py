import sys,os,csv,io,requests,warnings
warnings.filterwarnings('ignore')
sys.path.insert(0,os.path.dirname(__file__)); import vz,ned_dl
TAP='https://gea.esac.esa.int/tap-server/tap/sync'
def q(adql):
    r=requests.post(TAP,data={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':adql},headers=vz.H,timeout=200)
    if r.status_code!=200 or r.text.lstrip().startswith('<'): raise RuntimeError('bad reply %s %s'%(r.status_code,r.text[:200]))
    return list(csv.DictReader(io.StringIO(r.text)))
def cone(ra,dec,r):
    return q("SELECT s.source_id,s.ra,s.dec,s.phot_g_mean_mag,g.classprob_dsc_combmod_galaxy AS pgal,g.classlabel_dsc_joint AS gal_label,g.redshift_ugc,qq.classprob_dsc_combmod_quasar AS pqso,qq.source_id AS qso_sid,g.source_id AS gal_sid FROM gaiadr4.gaia_source AS s LEFT JOIN gaiadr4.galaxy_candidates AS g ON g.source_id=s.source_id LEFT JOIN gaiadr4.qso_candidates AS qq ON qq.source_id=s.source_id WHERE 1=CONTAINS(POINT('ICRS',s.ra,s.dec),CIRCLE('ICRS',%f,%f,%f)) AND (g.source_id IS NOT NULL OR qq.source_id IS NOT NULL)"%(ra,dec,r/3600))
if __name__=='__main__':
    c=q("SELECT TOP 1 s.ra,s.dec FROM gaiadr4.galaxy_candidates AS g JOIN gaiadr4.gaia_source AS s ON s.source_id=g.source_id WHERE g.classprob_dsc_combmod_galaxy>0.99")
    ctrl=(float(c[0]['ra']),float(c[0]['dec'])); print('control',ctrl,len(cone(ctrl[0],ctrl[1],30)),flush=True)
    ned_dl.run('GaiaDR4_galaxy_qso_candidates',cone,30,ctrl)
