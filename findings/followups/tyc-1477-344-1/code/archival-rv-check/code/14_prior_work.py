"""Prior-work check (Step 0): arXiv API and OpenAlex full-text search for each target identifier. A failed lookup is logged as FAIL."""
from common import *
import urllib.parse, re
Q={"hd-241325":["HD 241325","180549365585406848","BD+31 875"],
   "gaia-bh-4041396":["4041396206419566464"],
   "tyc-5538-1204-1":["TYC 5538-1204-1","3529644118588281344"],
   "gaia-dr4-5805568321200905728":["5805568321200905728","J163604.81-733848.6"],
   "tyc-1477-344-1":["TYC 1477-344-1","1234430539252391168","2MASS J14362956+1557295"],
   "desi-2305843022006328308":["2305843022006328308","1717410430709663616"]}
out={}
for name,terms in Q.items():
    out[name]=[]
    for term in terms:
        # OpenAlex (searches title, abstract and indexed full text)
        try:
            r=requests.get("https://api.openalex.org/works",params={"search":f'"{term}"',"per-page":10},headers=UA,timeout=40)
            if r.status_code==200:
                j=r.json(); hits=[(w.get("publication_date"),(w.get("title") or "")[:90],w.get("doi")) for w in j.get("results",[])]; s="OK"; n=j.get("meta",{}).get("count")
            else: s=f"FAIL: HTTP {r.status_code}"; hits=[]; n=None
        except Exception as e: s="FAIL: "+str(e)[:80]; hits=[]; n=None
        out[name].append(dict(service="openalex",term=term,status=s,count=n,hits=hits)); print(name,"| openalex |",term,"|",s,n,hits[:4]); sys.stdout.flush()
        time.sleep(1.2)
        try:
            r=requests.get("http://export.arxiv.org/api/query",params={"search_query":f'all:"{term}"',"max_results":10},headers=UA,timeout=40)
            if r.status_code==200:
                tot=re.search(r"<opensearch:totalResults[^>]*>(\d+)<",r.text); ts=re.findall(r"<entry>.*?<id>(.*?)</id>.*?<title>(.*?)</title>",r.text,flags=re.S)
                s="OK"; n=int(tot.group(1)) if tot else None; hits=[(a,re.sub(r"\s+"," ",b)[:90]) for a,b in ts]
            else: s=f"FAIL: HTTP {r.status_code}"; hits=[]; n=None
        except Exception as e: s="FAIL: "+str(e)[:80]; hits=[]; n=None
        out[name].append(dict(service="arxiv",term=term,status=s,count=n,hits=hits)); print(name,"| arxiv |",term,"|",s,n,hits[:4]); sys.stdout.flush()
        time.sleep(3.2)
json.dump(out,open("../out/prior_work.json","w"),indent=1)
