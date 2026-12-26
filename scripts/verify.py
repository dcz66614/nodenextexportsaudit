import json,os,sys,importlib.util
root=os.path.expanduser("~/workspace/p110-establishment")
checks=[]
def ck(name,cond): checks.append((name,bool(cond)))
s=json.load(open(f"{root}/summary.json")); p=json.load(open(f"{root}/summary_pilot.json"))
ck("main eligible 507",s["eligible"]==507); ck("main k 136",s["track_a_k"]==136)
ck("HT weighted 26.8",abs(s["weighted"]-136/507)<1e-9); ck("pilot k 77",p["track_a_k"]==77)
ck("pilot HT 24.1",abs(p["weighted"]-0.2413490703977874)<1e-9)
ck("manski eligible scale",s["manski_eligible_scale"]==[136/508,137/508])
ck("ex A3 subpath only",s["ex_a3_subpath_only"]["k"]==118 and s["a3_subpath_only_k"]==18)
ck("recent missing 0",s["recent_subset"]["missing_timestamp"]==0 and p["recent_subset"]["missing_timestamp"]==0)
for f in ["README.md","RESULTS_SUMMARY.md"]:
    txt=open(f"{root}/{f}").read(); ck(f"no old headline in {f}","27.2%**" not in txt and "weighted 27.2" not in txt and "weighted 24.8" not in txt)
ck("recent main",s["recent_subset"]["n"]==460 and s["recent_subset"]["k"]==117)
for f in ["README.md","LICENSE","SPEC_FREEZE.md","NOVELTY_REVIEW.md","RESULTS_SUMMARY.md","paper/paper.pdf","figures/mechanisms.png","figures/strata.png","manual_audit/MAIN_AUDIT_80.md","manual_audit/PILOT_AUDIT_20.md","data/frame.jsonl","data/main_records.jsonl","data/pilot_records.jsonl"]:
    ck(f"exists {f}",os.path.exists(f"{root}/{f}"))
spec=importlib.util.spec_from_file_location("tc",f"{root}/tests/test_core.py")
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
fns=[getattr(m,n) for n in dir(m) if n.startswith("test_")]
for f in fns:
    try: f(); ck(f.__name__,True)
    except Exception: ck(f.__name__,False)
# recompute main from records
sys.path.insert(0,f"{root}/scripts")
from analyze import analyze
a=analyze(f"{root}/data/main_records.jsonl",f"{root}/data/main_dates.json")
b=analyze(f"{root}/data/pilot_records.jsonl",f"{root}/data/pilot_dates.json")
ck("recompute pilot HT",abs(b["weighted"]-p["weighted"])<1e-9)
ck("recompute weighted",abs(a["weighted"]-s["weighted"])<1e-9)
ck("recompute k",a["track_a_k"]==s["track_a_k"])
for n,ok in checks: print("PASS" if ok else "FAIL",n)
print(f"{sum(ok for _,ok in checks)}/{len(checks)}")
sys.exit(0 if all(ok for _,ok in checks) else 1)
