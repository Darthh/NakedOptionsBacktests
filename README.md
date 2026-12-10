<p align="center">
  <img src="docs/assets/dashboard-verdict.png" alt="NakedOptionsBacktests dashboard: verdict tab with the top 5 naked 0DTE strategies, their yearly results, the equity curve against the +180R bar and the 2019-2023 hold-out" width="900">
</p>

<h1 align="center">NakedOptionsBacktests</h1>

<p align="center"><strong>Can a single same-day QQQ option, bought or sold naked, earn +180R from January 2024 to November 2026, with every year positive?</strong><br>27 strategies in two rounds. Three clear +180R with every year positive: N27, N25 and N21. All five of the top 5 clear +180R in total, and all five are positive on 2019–2023, five years no test or search saw before they were picked. Most of their profit came from puts, on a few fast days, by April 2025, and none keeps +180R with options priced 10% dearer.</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-22c3ab" alt="MIT license"></a>
  <img src="https://img.shields.io/badge/Python-%3E%3D3.10-333333" alt="Python 3.10 or newer">
  <img src="https://img.shields.io/badge/options-modelled%2C_checked_on_real_OPRA_quotes-22c3ab" alt="Option prices modelled, checked on real OPRA quotes">
  <img src="https://img.shields.io/badge/bar-%2B180R%2C_every_year_positive-333333" alt="Bar: +180R, every year 2024 to 2026 positive">
  <img src="https://img.shields.io/badge/status-research_only-dca94c" alt="Research only">
</p>

