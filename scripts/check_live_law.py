"""Run in deployment environment with LAW_GO_KR_OC set. No credential logging."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import law_client
try:
    r=law_client.search("영유아보육법")
    exact=next(x for x in r["results"] if x["name"]=="영유아보육법")
    a=law_client.articles(exact["id"],"1")
    assert a["articles"] and a["articles"][0]["text"]
    print("PASS: search and article retrieval",a["name"],a["checked_on"])
except Exception:
    print("FAIL: verify network, API approval, identifier, response schema")
    sys.exit(1)
