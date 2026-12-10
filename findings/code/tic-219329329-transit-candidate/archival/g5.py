"""D11: Gaia epoch products through the ESA archive data server (DataLink). Usage: g5.py <release> <source_id> <RETRIEVAL_TYPE> <outfile>"""
import requests, sys, time
UA = {"User-Agent": "python-requests (archive-check)"}
rel, sid, rt, out = sys.argv[1:5]
for i in range(1):
    try:
        r = requests.get("https://gea.esac.esa.int/data-server/data", params={"ID": f"Gaia {rel} {sid}", "RETRIEVAL_TYPE": rt, "DATA_STRUCTURE": "DATAMODEL_STANDARD", "FORMAT": "csv", "RELEASE": f"Gaia {rel}"}, headers=UA, timeout=int(__import__("os").environ.get("G5_TIMEOUT","150")))
        print(rel, sid, rt, r.status_code, len(r.content), r.headers.get("content-type"), r.headers.get("content-disposition"), flush=True)
        if r.status_code == 200 and len(r.content) > 0: open(out, "wb").write(r.content); break
        import re; print(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<style.*?</style>", "", r.text[:3000], flags=re.S)))[:330])
    except Exception as e: print("ERR", repr(e)[:150], flush=True)
    time.sleep(15 * (i + 1))
