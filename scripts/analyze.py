"""P110 analysis. Domain (eligible) ratio estimator, R2 fix.

R1 used sum_h (Nh/N) * phat_h(eligible), which weights strata by frame
share rather than by eligible-domain share and is wrong when eligibility
prevalence varies by stratum (27.2% main / 24.8% pilot). Correct estimator:
Horvitz-Thompson ratio R = Yhat/Dhat with Yhat=sum_h (Nh/nh) sum_i y_i,
Dhat=sum_h (Nh/nh) sum_i d_i (d=eligible indicator, y=Track A, 0 if
ineligible). Taylor-linearised stratified SRSWOR variance with FPC
(1-nh/Nh): Var(R)=Dhat^-2 sum_h Nh^2 (1-nh/Nh) s_zh^2/nh, z_i=y_i-R d_i.
Allocation was proportional, so R is close to unweighted k/n (26.8% main,
24.1% pilot) but not identical.
"""
import json, sys, math, collections, os
STRATA = [(1, 200), (201, 1500), (1501, 5000), (5001, 15000)]

def stratum(rank):
    for i, (a, b) in enumerate(STRATA):
        if a <= rank <= b:
            return i
    raise ValueError(rank)

def cluster(r):
    n = r["name"]
    if n.startswith("@"):
        return n.split("/")[0]
    m = r.get("maintainers") or []
    return m[0] if m else n

def wilson(k, n, z=1.96):
    if n == 0:
        return [0, 0]
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [(c - h) / d, (c + h) / d]

def ht_ratio(recs, yfun):
    Y = D = 0.0
    by = collections.defaultdict(list)
    for r in recs:
        by[stratum(r["rank"])].append(r)
    for i, (a, b) in enumerate(STRATA):
        Nh = b - a + 1; s = by.get(i, []); nh = len(s)
        if not nh:
            continue
        w = Nh / nh
        Y += w * sum(yfun(r) for r in s if r["bucket"] == "eligible")
        D += w * sum(1 for r in s if r["bucket"] == "eligible")
    R = Y / D if D else 0.0
    var = 0.0
    for i, (a, b) in enumerate(STRATA):
        Nh = b - a + 1; s = by.get(i, []); nh = len(s)
        if nh < 2:
            continue
        z = [(yfun(r) if r["bucket"] == "eligible" else 0) - R * (1 if r["bucket"] == "eligible" else 0) for r in s]
        mz = sum(z) / nh
        sz2 = sum((x - mz) ** 2 for x in z) / (nh - 1)
        var += Nh * Nh * (1 - nh / Nh) * sz2 / nh
    se = math.sqrt(var) / D if D else 0.0
    return R, se, Y, D

