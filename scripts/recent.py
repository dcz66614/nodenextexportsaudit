import json,sys,urllib.request,urllib.parse,gzip
from concurrent.futures import ThreadPoolExecutor
def fetch(r):
    u="https://packages.ecosyste.ms/api/v1/registries/npmjs.org/packages/"+urllib.parse.quote(r["name"],safe="")
    req=urllib.request.Request(u,headers={"User-Agent":"NodeNextExportsAudit research","Accept-Encoding":"gzip"})
    try:
        with urllib.request.urlopen(req,timeout=30) as resp:
            if resp.status==429: raise RuntimeError("429")
            d=resp.read()
            if resp.headers.get("Content-Encoding")=="gzip": d=gzip.decompress(d)
        j=json.loads(d); return r["name"],j.get("latest_release_published_at")
    except Exception as e: return r["name"],None
recs=[json.loads(l) for l in open(sys.argv[1])]
elig=[r for r in recs if r["bucket"]=="eligible"]
with ThreadPoolExecutor(max_workers=8) as ex: dates=dict(ex.map(fetch,elig))
json.dump(dates,open(sys.argv[2],"w"),indent=1)
recent=[r for r in elig if (dates.get(r["name"]) or "")>="2025-01-01"]
print("eligible",len(elig),"dated",sum(1 for v in dates.values() if v),"recent",len(recent),
      "recent_k",sum(r["track_a"] for r in recent),
      "rate",sum(r["track_a"] for r in recent)/len(recent) if recent else None)
