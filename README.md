<p align="center">
  <img src="docs/assets/dashboard-verdict.png" alt="NakedOptionsBacktests dashboard: verdict tab with the top 5 naked 0DTE strategies by R per option slot, their yearly results, the equity curve against the +160R goal and the 2020-2023 hold-out" width="900">
</p>

<h1 align="center">NakedOptionsBacktests</h1>

<p align="center"><strong>How much can one same-day QQQ option slot earn from January 2024 to November 2026 without a losing year?</strong><br>140 strategies in seven rounds. Round 7 lowered the bars by 20%, to +92R a slot in 2024 and +160R a slot in all, and kills any strategy that loses money in 2024, 2025 or 2026. Fifteen clear that: eight from earlier rounds and seven of 15 new ones. 25 that passed 2024 died on a losing 2026, among them five of round 6’s seven over +200R a slot. The top 5 are one-option Keltner breakouts on EMA30, and all five are positive in every year of the 2020–2023 hold-out. The best, N139, buys only puts: +224.4R a slot, the smallest drawdown and the only one that keeps the goal with options priced 10% dearer, on the one part of the option model the real quotes here cannot check.</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-22c3ab" alt="MIT license"></a>
  <img src="https://img.shields.io/badge/Python-%3E%3D3.10-333333" alt="Python 3.10 or newer">
  <img src="https://img.shields.io/badge/options-modelled%2C_checked_on_real_OPRA_quotes-22c3ab" alt="Option prices modelled, checked on real OPRA quotes">
  <img src="https://img.shields.io/badge/goal-%2B160R_per_option_slot%2C_every_year_positive-333333" alt="Goal +160R per option slot, every year positive">
  <img src="https://img.shields.io/badge/status-research_only-dca94c" alt="Research only">
</p>

