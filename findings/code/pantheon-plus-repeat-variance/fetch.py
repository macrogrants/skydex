"""Restore absent files from their public, pinned sources. Refuse any byte mismatch."""
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import quote
import hashlib
import io
import csv
import zipfile

root=Path(__file__).resolve().parent
base='https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/82af1443540fa9e046c317545c9b93cbbad573f8/'
att='https://github.com/user-attachments/files/'
def fetch():
    sources={}
    with open(root/'sources.csv') as f:
        for row in csv.DictReader(f):
            dest=root/row['file']
            if dest.exists():
                data=dest.read_bytes()
            else:
                url=row['url']
                with urlopen(url, timeout=90) as inp:
                    data=inp.read()
                if row['zip_member']:
                    data=zipfile.ZipFile(io.BytesIO(data)).read(row['zip_member'])
            if hashlib.sha256(data).hexdigest()!=row['sha256']:
                raise ValueError(f'{dest} differs from the version analyzed')
            if not dest.exists():
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(data)
            sources[dest]=len(data)
    print(f'Verified {len(sources)} files, {sum(sources.values()):,} bytes')
if __name__=='__main__':fetch()
