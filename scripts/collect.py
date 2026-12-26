import urllib.request, urllib.parse, json, gzip, tarfile, io, sys, os, time, re
sys.path.insert(0,os.path.expanduser("~/workspace/p110-establishment/src"))
from nodenextexportsaudit.core import audit_package, is_dts, norm
UA={"User-Agent":"NodeNextExportsAudit research (github dcz66614)","Accept-Encoding":"gzip"}
def get(url,timeout=30):
    req=urllib.request.Request(url,headers=UA)
    with urllib.request.urlopen(req,timeout=timeout) as r:
        if r.status==429: raise RuntimeError("HTTP429")
        d=r.read()
        if r.headers.get("Content-Encoding")=="gzip": d=gzip.decompress(d)
        return d
def collect(row):
    name=row["name"]; rec=dict(row)
    if name.startswith("@types/"): rec["bucket"]="types_only"; return rec
    if row.get("status")=="deprecated": rec["bucket"]="deprecated"; return rec
    ver=row.get("latest")
    if not ver or "-" in ver: rec["bucket"]="no_stable_latest"; return rec
    try:
        doc=json.loads(get(f"https://registry.npmjs.org/{urllib.parse.quote(name,safe='@')}/{urllib.parse.quote(ver,safe='')}"))
    except Exception as e:
        rec["bucket"]="fetch_parse"; rec["error"]=repr(e)[:200]; return rec
    rec["version"]=ver; rec["deprecated_field"]=bool(doc.get("deprecated"))
    if doc.get("deprecated"): rec["bucket"]="deprecated"; return rec
    if not doc.get("exports"): rec["bucket"]="no_exports"; return rec
    tarball=(doc.get("dist") or {}).get("tarball")
    unpacked=(doc.get("dist") or {}).get("unpackedSize")
    rec["tarball"]=tarball; rec["unpacked_size"]=unpacked
    if not tarball: rec["bucket"]="fetch_parse"; rec["error"]="no tarball"; return rec
    try:
        # HEAD-ish size check via streaming cap 32MiB compressed
        req=urllib.request.Request(tarball,headers={"User-Agent":UA["User-Agent"]})
        with urllib.request.urlopen(req,timeout=60) as r:
            if r.status==429: raise RuntimeError("HTTP429")
            cl=r.headers.get("Content-Length")
            if cl and int(cl)>32*1024*1024:
                rec["bucket"]="oversize"; rec["tarball_bytes"]=int(cl); return rec
            data=r.read(32*1024*1024+1)
            if len(data)>32*1024*1024:
                rec["bucket"]="oversize"; return rec
        rec["tarball_bytes"]=len(data)
        members=[]; pkg_types={}; root_pkg=None
        with tarfile.open(fileobj=io.BytesIO(data),mode="r:gz") as tf:
            for m in tf.getmembers():
                p=m.name
                if p.startswith("package/"): p=p[8:]
                if not p or m.isdir(): continue
                members.append(p)
                if p=="package.json" or p.endswith("/package.json"):
                    f=tf.extractfile(m)
                    if f:
                        try:
                            pj=json.loads(f.read().decode("utf-8","replace"))
                            d=p.rsplit("/",1)[0] if "/" in p else ""
                            if isinstance(pj,dict): pkg_types[d]=pj.get("type")
                            if p=="package.json": root_pkg=pj
                        except Exception: pass
        rec["member_count"]=len(members)
        rec["members"]=members
        rec["pkg_types"]=pkg_types
        pkg=root_pkg or {k:doc.get(k) for k in ("name","version","type","exports","main","types","typings","module")}
        rec["package_json"]={k:pkg.get(k) for k in ("name","version","type","exports","main","types","typings","module") if k in pkg}
        rec["maintainers"]=[m.get("name") for m in (doc.get("maintainers") or []) if isinstance(m,dict)]
        bundled=[m for m in members if is_dts(m)]
        rec["bundled_types_count"]=len(bundled)
        if not bundled and not (pkg.get("types") or pkg.get("typings")):
            rec["bucket"]="no_bundled_types"; return rec
        if not bundled:
            rec["bucket"]="no_bundled_types"; return rec
        audit=audit_package(pkg,set(members),pkg_types)
        rec["audit"]=audit; rec["bucket"]="eligible"
        rec["track_a"]=audit["track_a"]
        for k in ("A1","A2","A3","A4"): rec[k.lower()]=bool(audit["findings"][k])
        # root-only sensitivity
        root_pkg2=dict(pkg)
        from nodenextexportsaudit.core import normalize_exports
        ex=normalize_exports(pkg.get("exports"))
        if "." in ex:
            root_pkg2["exports"]={".":ex["."]}
            rec["track_a_root_only"]=audit_package(root_pkg2,set(members),pkg_types)["track_a"]
        else: rec["track_a_root_only"]=False
        return rec
    except RuntimeError:
        raise
    except Exception as e:
        rec["bucket"]="fetch_parse"; rec["error"]=repr(e)[:200]; return rec
if __name__=="__main__":
    from concurrent.futures import ThreadPoolExecutor, as_completed
    inp,out=sys.argv[1],sys.argv[2]
    rows=[json.loads(l) for l in open(inp)]
    done=set()
    if os.path.exists(out):
        for l in open(out):
            try: done.add(json.loads(l)["name"])
            except: pass
    todo=[r for r in rows if r["name"] not in done]
    print("todo",len(todo),flush=True)
    with open(out,"a") as f, ThreadPoolExecutor(max_workers=8) as ex:
        futs={ex.submit(collect,r):r for r in todo}
        for i,fut in enumerate(as_completed(futs)):
            rec=fut.result()
            f.write(json.dumps(rec)+"\n"); f.flush()
            if i%100==0: print(i,rec["name"],rec["bucket"],flush=True)
    print("done")
