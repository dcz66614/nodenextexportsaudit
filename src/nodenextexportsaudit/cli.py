import argparse, json, os, sys, tarfile, io
from .core import audit_package
def load_dir(path):
    members=[]; pkg_types={}; root=None
    for dp,dn,fn in os.walk(path):
        if "node_modules" in dn and os.path.abspath(dp)==os.path.abspath(path): dn.remove("node_modules")
        for f in fn:
            full=os.path.join(dp,f); rel=os.path.relpath(full,path).replace(os.sep,"/")
            members.append(rel)
            if f=="package.json":
                try:
                    pj=json.load(open(full)); d=rel.rsplit("/",1)[0] if "/" in rel else ""
                    pkg_types[d]=pj.get("type")
                    if rel=="package.json": root=pj
                except Exception as e: raise ValueError(f"bad package.json {rel}: {e}")
    if root is None: raise ValueError("no root package.json")
    return root,members,pkg_types
def load_tgz(path):
    members=[]; pkg_types={}; root=None
    with tarfile.open(path,"r:gz") as tf:
        for m in tf.getmembers():
            p=m.name[8:] if m.name.startswith("package/") else m.name
            if not p or m.isdir(): continue
            members.append(p)
            if p=="package.json" or p.endswith("/package.json"):
                f=tf.extractfile(m)
                if f:
                    pj=json.loads(f.read().decode("utf-8","replace"))
                    d=p.rsplit("/",1)[0] if "/" in p else ""
                    pkg_types[d]=pj.get("type")
                    if p=="package.json": root=pj
    if root is None: raise ValueError("no root package.json in tarball")
    return root,members,pkg_types
def audit_path(path):
    if os.path.isdir(path): pkg,members,pt=load_dir(path)
    elif path.endswith((".tgz",".tar.gz")): pkg,members,pt=load_tgz(path)
    else: raise ValueError("path must be package dir or .tgz")
    r=audit_package(pkg,set(members),pt); r["name"]=pkg.get("name"); r["version"]=pkg.get("version"); return r
def main(argv=None):
    ap=argparse.ArgumentParser(prog="nodenext-exports-audit")
    ap.add_argument("path",nargs="?",help="package dir or .tgz")
    ap.add_argument("--node-modules",help="scan every package in node_modules dir")
    ap.add_argument("--lockfile",help="package-lock.json; audits sibling node_modules packages listed")
    a=ap.parse_args(argv)
    try:
        results=[]
        if a.node_modules:
            for entry in sorted(os.listdir(a.node_modules)):
                p=os.path.join(a.node_modules,entry)
                if entry.startswith("@") and os.path.isdir(p):
                    for sub in sorted(os.listdir(p)): results.append(audit_path(os.path.join(p,sub)))
                elif os.path.isdir(p): results.append(audit_path(p))
        elif a.lockfile:
            lock=json.load(open(a.lockfile)); base=os.path.join(os.path.dirname(os.path.abspath(a.lockfile)),"node_modules")
            names=set()
            for k in (lock.get("packages") or {}):
                if "node_modules/" in k: names.add(k.split("node_modules/")[-1])
            for n in sorted(names):
                p=os.path.join(base,n)
                if os.path.isdir(p): results.append(audit_path(p))
            if not results: raise ValueError("no lockfile packages found in sibling node_modules")
        elif a.path: results=[audit_path(a.path)]
        else: ap.error("give path, --node-modules, or --lockfile")
    except Exception as e:
        print(json.dumps({"error":str(e)})); return 2
    print(json.dumps(results,indent=2))
    return 1 if any(r["track_a"] for r in results) else 0
if __name__=="__main__": sys.exit(main())
