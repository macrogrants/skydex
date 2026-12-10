import requests,sys,time,re,warnings
warnings.filterwarnings('ignore')
M='https://vizier.idia.ac.za/viz-bin/asu-tsv'
H={'User-Agent':'Mozilla/5.0 (research script)'}
cats=sys.argv[1:]
for c in cats:
    try:
        r=requests.get(M,params={'-source':c,'-meta':''},headers=H,timeout=90)
        t=r.text
    except Exception as e:
        print(c,'FAILED',e); continue
    err=re.findall(r'Error=(.*)',t)
    titles=re.findall(r'^#Title: (.*)$',t,re.M)
    names=re.findall(r'^#Name: (.*)$',t,re.M)
    print('##',c,'|',err[:1] if err else '')
    for n,ti in zip(names,titles): print('   ',n,'|',ti[:110])
    time.sleep(0.4)
