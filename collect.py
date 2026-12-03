#!/usr/bin/env python3
"""Launchpad Survival Study — data collector.

Retrospective study: sample Solana pools created ~7 and ~30 days ago via
CoinGecko's megafilter, then judge each pool's state TODAY:
  alive: reserve >= $1,000 AND >= 1 trade in the last 24h
  weak:  reserve $100-$1,000, or reserve >= $1,000 but zero 24h trades
  dead:  reserve < $100

No per-pool calls: the megafilter response already carries reserve, 24h
volume, 24h transactions, creation time and DEX.

Usage:
  python3 collect.py [--cohorts 7d,30d] [--pages 25] [--out data/cohorts.json]
  python3 collect.py --from-cache   # recompute web/survival.json from data/cohorts.json

The CoinGecko key lives in the registered connection custom.coingecko and
reaches requests only as a surrogate (see the helper); it is never in this
file, in args, or in logs.
"""
import argparse
import json
import os
import statistics
import sys
import time
import urllib.error

sys.path.insert(0, os.path.expanduser("~/workspace/custom-connectors/custom.coingecko/bin"))
from coingecko import call  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE_SIZE = 20

COHORTS = {
    "7d": {"min_age_h": 168, "max_age_h": 192, "label": "Day 7"},
    "30d": {"min_age_h": 720, "max_age_h": 744, "label": "Day 30"},
}

ALIVE_RESERVE = 1000.0
DEAD_RESERVE = 100.0


def classify(pool):
    """Return alive / weak / dead for one pool's attributes."""
    reserve = float(pool.get("reserve_in_usd") or 0)
    txns = pool.get("transactions") or {}
    h24 = txns.get("h24") or {}
    trades = int(h24.get("buys") or 0) + int(h24.get("sells") or 0)
    if reserve < DEAD_RESERVE:
        return "dead"
    if reserve >= ALIVE_RESERVE and trades > 0:
        return "alive"
    return "weak"


def fetch_cohort(key, min_age_h, max_age_h, max_pages, sleep_s=0.4, sort="pool_created_at_desc"):
    """Fetch up to max_pages of the megafilter for one age window.

    Dedupes by pool address: the API's pagination can return the same pool
    on two pages (observed 2026-12-03: 190 dup addresses in 500 rows for
    the 7d cohort), so only the first occurrence is kept.
    NOTE: only pool_created_at_desc is a valid sort for age windows
    (pool_created_at_asc -> HTTP 400); different slices of a day are
    sampled with separate age windows instead.
    """
    cfg = COHORTS[key]
    pools = []
    seen = set()
    dex_names = {}
    for page in range(1, max_pages + 1):
        params = {
            "networks": "solana",
            "page": page,
            "pool_created_hour_min": min_age_h,
            "pool_created_hour_max": max_age_h,
            "sort": sort,
            "include": "dex",
        }
        for attempt in range(4):
            try:
                payload = call("/onchain/pools/megafilter", params)
                break
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 3:
                    wait = 10 * (attempt + 1)
                    print(f"  429 on page {page}, waiting {wait}s", flush=True)
                    time.sleep(wait)
                    continue
                raise
        for item in payload.get("included") or []:
            if item.get("type") == "dex":
                dex_names[item["id"]] = (item.get("attributes") or {}).get("name") or item["id"]
        batch = payload.get("data") or []
        for item in batch:
            if item.get("id") in seen:
                continue
            seen.add(item.get("id"))
            rel = ((item.get("relationships") or {}).get("dex") or {}).get("data") or {}
            dex_id = rel.get("id") or "unknown"
            pools.append({
                "address": item.get("id"),
                "dex": dex_id,
                "dex_name": dex_names.get(dex_id, dex_id),
                "name": (item.get("attributes") or {}).get("name"),
                "pool_created_at": (item.get("attributes") or {}).get("pool_created_at"),
                "reserve_in_usd": (item.get("attributes") or {}).get("reserve_in_usd"),
                "fdv_usd": (item.get("attributes") or {}).get("fdv_usd"),
                "volume_usd_h24": ((item.get("attributes") or {}).get("volume_usd") or {}).get("h24"),
                "txns_h24": ((item.get("attributes") or {}).get("transactions") or {}).get("h24"),
                "price_change_h24": ((item.get("attributes") or {}).get("price_change_percentage") or {}).get("h24"),
            })
        print(f"  {key} page {page}: {len(batch)} pools ({len(pools)} unique)", flush=True)
        if len(batch) < PAGE_SIZE:
            break
        time.sleep(sleep_s)
    return {"cohort": key, "age_hours": [min_age_h, max_age_h],
            "label": cfg["label"], "n": len(pools), "sort": sort, "pools": pools}


