"""Optional archive refresh. Run from this finding's code directory."""
import csv,hashlib,requests,xml.etree.ElementTree as ET
from pathlib import Path
p=Path('input');p.mkdir(exist_ok=True)
for r in csv.DictReader(open('sources.csv')):
    path=p/r['name']
    if path.exists():body=path.read_bytes()
    else:
        response=requests.get(r['url'],timeout=200);response.raise_for_status()
        body=response.content
        if path.suffix=='.tbl':
            root=ET.fromstring(body)
            assert root.get('status')=='OK'
            url=root.findtext('.//outASCII').strip()
            from urllib.parse import urlparse
            assert urlparse(url).hostname=='irsa.ipac.caltech.edu' and urlparse(url).scheme=='https'
            a=requests.get(url,timeout=200);a.raise_for_status();body=a.content
            assert b'RowsRetrieved' in body[:400]
    digest=hashlib.sha256(body).hexdigest()
    if digest!=r['sha256']:
        if path.suffix=='.fits':raise ValueError('FITS receipt mismatch '+path.name)
        print('Live table changed. Compare the new results against the archived tables.',path,digest)
    if not path.exists():path.write_bytes(body)
    print(path,len(body))
