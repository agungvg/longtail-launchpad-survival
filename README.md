# Launchpad Survival Study

Of the Solana pools created 7 and 30 days ago, how many still have real
liquidity today — and does it depend on the launch venue (DEX)?

A static dashboard built on CoinGecko onchain data, for the Long Tail
hackathon (CoinGecko API × Superteam), **Analytics, Data & Media** track.
Standalone project — separate repo/product from the LongTail SOL Screener
(AI Agents entry).

**Live demo:** https://longtail-launchpad-survival.vercel.app/
**Demo video:** `demo-video-survival.mp4` (in the workdir, kept out of git —
Lyso posts it on X himself; see `SUBMISSION.md`).

## The question

New Solana pools appear by the thousands every day. Most of them are gone
within a week. This study samples pools created ~7 and ~30 days ago and
judges each pool's state **today**: alive, weak, or dead — then breaks
survival down by the DEX the pool lives on.

## Snapshot results

<!-- RESULTS: filled from web/survival.json at build time; every figure below comes from that file. -->

**Day 7 — n=1,389 unique pools, survival 7.2% (100 alive / 934 weak / 355 dead).**
Median reserve $1,565.70.
**Day 30 — n=499 unique pools, survival 22.0% (110 alive / 222 weak / 167 dead).**
Median reserve $1,513.20.

Snapshot: 2026-12-03T15:00:25Z. Day-7 launches are from 26 Nov 2026;
day-30 launches from 3 Nov 2026.

Day-30 survival looks higher than day-7 — do **not** read that as pools
getting safer with age. The two cohorts are different launch days with
different venue mixes, and pools that vanish from the index entirely never
appear in the older sample, so the 30d figure is likely biased upward.
See the caveats on the dashboard.

By venue (day 7, venues with n≥10): Pump.fun n=1,014, survival 6.3%;
PumpSwap n=152, survival 20.4%; Meteora DAMM V2 n=140, survival 0.0%;
Raydium Launchlab n=23, survival 4.3%; Meteora DBC n=21, survival 4.8%.
By venue (day 30, venues with n≥10): Pump.fun n=162, survival 21.6%;
Meteora DAMM V2 n=145, survival 3.4%; PumpSwap n=113, survival 30.1%;
Raydium n=15, survival 46.7%; Orca n=15, survival 60.0%;
Raydium (CLMM) n=13, survival 76.9% — but its median reserve is
$104.7M: those are large established-token pools, not memecoin launches.

## Definitions

- **Alive:** reserve ≥ $1,000 AND at least 1 trade in the last 24h.
- **Weak:** reserve $100–$1,000, or reserve ≥ $1,000 but zero trades in 24h.
- **Dead:** reserve < $100.
- **Cohort 7d:** pools created 168–192 hours before the snapshot.
  **Cohort 30d:** pools created 720–744 hours before the snapshot.
- **Sample:** unique pools per cohort (deduped by pool address — the API's
  pagination can return the same pool on two pages, so only the first
  occurrence counts), taken from CoinGecko's megafilter sorted by creation
  time within the age windows. 7d uses three 6h windows spread across the
  day (168–174h, 180–186h, 186–192h), merged; 30d uses one 24h window
  (720–744h). The sample is time slices, not every pool ever created —
  sample sizes are shown next to every number.

## Caveats (also rendered prominently on the dashboard)

- Day-7 and day-30 are different launch days, with different venue mixes —
  do NOT read them as one survival curve over time.
- Day-30 survival is higher than day-7. That is not "pools get safer with
  age": the two days differ, and pools that vanish from the index entirely
  never appear in the older sample, so the 30d figure is likely biased upward.
- DEX is where the pool lives now, not necessarily where the token launched
  (e.g. a token can launch on pump.fun and its pool can live on Raydium).
  Shown as "launch venue (DEX)".
- The 30d top-survivor list is dominated by large established-token pools
  (stablecoins etc.) whose pools happen to have been created 30 days ago —
  they are not memecoin launches.
- Two snapshots, not daily tracking: a pool's fate between launch and the
  snapshot is not observed.

## How CoinGecko API is used

All data comes from one endpoint:

```
GET /onchain/pools/megafilter
  networks=solana
  pool_created_hour_min / pool_created_hour_max   (168–192 for 7d, 720–744 for 30d)
  sort=pool_created_at_desc  (7d also fetches pool_created_at_asc and merges)
  include=dex
  page=1..25  (20 pools per page)
```

No other API, no per-pool calls: the megafilter response already carries
reserve, 24h volume, 24h transactions, creation time and DEX. The collector
needs a CoinGecko Pro API key (Analyst plan); the dashboard itself never
calls CoinGecko from the browser and contains no API key — it reads the
precomputed `web/survival.json` snapshot.

## How Solana is used

The study analyses Solana onchain pool data: pools on Pump.fun, PumpSwap,
Meteora, Raydium, Orca and other Solana DEXes, discovered through
CoinGecko's Solana onchain endpoints. Read-only research over Solana pool
data — no wallet, no transaction, no trading.

## Setup

```bash
# 1. Copy the env template and add your CoinGecko Pro API key (never commit .env)
cp .env.example .env

# 2. Collect fresh data (writes data/cohorts.json + web/survival.json)
python3 collect.py

# 3. View the dashboard
python3 -m http.server --directory web 8000
# open http://localhost:8000/
```

Recompute the study from cached raw data without new API calls:

```bash
python3 collect.py --from-cache
```

`collect.py` is stdlib-only Python 3 (the CoinGecko key reaches requests
only as a surrogate through the registered `custom.coingecko` connection
helper; the key is never in the file, in args, or in logs).

## Deploy

Static site, root directory `web`:

```bash
cd web && vercel --prod
```

Refresh = re-run `collect.py` (it rewrites `web/survival.json`) + redeploy.

## Screenshots

- `docs/screenshots/desktop-hero.png` — hero + stat cards
- `docs/screenshots/desktop-venue.png` — survival by venue (day 7)
- `docs/screenshots/desktop-venue-day30.png` — survival by venue (day 30)
- `docs/screenshots/desktop-funnel-survivors.png` — funnel + top survivors
- `docs/screenshots/desktop-caveats.png` — method, definitions & caveats
- `docs/screenshots/mobile.png` — mobile layout

## Attribution

Data: [CoinGecko](https://www.coingecko.com/) Onchain API. Pool links go to
[GeckoTerminal](https://www.geckoterminal.com/solana).

## What it is not

No trading, no wallet, no auto-buy, no price predictions. No 7-day daily
curve, no holder analysis, no token security checks. A survival count is
not a recommendation to buy — not financial advice.
