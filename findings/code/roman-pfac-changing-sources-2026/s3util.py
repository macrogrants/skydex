"""Minimal anonymous listing/downloading of the public STScI bucket (stpubdata)."""
import re, os, requests
from urllib.parse import quote
B = "https://stpubdata.s3.amazonaws.com/"
_s = requests.Session()
def ls(prefix, delim=""):
    tok = None; pre = []; keys = []
    while True:
        u = B + "?list-type=2&prefix=" + quote(prefix) + ("&delimiter=" + quote(delim) if delim else "") + "&max-keys=1000"
        if tok: u += "&continuation-token=" + quote(tok, safe="")
        for attempt in range(5):
            try:
                x = requests.get(u, timeout=90).text; break
            except Exception as e:
                if attempt == 4: raise
        pre += re.findall(r'<CommonPrefixes><Prefix>([^<]+)</Prefix>', x)
        keys += [(k, m, int(s)) for k, m, s in re.findall(r'<Key>([^<]+)</Key><LastModified>([^<]+)</LastModified>.*?<Size>(\d+)</Size>', x)]
        m = re.search(r'<NextContinuationToken>([^<]+)<', x)
        if not m: break
        tok = m.group(1)
    return pre, keys
def get(key, dest, retries=5):
    if os.path.exists(dest) and os.path.getsize(dest) > 0: return dest
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    for attempt in range(retries):
        try:
            r = requests.get(B + key, timeout=300, stream=True); r.raise_for_status()
            with open(dest + ".part", "wb") as f:
                for ch in r.iter_content(1 << 20): f.write(ch)
            os.replace(dest + ".part", dest); return dest
        except Exception as e:
            if attempt == retries - 1: raise
