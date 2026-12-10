import sys,os,csv,io,requests,warnings
warnings.filterwarnings('ignore')
sys.path.insert(0,os.path.dirname(__file__)); import vz,ned_dl
def simbad(ra,dec,r):
    q="SELECT main_id,ra,dec,otype,rvz_radvel,rvz_redshift,rvz_bibcode,coo_bibcode FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%f,%f,%f))=1"%(ra,dec,r/3600)
    x=requests.post('https://simbad.cfa.harvard.edu/simbad/sim-tap/sync',data={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':q},headers=vz.H,timeout=90)
    if x.status_code!=200 or not x.text.startswith('main_id'): raise RuntimeError('bad reply %s %s'%(x.status_code,x.text[:100]))
    return list(csv.DictReader(io.StringIO(x.text)))
ned_dl.run('SIMBAD_cfa_basic',simbad,90,(39.14779,59.65488))  # control: Maffei 1 field
