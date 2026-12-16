from split import *
r=requests.post(base[:-5]+'sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY="select u.pix,count(*) as n from (select gaia_healpix_index(1,source_id) as pix from gaiadr4.gaia_crf4 where in_crf4='true') as u group by u.pix"),timeout=90);print(r.text[:500]);open('counts.txt','w').write(r.text)