[OptionsBacktests](https://github.com/Darthh/OptionsBacktests) traded [NasdaqBacktests](https://github.com/Darthh/NasdaqBacktests)’ rules as same-day (0DTE) QQQ **debit spreads**. This repository trades them, and new signals, as **naked 0DTE options**: a call or put bought on its own, with no short leg to cap the gain, or an option sold with nothing to cap the loss. It ran in two rounds:
- **Round 1, written first.** 20 strategies, with their rules, strikes and exits, went into [`strategies.py`](strategies.py) before the first one ran. One run on 2024 each: under the **kill line** a strategy was killed and never run on 2025–2026. None was changed after. None reached OptionsBacktests’ goal of +160R with every year positive.
- **The kill line is +100R in 2024.** Round 1 ran with +25R, where 8 of its 20 survived; the line was raised to +100R in round 2, and only N04 of round 1 clears it. Their earlier 2025–2026 results are in the [first README](https://github.com/Darthh/NakedOptionsBacktests/blob/fd9ba64/README.md).
- **Round 2, a search.** [`search.py`](search.py) tried **77 variants** of 10 signal families and their combinations and logged every one in [`results/search.jsonl`](results/search.jsonl). The bar rose twice along the way. The first 63 variants looked for **+140R**. The last 14 modified near misses after it became +140R with each of 2024, 2025 and 2026 positive. It then rose to **+180R with every year positive**; a variant already in the log cleared that, so no new one was run. Seven were kept as N21–N27. They were picked on the same window they are scored on, so 2025–2026 are not out of sample for them. Their out-of-sample test is **2019–2023**, run once after they were fixed ([`holdout.py`](holdout.py)).

**1R** for a **bought** option is the premium paid, costs included: the most a trade can lose. For a **sold** option it is the loss at the option stop, (stop − 1) × credit plus both sides’ costs; a jump through the stop can lose more. Every strategy in the top 5 buys.

**Status: research.** QQQ option prices are **modelled** with OptionsBacktests’ calibration (9,544 real OPRA 0DTE quotes), and checked here against single calls bought at real OPRA asks ([the option model](#the-option-model)). The results describe one model on one dataset, and round 2’s come out of a search. They are not a forecast, a trading recommendation or financial advice.

## Contents

- [The verdict](#the-verdict)
- [The hold-out: 2019–2023](#the-hold-out-20192023)
- [All 27 strategies](#all-27-strategies)
- [Round 2: the search](#round-2-the-search)
- [The top 5, exactly](#the-top-5-exactly)
- [How a backtest runs](#how-a-backtest-runs)
- [The option model](#the-option-model)
- [Fills, costs and measurement](#fills-costs-and-measurement)
- [The verification suite](#the-verification-suite)
- [Results in detail](#results-in-detail)
- [What moved the results](#what-moved-the-results)
- [Dashboard and API](#dashboard-and-api)
- [Data](#data)
- [Repository map](#repository-map)
- [Getting started](#getting-started)
- [Commands](#commands)
- [Troubleshooting](#troubleshooting)
- [Limitations](#limitations)
- [Sources](#sources)
- [Contributing and license](#contributing-and-license)

## The verdict

**Three strategies clear +180R with every year positive: N27 (+219.6R), N25 (+195.5R) and N21 (+186.6R).** N27 pairs a z-score of the move since the open with a trend-filtered 15-minute opening range. N25 is NasdaqBacktests’ five-condition entry paired with noise-area breakouts. N21 is a Keltner-channel breakout. N04 and N24 also clear +180R in total, but lost money in 2026.

| Strategy | 2024 (kill test) | 2025 | 2026 to 30 Nov | **Jan 2024 – Nov 2026** | PF | Max DD | Win rate | Open at once | Hold-out 2019–2023 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **N27** Z-score momentum plus a trend-filtered 15-minute opening range | +119.2R | +63.8R | +36.5R | **+219.6R** | 1.34 | 52.2R | 28% | up to 2 | +411.4R |
| **N25** NasdaqBacktests’ five conditions plus noise-area breakouts | +120.6R | +46.2R | +28.7R | **+195.5R** | 1.55 | 42.8R | 28% | up to 2 | +210.2R |
| **N21** Keltner channel breakouts, out at the EMA | +125.6R | +60.4R | +0.5R | **+186.6R** | 1.47 | 31.4R | 27% | 1 | +186.3R |
| N04 Two playbooks (OptionsBacktests S30), a quarter move out | +168.9R | +57.0R | −25.4R | +200.4R | 1.32 | 58.1R | 34% | up to 2 | +422.4R |
| N24 NasdaqBacktests’ five conditions plus an EMA cross | +142.7R | +65.0R | −8.6R | +199.1R | 1.28 | 44.5R | 24% | up to 2 | +147.7R |

**How to read it:**
- **The ranking puts the bar first.** Strategies over +180R with every year positive come first, by net R, then the rest by net R. Six of 27 pass the +100R kill line; the sixth, N23 (+144.7R), ranks below the five.
- **Only N04 was written before it ran.** N21–N27 came out of 77 searched variants on this same window, so their 2024–2026 totals are in sample. The hold-out column is their out-of-sample result.
- **N21 clears "every year positive" by a hair:** +0.5R in 2026.
- **"Open at once"** is the most options held at the same moment. N27, N25, N04 and N24 run two playbooks side by side, so they can have 2R at risk, and part of their totals comes from that. N21 is the only one-position strategy over +180R.

**What holds and what doesn’t:**

| Strategy | Net R | Coin flips at or above | Coin-flip median | Bootstrap R/trade 2024–26 | Same, 2025–26 only | Deflated Sharpe (97 trials) | Options 10% dearer | $0.02 half spread + $0.65 fees | Without the best 20 trades |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **N27** | +219.6R | 1 of 200 | +115.9R | +0.047 to +0.298 | −0.023 to +0.280 | 0.0% | +94.2R | +180.4R | +16.6R |
| **N25** | +195.5R | 0 of 200 | +76.1R | +0.048 to +0.380 | −0.056 to +0.337 | 0.0% | +127.3R | +164.8R | +7.8R |
| **N21** | +186.6R | 1 of 200 | +94.7R | +0.052 to +0.325 | −0.041 to +0.247 | 0.0% | +114.3R | +146.6R | −54.1R |
| **N04** | +200.4R | 24 of 200 | +146.2R | +0.025 to +0.331 | −0.111 to +0.206 | 0.0% | +66.6R | +171.5R | +2.6R |
| **N24** | +199.1R | 0 of 200 | +52.5R | +0.020 to +0.208 | −0.045 to +0.151 | 0.0% | +97.7R | +138.3R | −17.3R |

- **The direction call beats chance, but buying options at those moments paid either way.** On the same entries with a coin choosing call or put, N25 and N24 beat all 200 runs, N27 and N21 199. The coin flips themselves earn a median of +52R (N24) to +146R (N04), and +116R for N27: a quarter to three quarters of each total comes from buying 0DTE options when these rules fire, whichever way.
- **The option price decides the bar.** With every option 10% dearer, closer to where 2024’s real one-day options sat, N27 keeps +94.2R, N25 +127.3R and N21 +114.3R: none clears +180R, or even +140R. 20% dearer, N27 loses 5.7R.
- **Costs matter less, except in a fast market.** $0.02 half spreads and $0.65 fees cost 29R to 61R; N27 still makes +180.4R. $0.05 half spreads leave N24 +3.1R.
- **A thin right tail carries them.** Without its 20 best trades, N27 makes +16.6R, N25 +7.8R and N21 −54.1R.
- **2025–2026 alone are not distinguishable from zero, and the deflated Sharpe is 0.0%.** The bootstrap interval for 2025–2026 spans zero for all five. Counting all 97 strategies and variants tried, none of the five beats what the luckiest of 97 tries would show; 95% would be convincing.

<p align="center">
  <img src="docs/assets/equity-curve.png" alt="Cumulative R from January 2024 to 30 November 2026 for the top 5 naked 0DTE strategies, with the +100R kill line and the +180R bar" width="900">
</p>

**The money was made by April 2025.** Every curve climbs through 2024 and the April 2025 sell-off, then goes roughly flat. From 1 May 2025 to 30 November 2026, 19 months:

| Since 1 May 2025 | N27 | N25 | N21 | N04 | N24 |
| --- | --- | --- | --- | --- | --- |
| Net R | +27.5R | +8.7R | +8.8R | −37.1R | −26.4R |

The hold-out shows the same pattern. These strategies earn in fast, trending markets, as in 2022, 2024 and April 2025, and roughly tread water between them.

**Five strategies, close to one bet.** Their daily results correlate at 0.59 to 0.84, and the 10 best days of the five together are 78% of their combined profit. Most of it is made on **puts** on fast down days: N27’s puts made +236.7R and its calls −17.1R; N21’s puts +190.8R and its calls −4.2R. Puts are the part of the option model the real OPRA quotes here cannot check ([What moved the results](#what-moved-the-results)).

## The hold-out: 2019–2023

The same rules, strikes, exits and option model on 1,241 sessions from January 2019 to December 2023. No test or search looked at them before the top 5 were fixed.

<p align="center">
  <img src="docs/assets/holdout.png" alt="Net R by year 2019 to 2023 for the top 5, sessions no test or search saw before the picks were fixed" width="900">
</p>

| Strategy | 2019 | 2020 | 2021 | 2022 | 2023 | **2019–2023** | PF | Max DD | Options |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **N27** | −46.8R | +47.1R | +11.1R | +236.2R | +163.8R | **+411.4R** | 1.36 | 64.0R | 2,287 |
| **N25** | −22.1R | +50.6R | +4.0R | +79.4R | +98.3R | **+210.2R** | 1.30 | 42.9R | 1,830 |
| **N21** | −51.8R | +6.7R | +33.6R | +85.2R | +112.7R | **+186.3R** | 1.25 | 87.2R | 1,865 |
| N04 | −1.5R | +76.9R | +19.2R | +197.7R | +130.0R | +422.4R | 1.39 | 48.2R | 2,004 |
| N24 | −66.3R | +45.0R | −31.8R | +111.3R | +89.6R | +147.7R | 1.11 | 85.8R | 3,272 |

- **All five end positive on five unseen years, but none is positive in every one.** All five lost money in 2019, a calm rising year. N26, in the top 5 under the +140R bar (and killed by the +100R line, with +94.5R in 2024), made +272.9R and was positive every year (2019 by +0.9R).
- **2022 and 2023 carry it.** The 2022 bear market and 2023’s rally give each strategy most of its hold-out total: 400R of N27’s 411R.
- **The hold-out drawdowns are deeper.** N21 and N24 drew down 86–87R and N27 64R, against 31R, 45R and 52R in 2024–2026.
- **One caveat is shared with the main test.** The model’s price level was fitted on 2025–2026 quotes and reaches earlier years only through VXN. A year whose 0DTE options sat dearer or cheaper against VXN is mispriced by that much, and 0DTE QQQ options did not trade every day before late 2022.
- **Close relatives’ hold-out had been seen before N25 and N27 were chosen.** N25 modifies N24; N27 pairs the z-score of N23 and N26 with N22’s opening range. All three were picked on 2024–2026 alone, N27 as the variant with the highest total among those over +180R every year that share no playbook with N21 or N25. Still, their hold-out is not entirely blind: their relatives’ results were known.

## All 27 strategies

<p align="center">
  <img src="docs/assets/scoreboard.png" alt="All 27 naked 0DTE strategies: 2024 net R against the +100R kill line, with the January 2024 to November 2026 total for the survivors and the +180R bar" width="900">
</p>

| Strategy | Round | Trade | 2024 (kill test) | 2025 | 2026 | Jan 2024 – Nov 2026 | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| N01 First half hour, at the money | 1 | bought | +52.2R | | | | killed |
| N02 First half hour, half a move out, closed at 15:30 | 1 | bought | +87.8R | | | | killed |
| N03 Stop-and-reverse (OptionsBacktests S29), a quarter move out | 1 | bought | +86.4R | | | | killed |
| **N04** Two playbooks (OptionsBacktests S30), a quarter move out | 1 | bought | +168.9R | +57.0R | −25.4R | **+200.4R** | over +180R |
| N05 Noise-area breakouts with a band exit | 1 | bought | +42.2R | | | | killed |
| N06 NasdaqBacktests’ five-condition entry with its ATR stop and trail | 1 | bought | +44.3R | | | | killed |
| N07 Opening-range breakout at 09:35 | 1 | bought | +28.7R | | | | killed |
| N08 Into-the-close momentum, held to expiry | 1 | bought | −6.4R | | | | killed |
| N09 Gap and go | 1 | bought | +12.1R | | | | killed |
| N10 Held trend, bought for the afternoon | 1 | bought | +0.3R | | | | killed |
| N11 Volatility-expansion breakout | 1 | bought | +6.2R | | | | killed |
| N12 Lottery ticket: first half hour, one move out, held to expiry | 1 | bought | +58.0R | | | | killed |
| N13 First half hour with a double-or-half bracket | 1 | bought | +23.5R | | | | killed |
| N14 Long straddle on fast mornings | 1 | bought pair | −1.6R | | | | killed |
| N15 Sell the other side of the first half hour | 1 | sold | −2.0R | | | | killed |
| N16 Sell against the stop-and-reverse direction | 1 | sold | −10.3R | | | | killed |
| N17 Short strangle every day at 10:00 (benchmark) | 1 | sold pair | −18.0R | | | | killed |
| N18 Calm-day short strangle | 1 | sold pair | +3.4R | | | | killed |
| N19 Afternoon short straddle on range days | 1 | sold pair | −25.5R | | | | killed |
| N20 Last-hour short strangle | 1 | sold pair | −8.1R | | | | killed |
| **N21** Keltner channel breakouts, out at the EMA | 2 | bought | +125.6R | +60.4R | +0.5R | **+186.6R** | over +180R, every year positive |
| N22 15-minute opening-range breakouts, stop at the midpoint | 2 | bought | +72.0R | | | | killed |
| N23 Standardised-move momentum, every 15 minutes | 2 | bought | +100.3R | +47.9R | −3.5R | +144.7R | survived |
| **N24** NasdaqBacktests’ five conditions plus an EMA cross | 2 | bought | +142.7R | +65.0R | −8.6R | **+199.1R** | over +180R |
| **N25** NasdaqBacktests’ five conditions plus noise-area breakouts | 2 | bought | +120.6R | +46.2R | +28.7R | **+195.5R** | over +180R, every year positive |
| N26 Standardised-move momentum, threshold 0.65 | 2 | bought | +94.5R | | | | killed |
| **N27** Z-score momentum plus a trend-filtered 15-minute opening range | 2 | bought | +119.2R | +63.8R | +36.5R | **+219.6R** | over +180R, every year positive |

Every row is under the +100R kill line; killed strategies are not run on 2025–2026. Under round 1’s +25R line, N01–N03, N05–N07 and N12 survived (best: N03, +95.1R; worst: N12, −106.2R), and N22 (+150.0R) and N26 (+142.2R, every year positive) were kept under round 2’s earlier +140R bars. Every strategy’s idea, source and exact rules are in [`strategies.py`](strategies.py) and on the dashboard’s All 27 tab.

## Round 2: the search

Round 1’s survivors topped out at N04’s +200.4R, with a losing 2026. Round 2 kept the engine, the option model and the costs, and searched new signals and rules on the full window. Each variant was run once and logged under its tag, whether it went anywhere or not.

| Family | Variants | Best total | Over +180R with every year positive | Kept as |
| --- | --- | --- | --- | --- |
| Z-score of the move since the open | 22 | +144.7R (Z12) | — | N23 (Z12), N26 (Z21), inside N27 |
| Opening range and initial balance | 15 | +164.1R (OR15d) | — | N22 (OR15w), inside N27 |
| Keltner channel | 4 | +221.6R (KC1, window bug) | KC1 (bug), KC1w | **N21** (KC1w) |
| NasdaqBacktests’ five conditions | 7 | +85.1R (FC6) | — | inside N24, N25 |
| EMA cross | 5 | +124.0R (EC1w) | — | inside N24 |
| Supertrend | 6 | +117.8R (ST3) | — | — |
| Two-playbook portfolios | 9 | +219.6R (ZP4) | FP3, FP5, ZP1, ZP3, ZP4 | N24 (FP2), **N25** (FP3), **N27** (ZP4) |
| Session efficiency ratio break | 2 | +72.0R (ER1) | — | — |
| Prior-day high/low break | 3 | +46.9R (PD1) | — | — |
| N04’s reversal, re-shaped | 2 | +105.9R (REV15) | — | — |
| Last half hour (Gao et al.) | 2 | −56.8R (LH1) | — | — |

- **Seven were kept as the bar rose.** N21–N24 were the best of four families over +140R. N25 and N26 modified near misses to stay positive every year. When the bar rose to +180R with every year positive, the Keltner rows (KC1’s bug, and KC1w, already N21) and five portfolios cleared it. FP3 was already N25; ZP1 and FP5 share a playbook with N04 or N25. Of ZP3 and ZP4, ZP4 had the higher total and became N27.
- **KC1’s +221.6R was a bug.** Four new families did not apply the 10:00–15:00 entry window, so KC1 also entered from 09:35 and after 15:00. Fixed, the same rule is KC1w, +186.6R, now N21. The buggy rows stay in the log; they count as trials.
- **The deflated Sharpe counts all of it:** 97 trials (round 1’s 20 plus 77 searched variants).

## The top 5, exactly

All five share NasdaqBacktests’ definitions:
- completed 5-minute candles, overnight history in the indicators;
- entries at the open of the minute after the signal candle closes, from 10:00, the last signal at or before 15:00;
- full NYSE sessions only.

All five **buy** the option: a call for a long signal, a put for a short one, **0.25 expected moves out of the money**, sold at **15:30** at the latest. None has a stop on the option: the premium is the stop.

| Part | Rule |
| --- | --- |
| Noise band | `m` = mean of \|close at this clock time ÷ 09:30 open − 1\| over the last N sessions that have that clock time (N = 14 unless stated). Upper = max(O, P) × (1 + k·m), lower = min(O, P) × (1 − k·m), with O the 09:30 open, P the previous 16:00 close and k the band width (1 unless stated). NasdaqBacktests’ boundary. |
| Five conditions | NasdaqBacktests’ entry: close beyond the noise band; close beyond the highest high (lowest low) of the prior 8 candles; close above (below) EMA16; EMA16 above (below) its value 3 candles earlier; ER20 = \|close − close 20 bars ago\| ÷ sum of the 20 absolute close-to-close changes, above a threshold (0.40 in NasdaqBacktests). |
| Strike | Expected move = spot × at-the-money vol × √(variance left to 16:00). Strikes rounded to $1. |
| Costs | $0.01 half bid/ask plus $0.40 commission and fees per contract, on each side ($0.014 per option per side). |

| Strategy | Signals | Out | Positions |
| --- | --- | --- | --- |
| **N27** | Playbook A: every 15 minutes, z = ln(close ÷ 09:30 open) ÷ (VXN × √(variance time since 09:30)), the move measured against what the options price in; long above 0.7, short below −0.7. Playbook B: the 09:30–09:45 range; from 10:00, a 5-minute close above its high (long) or below its low (short), only in the direction of the prior close against its 20-session mean; re-armed inside the range. | A: z back through 0 at a 15-minute mark; the next signal can open at once. B: QQQ crossing the range’s midpoint. Else 15:30. | up to 2 |
| **N25** | Playbook A: the five conditions with **ER20 above 0.20**, on any 5-minute candle; re-armed after a close back inside the band. Playbook B: at each half-hour mark from 10:00 to 14:30, a close outside the noise band; re-armed inside it. | A: a 5-minute close back through EMA16. B: a half-hour close back inside the band. Else 15:30. | up to 2 |
| **N21** | A 5-minute close above EMA20 + 2 × ATR14 (long) or below EMA20 − 2 × ATR14 (short), ATR the simple average of true range; re-armed after a close back inside the channel. | A 5-minute close back through EMA20, or 15:30. | one |
| **N04** | Playbook A: at 10:00, the first half hour’s direction, reversed on band breaks checked every 15 minutes from 10:30 to 15:00 on a 10-session band × 1.25. Playbook B: the first half-hour close outside the 20-session band from 10:30 to 15:00, held. | A: a reversal. Else 15:30. | up to 2 |
| **N24** | Playbook A: the five conditions with ER20 above 0.30; re-armed inside the band. Playbook B: EMA9 crossing EMA21 on 5-minute candles, at 10:00 the side they are on. | A: a close back through EMA16. B: the next cross reverses it. Else 15:30. | up to 2 |

**Against NasdaqBacktests’ table.** N25 and N24 keep its five conditions on completed 5-minute candles with the overnight history. They change four things: a looser ER20 (0.20 or 0.30 instead of 0.40), the exit (a close back through EMA16 instead of a 2 × ATR14 stop and 3.5 × ATR14 trail), entries from 10:00 instead of 09:40, and options sold at 15:30 instead of 15:55. Its rules unchanged, buying at-the-money options, are N06: +71.4R.

## How a backtest runs

```mermaid
flowchart TB
    DATA["Nasdaq-QQQ-Options-Data<br/>rebuild.py"] -->|"qqq_m1.pkl · daily.csv · OPRA grid"| OB["../OptionsBacktests/data<br/>(or QQQ_DATA)"]
    OB --> PREP["engine.prepare()<br/>M5 candles · sessions · realised variance"]
    CLK["data/vol_profile.json<br/>the variance clock"] --> PREP
    PREP --> ENG["engine.run(strategy)<br/>signals · strike · option value each minute"]
    SRCH["search.py<br/>77 variants → results/search.jsonl"] -->|"picks N21–N27"| STR
    ENG --> SRCH
    STR["strategies.py<br/>27 strategies, in the order kept"] --> RUN["run.py<br/>kill rule · 2024 · then to Nov 2026"]
    ENG --> RUN
    RUN --> RES["results/results.json<br/>all 27 · the top 5"]
    RES --> VER["verify.py<br/>stress · coin flips · bootstrap · DSR"]
    RES --> HOLD["holdout.py<br/>2019–2023, once"]
    OB -->|"OPRA 0DTE call asks"| RC["realcheck.py<br/>calls at real asks vs the model"]
    VER --> REP["report.py"]
    HOLD --> REP
    RC --> REP
    REP --> DASH["results/dashboard.json"]
    REP --> PNG["docs/assets/*.png"]
    DASH --> APP["app.py<br/>127.0.0.1:8767"]
    ENG -->|"/api/day"| APP
    APP --> UI["ui/ dashboard<br/>Chart.js · FearGreedFlow dark"]
```

1. **Prepare once.** `prepare()` builds M5 candles labelled by their close time, the full NYSE sessions, a sessions × slots matrix of closes, each session’s 09:30 open and previous close, and the variance each session has realised since 09:30 at every minute.
2. **Vectorise the signals.** A strategy turns the M5 series into boolean long and short matrices of shape *sessions × slots*, with optional exit and stop matrices.
3. **Walk each session.** One position at a time (or one per playbook). At a signal the engine picks the strike, prices the option, and values it at every minute’s open, high, low and close until the exit.
4. **Measure.** Each trade records its strike, premium, exit value, R and exit reason, and its minute-by-minute mark-to-market, so drawdown includes open losses. For two-playbook strategies the marks of overlapping options add up.

## The option model

No free source has intraday QQQ option quotes for 2019–2026, so the engine prices every option. The model is OptionsBacktests’, unchanged; its calibration is documented there ([the option model](https://github.com/Darthh/OptionsBacktests#the-option-model)).

| Piece | What it is |
| --- | --- |
| Volatility level | The previous session’s VXN close × 0.791 at 10:00, falling to 0.633 at 14:00 (flat outside 10:00–14:45), fitted to OPRA at-the-money asks |
| Same-day factor | × 1.096 · q^0.343, with q = variance QQQ realised since 09:30 ÷ what VXN expected by then |
| The clock | A session holds 55.2% of a close-to-close day’s variance, 17.8% of it by 10:00 |
| Smile | Leg vol ÷ at-the-money vol = 1 + c · min(\|z\| − z₀, cap)²: puts c = 0.192 from the money, calls c = 0.159 past one move, capped at 1.40 and 2.20 moves |
| Sticky strike | The smile is centred on spot^0.75 × open^0.25 |

**The real-money check for single options.** [`realcheck.py`](realcheck.py) checks what this repository trades: **single 0DTE calls bought at real OPRA asks** (plus the $0.40 fee) at every grid hour from 10:00 to 14:45 on 94 sessions, November 2025 to June 2026, held to the 16:00 expiry, against the engine’s R for the same strike at the same minute.

<p align="center">
  <img src="docs/assets/real-check.png" alt="R per call held to expiry: real OPRA asks against the model, at the money and 0.25, 0.5 and 1 expected moves out" width="900">
</p>

| Strike | Calls | Real R / model R, all hours | At 10:00 only | Model price ÷ real ask |
| --- | --- | --- | --- | --- |
| At the money | 564 | +0.067 / +0.080 | +0.018 / +0.031 | 1.03 |
| 0.25 moves out (all of the top 5) | 564 | +0.106 / +0.108 | −0.011 / −0.024 | 1.06 |
| 0.5 moves out | 564 | +0.146 / +0.150 | +0.016 / −0.067 | 1.12 |
| 1 move out | 555 | +0.213 / +0.268 | −0.233 / −0.303 | 1.26 |

- **At the top 5’s strike, the model’s R is within 0.002R a trade of the real R.** Up to half a move out it is within 0.015R; one move out it is kinder by 0.055R.
- **The model is not cheap.** It prices calls at or above the real ask (median 1.03× at the money, 1.26× one move out), so the buyers here are not profiting from options the model underprices in this window.
- **What the free data cannot check:** puts (the grid has calls only); exits before expiry, which is how every top-5 trade ends; and the price level before November 2025. End-of-day one-day options sat at 0.82 × VXN in 2024 and 0.76 in 2026, so the volatility × 1.1 stress is the fair test for 2024.

## Fills, costs and measurement

| Item | Model |
| --- | --- |
| Entry | Model mid at the open of the minute after the signal candle, plus $0.01 half bid/ask and $0.40 per contract. |
| Mark | Model value at every minute’s close, with that minute’s volatility, same-day factor and sticky-strike smile. |
| Option stops and targets | Checked on the option’s value at the minute’s high and low (its worst and best price). They fill at the level, or at the minute’s open if it gapped past. |
| Exit | Model value at the exit minute less the same costs. A bought option not worth its closing costs is left to expire; held to 16:00, it settles at intrinsic value. |
| R, bought | (proceeds − premium) ÷ premium, costs included: never below −1R, no cap above. |
| R, sold | (credit − buy-back) ÷ 1R, with 1R = (stop − 1) × credit + both sides’ costs. The worst sold trade lost 1.02R. |
| Drawdown | Peak to trough of equity marked at every minute close, open options included; overlapping options add up. |

## The verification suite

[`verify.py`](verify.py) runs these on the top 5 and writes [`results/verify.json`](results/verify.json); [`holdout.py`](holdout.py) writes [`results/holdout.json`](results/holdout.json):

| Test | What it asks |
| --- | --- |
| Hold-out | 2019–2023, run once after the top 5 were fixed. |
| Costs | $0.02 half spreads with $0.65 fees; $0.05 half spreads (a fast market); a $0.005 / $0.10 low-cost broker. |
| Volatility level | Every option priced at 0.9×, 1.1× and 1.2× the calibrated volatility. |
| Opening volatility | 09:35 volatility 20% above the 10:00 level (real quotes start at 10:00); the top 5 enter at 10:00 or later, so this changes nothing. |
| Smile and wings | Flat smile, 1.5× the smile, the one-day put wing (c = 0.06), a flat call wing. |
| Strike | One step (0.25 expected moves) nearer and further. |
| Exit time | 15:00 and 15:55 against the base 15:30. |
| Coin flips | 200 runs with a random direction at the same entries. |
| Weekly bootstrap | 10,000 resamples of weeks; 95% range of R per trade, for 2024–2026 and for 2025–2026 alone. |
| Deflated Sharpe | Bailey & López de Prado, at 97 trials (every strategy and variant tried) and 200. |

## Results in detail

### By year

<p align="center">
  <img src="docs/assets/yearly.png" alt="Net R by year 2024, 2025 and 2026 for the top 5" width="900">
</p>

Each strategy earns most in 2024, a third to just over half of that in 2025, and between −25R and +37R in 2026.

### Under stress

<p align="center">
  <img src="docs/assets/stress.png" alt="Net R under every stress test for the top 5: green over +180R, teal positive, red a loss" width="900">
</p>

| Stress, Jan 2024 – Nov 2026 net R | N27 | N25 | N21 | N04 | N24 |
| --- | --- | --- | --- | --- | --- |
| Base (calibrated model) | **+219.6R** | **+195.5R** | **+186.6R** | +200.4R | +199.1R |
| $0.02 half spread and $0.65 fees | **+180.4R** | +164.8R | +146.6R | +171.5R | +138.3R |
| $0.05 half spread and $0.65 fees (a fast market) | +94.0R | +96.0R | +58.2R | +107.2R | +3.1R |
| Low-cost broker ($0.005, $0.10) | **+245.7R** | **+215.7R** | **+213.3R** | +219.9R | +239.6R |
| Volatility × 0.9 | **+368.6R** | **+282.0R** | **+268.5R** | **+362.7R** | **+321.3R** |
| Volatility × 1.1 | +94.2R | +127.3R | +114.3R | +66.6R | +97.7R |
| Volatility × 1.2 | −5.7R | +72.2R | +58.1R | −47.2R | +12.7R |
| Opening volatility 20% dearer | **+219.6R** | **+195.5R** | **+186.6R** | +200.4R | +199.2R |
| Flat smile | **+233.7R** | **+205.1R** | **+193.6R** | +244.1R | +184.4R |
| 1.5 × the smile | **+219.1R** | **+196.0R** | **+188.0R** | +187.6R | +210.7R |
| One-day put wing (c = 0.06) | **+229.6R** | **+202.6R** | **+191.5R** | +229.4R | +189.7R |
| Flat call wing | **+215.9R** | **+191.6R** | +183.8R | +197.4R | +195.8R |
| Strike 0.25 nearer | **+206.7R** | +172.1R | +133.3R | +198.2R | +168.8R |
| Strike 0.25 further | **+206.8R** | **+200.7R** | +192.6R | +174.0R | +219.6R |
| Exit 15:00 | +174.5R | +151.9R | +165.0R | +152.2R | +168.0R |
| Exit 15:55 | +142.4R | +163.2R | +146.6R | +124.9R | +128.1R |

Bold marks a run that still clears +180R with every year positive.
- **N27 holds up best.** It keeps the bar under every cost, smile, wing and strike test except the $0.05 fast-market spread, and loses it with dearer volatility or an exit at 15:00 (+174.5R) or 15:55 (+142.4R).
- **N25 and N21 have less room.** $0.02 half spreads, a strike nearer the money or another exit time put them under +180R. N21’s 2026 was +0.5R, so almost any extra drag turns it negative.
- **Only volatility × 0.9 puts all five over the bar**, N27 at +368.6R and N04 at +362.7R. That is the direction the model would have to be wrong in; the real 2024 prices point the other way.

### Luck tests

<p align="center">
  <img src="docs/assets/random-direction.png" alt="Histograms of 200 coin-flip runs for each of the top 5 with each strategy's result marked" width="900">
</p>

On the same entries, the direction call adds +104R to N27 (+219.6R against a +115.9R coin-flip median), +119R to N25, +92R to N21, +54R to N04 and +147R to N24. N25 and N24 beat all 200 coin-flip runs, N27 and N21 199, and N04 176.

## What moved the results

1. **Puts did the work, and puts are the unchecked part of the model.** N27’s calls lost 17.1R and its puts made +236.7R; N21’s calls lost 4.2R and its puts made +190.8R. N25, N04 and N24 made 2.6 to 6.4 times as much on puts as on calls. The real-money check covers calls only; put prices come from the calibrated put wing through put-call parity. If 0DTE puts on fast down days cost more than the model says, the totals fall.
2. **The same few days pay for all five.** Their daily results correlate at 0.59 to 0.84. Each strategy’s 5 best days are 44% (N27) to 62% of its total, and the 10 best days of the five together are 78% of their combined profit. 9 April 2025, the tariff-pause rally, gave N25 +50.0R. 4 April 2024 gave N21 +43.0R on one 445 put, bought at $0.19 and worth $9.20 at 15:30.
3. **Cutting a loser at the average, not at a stop.** N21, N25 and N24 sell on the first 5-minute close back through their moving average. Those exits lose 173R, 185R and 421R in many small pieces; the options held to 15:30 earn 360R, 381R and 620R. NasdaqBacktests’ own 2 × ATR stop and 3.5 × ATR trail, on the same entry, made +71.4R (N06).
4. **A quarter move out and out by 15:30, again.** Round 1 found both, and every new family agreed: Z6, half a move out, made +104.8R against Z2’s +114.4R; Z7, held to 15:55, made +76.4R.
5. **"Every year positive" was a narrow pass.** Checked every 15 minutes, the z-score’s threshold traded the total against 2026: 0.6 made +144.7R (N23) with a −3.5R 2026; 0.65 made +142.2R (N26) with +1.5R; 0.7 made +136.2R with +1.3R; 0.75 made +131.5R with +6.1R.
6. **Filters mostly cost R.** Allowing longs only above the 20-session mean and shorts only below it cut Supertrend from +106.8R to +8.3R and the z-score from +119.8R to +81.1R. Trading the z-score only when VXN sat above its 60-session median kept it positive every year (+21.9R in 2026) but cut the total to +107.8R.
7. **+180R took two playbooks, except for the Keltner channel.** N21 is the only one-position strategy over +180R. N27’s z-score playbook made +136.2R and its opening range +83.4R; holding up to two options at once adds R by adding risk, and the totals are roughly the sum of their parts.
8. **The one filter that helped.** Taking the 15-minute opening range only in the direction of the daily trend cut it from +150.0R to +90.7R but turned 2026 from −6.5R to +36.6R, which is what lets N27 stay positive every year.
9. **Selling naked 0DTE premium did not pay** (round 1). All six sellers were killed in 2024, from +3.4R down to −25.5R; priced 10% dearer, the best would still have made +14.9R.

## Dashboard and API

```sh
python app.py
```

Opens `http://127.0.0.1:8767`. The server binds to localhost only, and answers only requests addressed to `127.0.0.1` or `localhost` on its own port from its own pages (other Hosts or Origins get 403, which blocks DNS rebinding and cross-site requests).

<p align="center">
  <img src="docs/assets/dashboard-trades.png" alt="Dashboard trades tab: QQQ five-minute candles for one session with the noise band, EMA16, the strategy's strikes, entries and exits" width="900">
</p>

| Tab | What it shows |
| --- | --- |
| Verdict | Headline metrics for the selected strategy, the bottom line, the top 5 side by side, the equity curve against the bar and kill line, results by period, net R by year, and the 2019–2023 hold-out. |
| All 27 | Every strategy’s 2024 result against the kill line, its total if it survived, its round, trade type and source; then every variant round 2 searched, best first. |
| Robustness | The real-money check, then every stress test with a bar against +180R, by family. |
| Luck tests | Coin-flip histogram, weekly bootstrap (2024–2026 and 2025–2026 alone), deflated Sharpe, how the strategy trades, and the distribution of R per option. |
| Trades | Every option, filterable by year, type, result and playbook. Click one to draw that session’s QQQ candles with EMA16, the noise band, the strike, entry and exit. Deep link: `#trades=2024-12-18`. |
| Rules and data | The selected strategy’s exact rules, the protocol and the data sources. |

The **strategy picker** switches every tab. Add `?s=N21` to the URL to open on a strategy. The session chart always draws the noise band and EMA16; N21’s Keltner channel, N27’s z-score and opening range are not drawn.

<p align="center">
  <img src="docs/assets/dashboard-all.png" alt="Dashboard All 27 tab: every strategy's 2024 result against the kill line and its total if it survived" width="900">
</p>

| Endpoint | Behaviour |
| --- | --- |
| `GET /dashboard.json` | Everything the UI shows, written by `report.py`. |
| `GET /api/day?key=N21&date=YYYY-MM-DD` | QQQ M5 candles, EMA16, noise band, VXN and the strategy’s options for one full session. |

Without downloaded market data, the dashboard shows the committed results; `/api/day` returns 503 with instructions.

## Data

| Input | Source | Coverage |
| --- | --- | --- |
| QQQ minute bars | NAS100 bid bars from NasdaqBacktests (HistData, gaps filled from Dukascopy), scaled to QQQ by the previous session’s NAS100/QQQ close ratio | 2 Jan 2019 – 13 Nov 2026 |
| | Real QQQ 1-minute bars from Yahoo Finance | 13 Nov – 8 Dec 2026 |
| VXN and QQQ daily closes | Yahoo Finance | Dec 2018 – Dec 2026 |
| OPRA 0DTE call asks (calibration and real-money check) | [aymanokoji/0DTE_QQQ_OPTIONS](https://github.com/aymanokoji/0DTE_QQQ_OPTIONS), built from Databento OPRA | 96 sessions, Nov 2025 – Jun 2026 |

All of it is built by OptionsBacktests’ `fetch_data.py` and published month by month in [Nasdaq-QQQ-Options-Data](https://github.com/Darthh/Nasdaq-QQQ-Options-Data). The engine reads `../OptionsBacktests/data/` (or the folder in `QQQ_DATA`); only the variance clock, `data/vol_profile.json`, is committed here.

**Untraded sessions:** 10 sessions in the 2024–2026 test span are short in both minute feeds and are not traded (7 Mar, 12 Aug and 26 Aug 2024; 1 Jul, 27 Aug and 26 Sep 2025; 24 Mar, 28 May, 5 Jun and 8 Jun 2026); 714 are tradable. In the hold-out, 7 are short (25 Jan 2019; 9, 12, 16 and 18 Mar 2020; 2 Jun and 7 Aug 2023), and the data starts on 2 Jan 2019, leaving 1,241 tradable sessions. They are listed in [`data/sources.json`](data/sources.json). Four of the March 2020 crash’s biggest days are among them.

## Repository map

```text
NakedOptionsBacktests/
├── engine.py            option model, single-option and pair pricing, the trade loop, portfolios, statistics
├── strategies.py        all 27 strategies, in the order kept, with the idea, source and exact rules of each
├── search.py            round 2: every searched variant, by batch -> results/search.jsonl
├── run.py               the kill-rule protocol and the ranking -> results/results.json
├── verify.py            stress and luck tests for the top 5 -> results/verify.json
├── holdout.py           the top 5 on 2019-2023, once -> results/holdout.json
├── realcheck.py         single calls at real OPRA asks vs the model -> results/realcheck.json
├── report.py            dashboard data and README charts -> results/dashboard.json, docs/assets/
├── app.py               the local dashboard server and its API
├── test_engine.py       self-checks: parity, intrinsic value, no strike arbitrage, R bounds, stops, new signals
├── ui/                  index.html, app.js, style.css (FearGreedFlow dark), Chart.js, Inter
├── data/                vol_profile.json and sources.json; the bars are read from OptionsBacktests' data folder
├── results/             results.json, search.jsonl, verify.json, holdout.json, realcheck.json, dashboard.json
└── docs/assets/         charts and dashboard screenshots used here
```

## Getting started

### Requirements

- Python **3.10 or newer**.
- `numpy`, `pandas`, `scipy`, `pandas_market_calendars` and `matplotlib` (see [`requirements.txt`](requirements.txt)).
- A modern browser. No Node.js, build step or API keys.

### Look at the results

```sh
git clone https://github.com/Darthh/NakedOptionsBacktests.git
cd NakedOptionsBacktests
python -m pip install -r requirements.txt
python app.py
```

The dashboard opens with the committed results. Run `python app.py --no-browser` to start it without a browser, or `python app.py --port 9000` for a fixed port. Session charts need the data from the next step.

### Reproduce everything

Clone [Nasdaq-QQQ-Options-Data](https://github.com/Darthh/Nasdaq-QQQ-Options-Data) next to this repository and rebuild the files OptionsBacktests reads (it writes them to `../OptionsBacktests/data/`; it needs `pyarrow`):

```sh
git clone https://github.com/Darthh/Nasdaq-QQQ-Options-Data.git ../Nasdaq-QQQ-Options-Data
python ../Nasdaq-QQQ-Options-Data/rebuild.py
python test_engine.py     # self-checks
python run.py             # the kill-rule protocol for all 27 strategies (seconds)
python verify.py          # stress and luck tests for the top 5 (about 25 minutes)
python holdout.py         # the top 5 on 2019-2023
python realcheck.py       # single calls at real OPRA asks vs the model
python report.py          # dashboard data and README charts
python app.py
```

Set `QQQ_DATA` to use another folder holding `qqq_m1.pkl`, `daily.csv` and `raw/opra-0dte/`.

To try a new strategy, append it to `STRATEGIES` in [`strategies.py`](strategies.py), with its idea, source and exact rules, before running it. To search variants, add a batch to [`search.py`](search.py) so each one is logged. Leave the others in place: together they are the trial count.

## Commands

| Command | Purpose / effect |
| --- | --- |
| `python app.py [--port PORT] [--no-browser]` | Start the dashboard on localhost. By default, try ports 8767 through 8786. |
| `python run.py [N21 N25 ...]` | Run the protocol for all strategies, or only the named ones; write every row and the top 5 to `results/results.json`. |
| `python search.py <batch> [...]` | Run round 2’s named batches and append each new variant to `results/search.jsonl`; `--count` prints how many have been tried. |
| `python verify.py [N21 ...]` | Stress and luck tests (the top 5 by default); entries in `results/verify.json` are replaced by key. |
| `python holdout.py` | The top 5 on January 2019 – December 2023. |
| `python realcheck.py` | Single calls at real OPRA asks against the model. |
| `python report.py` | Rebuild `results/dashboard.json` and the charts in `docs/assets/`. |
| `python test_engine.py` | Put-call parity, intrinsic value, no strike arbitrage, bought options never below −1R, stops fill at their level or worse, one position at a time, and round 2’s signals stay inside their window. |

## Troubleshooting

| Symptom | Check / next step |
| --- | --- |
| `... qqq_m1.pkl not found` | Run Nasdaq-QQQ-Options-Data’s `rebuild.py`, or set `QQQ_DATA` to a folder holding the files. |
| Session chart says “No market data yet” | The dashboard is showing committed results; see [Reproduce everything](#reproduce-everything). |
| `realcheck.py` cannot find the grid | It reads `raw/opra-0dte/0dte_real_opra_v6_grid.csv` in the data folder; `rebuild.py` writes it. |
| `... is not a full NYSE session in the data` | The date is a weekend, holiday or early close, or falls outside the data. |
| `key must be one of the top 5 strategies` | `/api/day` only serves the strategies in `results.json`’s top 5. |
| `403 forbidden` from the dashboard | Open it at `127.0.0.1` or `localhost` on the port it printed; other hostnames are refused. |
| `a sold option needs stop > 1` | A sold option’s stop defines its 1R; give it one. |

## Limitations

- **Round 2 is a search.** Its seven strategies were picked from 77 variants on the window they are scored on, as the bar and the kill line rose. The hold-out is the honest test of them, and even it is not fully blind for N25 and N27 (see [the hold-out](#the-hold-out-20192023)).
- **Modelled options.** The intraday calibration covers 96 sessions from November 2025 to June 2026, calls only, from 10:00. Puts, earlier years’ price level and exits before expiry are extrapolated. The volatility stress shows how much the totals depend on that level.
- **Puts carry the totals and are not checked.** The real-money check holds calls only; put prices come from the calibrated put wing through put-call parity.
- **One bet, not five.** The top 5 win and lose on the same days (daily correlation 0.59–0.87), so running them together is not diversification.
- **A flat stretch.** From May 2025 to November 2026 the three strategies that meet the bar made +8.7R to +27.5R each.
- **Fills at model mid ± costs.** Real fills on a fast trend day can be worse than a $0.01 half spread; the $0.05 stress is the check.
- **Equity from a CFD.** Minute bars are NAS100 CFD bid prices scaled to QQQ until 13 November 2026.
- **R is per option.** N25, N04 and N24 can have 2R open at once; position sizing and margin are not modelled.

## Sources

- C. Zarattini, A. Aziz & A. Barbon (2024), *Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)*, SSRN 4824172. The noise area.
- L. Gao, Y. Han, S. Z. Li & G. Zhou (2018), *Market intraday momentum*, Journal of Financial Economics 129(2). The first half hour’s direction, and the last-half-hour test.
- G. Baltussen, Z. Da, S. Lammers & M. Martens (2021), *Hedging demand and market intraday momentum*, Journal of Financial Economics 142(1).
- C. Zarattini & A. Aziz (2023), *Can Day Trading Really Be Profitable?*, SSRN working paper. The opening-range breakout.
- T. Crabel (1990), *Day Trading with Short Term Price Patterns and Opening Range Breakout*. The opening range.
- C. W. Keltner (1960), *How to Make Money in Commodities*. The channel N21 uses, in its later ATR form.
- P. J. Kaufman (1995), *Smarter Trading*. The efficiency ratio.
- D. Bailey & M. López de Prado (2014), *The Deflated Sharpe Ratio*, Journal of Portfolio Management 40(5).
- NasdaqBacktests: [github.com/Darthh/NasdaqBacktests](https://github.com/Darthh/NasdaqBacktests). OptionsBacktests: [github.com/Darthh/OptionsBacktests](https://github.com/Darthh/OptionsBacktests).

## Contributing and license

Issues and pull requests are welcome. Add a strategy by appending it to `strategies.py` with its reasoning before its first run, log searched variants through `search.py`, and keep the kill rule (+100R in 2024). MIT, see [LICENSE](LICENSE). Research only; not financial advice.
