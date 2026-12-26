import sys,os
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","src"))
from nodenextexportsaudit.core import audit_package
def test_dual_shared_dts_a2():
    pkg={"type":"commonjs","exports":{".":{"types":"./index.d.ts","import":"./index.mjs","require":"./index.cjs"}}}
    r=audit_package(pkg,{"package.json","index.d.ts","index.mjs","index.cjs"})
    assert r["findings"]["A2"] and r["track_a"]
def test_shadowed_types_a1():
    pkg={"exports":{".":{"import":"./dist/index.mjs","types":"./types/index.d.mts","default":"./dist/index.cjs"}}}
    r=audit_package(pkg,{"package.json","types/index.d.mts","dist/index.mjs","dist/index.cjs"})
    assert r["findings"]["A1"]
def test_clean_dual():
    pkg={"exports":{".":{"import":{"types":"./index.d.mts","default":"./index.mjs"},"require":{"types":"./index.d.cts","default":"./index.cjs"}}}}
    assert not audit_package(pkg,{"package.json","index.d.mts","index.d.cts","index.mjs","index.cjs"})["track_a"]
def test_dangling_a4_custom_condition_ignored():
    pkg={"exports":{".":{"types":"./index.d.ts","import":"./index.mjs","@custom/source":"./src/index.ts"}}}
    r=audit_package(pkg,{"package.json","index.d.ts"})
    assert [x["target"] for x in r["findings"]["A4"]]==["./index.mjs"]
def test_subpath_no_types_a3():
    pkg={"type":"module","exports":{".":{"types":"./index.d.ts","default":"./index.js"},"./sub":"./sub.js"}}
    r=audit_package(pkg,{"package.json","index.d.ts","index.js","sub.js"})
    assert r["findings"]["A3"]
def test_null_not_a4():
    pkg={"exports":{".":{"types":"./index.d.ts","default":"./index.js"},"./internal":None}}
    assert not audit_package(pkg,{"package.json","index.d.ts","index.js"})["track_a"]
def test_nested_type_format():
    pkg={"type":"commonjs","exports":{".":{"types":"./dist/esm/index.d.ts","import":"./dist/esm/index.js"}}}
    r=audit_package(pkg,{"package.json","dist/esm/index.d.ts","dist/esm/index.js","dist/esm/package.json"},{"":"commonjs","dist/esm":"module"})
    assert not r["track_a"]
