# Analytics, Data & Media — Submission Pack (Long Tail Hackathon)

**Track:** Long Tail: Analytics, Data & Media with Coingecko Data
**Listing:** https://superteam.fun/earn/listing/long-tail-analytics-data-and-media-with-coingecko-data/
**Deadline:** 15 Dec 2026 23:59 UTC (16 Dec 06:59 WIB) · Results: 22 Dec 2026
**Prizes:** 1st $3,000 / 2nd $2,000 / 3rd $1,250 USDC + 1-year CoinGecko API Lite plan; 4th/5th Analyst plan only.

> This is a **standalone project** — a different repo/product from the
> LongTail SOL Screener submitted in the AI Agents track. It asks a
> different question (how many pools survive 7 / 30 days, by venue) from a
> different CoinGecko endpoint (megafilter, not new_pools), with its own
> collector, dashboard, repo and video.

## Copy-paste fields

**Link to Your Submission (live app):**
https://longtail-launchpad-survival.vercel.app/

**Public GitHub repository:**
https://github.com/agungvg/longtail-launchpad-survival

**Project name:**
Launchpad Survival Study

**One-line pitch:**
Of 1,389 Solana pools created 7 days ago, only 7.2% are still alive — and survival depends heavily on the venue: PumpSwap 20.4%, Pump.fun 6.3%, Meteora DAMM V2 0%.

**Description (analytics-framed):**
Launchpad Survival Study is a static research dashboard that answers one
question from CoinGecko onchain data: of the Solana pools created 7 and 30
days ago, how many still have real liquidity today — and does it depend on
the launch venue? It samples unique pools via CoinGecko's megafilter
endpoint (day 7: three 6h age windows spread across the day, merged and
deduped by pool address, n=1,389; day 30: one 24h window, n=499) and
classifies each pool alive / weak / dead on its state today (alive =
reserve ≥ $1,000 AND ≥1 trade in 24h; weak = $100–$1,000 reserve, or no
24h trades; dead = reserve under $100). Headline: day-7 survival is 7.2%
(100 of 1,389), day-30 survival is 22.0% (110 of 499). By venue at day 7:
Pump.fun 6.3% (64 of 1,014), PumpSwap 20.4% (31 of 152), Meteora DAMM V2
0.0% (0 of 140), Raydium Launchlab 4.3%, Meteora DBC 4.8%. At day 30:
Pump.fun 21.6%, Meteora DAMM V2 3.4%, PumpSwap 30.1%, Raydium 46.7%, Orca
60.0%, Raydium (CLMM) 76.9% — but that last figure is large
established-token pools (median reserve $104.7M), not memecoin launches.
The dashboard shows the survival-by-venue table, the alive/weak/dead
funnel per cohort, the top survivors with GeckoTerminal links, and a
plain-language "What this means" section. The method, definitions and
caveats are rendered on the page itself — including the key one: day 7 and
day 30 are different launch days, not one survival curve, and the day-30
figure is likely biased upward because dead pools vanish from the index.
Every figure comes from the published `web/survival.json` snapshot; the
collector (`collect.py`, stdlib-only) re-runs the same query. No trading,
no wallet, no auto-buy — a tool for reading the market, not trading it.

**What role does CoinGecko API play:**
CoinGecko data is core: the whole study is one endpoint,
GET /onchain/pools/megafilter (Analyst plan) with networks=solana,
pool_created_hour_min/max age windows (168–192h for day 7, 720–744h for
day 30), sort=pool_created_at_desc, include=dex, 20 pools per page. No
per-pool calls — the megafilter response already carries reserve, 24h
volume, 24h transactions, creation time and DEX. Every number on the
dashboard is computed from that data and attributed wherever it is shown.

**How does your project use Solana:**
It analyses Solana onchain data: pools on Pump.fun, PumpSwap, Meteora,
Raydium, Orca and other Solana DEXes, discovered through CoinGecko's
Solana onchain endpoints. Read-only research over Solana pool data — no
wallet, no transaction.

**Team members' X handles:**
@Agv992

**Demo video (≤3 min, YouTube / Loom / X link):**
TODO — Lyso posts demo-video-survival.mp4 on X himself and pastes the tweet URL here. File: ~/workspace/hackenproof/long-tail/survival-study/demo-video-survival.mp4 (kept out of git; do NOT upload it anywhere without his say-so).

**Tweet Link (optional):**
Same X post as the demo video, once posted.

**Feedback on building with CoinGecko API (optional):**
Building with the CoinGecko API was smooth — the docs were clear, the
Analyst plan covered the 100 megafilter calls comfortably, and the
megafilter response already carried everything the study needed (reserve,
volume, transactions, creation time, DEX), so no per-pool calls were
necessary. One gotcha worth documenting: pool_created_at_asc is not a
valid sort (HTTP 400) even though pool_created_at_desc is — the docs list
the allowed sorts, and age-window slicing is the way to get the older end
of a window.

**Anything Else? (optional):**
—

**Confirmation checkbox:** tick "I confirm that I have reviewed the scope of this track..." at submit time.

## Checklist before submitting

- [ ] Live dashboard shows the real numbers (verify on https://longtail-launchpad-survival.vercel.app/ — day 7: 7.2%, day 30: 22.0%)
- [ ] demo-video-survival.mp4 recorded (≤3 min) and posted on X by Lyso; URL pasted above
- [ ] README has "How CoinGecko API is used" + "How Solana is used" + screenshots
- [ ] No secrets in repo (grep: no API key, no bot token; .env.example placeholders only)
- [ ] Lyso has logged in to Superteam with the right account before submitting
