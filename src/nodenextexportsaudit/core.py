"""Static NodeNext exports/types contract audit. Reads package.json + member paths only."""
import json, re

DTS_EXT=(".d.ts",".d.mts",".d.cts")
JS_EXT=(".js",".mjs",".cjs",".ts",".mts",".cts",".jsx",".tsx")
def norm(p):
    if not isinstance(p,str): return None
    p=p.replace("\\","/")
    if p.startswith("./"): p=p[2:]
    elif p.startswith("/"): p=p[1:]
    return p
def is_dts(p): return bool(p) and p.lower().endswith(DTS_EXT)
def is_js(p): return bool(p) and p.lower().endswith(JS_EXT) and not is_dts(p)

def effective_format(path, pkg_types):
    """pkg_types: dict dir->type ('module'/'commonjs'/None), ''=root."""
    if not path: return None
    low=path.lower()
    if low.endswith((".mjs",".d.mts",".mts")): return "esm"
    if low.endswith((".cjs",".d.cts",".cts")): return "cjs"
    if low.endswith((".js",".d.ts",".ts",".jsx",".tsx")):
        d=path.rsplit("/",1)[0] if "/" in path else ""
        while True:
            t=pkg_types.get(d)
            if t in ("module","commonjs"): return "esm" if t=="module" else "cjs"
            if not d: return "cjs"
            d=d.rsplit("/",1)[0] if "/" in d else ""
    return None

def normalize_exports(exports):
    if isinstance(exports,(str,list)): return {".":exports}
    if not isinstance(exports,dict): return {}
    if exports and not any(isinstance(k,str) and k.startswith(".") for k in exports):
        return {".":exports}
    return {k:v for k,v in exports.items() if isinstance(k,str) and k.startswith(".")}

def resolve(node, conditions):
    """First-match condition resolution. Returns dict target/shadowed_types/blocked."""
    if node is None: return {"target":None,"blocked":True,"shadowed":[]}
    if isinstance(node,str): return {"target":node,"blocked":False,"shadowed":[]}
    if isinstance(node,list):
        shadowed=[]
        for item in node:
            r=resolve(item,conditions)
            shadowed+=r["shadowed"]
            if r["target"] is not None or r["blocked"]:
                r["shadowed"]=shadowed; return r
        return {"target":None,"blocked":False,"shadowed":shadowed}
    if isinstance(node,dict):
        shadowed=[]
        for k,v in node.items():
            if k=="types" and "types" in conditions:
                r=resolve(v,conditions); r["shadowed"]=shadowed+r["shadowed"]; return r
            if k in conditions:
                # types key later in this object would be shadowed for types resolution
                if "types" in conditions and "types" in node:
                    t=resolve(node["types"],conditions)
                    if t["target"]: shadowed.append(t["target"])
                r=resolve(v,conditions); r["shadowed"]=shadowed+r["shadowed"]; return r
        return {"target":None,"blocked":False,"shadowed":shadowed}
    return {"target":None,"blocked":False,"shadowed":[]}

def sibling_dts(js_path, members):
    if not js_path: return None
    p=norm(js_path)
    for ext,repl in [(".mjs",".d.mts"),(".cjs",".d.cts"),(".js",".d.ts"),(".mts",".d.mts"),(".cts",".d.cts"),(".ts",".d.ts"),(".jsx",".d.ts"),(".tsx",".d.ts")]:
        if p.lower().endswith(ext):
            cand=p[:-len(ext)]+repl
            return cand if cand in members else None
    return None

STANDARD_CONDITIONS={"types","import","require","default","node","bundler","module","main","development","production"}
def all_targets(node):
    # Only standard-condition reachable targets: custom conditions (e.g. @zod/source)
    # are not NodeNext consumer paths and must not create dangling findings.
    if isinstance(node,str): yield node
    elif isinstance(node,list):
        for x in node: yield from all_targets(x)
    elif isinstance(node,dict):
        for k,v in node.items():
            if k in STANDARD_CONDITIONS: yield from all_targets(v)

def audit_package(pkg, members, pkg_types=None):
    """pkg: root package.json dict; members: set of normalized paths; pkg_types dir->type."""
    members={norm(m) for m in members if norm(m)}
    pkg_types=pkg_types or {"":pkg.get("type")}
    if "" not in pkg_types: pkg_types[""]=pkg.get("type")
    bundled_types=sorted(m for m in members if is_dts(m))
    exports=normalize_exports(pkg.get("exports"))
    entries=[]; findings={"A1":[],"A2":[],"A3":[],"A4":[]}
    wildcard=0
    for sub,node in exports.items():
        if "*" in sub: wildcard+=1; continue
        if sub=="./package.json": continue
        targets=[t for t in all_targets(node)]
        # A4 dangling (non-wildcard, ./ targets only)
        for t in targets:
            if isinstance(t,str) and t.startswith("./") and "*" not in t:
                if norm(t) not in members:
                    findings["A4"].append({"entry":sub,"target":t})
        modes={}
        for mode,conds in [("esm",{"node","import","default"}),("cjs",{"node","require","default"})]:
            rt=resolve(node,conds)
            ty=resolve(node,conds|{"types"})
            runtime=norm(rt["target"]) if rt["target"] else None
            types_t=None
            if ty["target"] and is_dts(norm(ty["target"])): types_t=norm(ty["target"])
            elif runtime: types_t=sibling_dts(runtime,members)
            modes[mode]={"runtime":runtime,"types":types_t,"blocked":rt["blocked"],
                         "shadowed":[norm(s) for s in ty["shadowed"]],
                         "runtime_format":effective_format(runtime,pkg_types),
                         "types_format":effective_format(types_t,pkg_types)}
            if ty["shadowed"] and not types_t:
                findings["A1"].append({"entry":sub,"mode":mode,"shadowed_types":modes[mode]["shadowed"],"runtime":runtime})
            if runtime and runtime in members and types_t and modes[mode]["runtime_format"] and modes[mode]["types_format"] and modes[mode]["runtime_format"]!=modes[mode]["types_format"]:
                findings["A2"].append({"entry":sub,"mode":mode,"runtime":runtime,"types":types_t,
                                        "runtime_format":modes[mode]["runtime_format"],"types_format":modes[mode]["types_format"]})
            if runtime and is_js(runtime) and not types_t and bundled_types:
                findings["A3"].append({"entry":sub,"mode":mode,"runtime":runtime})
        entries.append({"entry":sub,"modes":modes})
    # dedup A4
    seen=set(); a4=[]
    for x in findings["A4"]:
        k=(x["entry"],x["target"])
        if k not in seen: seen.add(k); a4.append(x)
    findings["A4"]=a4
    track_a=bool(findings["A1"] or findings["A2"] or findings["A3"] or findings["A4"])
    # Track B profile
    root=exports.get(".")
    has_default=False
    def has_key(n,k):
        if isinstance(n,dict): return k in n or any(has_key(v,k) for v in n.values())
        if isinstance(n,list): return any(has_key(x,k) for x in n)
        return False
    if root is not None: has_default=has_key(root,"default")
    return {"track_a":track_a,"findings":findings,"entries":entries,
            "bundled_types_count":len(bundled_types),
            "track_b":{"wildcard_entries":wildcard,"root_has_default":has_default,
                       "has_main":bool(pkg.get("main")),"has_types_field":bool(pkg.get("types") or pkg.get("typings"))}}
