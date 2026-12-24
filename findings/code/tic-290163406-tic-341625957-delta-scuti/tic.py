import json,urllib.request,urllib.parse,csv,collections,math
def call(p):
    r=urllib.request.Request('https://mast.stsci.edu/api/v0/invoke',data=urllib.parse.urlencode({'request':json.dumps(p)}).encode())
    return json.load(urllib.request.urlopen(r,timeout=100))
d=[];pg=1
while True:
    x=call({"service":"Mast.Catalogs.Filtered.Tic.Position","format":"json","pagesize":20000,"page":pg,"params":{"columns":"ID,ra,dec,Tmag,GAIA,GAIAmag,gaiabp,gaiarp,plx,Teff,e_Tmag,lumclass","filters":[{"paramName":"Tmag","values":[{"min":3,"max":15.5}]}],"ra":120,"dec":-55,"radius":1.5}})
    d+=x['data']; print(x.get('status'),len(d),x.get('paging'))
    if len(x['data'])<20000: break
    pg+=1
json.dump(d,open('tic.json','w'))
s=[r for r in d if r['gaiabp'] and r['gaiarp'] and r['GAIAmag'] and 11<=r['GAIAmag']<=13.8 and -.1<=r['gaiabp']-r['gaiarp']<=.7]
print(len(s))