def summarize(cohort):
    pools = cohort["pools"]
    for p in pools:
        p["status"] = classify({
            "reserve_in_usd": p["reserve_in_usd"],
            "transactions": {"h24": p["txns_h24"]},
        })
    by_dex = {}
    for p in pools:
        d = by_dex.setdefault(p["dex"], {"dex": p["dex"], "dex_name": p["dex_name"],
                                         "n": 0, "alive": 0, "weak": 0, "dead": 0,
                                         "reserves": [], "volumes": []})
        d["n"] += 1
        d[p["status"]] += 1
        d["reserves"].append(float(p["reserve_in_usd"] or 0))
        d["volumes"].append(float(p["volume_usd_h24"] or 0))
    dex_rows = []
    for d in sorted(by_dex.values(), key=lambda r: -r["n"]):
        dex_rows.append({
            "dex": d["dex"], "dex_name": d["dex_name"], "n": d["n"],
            "alive": d["alive"], "weak": d["weak"], "dead": d["dead"],
            "survival_pct": round(100.0 * d["alive"] / d["n"], 1) if d["n"] else 0,
            "median_reserve": round(statistics.median(d["reserves"]), 2),
            "median_volume_h24": round(statistics.median(d["volumes"]), 2),
        })
    alive = [p for p in pools if p["status"] == "alive"]
    counts = {s: sum(1 for p in pools if p["status"] == s) for s in ("alive", "weak", "dead")}
    return {
        "cohort": cohort["cohort"], "label": cohort["label"],
        "age_hours": cohort["age_hours"], "n": len(pools),
        "counts": counts,
        "survival_pct": round(100.0 * counts["alive"] / len(pools), 1) if pools else 0,
        "median_reserve": round(statistics.median([float(p["reserve_in_usd"] or 0) for p in pools]), 2) if pools else 0,
        "median_volume_h24": round(statistics.median([float(p["volume_usd_h24"] or 0) for p in pools]), 2) if pools else 0,
        "by_dex": dex_rows,
        "top_survivors": [
            {"name": p["name"], "dex_name": p["dex_name"], "address": p["address"],
             "reserve_in_usd": round(float(p["reserve_in_usd"] or 0), 2),
             "volume_usd_h24": round(float(p["volume_usd_h24"] or 0), 2),
             "pool_created_at": p["pool_created_at"]}
            for p in sorted(alive, key=lambda p: -float(p["reserve_in_usd"] or 0))[:8]
        ],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cohorts", default="7d,30d")
    ap.add_argument("--pages", type=int, default=25)
    ap.add_argument("--from-cache", action="store_true")
    args = ap.parse_args()

    data_path = os.path.join(HERE, "data", "cohorts.json")
    if args.from_cache:
        with open(data_path) as f:
            raw = json.load(f)
    else:
        raw = {"generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "method": ("megafilter networks=solana, sort=pool_created_at_desc, "
                          "age windows 168-192h (7d) and 720-744h (30d), up to "
                          f"{args.pages} pages x 20 pools per cohort"),
               "cohorts": []}
        # 7d gets three 6h age windows spread across the day so the sample
        # is not one narrow burst of launches; 30d is one 24h window.
        # Windows are merged by pool address.
        windows = {"7d": [(168, 174), (180, 186), (186, 192)],
                   "30d": [(720, 744)]}
        for key in [c.strip() for c in args.cohorts.split(",") if c.strip()]:
            merged = None
            for (lo, hi) in windows[key]:
                print(f"Fetching cohort {key} age {lo}-{hi}h ...", flush=True)
                part = fetch_cohort(key, lo, hi, args.pages)
                if merged is None:
                    merged = part
                    merged["age_hours"] = [COHORTS[key]["min_age_h"], COHORTS[key]["max_age_h"]]
                else:
                    have = {p["address"] for p in merged["pools"]}
                    merged["pools"].extend(p for p in part["pools"] if p["address"] not in have)
                    merged["n"] = len(merged["pools"])
            raw["cohorts"].append(merged)
        os.makedirs(os.path.dirname(data_path), exist_ok=True)
        with open(data_path, "w") as f:
            json.dump(raw, f, indent=1)
        print(f"Wrote {data_path}", flush=True)

    study = {"generated_at_utc": raw.get("generated_at_utc"),
             "method": raw.get("method"),
             "definitions": {
                 "alive": "reserve >= $1,000 AND >= 1 trade in the last 24h",
                 "weak": "reserve $100-$1,000, or reserve >= $1,000 but zero 24h trades",
                 "dead": "reserve < $100",
                 "sample": "unique pools from megafilter pages sorted by creation time inside the age windows (7d: three 6h windows spread across the day, merged; 30d: one 24h window) — time slices, not every pool ever created",
             },
             "caveats": [
                 "Day-7 and day-30 are different launch days (26 Nov vs 3 Nov), with different venue mixes — do NOT read them as one survival curve over time.",
                 "Day-30 survival is higher than day-7 (see numbers). That is not 'pools get safer with age': the two days differ, and pools that vanish from the index entirely never appear in the older sample, so the 30d figure is likely biased upward.",
                 "DEX is where the pool lives now, not necessarily where the token launched (e.g. a token can launch on pump.fun and its pool can live on Raydium). Shown as 'launch venue (DEX)'.",
                 "The 30d top-survivor list is dominated by large established-token pools (stablecoins etc.) whose pools happen to have been created 30 days ago — they are not memecoin launches.",
                 "Two snapshots, not daily tracking: a pool's fate between launch and the snapshot is not observed.",
             ],
             "cohorts": [summarize(c) for c in raw["cohorts"]]}
    out_path = os.path.join(HERE, "web", "survival.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(study, f, indent=1)
    print(f"Wrote {out_path}", flush=True)
    for c in study["cohorts"]:
        print(f"{c['label']}: n={c['n']} alive={c['counts']['alive']} "
              f"weak={c['counts']['weak']} dead={c['counts']['dead']} "
              f"survival={c['survival_pct']}%", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
