"""List paths of a public GitHub repository tree (read-only, anonymous). usage: ghtree.py owner/repo [branch] [regex]"""
import sys, re, json, urllib.request
repo = sys.argv[1]; br = sys.argv[2] if len(sys.argv) > 2 else "main"; rx = re.compile(sys.argv[3]) if len(sys.argv) > 3 else None
req = urllib.request.Request("https://api.github.com/repos/%s/git/trees/%s?recursive=1" % (repo, br), headers={"User-Agent": "ucd-search/1.0"})
t = json.load(urllib.request.urlopen(req, timeout=60))
for e in t["tree"]:
    if rx is None or rx.search(e["path"]): print(e["path"], e.get("size", ""))
print("truncated:", t.get("truncated"), file=sys.stderr)