[OptionsBacktests](https://github.com/Darthh/OptionsBacktests) traded [NasdaqBacktests](https://github.com/Darthh/NasdaqBacktests)’ rules as same-day (0DTE) QQQ **debit spreads**. This repository trades them, and many other rules, as **naked 0DTE options**: a call or put bought on its own, with no short leg to cap the gain, or an option sold with nothing to cap the loss. It ran in seven rounds:
- **Round 1, written first (N01–N20).** 20 strategies, with their rules, strikes and exits, went into [`strategies.py`](strategies.py) before the first one ran, and none was changed after. None reached OptionsBacktests’ goal of +160R with every year positive. Their results are in the [first README](https://github.com/Darthh/NakedOptionsBacktests/blob/fd9ba64/README.md).
- **Round 2, a search (N21–N27).** [`search.py`](search.py) tried **77 variants** of 10 signal families and logged every one in [`results/search.jsonl`](results/search.jsonl). It found N21, the Keltner breakout every later winner builds on.
- **Rounds 3 to 5, written in batches (N28–N94).** 67 strategies: 19 popular quant rules, then position rules that hold more options on the strongest signals. The goal rose from +200R to +560R in total R, and the totals reached +998.8R, by holding up to eight options at once. Their write-ups are kept below.
- **Round 6, per option slot (N95–N125).** 31 strategies in three batches, judged by **R per option slot**: net R divided by the most options open at the same time. A shared cap on options open did not help; slower Keltner channels did.
- **Round 7, every year positive (N126–N140).** Both lines 20% lower, and a losing year kills. 15 strategies, written as one batch before any ran: N115 with one change each, aimed at 2026.

**The bars now.** Everything is measured per option slot. A strategy must earn **+92R a slot in 2024** or it is killed and never run on 2025–2026. A survivor that then **loses money in 2025 or 2026 is killed too**, however much it made in total. The goal is **+160R a slot summed over January 2024 to 30 November 2026**, with all three years positive. These are round 6’s +115R and +200R a slot, both 20% lower. Six multi-option strategies survive, two of them over the goal (N109 and N50, two options each, +178.7R and +164.4R a slot); N82’s +643.9R in 2024 over seven slots is +91.98R a slot, just under the line.

**1R** for a **bought** option is the premium paid, costs included: the most a trade can lose. For a **sold** option it is the loss at the option stop, (stop − 1) × credit plus both sides’ costs; a jump through the stop can lose more. Every strategy in the top 5 buys.

**Status: research.** QQQ option prices are **modelled** with OptionsBacktests’ calibration (9,544 real OPRA 0DTE quotes), and checked here against single calls bought at real OPRA asks ([the option model](#the-option-model)). The results describe one model on one dataset, after 210 tries. They are not a forecast, a trading recommendation or financial advice.

## Contents

- [The verdict](#the-verdict)
- [What it takes to run them](#what-it-takes-to-run-them)
- [The hold-out: 2020–2023](#the-hold-out-20202023)
- [All 140 strategies](#all-140-strategies)
- [Round 7: every year positive](#round-7-every-year-positive)
- [Round 6: R per option slot](#round-6-r-per-option-slot)
- [Rounds 3–5: total R from stacking options](#rounds-35-total-r-from-stacking-options)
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

**Fifteen strategies clear +160R per option slot with 2024, 2025 and 2026 all positive. The top 5 are N139, N129, N115, N126 and N140**, all Keltner breakouts on an EMA30 channel holding one option at a time, so their R is their R per slot. N115 is round 6’s best, unchanged; the other four are new in round 7: N139 buys only puts, N126 and N129 take a breakout only in the direction the day has moved, and N140 skips choppy markets.

| Strategy | 2024 (kill test) | 2025 | 2026 to 30 Nov | **Jan 2024 – Nov 2026** | Open at once | Per option slot | PF | Max DD | Hold-out 2020–2023 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **N139** Keltner on EMA30, puts only | +104.3R | +84.2R | +35.9R | **+224.4R** | 1 | +224.4R | 2.07 | 13.4R | +185.3R |
| **N129** One slot: the three channel speeds, each with the day | +132.5R | +75.1R | +14.9R | **+222.5R** | 1 | +222.5R | 1.48 | 29.9R | +241.8R |
| **N115** Keltner on EMA30 | +137.4R | +76.9R | +2.7R | **+217.1R** | 1 | +217.1R | 1.46 | 33.1R | +294.1R |
| **N126** Keltner on EMA30 with the day's direction | +131.7R | +65.0R | +13.2R | **+209.9R** | 1 | +209.9R | 1.48 | 34.1R | +241.2R |
| **N140** Keltner on EMA30 out of chop | +126.3R | +72.8R | +10.0R | **+209.1R** | 1 | +209.1R | 1.47 | 32.4R | +270.1R |

**How to read it:**
- **One option at a time.** Each of the five holds at most one option. N129 lets three channels (EMA30, EMA40, EMA20) take turns in that one slot; a signal that finds it taken is skipped.
- **2026 decides.** Every losing year among the 140 strategies was 2026. N115 made +2.7R there; the day’s direction lifted N126 and N129 to +13R to +15R, and puts only lifted N139 to +35.9R.
- **N139 is the steadiest, and the least checked.** It has the smallest drawdown (13.4R), the highest profit factor (2.07) and by far the most since May 2025, but it trades only puts, the part of the option model the real quotes here cannot check.
- **Picked on this window.** Round 7 was written after seeing round 6’s results on 2024–2026, so 2025–2026 are not a clean test. 2020–2023 is the better one, and there all five are positive in every year.

**What holds and what doesn’t:**

| Strategy | Net R | Coin flips at or above | Coin-flip median | Bootstrap R/trade 2024–26 | Same, 2025–26 only | Deflated Sharpe (210 trials) | Options 10% dearer | $0.02 half spread + $0.65 fees | Without the best 20 trades |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **N139** | +224.4R | 0 of 200 | +120.8R | +0.211 to +0.634 | +0.150 to +0.546 | 5.9% | +169.4R | +201.3R | +6.1R |
| **N129** | +222.5R | 0 of 200 | +107.7R | +0.079 to +0.338 | −0.007 to +0.282 | 1.9% | +134.4R | +181.0R | −18.2R |
| **N115** | +217.1R | 0 of 200 | +96.6R | +0.071 to +0.327 | −0.023 to +0.263 | 1.5% | +128.6R | +173.6R | −29.9R |
| **N126** | +209.9R | 0 of 200 | +100.1R | +0.075 to +0.342 | −0.019 to +0.276 | 1.3% | +129.3R | +170.2R | −26.9R |
| **N140** | +209.1R | 0 of 200 | +89.9R | +0.072 to +0.340 | −0.013 to +0.282 | 1.1% | +126.3R | +168.5R | −34.7R |

- **N139 survives the price tests the others fail.** With $0.02 half spreads and $0.65 fees it makes +201.3R; with every option 10% dearer, closer to where 2024’s real one-day options sat, +169.4R, every year positive. N129, N126 and N140 keep the goal and every year positive with the dearer costs (+168R to +181R) but not with dearer options (+126R to +134R). N115 fails both: its 2026 turns negative.
- **The direction call beats every coin flip.** On the same entries with a coin choosing call or put, all five beat all 200 runs. The coin flips themselves earn a median of +90R (N140) to +121R (N139): 43% to 54% of each total comes from buying 0DTE options when these rules fire, whichever way.
- **A thin right tail carries four of them.** Without their 20 best trades, N129, N115, N126 and N140 lose 18R to 35R; N139 keeps +6.1R.
- **Only N139’s 2025–2026 is distinguishable from zero.** Its bootstrap interval for 2025–2026 alone is +0.150R to +0.546R a trade; the other four span zero. The deflated Sharpe, counting all 210 strategies and variants tried, is 1.1% to 5.9%: none beats what the luckiest of 210 tries would show; 95% would be convincing.

<p align="center">
  <img src="docs/assets/equity-curve.png" alt="Cumulative R from January 2024 to 30 November 2026 for the top 5, one option at a time, with the +92R kill line and the +160R goal" width="900">
</p>

**Puts only kept earning after April 2025; the others made most of their money by then.** From 1 May 2025 to 30 November 2026, 19 months:

| Since 1 May 2025 | N139 | N129 | N115 | N126 | N140 | N21 |
| --- | --- | --- | --- | --- | --- | --- |
| Net R | +76.3R | +32.0R | +18.6R | +21.9R | +26.7R | +8.8R |

**Four strategies, one bet; N139 a little apart.** N129, N115, N126 and N140 correlate at 0.96 to 0.99 day by day; N139 at 0.81 to 0.85 with them, and all five at 0.82 to 0.95 with N21. Nearly all of the profit is made on **puts**: N115’s puts made +227.9R and its calls −10.9R; N129’s calls made +2.4R of its +222.5R, and N126 and N140 lost money on calls. Puts are the part of the option model the real OPRA quotes here cannot check. Each strategy’s 5 best days are 44–53% of its total; 4 April 2024 alone gave each of them +42R to +43R.

## What it takes to run them

All five hold **one option at a time**: never two at once. N139 trades about 0.8 times a session, the others about 1.5; all buy QQQ options a quarter of an expected move out of the money.

| Strategy | Options open at once | Trades | Trades a session | Average premium (1R), per contract | Middle 80% of premiums | Largest premium | Average by year: 2024 / 2025 / 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **N139** | 1 | 555 | 0.78 | $96 | $47–$163 | $344 | $72 / $95 / $127 |
| **N129** | 1 | 1,115 | 1.56 | $97 | $46–$163 | $366 | $70 / $94 / $134 |
| **N115** | 1 | 1,134 | 1.59 | $93 | $43–$155 | $372 | $68 / $90 / $127 |
| **N126** | 1 | 1,049 | 1.47 | $95 | $44–$161 | $366 | $69 / $92 / $132 |
| **N140** | 1 | 1,057 | 1.48 | $93 | $43–$155 | $372 | $68 / $91 / $125 |

- **1R is the premium plus costs**, the most one trade can lose. One contract of N139 risked about $96 on average; at most $344.
- **Premiums grew with QQQ.** QQQ rose from about $400 to over $600, and the same quarter-move strike cost nearly twice as much in 2026 as in 2024.
- **The money needed at once is one premium.** With one option at a time, the cash a strategy ties up is a single premium, plus whatever margin and buffer your broker requires for buying options. A run of losses is a different number: the worst drawdowns were 13R (N139) to 34R, about $1,300 to $3,300 a contract at the average premium and about $1,700 to $4,500 at 2026’s.

## The hold-out: 2020–2023

The same rules, strikes, exits and option model on 994 sessions from January 2020 to December 2023. Round 7 never ran on them before its top 5 were fixed. Until round 6 the hold-out started in 2019; round 7 dropped that year at the user’s request.

<p align="center">
  <img src="docs/assets/holdout.png" alt="Net R by year 2020 to 2023 for the top 5" width="900">
</p>

| Strategy | 2020 | 2021 | 2022 | 2023 | **2020–2023** | PF | Max DD | Options |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **N139** | +47.2R | +20.4R | +59.2R | +58.4R | **+185.3R** | 1.60 | 16.5R | 788 |
| **N129** | +30.3R | +17.6R | +102.7R | +91.1R | **+241.8R** | 1.35 | 27.2R | 1,635 |
| **N115** | +32.7R | +37.8R | +101.0R | +122.7R | **+294.1R** | 1.42 | 29.6R | 1,641 |
| **N126** | +33.6R | +10.2R | +101.8R | +95.6R | **+241.2R** | 1.38 | 33.7R | 1,521 |
| **N140** | +20.5R | +42.5R | +81.4R | +125.7R | **+270.1R** | 1.41 | 29.4R | 1,543 |

- **All five are positive in every hold-out year,** +185.3R to +294.1R over the four years. N21 made +238.1R on the same sessions: N115 (+294.1R) and N140 (+270.1R) beat it, N129 and N126 about match it, and N139 makes less (+185.3R) with the smallest drawdown (16.5R) and the highest profit factor (1.60).
- **2022 and 2023 carry the totals,** except for N139, whose four years are closer together (+20R to +59R).
- **The hold-out drawdowns match 2024–2026’s:** 16.5R to 33.7R.
- **Dropping 2019 flatters the hold-out.** In round 6, 2019 was the one losing hold-out year for every top-5 strategy (−45R to −68R). Without it, no hold-out year is negative.
- **Not fully blind.** N115’s and N21’s hold-outs were known from earlier rounds. The round-7 strategies themselves were run on it once, after all 15 had run on 2024–2026.

## All 140 strategies

<p align="center">
  <img src="docs/assets/scoreboard.png" alt="All 140 naked 0DTE strategies: 2024 R per option slot against the +92R kill line, with the January 2024 to November 2026 R per slot for the survivors and the +160R goal" width="900">
</p>

| Strategy | Round | Trade | 2024 per slot (kill test) | 2025 | 2026 | Jan 2024 – Nov 2026 | Per slot | Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| N01 First half hour, at the money | 1 | bought | +52.2R |  |  |  |  | killed |
| N02 First half hour, half a move out, closed at 15:30 | 1 | bought | +87.8R |  |  |  |  | killed |
| N03 Stop-and-reverse (OptionsBacktests S29), a quarter move out | 1 | bought | +86.4R |  |  |  |  | killed |
| N04 Two playbooks (OptionsBacktests S30), a quarter move out (up to two open) | 1 | bought | +84.4R |  |  |  |  | killed |
| N05 Noise-area breakouts with a band exit | 1 | bought | +42.2R |  |  |  |  | killed |
| N06 NasdaqBacktests' five-condition entry with its ATR stop and trail | 1 | bought | +44.3R |  |  |  |  | killed |
| N07 Opening-range breakout at 09:35 | 1 | bought | +28.7R |  |  |  |  | killed |
| N08 Into-the-close momentum, held to expiry | 1 | bought | −6.4R |  |  |  |  | killed |
| N09 Gap and go | 1 | bought | +12.1R |  |  |  |  | killed |
| N10 Held trend, bought for the afternoon | 1 | bought | +0.3R |  |  |  |  | killed |
| N11 Volatility-expansion breakout | 1 | bought | +6.2R |  |  |  |  | killed |
| N12 Lottery ticket: first half hour, one move out, held to expiry | 1 | bought | +58.0R |  |  |  |  | killed |
| N13 First half hour with a double-or-half bracket | 1 | bought | +23.5R |  |  |  |  | killed |
| N14 Long straddle on fast mornings | 1 | bought | −1.6R |  |  |  |  | killed |
| N15 Sell the other side of the first half hour | 1 | sold | −2.0R |  |  |  |  | killed |
| N16 Sell against the stop-and-reverse direction | 1 | sold | −10.3R |  |  |  |  | killed |
| N17 Short strangle every day at 10:00 (benchmark) | 1 | sold | −18.0R |  |  |  |  | killed |
| N18 Calm-day short strangle | 1 | sold | +3.4R |  |  |  |  | killed |
| N19 Afternoon short straddle on range days | 1 | sold | −25.5R |  |  |  |  | killed |
| N20 Last-hour short strangle | 1 | sold | −8.1R |  |  |  |  | killed |
| N21 Keltner channel breakouts, out at the EMA | 2 | bought | +125.6R | +60.4R | +0.5R | +186.6R | +186.6R | over +160R a slot, every year positive |
| N22 15-minute opening-range breakouts, stop at the midpoint | 2 | bought | +72.0R |  |  |  |  | killed |
| N23 Standardised-move momentum, every 15 minutes | 2 | bought | +100.3R | +47.9R | −3.5R | +144.7R | +144.7R | killed, 2026 negative |
| N24 NasdaqBacktests' five conditions plus an EMA cross (up to two open) | 2 | bought | +71.4R |  |  |  |  | killed |
| N25 NasdaqBacktests' five conditions plus noise-area breakouts (up to two open) | 2 | bought | +60.3R |  |  |  |  | killed |
| N26 Standardised-move momentum, threshold 0.65 | 2 | bought | +94.5R | +46.2R | +1.5R | +142.2R | +142.2R | survived |
| N27 Z-score momentum plus a trend-filtered 15-minute opening range (up to two open) | 2 | bought | +59.6R |  |  |  |  | killed |
| N28 Donchian channel breakout (Turtle rules, on 5-minute candles) | 3 | bought | +79.1R |  |  |  |  | killed |
| N29 Bollinger band breakout, out at the middle band | 3 | bought | +90.5R |  |  |  |  | killed |
| N30 TTM Squeeze release | 3 | bought | +34.7R |  |  |  |  | killed |
| N31 MACD signal-line cross above or below zero | 3 | bought | +43.3R |  |  |  |  | killed |
| N32 RSI range shift: 60 in, 50 out | 3 | bought | +57.0R |  |  |  |  | killed |
| N33 ADX/DMI trend start | 3 | bought | +29.2R |  |  |  |  | killed |
| N34 Parabolic SAR stop-and-reverse | 3 | bought | +55.1R |  |  |  |  | killed |
| N35 Heikin-Ashi trend candles | 3 | bought | +21.9R |  |  |  |  | killed |
| N36 Larry Williams volatility breakout | 3 | bought | +84.7R |  |  |  |  | killed |
| N37 Floor pivot breakout (R1 / S1) | 3 | bought | +85.6R |  |  |  |  | killed |
| N38 Camarilla H4 / L4 breakout | 3 | bought | +87.1R |  |  |  |  | killed |
| N39 NR7 opening-range breakout | 3 | bought | +30.8R |  |  |  |  | killed |
| N40 Regression-slope t-statistic | 3 | bought | +43.4R |  |  |  |  | killed |
| N41 Elder impulse system | 3 | bought | +85.5R |  |  |  |  | killed |
| N42 Hull moving average turn | 3 | bought | +33.6R |  |  |  |  | killed |
| N43 TWAP reclaim with the session trend | 3 | bought | −34.6R |  |  |  |  | killed |
| N44 Ichimoku cloud breakout | 3 | bought | +60.4R |  |  |  |  | killed |
| N45 Gap fill fade | 3 | bought | +8.5R |  |  |  |  | killed |
| N46 Connors RSI(2) pullback in the trend | 3 | bought | −11.8R |  |  |  |  | killed |
| N47 Keltner breakouts on trending stretches only | 3 | bought | +120.8R | +65.3R | −1.3R | +184.8R | +184.8R | killed, 2026 negative |
| N48 Keltner breakouts with a pyramid add at 3 ATR (up to two open) | 3 | bought | +89.5R |  |  |  |  | killed |
| N49 Z-score momentum with a 45-minute time stop | 3 | bought | +94.9R | +41.7R | +5.3R | +141.8R | +141.8R | survived |
| N50 Keltner plus z-score momentum (up to two open) | 3 | bought | +110.1R | +106.7R | +2.0R | +328.8R | +164.4R | over +160R a slot, every year positive |
| N51 Z-score momentum with a pyramid add at 1.3 (up to two open) | 3 | bought | +74.7R |  |  |  |  | killed |
| N52 Bollinger breakouts with a pyramid add at 3 standard deviations (up to two open) | 3 | bought | +64.7R |  |  |  |  | killed |
| N53 Keltner breakouts plus noise-area breakouts (up to two open) | 3 | bought | +97.1R | +90.1R | +12.5R | +296.9R | +148.5R | survived |
| N54 Keltner breakouts with two pyramid adds, at 3 and 4 ATR (up to three open) | 3 | bought | +74.6R |  |  |  |  | killed |
| N55 Turtle pyramid on Keltner: a unit every half ATR, up to four | 4 | bought | +78.0R |  |  |  |  | killed |
| N56 Keltner, z-score and noise-area breakouts side by side (up to three open) | 4 | bought | +96.3R | +136.3R | +14.1R | +439.1R | +146.4R | survived |
| N57 N54's Keltner pyramid plus z-score momentum (up to four open) | 4 | bought | +79.6R |  |  |  |  | killed |
| N58 Z-score Turtle pyramid: 0.65, 1.0, 1.3 and 1.6 | 4 | bought | +60.0R |  |  |  |  | killed |
| N59 Bollinger Turtle pyramid: 2, 2.5, 3 and 3.5 standard deviations | 4 | bought | +58.6R |  |  |  |  | killed |
| N60 Keltner pyramid plus noise-area breakouts (up to three open) | 4 | bought | +82.6R |  |  |  |  | killed |
| N61 Keltner pyramid plus Camarilla breakouts (up to three open) | 4 | bought | +88.7R |  |  |  |  | killed |
| N62 Keltner and z-score, each with its pyramid add (up to four open) | 4 | bought | +82.1R |  |  |  |  | killed |
| N63 Fast and slow Keltner channels with a 3-ATR add (up to three open) | 4 | bought | +86.8R |  |  |  |  | killed |
| N64 Keltner pyramid with the adds half a move out of the money (up to three open) | 4 | bought | +89.9R |  |  |  |  | killed |
| N65 Donchian pyramid: 20-, 40- and 80-candle breakouts (up to three open) | 4 | bought | +87.4R |  |  |  |  | killed |
| N66 Keltner pyramid plus Elder impulse (up to three open) | 4 | bought | +88.2R |  |  |  |  | killed |
| N67 Keltner pyramid plus Larry Williams' volatility breakout (up to three open) | 4 | bought | +87.9R |  |  |  |  | killed |
| N68 Four signals: Keltner, z-score, noise area and Bollinger (up to four open) | 4 | bought | +94.8R | +183.2R | +4.7R | +567.1R | +141.8R | survived |
| N69 Keltner pyramid plus the opening range with the trend (up to three open) | 4 | bought | +69.4R |  |  |  |  | killed |
| N70 Keltner at 3 ATR on its own | 4 | bought | +53.5R |  |  |  |  | killed |
| N71 Extreme Keltner pyramid: 3, 4 and 5 ATR (up to three open) | 4 | bought | +44.9R |  |  |  |  | killed |
| N72 Z-score pyramid plus noise-area breakouts (up to three open) | 4 | bought | +72.7R |  |  |  |  | killed |
| N73 Keltner and z-score pyramids together: five units (up to five open) | 4 | bought | +74.7R |  |  |  |  | killed |
| N74 Keltner pyramid, z-score and noise-area breakouts (up to five open) | 4 | bought | +77.4R |  |  |  |  | killed |
| N75 N74 plus Bollinger breakouts (up to six open) | 5 | bought | +79.6R |  |  |  |  | killed |
| N76 N74 plus a slow Keltner channel on EMA40 (up to six open) | 5 | bought | +85.6R |  |  |  |  | killed |
| N77 Turtle Keltner pyramid plus the z-score pyramid (up to six open) | 5 | bought | +76.9R |  |  |  |  | killed |
| N78 Turtle Keltner pyramid plus z-score and noise-area breakouts (up to six open) | 5 | bought | +79.2R |  |  |  |  | killed |
| N79 N73 plus noise-area breakouts (up to six open) | 5 | bought | +73.7R |  |  |  |  | killed |
| N80 N68 plus the z-score add (up to five open) | 5 | bought | +86.8R |  |  |  |  | killed |
| N81 Fast, standard and slow Keltner, each with a 3-ATR add (up to six open) | 5 | bought | +88.9R |  |  |  |  | killed |
| N82 All-stars: the seven playbooks with the most R per option (up to seven open) | 5 | bought | +92.0R |  |  |  |  | killed |
| N83 Keltner pyramid plus Bollinger pyramid (up to four open) | 5 | bought | +77.1R |  |  |  |  | killed |
| N84 Keltner and Bollinger Turtle pyramids (up to eight open) | 5 | bought | +68.3R |  |  |  |  | killed |
| N85 Keltner and z-score Turtle pyramids (up to eight open) | 5 | bought | +69.0R |  |  |  |  | killed |
| N86 Keltner breakouts with the day's direction | 5 | bought | +121.3R | +40.9R | +13.6R | +175.8R | +175.8R | over +160R a slot, every year positive |
| N87 N74 with every breakout taken in the day's direction (up to five open) | 5 | bought | +75.9R |  |  |  |  | killed |
| N88 Keltner pyramid plus Camarilla and Williams breakouts (up to four open) | 5 | bought | +87.7R |  |  |  |  | killed |
| N89 N62 plus noise-area and Bollinger breakouts (up to six open) | 5 | bought | +81.3R |  |  |  |  | killed |
| N90 Slow Keltner pyramid (EMA40) plus z-score (up to four open) | 5 | bought | +99.2R | +210.9R | −6.7R | +601.0R | +150.2R | killed, 2026 negative |
| N91 N74 with its adds half a move out of the money (up to five open) | 5 | bought | +86.5R |  |  |  |  | killed |
| N92 N91 plus Bollinger breakouts (up to six open) | 5 | bought | +87.2R |  |  |  |  | killed |
| N93 N74 with every option half a move out of the money (up to five open) | 5 | bought | +90.8R |  |  |  |  | killed |
| N94 Turtle Keltner pyramid with its adds half a move out (up to four open) | 5 | bought | +94.1R | +211.9R | +12.3R | +600.7R | +150.2R | survived |
| N95 One slot: Keltner first, then z-score, then noise-area breakouts | 6 | bought | +115.5R | +28.2R | −12.9R | +130.8R | +130.8R | killed, 2026 negative |
| N96 One slot shared by N82's seven playbooks | 6 | bought | +82.9R |  |  |  |  | killed |
| N97 Two slots shared by N82's seven playbooks | 6 | bought | +106.8R | +100.3R | −40.6R | +273.3R | +136.7R | killed, 2026 negative |
| N98 One slot: Keltner at three speeds | 6 | bought | +127.0R | +68.6R | −1.7R | +193.8R | +193.8R | killed, 2026 negative |
| N99 One slot: Keltner, then z-score | 6 | bought | +115.7R | +29.6R | −14.6R | +130.8R | +130.8R | killed, 2026 negative |
| N100 One slot: Keltner, then Bollinger | 6 | bought | +92.6R | +52.0R | −9.1R | +135.5R | +135.5R | killed, 2026 negative |
| N101 One slot: Keltner, then yesterday's levels (Williams, Camarilla) | 6 | bought | +106.7R | +35.4R | +2.4R | +144.6R | +144.6R | survived |
| N102 Two slots shared by N76's six playbooks | 6 | bought | +116.1R | +101.2R | −4.1R | +329.3R | +164.7R | killed, 2026 negative |
| N103 Two slots shared by N84's eight playbooks | 6 | bought | +91.1R |  |  |  |  | killed |
| N104 Two slots shared by N85's eight playbooks | 6 | bought | +107.8R | +51.4R | −8.9R | +258.2R | +129.1R | killed, 2026 negative |
| N105 Keltner breakouts, half a move out of the money | 6 | bought | +140.1R | +64.5R | −12.1R | +192.6R | +192.6R | killed, 2026 negative |
| N106 Slow Keltner channel (EMA40) on its own | 6 | bought | +126.5R | +77.0R | +4.0R | +207.5R | +207.5R | over +160R a slot, every year positive |
| N107 Keltner breakouts, puts only | 6 | bought | +105.2R | +60.2R | +23.9R | +189.3R | +189.3R | over +160R a slot, every year positive |
| N108 Z-score momentum, puts only | 6 | bought | +67.3R |  |  |  |  | killed |
| N109 Two slots shared by N91's playbooks (cheaper adds) | 6 | bought | +129.7R | +94.8R | +3.2R | +357.4R | +178.7R | over +160R a slot, every year positive |
| N110 Two slots: the four best playbooks per option | 6 | bought | +110.3R | +101.5R | −38.4R | +283.6R | +141.8R | killed, 2026 negative |
| N111 Three slots shared by N82's seven playbooks | 6 | bought | +110.5R | +181.3R | −20.8R | +491.9R | +164.0R | killed, 2026 negative |
| N112 One slot shared by eight signals | 6 | bought | +71.8R |  |  |  |  | killed |
| N113 Two slots shared by eight signals | 6 | bought | +96.1R | +90.1R | −29.2R | +253.0R | +126.5R | killed, 2026 negative |
| N114 Three slots shared by eight signals | 6 | bought | +104.6R | +164.9R | −38.3R | +440.4R | +146.8R | killed, 2026 negative |
| **N115** Keltner on EMA30 | 6 | bought | +137.4R | +76.9R | +2.7R | +217.1R | **+217.1R** | over +160R a slot, every year positive |
| N116 Keltner on EMA50 | 6 | bought | +109.7R | +72.1R | −3.0R | +178.8R | +178.8R | killed, 2026 negative |
| N117 Keltner on EMA60 | 6 | bought | +103.7R | +78.1R | −15.8R | +166.0R | +166.0R | killed, 2026 negative |
| N118 Slow Keltner at 2.5 ATR | 6 | bought | +112.7R | +63.8R | −8.6R | +167.9R | +167.9R | killed, 2026 negative |
| N119 Slow Keltner, half a move out of the money | 6 | bought | +145.7R | +73.8R | −5.7R | +213.8R | +213.8R | killed, 2026 negative |
| N120 Slow Bollinger bands (SMA40, 2 standard deviations) | 6 | bought | +95.2R | +45.2R | +8.7R | +149.1R | +149.1R | survived |
| N121 One slot: the slow channel first, then the standard one | 6 | bought | +138.7R | +88.5R | −3.0R | +224.2R | +224.2R | killed, 2026 negative |
| N122 Slow Keltner with the day's direction | 6 | bought | +120.6R | +65.1R | +12.9R | +198.7R | +198.7R | over +160R a slot, every year positive |
| N123 Keltner on EMA30, half a move out of the money | 6 | bought | +151.5R | +76.4R | −9.5R | +218.4R | +218.4R | killed, 2026 negative |
| N124 One slot: Keltner on EMA30, then EMA40, then EMA20 | 6 | bought | +136.3R | +91.4R | −1.4R | +226.4R | +226.4R | killed, 2026 negative |
| N125 One slot: the slow channel first, then the standard one, half a move out | 6 | bought | +157.2R | +88.6R | −14.1R | +231.7R | +231.7R | killed, 2026 negative |
| **N126** Keltner on EMA30 with the day's direction | 7 | bought | +131.7R | +65.0R | +13.2R | +209.9R | **+209.9R** | over +160R a slot, every year positive |
| N127 Keltner on EMA30 on clear trend days | 7 | bought | +101.8R | +58.8R | +10.1R | +170.8R | +170.8R | over +160R a slot, every year positive |
| N128 Slow Keltner (EMA40) on clear trend days | 7 | bought | +99.9R | +61.5R | +14.3R | +175.8R | +175.8R | over +160R a slot, every year positive |
| **N129** One slot: the three channel speeds, each with the day | 7 | bought | +132.5R | +75.1R | +14.9R | +222.5R | **+222.5R** | over +160R a slot, every year positive |
| N130 Keltner on EMA30, at the money | 7 | bought | +88.7R |  |  |  |  | killed |
| N131 Keltner on EMA30, no entries after 14:00 | 7 | bought | +104.2R | +72.8R | −8.4R | +168.6R | +168.6R | killed, 2026 negative |
| N132 Keltner on EMA30, sold by 15:00 | 7 | bought | +128.8R | +52.0R | +2.4R | +183.2R | +183.2R | over +160R a slot, every year positive |
| N133 Keltner on EMA30, one trade a session | 7 | bought | +82.3R |  |  |  |  | killed |
| N134 Keltner on EMA30 when VXN is high | 7 | bought | +68.9R |  |  |  |  | killed |
| N135 Keltner on EMA30 on efficient sessions | 7 | bought | +86.4R |  |  |  |  | killed |
| N136 Keltner on EMA30 with the 20-session trend | 7 | bought | +18.3R |  |  |  |  | killed |
| N137 Keltner on EMA30 with a 2-ATR trailing stop | 7 | bought | +46.9R |  |  |  |  | killed |
| N138 Keltner on EMA30 with a 60-minute time stop | 7 | bought | +130.3R | +78.0R | −8.7R | +199.6R | +199.6R | killed, 2026 negative |
| **N139** Keltner on EMA30, puts only | 7 | bought | +104.3R | +84.2R | +35.9R | +224.4R | **+224.4R** | over +160R a slot, every year positive |
| **N140** Keltner on EMA30 out of chop | 7 | bought | +126.3R | +72.8R | +10.0R | +209.1R | **+209.1R** | over +160R a slot, every year positive |

Every row is under round 7’s bars, per option slot: killed in 2024 under +92R a slot, or killed later for a losing year (every one was 2026). Strategies killed in 2024 are not run on 2025–2026, so the stacks of rounds 3–5, which made up to +998.8R in total, show only their 2024 result per slot. Their full results under their own bars are in the round sections below and in the earlier READMEs. Every strategy’s idea, source and exact rules are in [`strategies.py`](strategies.py) and on the dashboard’s All 140 tab.

## Round 7: every year positive

The user set round 7’s rules: the kill line and the goal both 20% lower than round 6’s, **+92R a slot in 2024** and **+160R a slot** over January 2024 to November 2026, and **each of 2024, 2025 and 2026 must end positive**: one losing year kills a strategy, however much it made in total. The hold-out drops 2019 and runs 2020–2023.

**Rounds 1–6 re-tested.** All 125 earlier strategies ran again under these rules; their 2024 results are unchanged, only the lines moved. 39 pass +92R a slot in 2024, where +115R let 17 through. 23 of the 39 then lose money in 2026 and are killed, among them five of round 6’s seven over +200R a slot: N125 (+231.7R), N124, N121, N123 and N119. Eight clear the new goal: N115, N106, N122, N107, N21, N109, N86 and N50. Eight more survive short of it.

**Fifteen new strategies (N126–N140), written as one batch before any of them ran,** while rounds 1–6 were being re-tested. Round 6 had shown that single-option Keltner channels earn the most per slot, that most of them lose a little in 2026, and that taking breakouts only in the day’s direction (N86, N122) kept 2026 positive. So each new strategy is N115, Keltner on EMA30 and the best per slot with every year positive, with one change aimed at 2026: a direction filter, a market filter, a strike, an exit, a stop or one side only.

| Strategy | 2024 (kill test) | 2025 | 2026 | **Jan 2024 – Nov 2026** | Result |
| --- | --- | --- | --- | --- | --- |
| **N126** Keltner on EMA30 with the day's direction | +131.7R | +65.0R | +13.2R | **+209.9R** | over +160R a slot, every year positive |
| N127 Keltner on EMA30 on clear trend days | +101.8R | +58.8R | +10.1R | **+170.8R** | over +160R a slot, every year positive |
| N128 Slow Keltner (EMA40) on clear trend days | +99.9R | +61.5R | +14.3R | **+175.8R** | over +160R a slot, every year positive |
| **N129** One slot: the three channel speeds, each with the day | +132.5R | +75.1R | +14.9R | **+222.5R** | over +160R a slot, every year positive |
| N130 Keltner on EMA30, at the money | +88.7R |  |  |  | killed |
| N131 Keltner on EMA30, no entries after 14:00 | +104.2R | +72.8R | −8.4R | **+168.6R** | killed, 2026 negative |
| N132 Keltner on EMA30, sold by 15:00 | +128.8R | +52.0R | +2.4R | **+183.2R** | over +160R a slot, every year positive |
| N133 Keltner on EMA30, one trade a session | +82.3R |  |  |  | killed |
| N134 Keltner on EMA30 when VXN is high | +68.9R |  |  |  | killed |
| N135 Keltner on EMA30 on efficient sessions | +86.4R |  |  |  | killed |
| N136 Keltner on EMA30 with the 20-session trend | +18.3R |  |  |  | killed |
| N137 Keltner on EMA30 with a 2-ATR trailing stop | +46.9R |  |  |  | killed |
| N138 Keltner on EMA30 with a 60-minute time stop | +130.3R | +78.0R | −8.7R | **+199.6R** | killed, 2026 negative |
| **N139** Keltner on EMA30, puts only | +104.3R | +84.2R | +35.9R | **+224.4R** | over +160R a slot, every year positive |
| **N140** Keltner on EMA30 out of chop | +126.3R | +72.8R | +10.0R | **+209.1R** | over +160R a slot, every year positive |

- **Seven of the fifteen clear the goal with every year positive.** Six fail +92R in 2024, and two lose money in 2026.
- **Puts only did best (N139, +224.4R).** Keltner on EMA30 buying only puts made +35.9R in 2026, more than any other survivor that year, with half of N115’s trades. N107, the same on EMA20, now clears the goal too (+189.3R); round 6 killed it at +105.2R in 2024.
- **The day’s direction kept 2026 positive.** N115 with the filter (N126) made +13.2R in 2026 against +2.7R; the three channel speeds sharing one slot, each with the filter (N129), made +14.9R, where the same slot without it (N124) lost 1.4R. A stricter filter that waits for a half-standard-deviation day (N127, N128) kept 2026 positive but cut 2024 to about +100R.
- **Leaving out choppy markets (N140) and selling by 15:00 (N132) kept every year positive,** at +209.1R and +183.2R.
- **Session and market filters failed 2024:** high VXN (N134, +68.9R), the efficiency ratio (N135), the 20-session trend (N136, +18.3R) and one trade a session (N133). So did a 2-ATR trailing stop (N137, +46.9R) and the at-the-money strike (N130, +88.7R). No entries after 14:00 (N131) and a 60-minute time stop (N138) passed 2024 but lost money in 2026.

## Round 6: R per option slot

Round 5 ended with totals near +1,000R and every one of them below N21 per option slot. Round 6 changed the yardstick and wrote 31 strategies in three batches. This section shows them under round 6’s own bars (+115R and +200R a slot; every year positive ranked first but was not required). Under round 7’s rules, every one of them with a losing 2026 is killed.

**First batch (N95–N114), written before any ran.** Twenty strategies, mostly built on one position rule: a shared cap on options open, so several signals take turns in one, two or three slots, with a few single-option tests (a further strike, a slow channel, puts only).
- **The shared cap lowered R per slot.** N82’s seven playbooks in one slot (N96) made +82.9R in 2024, against +125.6R for Keltner alone: a weaker signal that took the slot first blocked the Keltner breakout that would have paid. Capping round 5’s stacks at two or three slots failed the kill line too (N97, N103, N104, N111, N113, N114); N102 and N109 survived at +165R and +179R a slot.
- **Puts only did not help in 2024.** N21’s calls lost 4.2R over the whole window but made +19.5R in 2024; without them (N107) 2024 fell to +105.2R and the strategy was killed.
- **The slow channel was the one strategy over the goal:** Keltner on EMA40 (N106), +207.5R, every year positive.

**Second batch (N115–N122), written after the first had run,** around the slow channel: other EMA lengths, a wider band, a further strike, a slow Bollinger band, the slow channel first in a shared slot, and the direction filter. EMA30 (N115, +217.1R) cleared the goal with every year positive; EMA50 and EMA60 failed the kill line, so the result depends on that one setting.

**Third batch (N123–N125)** combined the pieces, and the search stopped there.

| Strategy | 2024 | 2026 | **Jan 2024 – Nov 2026** | Open at once | Per option slot | Result |
| --- | --- | --- | --- | --- | --- | --- |
| N95 One slot: Keltner first, then z-score, then noise-area breakouts | +115.5R | −12.9R | +130.8R | 1 | +130.8R | survived |
| N96 One slot shared by N82's seven playbooks | +82.9R |  |  |  |  | killed |
| N97 Two slots shared by N82's seven playbooks | +213.7R |  |  |  |  | killed |
| N98 One slot: Keltner at three speeds | +127.0R | −1.7R | +193.8R | 1 | +193.8R | survived |
| N99 One slot: Keltner, then z-score | +115.7R | −14.6R | +130.8R | 1 | +130.8R | survived |
| N100 One slot: Keltner, then Bollinger | +92.6R |  |  |  |  | killed |
| N101 One slot: Keltner, then yesterday's levels | +106.7R |  |  |  |  | killed |
| N102 Two slots shared by N76's six playbooks | +232.3R | −4.1R | +329.3R | 2 | +164.7R | survived |
| N103 Two slots shared by N84's eight playbooks | +182.2R |  |  |  |  | killed |
| N104 Two slots shared by N85's eight playbooks | +215.7R |  |  |  |  | killed |
| N105 Keltner breakouts, half a move out of the money | +140.1R | −12.1R | +192.6R | 1 | +192.6R | survived |
| **N106** Slow Keltner channel on its own | +126.5R | +4.0R | **+207.5R** | 1 | +207.5R | over +200R a slot, every year positive |
| N107 Keltner breakouts, puts only | +105.2R |  |  |  |  | killed |
| N108 Z-score momentum, puts only | +67.3R |  |  |  |  | killed |
| N109 Two slots shared by N91's playbooks | +259.4R | +3.2R | +357.4R | 2 | +178.7R | survived |
| N110 Two slots: the four best playbooks per option | +220.5R |  |  |  |  | killed |
| N111 Three slots shared by N82's seven playbooks | +331.4R |  |  |  |  | killed |
| N112 One slot shared by eight signals | +71.8R |  |  |  |  | killed |
| N113 Two slots shared by eight signals | +192.2R |  |  |  |  | killed |
| N114 Three slots shared by eight signals | +313.8R |  |  |  |  | killed |
| **N115** Keltner on EMA30 | +137.4R | +2.7R | **+217.1R** | 1 | +217.1R | over +200R a slot, every year positive |
| N116 Keltner on EMA50 | +109.7R |  |  |  |  | killed |
| N117 Keltner on EMA60 | +103.7R |  |  |  |  | killed |
| N118 Slow Keltner at 2.5 ATR | +112.7R |  |  |  |  | killed |
| N119 Slow Keltner, half a move out of the money | +145.7R | −5.7R | +213.8R | 1 | +213.8R | over +200R a slot |
| N120 Slow Bollinger bands | +95.2R |  |  |  |  | killed |
| **N121** One slot: the slow channel first, then the standard one | +138.7R | −3.0R | **+224.2R** | 1 | +224.2R | over +200R a slot |
| N122 Slow Keltner with the day's direction | +120.6R | +12.9R | +198.7R | 1 | +198.7R | survived |
| N123 Keltner on EMA30, half a move out of the money | +151.5R | −9.5R | +218.4R | 1 | +218.4R | over +200R a slot |
| **N124** One slot: Keltner on EMA30, then EMA40, then EMA20 | +136.3R | −1.4R | **+226.4R** | 1 | +226.4R | over +200R a slot |
| **N125** One slot: the slow channel first, then the standard one, half a move out | +157.2R | −14.1R | **+231.7R** | 1 | +231.7R | over +200R a slot |

## Rounds 3–5: total R from stacking options

These rounds aimed at total R. Their results stand under their own bars and are kept here as they were written.

### Round 5: the biggest stacks (goal +560R in total)

Round 5 wrote 20 strategies before any of them ran. Most stack the playbooks that earned the most per option on their own: Keltner at 2 ATR (EMA20), Keltner on a slow EMA40, the z-score, Bollinger at 2 standard deviations, Keltner at 3 ATR, noise-area breakouts and Larry Williams’ breakout. Others give round 4’s winners cheaper adds, and two test a filter meant to raise R per option instead: a breakout is taken only in the direction of the day so far.

| Strategy | 2024 | 2026 | **Jan 2024 – Nov 2026** | Open at once | Per option slot | Result |
| --- | --- | --- | --- | --- | --- | --- |
| N75 N74 plus Bollinger breakouts | +477.5R | +19.9R | +757.1R | 6 | +126.2R | over +560R, every year positive |
| **N76** N74 plus a slow Keltner channel on EMA40 | +513.4R | +33.3R | **+836.6R** | 6 | +139.4R | over +560R, every year positive |
| N77 Turtle Keltner pyramid plus the z-score pyramid | +461.4R | +22.0R | +753.6R | 6 | +125.6R | over +560R, every year positive |
| N78 Turtle Keltner pyramid plus z-score and noise-area breakouts | +475.0R | +31.7R | +781.1R | 6 | +130.2R | over +560R, every year positive |
| N79 N73 plus noise-area breakouts | +441.9R | +31.6R | +712.0R | 6 | +118.7R | over +560R, every year positive |
| N80 N68 plus the z-score add | +434.2R | +7.0R | +649.9R | 5 | +130.0R | over +560R, every year positive |
| **N81** Fast, standard and slow Keltner, each with a 3-ATR add | +533.5R | +24.1R | **+872.7R** | 6 | +145.4R | over +560R, every year positive |
| **N82** All-stars: the seven playbooks with the most R per option | +643.9R | +16.6R | **+998.8R** | 7 | +142.7R | over +560R, every year positive |
| N83 Keltner pyramid plus Bollinger pyramid | +308.4R | +23.5R | +522.7R | 4 | +130.7R | survived |
| **N84** Keltner and Bollinger Turtle pyramids | +546.2R | +55.6R | **+933.8R** | 8 | +116.7R | over +560R, every year positive |
| **N85** Keltner and z-score Turtle pyramids | +551.8R | +26.8R | **+910.7R** | 8 | +113.8R | over +560R, every year positive |
| N86 Keltner breakouts with the day's direction | +121.3R |  |  |  |  | killed |
| N87 N74 with every breakout taken in the day's direction | +379.7R | +46.4R | +609.2R | 5 | +121.8R | over +560R, every year positive |
| N88 Keltner pyramid plus Camarilla and Williams breakouts | +350.8R | +4.0R | +514.2R | 4 | +128.6R | survived |
| N89 N62 plus noise-area and Bollinger breakouts | +487.7R | +21.6R | +768.1R | 6 | +128.0R | over +560R, every year positive |
| N90 Slow Keltner pyramid plus z-score | +396.8R | −6.7R | +601.0R | 4 | +150.2R | over +560R |
| N91 N74 with its adds half a move out of the money | +432.7R | +28.7R | +689.0R | 5 | +137.8R | over +560R, every year positive |
| N92 N91 plus Bollinger breakouts | +523.3R | +19.4R | +817.0R | 6 | +136.2R | over +560R, every year positive |
| N93 N74 with every option half a move out of the money | +453.8R | −3.4R | +670.7R | 5 | +134.1R | over +560R |
| N94 Turtle Keltner pyramid with its adds half a move out | +376.4R | +12.3R | +600.7R | 4 | +150.2R | over +560R, every year positive |

- **Seventeen of the twenty clear +560R,** fifteen with every year positive. Totals grow with the options held, from +601R with four open (N90, N94) to +999R with seven (N82); the two eight-option stacks made less than N82.
- **Per slot, none beats N21’s +186.6R.** The best of round 5 per option slot are N94 and N90, +150.2R with four open.
- **The direction filter did not raise R per option.** N86, N21 with it, made +121.3R in 2024 against N21’s +125.6R and was killed; over the full window it made +175.8R against +186.6R, with a better 2026 (+13.6R against +0.5R). N87, N74 with it, made +609.2R against +629.1R, again with a better 2026.
- **Cheaper adds helped again.** N74 with its adds half a move out (N91) made +689.0R against +629.1R; N55 with them (N94) +600.7R against +528.6R. Every option half a move out (N93) made +670.7R but lost money in 2026.

### Round 4: more options on the same signals (goal +320R)

Round 3’s lesson was that totals rise when a strategy holds more options on its strongest signals. Round 4 wrote 20 strategies that push it, all before any of them ran: the Turtles’ rule of adding one unit every half ATR up to four (Curtis Faith, *Way of the Turtle*), the same on the z-score and Bollinger bands, adds bought further out of the money, a fast and a slow channel, and up to five playbooks side by side.

| Strategy | 2024 | 2026 | **Jan 2024 – Nov 2026** | Open at once | Per option slot | Result |
| --- | --- | --- | --- | --- | --- | --- |
| N55 Turtle pyramid on Keltner: a unit every half ATR, up to four | +311.9R | +18.1R | +528.6R | 4 | +132.1R | survived |
| N56 Keltner, z-score and noise-area breakouts side by side | +288.8R | +14.1R | +439.1R | 3 | +146.4R | survived |
| N57 N54's Keltner pyramid plus z-score momentum | +318.3R | +17.2R | +518.8R | 4 | +129.7R | survived |
| N58 Z-score Turtle pyramid: 0.65, 1.0, 1.3 and 1.6 | +239.9R |  |  |  |  | killed |
| N59 Bollinger Turtle pyramid: 2, 2.5, 3 and 3.5 standard deviations | +234.4R |  |  |  |  | killed |
| N60 Keltner pyramid plus noise-area breakouts | +247.7R |  |  |  |  | killed |
| N61 Keltner pyramid plus Camarilla breakouts | +266.1R | +10.6R | +408.1R | 3 | +136.0R | survived |
| N62 Keltner and z-score, each with its pyramid add | +328.6R | +18.9R | +529.8R | 4 | +132.4R | survived |
| N63 Fast and slow Keltner channels with a 3-ATR add | +260.4R | +26.3R | +458.3R | 3 | +152.8R | survived |
| N64 Keltner pyramid with the adds half a move out of the money | +269.6R | +15.2R | +436.5R | 3 | +145.5R | survived |
| N65 Donchian pyramid: 20-, 40- and 80-candle breakouts | +262.3R | −22.6R | +381.4R | 3 | +127.1R | survived |
| N66 Keltner pyramid plus Elder impulse | +264.6R | −61.3R | +280.1R | 3 | +93.4R | survived |
| N67 Keltner pyramid plus Larry Williams' volatility breakout | +263.8R | +8.5R | +410.8R | 3 | +136.9R | survived |
| N68 Four signals: Keltner, z-score, noise area and Bollinger | +379.3R | +4.7R | +567.1R | 4 | +141.8R | over +560R, every year positive |
| N69 Keltner pyramid plus the opening range with the trend | +208.2R |  |  |  |  | killed |
| N70 Keltner at 3 ATR on its own | +53.5R |  |  |  |  | killed |
| N71 Extreme Keltner pyramid: 3, 4 and 5 ATR | +134.7R |  |  |  |  | killed |
| N72 Z-score pyramid plus noise-area breakouts | +218.1R |  |  |  |  | killed |
| N73 Keltner and z-score pyramids together: five units | +373.3R | +19.6R | +601.6R | 5 | +120.3R | over +560R, every year positive |
| N74 Keltner pyramid, z-score and noise-area breakouts | +386.9R | +29.3R | +629.1R | 5 | +125.8R | over +560R, every year positive |

- **Seventeen of the twenty cleared round 4’s +320R goal,** sixteen with every year positive. Their totals grow with the most options they hold: from +335R with three open to +629R with five.
- **The add alone is weak.** N70, the 3-ATR Keltner add on its own, made +53.5R in 2024 and was killed. Stacked on the 2-ATR base it adds about +118R over three years.
- **Per slot, none beats N21’s +186.6R.** The best of round 4 per option slot is N63 (+152.8R, three open); the top 5 make +120R to +142R.
- **Not every signal adds.** Elder’s impulse beside the Keltner pyramid (N66) lost 61.3R in 2026, and the Donchian pyramid (N65) lost 22.6R.

### Round 3: popular rules and position rules (goal +200R)

Round 3 kept the engine, the option model, the costs, and round 2’s lessons: buy 0.25 expected moves out of the money, enter from 10:00 to 15:00, sell by 15:30.

**The popular rules, alone, did not clear the kill line.** None of the 19 well-known rules (N28–N46) made +115R in 2024:

| Kind | Rules | 2024 |
| --- | --- | --- |
| Channel and band breakouts | Bollinger (N29), Camarilla (N38), floor pivots (N37), Larry Williams’ volatility breakout (N36), Donchian / Turtle (N28), TTM Squeeze (N30), NR7 opening range (N39) | +90.5R down to +30.8R |
| Trend and momentum indicators | Elder impulse (N41), Ichimoku (N44), RSI range shift (N32), Parabolic SAR (N34), regression t-stat (N40), MACD (N31), Hull MA (N42), ADX/DMI (N33), Heikin-Ashi (N35) | +85.5R down to +21.9R |
| Mean reversion and VWAP | Gap fill fade (N45), Connors RSI(2) pullback (N46), TWAP reclaim (N43) | +8.5R down to −34.6R |

**Round 2’s winners with a filter or a time stop did not improve.** The Choppiness Index filter left N21 at +184.8R with a losing 2026 (N47). A 45-minute time stop left N26 at +94.9R in 2024, killed (N49).

**A second playbook or a pyramid add did.** In the first batch, adding a second Keltner option at 3 ATR took N21 from +186.6R to +304.8R (N48), and pairing N21 with the z-score made +328.8R (N50). The second batch, written after the first had run, tried the same on other signals: an add at 4 ATR as well (N54, +376.6R), N21 with noise-area breakouts (N53, +296.9R), the z-score with an add at 1.3 (N51, +225.0R) and Bollinger bands with an add at 3 standard deviations (N52, +218.0R). All of them cleared the goal, and every one holds more than one option at a time.

## Round 2: the search

Round 1’s survivors topped out at N04’s +200.4R, with a losing 2026. Round 2 searched new signals and rules on the full window. Each variant was run once and logged under its tag, whether it went anywhere or not.

| Family | Variants | Best total | Kept as |
| --- | --- | --- | --- |
| Z-score of the move since the open | 22 | +144.7R (Z12) | N23 (Z12), N26 (Z21), inside N27 |
| Opening range and initial balance | 15 | +164.1R (OR15d) | N22 (OR15w), inside N27 |
| Keltner channel | 4 | +221.6R (KC1, window bug) | N21 (KC1w) |
| NasdaqBacktests’ five conditions | 7 | +85.1R (FC6) | inside N24, N25 |
| EMA cross | 5 | +124.0R (EC1w) | inside N24 |
| Supertrend | 6 | +117.8R (ST3) | — |
| Two-playbook portfolios | 9 | +219.6R (ZP4) | N24 (FP2), N25 (FP3), N27 (ZP4) |
| Session efficiency ratio break | 2 | +72.0R (ER1) | — |
| Prior-day high/low break | 3 | +46.9R (PD1) | — |
| N04’s reversal, re-shaped | 2 | +105.9R (REV15) | — |
| Last half hour (Gao et al.) | 2 | −56.8R (LH1) | — |

KC1’s +221.6R was a bug: four new families did not apply the 10:00–15:00 entry window. Fixed, the same rule is KC1w, +186.6R, now N21. The buggy rows stay in the log and count as tries.

## The top 5, exactly

All five share NasdaqBacktests’ definitions:
- completed 5-minute candles, overnight history in the indicators;
- entries at the open of the minute after the signal candle closes, from 10:00, the last signal before 15:00;
- full NYSE sessions only.

All five **buy one option at a time**: a call for a long signal, a put for a short one (N139: puts only), **0.25 expected moves out of the money**, sold at **15:30** at the latest. None has a stop on the option: the premium is the stop.

| Part | Rule |
| --- | --- |
| Keltner | EMA(n) ± 2 × ATR14 of 5-minute candles, ATR the simple average of true range. A close above the upper line buys the call, below the lower line the put; a close back through the EMA sells it. Re-armed after a close back inside the channel. N21 uses n = 20. |
| Shared slot | Several channels take turns in one option slot. A signal that finds the slot taken is skipped; at the same minute, the channel listed first wins. |
| Day’s direction | The standardised move since the open: ln(close ÷ 09:30 open) over VXN’s expected move to that minute on the variance clock. A long only while it is above 0, a short only while it is below 0 (N126, N129). |
| Choppiness | Dreiss’ Choppiness Index on 14 five-minute candles: 100 × log10(sum of 14 true ranges ÷ (14-candle high − low)) ÷ log10(14). Entries only while it is under 50 (N140). |
| Strike | Expected move = spot × at-the-money vol × √(variance left to 16:00). Strikes rounded to $1. |
| Costs | $0.01 half bid/ask plus $0.40 commission and fees per contract, on each side ($0.014 per option per side). |

| Strategy | Signals | Strike | Options open |
| --- | --- | --- | --- |
| **N139** | Keltner on EMA30, short signals only: it buys puts, never calls. | 0.25 out | 1 |
| **N129** | Keltner on EMA30, then EMA40, then EMA20, sharing one slot, each with the day’s direction. | 0.25 out | 1 |
| **N115** | Keltner on EMA30. | 0.25 out | 1 |
| **N126** | Keltner on EMA30, with the day’s direction. | 0.25 out | 1 |
| **N140** | Keltner on EMA30, entries only while the Choppiness Index is under 50. | 0.25 out | 1 |

## How a backtest runs

```mermaid
flowchart TB
    DATA["Nasdaq-QQQ-Options-Data<br/>rebuild.py"] -->|"qqq_m1.pkl · daily.csv · OPRA grid"| OB["../OptionsBacktests/data<br/>(or QQQ_DATA)"]
    OB --> PREP["engine.prepare()<br/>M5 candles · sessions · realised variance"]
    CLK["data/vol_profile.json<br/>the variance clock"] --> PREP
    PREP --> ENG["engine.run(strategy)<br/>signals · strike · option value each minute"]
    SRCH["search.py (round 2)<br/>77 variants → results/search.jsonl"] -->|"picks N21–N27"| STR
    ENG --> SRCH
    STR["strategies.py<br/>140 strategies, in the order written"] --> RUN["run.py<br/>kill rule +92R a slot in 2024 · then to Nov 2026, no losing year"]
    ENG --> RUN
    RUN --> RES["results/results.json<br/>all 140 · the top 5"]
    RES --> VER["verify.py<br/>stress · coin flips · bootstrap · DSR"]
    RES --> HOLD["holdout.py<br/>2020–2023, once"]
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
3. **Walk each session.** One position at a time per playbook, and at most `max_open` options across playbooks when a strategy sets a cap. At a signal the engine picks the strike, prices the option, and values it at every minute’s open, high, low and close until the exit.
4. **Measure.** Each trade records its strike, premium, exit value, R and exit reason, and its minute-by-minute mark-to-market, so drawdown includes open losses. The marks of overlapping options add up.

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
| 0.25 moves out (N115, N106, N124, N121) | 564 | +0.106 / +0.108 | −0.011 / −0.024 | 1.06 |
| 0.5 moves out (N125) | 564 | +0.146 / +0.150 | +0.016 / −0.067 | 1.12 |
| 1 move out | 555 | +0.213 / +0.268 | −0.233 / −0.303 | 1.26 |

- **At the top 5’s strikes, the model’s R is within 0.004R a trade of the real R** (0.002R at a quarter move, 0.004R at half). One move out it is kinder by 0.055R.
- **The model is not cheap.** It prices calls at or above the real ask (median 1.03× at the money, 1.26× one move out).
- **What the free data cannot check:** puts (the grid has calls only), which make nearly all of the top 5’s profit; exits before expiry, which is how every top-5 trade ends; and the price level before November 2025. End-of-day one-day options sat at 0.82 × VXN in 2024 and 0.76 in 2026, so the volatility × 1.1 stress is the fair test for 2024.

## Fills, costs and measurement

| Item | Model |
| --- | --- |
| Entry | Model mid at the open of the minute after the signal candle, plus $0.01 half bid/ask and $0.40 per contract. |
| Mark | Model value at every minute’s close, with that minute’s volatility, same-day factor and sticky-strike smile. |
| Option stops and targets | Checked on the option’s value at the minute’s high and low (its worst and best price). They fill at the level, or at the minute’s open if it gapped past. |
| Time stop | An option still worth less than its entry this many minutes after entry is sold at that minute’s open (N49 only). |
| Position cap | A strategy with several playbooks can cap the options open across them; a signal that finds every slot taken is skipped, and the playbook listed first wins a tie. A skipped trade leaves its playbook’s later trades as simulated. |
| Exit | Model value at the exit minute less the same costs. A bought option not worth its closing costs is left to expire; held to 16:00, it settles at intrinsic value. |
| R, bought | (proceeds − premium) ÷ premium, costs included: never below −1R, no cap above. |
| R, sold | (credit − buy-back) ÷ 1R, with 1R = (stop − 1) × credit + both sides’ costs. The worst sold trade lost 1.02R. |
| Drawdown | Peak to trough of equity marked at every minute close, open options included; overlapping options add up. |

## The verification suite

[`verify.py`](verify.py) runs these on the top 5 and writes [`results/verify.json`](results/verify.json); [`holdout.py`](holdout.py) writes [`results/holdout.json`](results/holdout.json):

| Test | What it asks |
| --- | --- |
| Hold-out | 2020–2023, run once on the top 5 after round 7 had run (2019 was dropped in round 7). |
| Costs | $0.02 half spreads with $0.65 fees; $0.05 half spreads (a fast market); a $0.005 / $0.10 low-cost broker. |
| Volatility level | Every option priced at 0.9×, 1.1× and 1.2× the calibrated volatility. |
| Opening volatility | 09:35 volatility 20% above the 10:00 level (real quotes start at 10:00); the top 5 enter at 10:00 or later, so this changes nothing. |
| Smile and wings | Flat smile, 1.5× the smile, the one-day put wing (c = 0.06), a flat call wing. |
| Strike | One step (0.25 expected moves) nearer and further. |
| Exit time | 15:00 and 15:55 against the base 15:30. |
| Coin flips | 200 runs with a random direction at the same entries. |
| Weekly bootstrap | 10,000 resamples of weeks; 95% range of R per trade, for 2024–2026 and for 2025–2026 alone. |
| Deflated Sharpe | Bailey & López de Prado, at 210 trials (round 1’s 20, round 2’s 77 searched variants, rounds 3 to 7’s 113) and 200. |

## Results in detail

### By year

<p align="center">
  <img src="docs/assets/yearly.png" alt="Net R by year 2024, 2025 and 2026 for the top 5" width="900">
</p>

Each strategy earns most in 2024 and about half to three fifths of that in 2025 (N139 four fifths). 2026 is the thin year: +2.7R (N115) to +35.9R (N139).

### Under stress

<p align="center">
  <img src="docs/assets/stress.png" alt="Net R under every stress test for the top 5: green over +160R, teal positive, red a loss" width="900">
</p>

| Stress, Jan 2024 – Nov 2026 net R | N139 | N129 | N115 | N126 | N140 |
| --- | --- | --- | --- | --- | --- |
| Base (calibrated model) | **+224.4R** | **+222.5R** | **+217.1R** | **+209.9R** | **+209.1R** |
| $0.02 half spread and $0.65 fees | **+201.3R** | **+181.0R** | +173.6R | **+170.2R** | **+168.5R** |
| $0.05 half spread and $0.65 fees (a fast market) | +150.2R | +89.3R | +77.7R | +82.7R | +78.9R |
| Low-cost broker ($0.005, $0.10) | **+239.7R** | **+250.1R** | **+246.1R** | **+236.3R** | **+236.2R** |
| Volatility × 0.9 | **+284.9R** | **+335.7R** | **+321.9R** | **+307.2R** | **+304.4R** |
| Volatility × 1.1 | **+169.4R** | +134.4R | +128.6R | +129.3R | +126.3R |
| Volatility × 1.2 | +127.1R | +65.4R | +57.2R | +62.0R | +57.6R |
| Opening volatility 20% dearer | **+224.4R** | **+222.5R** | **+217.1R** | **+209.9R** | **+209.1R** |
| Flat smile | **+240.5R** | **+228.7R** | **+229.1R** | **+223.1R** | **+221.7R** |
| 1.5 × the smile | **+222.3R** | **+224.7R** | **+217.4R** | **+209.6R** | **+208.9R** |
| One-day put wing (c = 0.06) | **+233.2R** | **+226.4R** | **+224.8R** | **+218.4R** | **+217.3R** |
| Flat call wing | **+224.3R** | **+220.0R** | **+214.3R** | **+207.1R** | **+206.3R** |
| Strike 0.25 nearer | +155.1R | **+168.8R** | +157.6R | +159.5R | +156.5R |
| Strike 0.25 further | **+240.4R** | **+233.5R** | +218.4R | **+218.9R** | +209.3R |
| Exit 15:00 | **+180.6R** | **+176.6R** | **+182.6R** | **+171.5R** | **+179.4R** |
| Exit 15:55 | **+175.4R** | +156.8R | +147.1R | +150.8R | +139.9R |

Bold marks a run that still clears +160R a slot with every year positive.
- **All five hold with a low-cost broker, every smile and wing test, volatility × 0.9 and an exit at 15:00.**
- **Costs and option prices separate them.** With $0.02 half spreads and $0.65 fees, N139, N129, N126 and N140 stay bold (+168R to +201R); N115’s 2026 turns negative. With options 10% dearer only N139 stays bold (+169.4R); the others fall to +126R to +134R. $0.05 half spreads take all five under the goal, N139 least (+150.2R).
- **The strike matters both ways.** Nearer the money only N129 stays bold (+168.8R). Further out, N139, N129 and N126 rise and stay bold; N115 and N140 turn 2026 negative.
- **Holding to 15:55 costs 59R to 70R;** N139 loses 49R and stays bold.

### Luck tests

<p align="center">
  <img src="docs/assets/random-direction.png" alt="Histograms of 200 coin-flip runs for each of the top 5 with each strategy's result marked" width="900">
</p>

On the same entries, the direction call adds +104R to N139 (+224.4R against a +120.8R coin-flip median), +115R to N129, +120R to N115, +110R to N126 and +119R to N140. All five beat all 200 coin-flip runs.

## What moved the results

1. **Every losing year was 2026, and the day’s direction and puts only fixed it.** Of the 48 strategies that passed 2024, 25 lost money in 2026 and none in 2025. Taking breakouts only in the day’s direction raised 2026 from +2.7R (N115) to +13R to +15R (N126, N129); buying only puts, to +35.9R (N139).
2. **Filters on the session or the market failed 2024** (round 7): high VXN, the efficiency ratio, the 20-session trend and one trade a session all fell under +92R a slot.
3. **R per option slot rose with a slower average, not with more options.** Keltner on EMA30 or EMA40 earned +207R to +217R a slot alone, against +186.6R on EMA20; sharing one slot between the slow and standard channels made up to +231.7R. Every multi-option stack of rounds 3–5 earned less per slot than N21 alone.
4. **A shared cap on options did not help.** A weaker signal that filled the slot first blocked the breakouts that paid; seven signals in one slot made +82.9R in 2024.
5. **The setting matters.** EMA30 and EMA40 cleared the goal; EMA50 and EMA60 did not pass the kill line. A strike half a move out raised the totals and turned 2026 negative for every strategy that used it.
6. **Puts did the work, and puts are the unchecked part of the model.** N115’s puts made +227.9R and its calls −10.9R; N139, puts only, is the best per slot. The real-money check covers calls only.
7. **The same few days pay.** Each strategy’s 5 best days are 44–53% of its total; four of the five correlate at 0.96–0.99.
8. **Cutting a loser at the average, not at a stop.** Every Keltner strategy sells on the first close back through its average: many small losses, and the options held to 15:30 earn the profit.
9. **Popular indicators alone did not get there** (round 3), **trailing and time stops did not help** (rounds 3 and 7), and **selling naked 0DTE premium did not pay** (round 1).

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
| Verdict | Headline metrics for the selected strategy, the bottom line, the top 5 side by side, the equity curve against the goal and kill line, results by period, net R by year, and the 2020–2023 hold-out. |
| All 140 | Every strategy’s 2024 result per slot against the kill line, its total if it survived, its round, trade type and source; then every variant round 2 searched, best first. |
| Robustness | The real-money check, then every stress test with a bar against +160R, by family. |
| Luck tests | Coin-flip histogram, weekly bootstrap (2024–2026 and 2025–2026 alone), deflated Sharpe, how the strategy trades, and the distribution of R per option. |
| Trades | Every option, filterable by year, type, result and playbook. Click one to draw that session’s QQQ candles with EMA16, the noise band, the strike, entry and exit. Deep link: `#trades=2024-04-04`. |
| Rules and data | The selected strategy’s exact rules, the protocol and the data sources. |

The **strategy picker** switches every tab. Add `?s=N115` to the URL to open on a strategy. The session chart always draws the noise band and EMA16; the Keltner channel and the z-score are not drawn.

<p align="center">
  <img src="docs/assets/dashboard-all.png" alt="Dashboard All 140 tab: every strategy's 2024 result against the kill line and its total if it survived" width="900">
</p>

| Endpoint | Behaviour |
| --- | --- |
| `GET /dashboard.json` | Everything the UI shows, written by `report.py`. |
| `GET /api/day?key=N115&date=YYYY-MM-DD` | QQQ M5 candles, EMA16, noise band, VXN and the strategy’s options for one full session. |

Without downloaded market data, the dashboard shows the committed results; `/api/day` returns 503 with instructions.

## Data

| Input | Source | Coverage |
| --- | --- | --- |
| QQQ minute bars | NAS100 bid bars from NasdaqBacktests (HistData, gaps filled from Dukascopy), scaled to QQQ by the previous session’s NAS100/QQQ close ratio | 2 Jan 2019 – 13 Nov 2026 |
| | Real QQQ 1-minute bars from Yahoo Finance | 13 Nov – 8 Dec 2026 |
| VXN and QQQ daily closes | Yahoo Finance | Dec 2018 – Dec 2026 |
| OPRA 0DTE call asks (calibration and real-money check) | [aymanokoji/0DTE_QQQ_OPTIONS](https://github.com/aymanokoji/0DTE_QQQ_OPTIONS), built from Databento OPRA | 96 sessions, Nov 2025 – Jun 2026 |

All of it is built by OptionsBacktests’ `fetch_data.py` and published month by month in [Nasdaq-QQQ-Options-Data](https://github.com/Darthh/Nasdaq-QQQ-Options-Data). The engine reads `../OptionsBacktests/data/` (or the folder in `QQQ_DATA`); only the variance clock, `data/vol_profile.json`, is committed here.

**Untraded sessions:** 10 sessions in the 2024–2026 test span are short in both minute feeds and are not traded (7 Mar, 12 Aug and 26 Aug 2024; 1 Jul, 27 Aug and 26 Sep 2025; 24 Mar, 28 May, 5 Jun and 8 Jun 2026); 714 are tradable. In the 2020–2023 hold-out, 6 are short (9, 12, 16 and 18 Mar 2020; 2 Jun and 7 Aug 2023), leaving 994 tradable sessions. They are listed in [`data/sources.json`](data/sources.json). Four of the March 2020 crash’s biggest days are among them.

## Repository map

```text
NakedOptionsBacktests/
├── engine.py            option model, single-option and pair pricing, the trade loop, portfolios, statistics
├── strategies.py        all 140 strategies, in the order written, with the idea, source and exact rules of each
├── search.py            round 2: every searched variant, by batch -> results/search.jsonl
├── run.py               the kill-rule protocol and the ranking -> results/results.json
├── verify.py            stress and luck tests for the top 5 -> results/verify.json
├── holdout.py           the top 5 on 2020-2023, once -> results/holdout.json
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
python run.py             # the kill-rule protocol for all 140 strategies (about three minutes)
python verify.py          # stress and luck tests for the top 5 (about 40 minutes)
python holdout.py         # the top 5 on 2020-2023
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
| `python run.py [N115 N125 ...]` | Run the protocol for all strategies, or only the named ones; write every row and the top 5 to `results/results.json`. |
| `python search.py <batch> [...]` | Run round 2’s named batches and append each new variant to `results/search.jsonl`; `--count` prints how many have been tried. |
| `python verify.py [N115 ...]` | Stress and luck tests (the top 5 by default); entries in `results/verify.json` are replaced by key. |
| `python holdout.py` | The top 5 on January 2020 – December 2023. |
| `python realcheck.py` | Single calls at real OPRA asks against the model. |
| `python report.py` | Rebuild `results/dashboard.json` and the charts in `docs/assets/`. |
| `python export_site.py --site <web root>` | Write the 12 signals' rules and results (the best of each kind plus round 7's N139, N129, N126 and N140), and a test fixture, for [feargreedflow.com](https://feargreedflow.com/signal-lab)'s Signal lab and GEX 1m chart. |
| `python test_engine.py` | Put-call parity, intrinsic value, no strike arbitrage, bought options never below −1R, stops fill at their level or worse, one position at a time, and the newer signals stay inside their window. |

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

- **140 strategies and 77 searched variants.** The top 5 come out of 210 tries on one window, and round 7 was written around round 6’s best. The deflated Sharpe counts them; the hold-out is the honest test, and it was not fully blind.
- **One setting carries it.** All five use the EMA30 channel; EMA50 and EMA60 failed in round 6. Another window could prefer another length.
- **Puts carry the totals and are not checked.** N139 trades nothing else, and the other four make nearly all of their R on puts. The real-money check holds calls only; put prices come from the calibrated put wing through put-call parity, including on the sharpest down days.
- **Modelled options.** The intraday calibration covers 96 sessions from November 2025 to June 2026, calls only, from 10:00. Earlier years’ price level and exits before expiry are extrapolated. With options 10% dearer only N139 keeps +160R a slot; with $0.02 spreads N115’s 2026 turns negative.
- **A thin 2026.** Every year positive is now the rule, but four of the five made +2.7R to +14.9R in 2026, a few trades’ worth. The hold-out no longer includes 2019, the one year round 6’s top 5 all lost.
- **One bet, not five.** Four of the top 5 win and lose on the same days (daily correlation 0.96–0.99); N139 correlates at 0.81–0.85 with them.
- **A slower stretch.** From May 2025 to November 2026 four of the top 5 made +19R to +32R each; N139 made +76R.
- **Fills at model mid ± costs.** Real fills on a fast trend day can be worse than a $0.01 half spread; the $0.05 stress is the check.
- **Equity from a CFD.** Minute bars are NAS100 CFD bid prices scaled to QQQ until 13 November 2026.

## Sources

- C. Zarattini, A. Aziz & A. Barbon (2024), *Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)*, SSRN 4824172. The noise area.
- L. Gao, Y. Han, S. Z. Li & G. Zhou (2018), *Market intraday momentum*, Journal of Financial Economics 129(2).
- G. Baltussen, Z. Da, S. Lammers & M. Martens (2021), *Hedging demand and market intraday momentum*, Journal of Financial Economics 142(1).
- C. Zarattini & A. Aziz (2023), *Can Day Trading Really Be Profitable?*, SSRN working paper. The opening-range breakout.
- T. Crabel (1990), *Day Trading with Short Term Price Patterns and Opening Range Breakout*. The opening range and NR7.
- C. W. Keltner (1960), *How to Make Money in Commodities*. The channel, here in its later ATR form.
- J. W. Wilder (1978), *New Concepts in Technical Trading Systems*. RSI, ADX/DMI, Parabolic SAR, ATR.
- J. Bollinger (2001), *Bollinger on Bollinger Bands*. J. Carter (2005), *Mastering the Trade*. The squeeze.
- C. Faith (2007), *Way of the Turtle*. The Donchian breakout and the unit-every-half-ATR pyramid.
- A. Elder (2002), *Come Into My Trading Room*. The impulse system.
- L. Williams (1999), *Long-Term Secrets to Short-Term Trading*. The volatility breakout.
- L. Connors & C. Alvarez (2008), *Short Term Trading Strategies That Work*. RSI(2).
- C. Brown (1999), *Technical Analysis for the Trading Professional*. RSI ranges.
- P. J. Kaufman (1995), *Smarter Trading*. The efficiency ratio.
- D. Bailey & M. López de Prado (2014), *The Deflated Sharpe Ratio*, Journal of Portfolio Management 40(5).
- NasdaqBacktests: [github.com/Darthh/NasdaqBacktests](https://github.com/Darthh/NasdaqBacktests). OptionsBacktests: [github.com/Darthh/OptionsBacktests](https://github.com/Darthh/OptionsBacktests).

## Contributing and license

Issues and pull requests are welcome. Add a strategy by appending it to `strategies.py` with its reasoning before its first run, log searched variants through `search.py`, and keep the kill rules (+92R a slot in 2024, and no losing year). MIT, see [LICENSE](LICENSE). Research only; not financial advice.