def analyze(path, dates_path=None):
    recs = [json.loads(l) for l in open(path)]
    elig = [r for r in recs if r["bucket"] == "eligible"]
    buckets = collections.Counter(r["bucket"] for r in recs)
    k = sum(r["track_a"] for r in elig); n = len(elig)
    R, se, Y, D = ht_ratio(recs, lambda r: 1 if r["track_a"] else 0)
    clusters = collections.defaultdict(list)
    for r in elig:
        clusters[cluster(r)].append(r)
    loo_ht, loo_uw = [], []
    for c in clusters:
        rest = [r for r in recs if not (r["bucket"] == "eligible" and cluster(r) == c)]
        loo_ht.append(ht_ratio(rest, lambda r: 1 if r["track_a"] else 0)[0])
        e = [r for r in elig if cluster(r) != c]
        loo_uw.append(sum(r["track_a"] for r in e) / len(e))
    unknown = buckets.get("fetch_parse", 0) + buckets.get("oversize", 0)
    out = {"n_raw": len(recs), "buckets": dict(buckets), "eligible": n, "track_a_k": k,
           "unweighted": k / n if n else 0, "wilson": wilson(k, n),
           "estimator": "HT domain ratio, Taylor-linearised stratified SRSWOR variance, FPC 1-nh/Nh",
           "weighted": R, "weighted_se": se,
           "weighted_ci": [R - 1.96 * se, R + 1.96 * se],
           "ht_eligible_total": D, "ht_track_a_total": Y,
           "pos_clusters": len({cluster(r) for r in elig if r["track_a"]}),
           "clusters": len(clusters),
           "loo_estimator": "HT domain ratio recomputed excluding each publisher/scope cluster in turn (all clusters)",
           "loo_min": min(loo_ht), "loo_max": max(loo_ht),
           "loo_unweighted_min": min(loo_uw), "loo_unweighted_max": max(loo_uw),
           "manski_sampled_scale": [k / len(recs), (k + unknown) / len(recs)],
           "manski_eligible_scale": [k / (n + unknown), (k + unknown) / (n + unknown)],
           "manski_unknown": unknown,
           "fetch_oversize_rate": unknown / len(recs) if recs else 0}
    out["manski"] = out["manski_eligible_scale"]
    for key in ["a1", "a2", "a3", "a4"]:
        kk = sum(bool(r.get(key)) for r in elig)
        rk, sek, _, _ = ht_ratio(recs, lambda r, key=key: 1 if r.get(key) else 0)
        out[key] = {"k": kk, "rate": kk / n if n else 0, "ht_rate": rk,
                    "ht_ci": [rk - 1.96 * sek, rk + 1.96 * sek]}
    def sens(name, yfun):
        kk = sum(yfun(r) for r in elig)
        rk, sek, _, _ = ht_ratio(recs, yfun)
        out[name] = {"k": kk, "unweighted": kk / n if n else 0, "ht_rate": rk,
                     "ht_ci": [rk - 1.96 * sek, rk + 1.96 * sek]}
    sens("root_only", lambda r: 1 if r.get("track_a_root_only") else 0)
    sens("ex_a4", lambda r: 1 if (r.get("a1") or r.get("a2") or r.get("a3")) else 0)
    sens("ex_a3", lambda r: 1 if (r.get("a1") or r.get("a2") or r.get("a4")) else 0)
    def a3_subpath_only(r):
        f = (r.get("audit") or {}).get("findings") or {}
        return bool(f.get("A3")) and not (f.get("A1") or f.get("A2") or f.get("A4")) \
            and all(x.get("entry") != "." for x in f["A3"])
    out["a3_subpath_only_k"] = sum(1 for r in elig if a3_subpath_only(r))
    sens("ex_a3_subpath_only", lambda r: 1 if (r["track_a"] and not a3_subpath_only(r)) else 0)
    top_elig = max(clusters, key=lambda c: len(clusters[c]))
    pos_counts = collections.Counter(cluster(r) for r in elig if r["track_a"])
    top_pos = max(pos_counts, key=lambda c: pos_counts[c])
    for name, c in [("ex_top_eligible_cluster", top_elig), ("ex_top_positive_cluster", top_pos)]:
        rest = [r for r in recs if not (r["bucket"] == "eligible" and cluster(r) == c)]
        e = [r for r in elig if cluster(r) != c]
        rk, sek, _, _ = ht_ratio(rest, lambda r: 1 if r["track_a"] else 0)
        out[name] = {"cluster": c, "cluster_eligible": len(clusters[c]),
                     "cluster_k": sum(r["track_a"] for r in clusters[c]),
                     "k": sum(r["track_a"] for r in e), "n": len(e),
                     "unweighted": sum(r["track_a"] for r in e) / len(e),
                     "ht_rate": rk, "ht_ci": [rk - 1.96 * sek, rk + 1.96 * sek]}
    out["root_only_k"] = out["root_only"]["k"]
    out["ex_a4_k"] = out["ex_a4"]["k"]; out["ex_a3_k"] = out["ex_a3"]["k"]
    out["strata"] = []
    for i, (a, b) in enumerate(STRATA):
        s = [r for r in recs if stratum(r["rank"]) == i]
        e = [r for r in s if r["bucket"] == "eligible"]
        out["strata"].append({"range": [a, b], "Nh": b - a + 1, "nh": len(s),
                              "eligible": len(e), "k": sum(r["track_a"] for r in e),
                              "rate": sum(r["track_a"] for r in e) / len(e) if e else None})
    if dates_path and os.path.exists(dates_path):
        dates = json.load(open(dates_path))
        missing = [r["name"] for r in elig if not dates.get(r["name"])]
        recent = [r for r in elig if (dates.get(r["name"]) or "") >= "2025-01-01"]
        out["recent_subset"] = {"n": len(recent), "k": sum(r["track_a"] for r in recent),
                                "rate": sum(r["track_a"] for r in recent) / len(recent) if recent else None,
                                "eligible": n, "dated": n - len(missing),
                                "missing_timestamp": len(missing), "missing_names": missing}
    return out

if __name__ == "__main__":
    print(json.dumps(analyze(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None), indent=2))
