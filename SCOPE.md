# Launchpad Survival Study — Scope Note

Built 2026-12-03 for the Long Tail hackathon, Analytics, Data & Media track.
Standalone project — separate repo/product from the LongTail SOL Screener (AI Agents entry).

## Question
Of the Solana pools created ~7 and ~30 days ago, how many still have real
liquidity today — and does it depend on the launch venue (DEX)?

## What the dashboard shows
1. **Survival rate by cohort** — % of pools still alive at day 7 and day 30.
2. **Survival by launch venue (DEX)** — pump.fun, Raydium, Meteora, Orca, …
   (whatever DEXes appear in the sample, with their sample sizes).
3. **The funnel** — how many pools were sampled, how many are dead / weak /
   alive, with the exact thresholds.
4. **A few example survivors** — top pools still alive, with GeckoTerminal links.
5. **Method + limits, stated on the page** — so a judge can reproduce it.

## Definitions (plain, on the page)
- **Cohort 7d:** pools created 168–192 hours before the snapshot.
  **Cohort 30d:** pools created 720–744 hours before the snapshot.
- **Alive:** reserve ≥ $1,000 AND at least 1 trade in the last 24h.
- **Weak:** reserve $100–$1,000, or reserve ≥ $1,000 but zero trades in 24h.
- **Dead:** reserve < $100.
- Sample: unique pools per cohort (deduped by pool address — the API's
  pagination returned the same pool on two pages in the first run, so only
  the first occurrence counts), taken from CoinGecko's megafilter sorted by
  creation time within the age windows. 7d uses three 6h windows spread
  across the day (168–174h, 180–186h, 186–192h), merged; 30d uses one 24h
  window (720–744h). The sample is time slices, not every pool ever
  created — sample sizes are shown next to every number. (pool_created_at_asc
  is NOT a valid sort — HTTP 400; slices are taken with separate windows.)

## Data source (CoinGecko only)
- `GET /onchain/pools/megafilter` (Analyst plan) with
  `networks=solana`, `pool_created_hour_min/max`, `sort=pool_created_at_desc`,
  `include=dex`. One call per page, 20 pools per page.
- No other API. No per-pool calls needed: the megafilter response already
  carries reserve, 24h volume, 24h transactions, creation time and DEX.

## What it cannot show
- **Not a 7/30-day survival curve** — it is two snapshots (day ~7, day ~30),
  not daily tracking of the same pools.
- **Day-30 survival can look higher than day-7.** The two cohorts are
  different launch days with different venue mixes, and pools that vanish
  from the index entirely never appear in the older sample — so the 30d
  figure is likely biased upward. Do NOT present the two cohorts as one
  survival curve over time.
- **No "liquidity at launch"** — the API gives current reserve, not a
  historical reserve series per pool. Survival is judged on the pool's
  state today, not on how much it has lost.
- **DEX ≠ launchpad, exactly.** `dex_id` is where the pool lives now.
  pump.fun pools are launchpad pools; Raydium/Meteora/Orca pools are the
  venues tokens migrate to. The page says "launch venue (DEX)" and explains
  this, it does not claim every Raydium pool was launched on Raydium.
- **Survivorship bias in the other direction:** pools that were removed
  from the index entirely would not appear at all. The study reports on
  pools the API still returns.

## Deliverables
- `collect.py` — stdlib-only collector, writes `data/cohorts.json` (raw
  sample) + `web/survival.json` (computed study). Re-runnable.
- `web/index.html` — static dashboard, dark theme, lime + purple, mobile
  responsive. No API key in the browser, no live CoinGecko calls.
- `README.md` + `.env.example` (placeholders only).
- Demo video ≤ 3 min (English voiceover), saved locally, not posted.
- `SUBMISSION.md` — paste-ready Analytics submission fields.
- New public repo `agungvg/longtail-launchpad-survival`, Vercel deploy
  (static, root `web`).

## Out of scope
- No trading, no wallet, no auto-buy, no price predictions.
- No 7-day daily curve, no holder analysis, no token security checks.
- No second submission of the screener; this is a different repo/product.
