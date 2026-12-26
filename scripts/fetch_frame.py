import urllib.request, json, gzip, time, hashlib, os
out=os.path.expanduser("~/workspace/p110-establishment/data/frame.jsonl")
seen=set(); rows=[]
for page in range(1,16):
 u=f"https://packages.ecosyste.ms/api/v1/search?registry=npmjs.org&sort=downloads&per_page=1000&page={page}"
 req=urllib.request.Request(u,headers={"User-Agent":"NodeNextExportsAudit research (github dcz66614)","Accept":"application/json","Accept-Encoding":"gzip"})
 with urllib.request.urlopen(req,timeout=60) as r:
  if r.status==429: raise SystemExit("429 hard stop")
  data=r.read()
  if r.headers.get("Content-Encoding")=="gzip": data=gzip.decompress(data)
  print(page,r.status,len(data),"remaining",r.headers.get("x-ratelimit-remaining"),"total",r.headers.get("total-count"))
 j=json.loads(data)
 for x in j["results"]:
  n=x.get("name")
  if not n or n in seen: continue
  seen.add(n)
  rows.append({"rank":len(rows)+1,"name":n,"latest":x.get("latest_release_number"),"status":x.get("status"),"dependent_packages_count":x.get("dependent_packages_count")})
 time.sleep(0.2)
rows=rows[:15000]
with open(out,"w") as f:
 for r in rows: f.write(json.dumps(r)+"\n")
print(len(rows),rows[0],rows[-1],hashlib.sha256(open(out,'rb').read()).hexdigest())
