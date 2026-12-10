<p align="center">
  <img src="docs/assets/dashboard-verdict.png" alt="NakedOptionsBacktests dashboard: verdict tab with the top 5 naked 0DTE strategies, their yearly results, the equity curve against the +200R goal and the 2019-2023 hold-out" width="900">
</p>

<h1 align="center">NakedOptionsBacktests</h1>

<p align="center"><strong>Can a single same-day QQQ option, bought or sold naked, earn +115R in 2024 and +200R from January 2024 to November 2026?</strong><br>54 strategies in three rounds. Eight clear both bars, seven of them with every year positive, and the top 5 are positive on 2019–2023, five years no test saw before they were written. But the top 5 are close to one strategy, a Keltner or z-score breakout bought in puts on fast down days. With options priced 10% dearer, only N54 and N48 keep +200R, and all five lose money in 2026.</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-22c3ab" alt="MIT license"></a>
  <img src="https://img.shields.io/badge/Python-%3E%3D3.10-333333" alt="Python 3.10 or newer">
  <img src="https://img.shields.io/badge/options-modelled%2C_checked_on_real_OPRA_quotes-22c3ab" alt="Option prices modelled, checked on real OPRA quotes">
  <img src="https://img.shields.io/badge/goal-%2B200R%2C_kill_line_%2B115R_in_2024-333333" alt="Goal +200R, kill line +115R in 2024">
  <img src="https://img.shields.io/badge/status-research_only-dca94c" alt="Research only">
</p>

[OptionsBacktests](https://github.com/Darthh/OptionsBacktests) traded [NasdaqBacktests](https://github.com/Darthh/NasdaqBacktests)’ rules as same-day (0DTE) QQQ **debit spreads**. This repository trades them, and many other rules, as **naked 0DTE options**: a call or put bought on its own, with no short leg to cap the gain, or an option sold with nothing to cap the loss. It ran in three rounds:
- **Round 1, written first (N01–N20).** 20 strategies, with their rules, strikes and exits, went into [`strategies.py`](strategies.py) before the first one ran, and none was changed after. Then the kill line was +25R; 8 survived and none reached OptionsBacktests’ goal of +160R with every year positive. Their 2025–2026 results are in the [first README](https://github.com/Darthh/NakedOptionsBacktests/blob/fd9ba64/README.md).
- **Round 2, a search (N21–N27).** [`search.py`](search.py) tried **77 variants** of 10 signal families and logged every one in [`results/search.jsonl`](results/search.jsonl), as the bar rose from +140R to +180R with every year positive. Seven were kept.
- **Round 3, written in two batches (N28–N54).** 23 strategies written before any of them ran: 19 popular quant and trading-desk rules, and round 2’s winners with a filter, a time stop, a pyramid add or a second playbook. After they ran, 4 more tried the pyramid add on the other strong signals.

**The bars now.** A strategy must earn **+115R in 2024** or it is killed and never run on 2025–2026. The goal is **+200R summed over January 2024 to 30 November 2026**. Every year positive ranks first but is not required. The top 5 are the survivors over +200R with every year positive, then the rest, each by net R.

**1R** for a **bought** option is the premium paid, costs included: the most a trade can lose. For a **sold** option it is the loss at the option stop, (stop − 1) × credit plus both sides’ costs; a jump through the stop can lose more. Every strategy in the top 5 buys.

**Status: research.** QQQ option prices are **modelled** with OptionsBacktests’ calibration (9,544 real OPRA 0DTE quotes), and checked here against single calls bought at real OPRA asks ([the option model](#the-option-model)). The results describe one model on one dataset, after 124 tries. They are not a forecast, a trading recommendation or financial advice.

## Contents

- [The verdict](#the-verdict)
- [The hold-out: 2019–2023](#the-hold-out-20192023)
- [All 54 strategies](#all-54-strategies)
- [Round 3: popular rules and position rules](#round-3-popular-rules-and-position-rules)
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

**Eight strategies clear +115R in 2024 and +200R in total; seven of them are positive in every year.** The top 5 are N54, N50, N48, N53 and N51. Four of them contain round 2’s Keltner breakout (N21), and two of those are the same rule with extra options added on bigger moves. The other three that clear both bars are N27 (+219.6R), N52 (+218.0R) and N04 (+200.4R, with a losing 2026).

| Strategy | 2024 (kill test) | 2025 | 2026 to 30 Nov | **Jan 2024 – Nov 2026** | PF | Max DD | Win rate | Open at once | Hold-out 2019–2023 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **N54** Keltner breakouts with two pyramid adds, at 3 and 4 ATR | +223.8R | +137.1R | +15.7R | **+376.6R** | 1.66 | 48.3R | 29% | up to 3 | +405.2R |
| **N50** Keltner plus z-score momentum | +220.1R | +106.7R | +2.0R | **+328.8R** | 1.43 | 50.2R | 29% | up to 2 | +459.2R |
| **N48** Keltner breakouts with a pyramid add at 3 ATR | +179.1R | +110.6R | +15.0R | **+304.8R** | 1.56 | 44.1R | 28% | up to 2 | +358.5R |
| **N53** Keltner breakouts plus noise-area breakouts | +194.3R | +90.1R | +12.5R | **+296.9R** | 1.50 | 47.9R | 27% | up to 2 | +343.9R |
| **N51** Z-score momentum with a pyramid add at 1.3 | +149.5R | +71.7R | +3.9R | **+225.0R** | 1.42 | 48.4R | 32% | up to 2 | +392.5R |

**How to read it:**
- **Each is a strategy of round 3, built on round 2’s winners.** N54 and N48 are N21’s Keltner breakout with pyramid adds at 3 and 4 ATR. N50 runs N21 beside N26’s z-score momentum, N53 runs it beside noise-area breakouts, and N51 is the z-score with its own pyramid add.
- **They were written before they ran, but not before 2024–2026 was known.** Their building blocks were picked on this window in round 2, so 2025–2026 are not a clean test. 2019–2023 is the better one.
- **"Open at once"** is the most options held at the same moment. All five run two or three playbooks side by side, so they can have 2R or 3R at risk. Their adds often open on the same candle as the first option, so part of every total comes from simply holding more options on the biggest candles.

**What holds and what doesn’t:**

| Strategy | Net R | Coin flips at or above | Coin-flip median | Bootstrap R/trade 2024–26 | Same, 2025–26 only | Deflated Sharpe (124 trials) | Options 10% dearer | $0.02 half spread + $0.65 fees | Without the best 20 trades |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **N54** | +376.6R | 0 of 200 | +195.1R | +0.077 to +0.455 | −0.015 to +0.376 | 0.0% | +264.7R | +318.1R | +58.9R |
| **N50** | +328.8R | 0 of 200 | +180.4R | +0.065 to +0.329 | −0.039 to +0.253 | 0.0% | +177.1R | +268.8R | +46.9R |
| **N48** | +304.8R | 0 of 200 | +152.2R | +0.065 to +0.387 | −0.024 to +0.335 | 0.0% | +202.1R | +250.4R | +11.3R |
| **N53** | +296.9R | 0 of 200 | +129.2R | +0.069 to +0.333 | −0.037 to +0.271 | 0.0% | +183.7R | +241.1R | +24.4R |
| **N51** | +225.0R | 3 of 200 | +145.4R | +0.057 to +0.400 | −0.067 to +0.327 | 0.0% | +108.0R | +196.7R | +25.9R |

- **The direction call beats chance, but buying options at those moments paid either way.** On the same entries with a coin choosing call or put, N54, N50, N48 and N53 beat all 200 runs, N51 197. The coin flips themselves earn a median of +129R (N53) to +195R (N54): 43% to 65% of each total comes from buying 0DTE options when these rules fire, whichever way.
- **The option price still decides it.** With every option 10% dearer, closer to where 2024’s real one-day options sat, N54 keeps +264.7R and N48 +202.1R; N50, N53 and N51 fall to +177.1R, +183.7R and +108.0R, and all five lose money in 2026. 20% dearer, N51 is near flat (+15.9R).
- **Costs matter less, except in a fast market.** $0.02 half spreads and $0.65 fees cost 28R to 60R. N54, N48 and N53 keep +200R with every year positive; N50 keeps +268.8R with a losing 2026, and N51 falls to +196.7R. $0.05 half spreads leave +117R to +189R, with a losing 2026 for all five.
- **The right tail is thick but carries them.** Without their 20 best trades, they keep +11R (N48) to +59R (N54).
- **2025–2026 alone are not distinguishable from zero, and the deflated Sharpe is 0.0%.** The bootstrap interval for 2025–2026 spans zero for all five. Counting all 124 strategies and variants tried, none of the five beats what the luckiest of 124 tries would show; 95% would be convincing.

<p align="center">
  <img src="docs/assets/equity-curve.png" alt="Cumulative R from January 2024 to 30 November 2026 for the top 5 naked 0DTE strategies, with the +115R kill line and the +200R goal" width="900">
</p>

**The money was made by April 2025.** Every curve climbs through 2024 and the April 2025 sell-off, then goes roughly flat. From 1 May 2025 to 30 November 2026, 19 months:

| Since 1 May 2025 | N54 | N50 | N48 | N53 | N51 |
| --- | --- | --- | --- | --- | --- |
| Net R | +37.1R | +12.3R | +31.0R | +10.1R | +2.4R |

**Five strategies, close to one bet.** Their daily results correlate at 0.73 to 0.99, and the 10 best days of the five together are 83% of their combined profit. Nearly all of it is made on **puts** on fast down days: N54’s puts made +343.1R and its calls +33.5R; N50’s puts +332.4R and its calls −3.6R. Puts are the part of the option model the real OPRA quotes here cannot check. One afternoon, 4 April 2024, gave N54 +88.6R, about a quarter of its total.

## The hold-out: 2019–2023

The same rules, strikes, exits and option model on 1,241 sessions from January 2019 to December 2023. No test or search ran on them before the top 5 were written.

<p align="center">
  <img src="docs/assets/holdout.png" alt="Net R by year 2019 to 2023 for the top 5" width="900">
</p>

| Strategy | 2019 | 2020 | 2021 | 2022 | 2023 | **2019–2023** | PF | Max DD | Options |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **N54** | −71.5R | +42.6R | +60.0R | +146.8R | +227.3R | **+405.2R** | 1.39 | 118.3R | 2,621 |
| **N50** | −50.8R | +52.6R | +50.6R | +202.6R | +204.3R | **+459.2R** | 1.33 | 101.8R | 3,091 |
| **N48** | −68.9R | +33.5R | +61.8R | +125.5R | +206.7R | **+358.5R** | 1.36 | 114.3R | 2,492 |
| **N53** | −56.3R | +39.6R | +53.5R | +134.3R | +172.7R | **+343.9R** | 1.31 | 84.0R | 2,759 |
| **N51** | −3.0R | +51.0R | +19.0R | +183.7R | +141.8R | **+392.5R** | 1.43 | 40.0R | 1,746 |

- **All five end positive on five unseen years, and all five lost money in 2019,** a calm rising year (N51 only 3.0R).
- **2022 and 2023 carry it.** The 2022 bear market and 2023’s rally give each strategy most of its hold-out total.
- **The hold-out drawdowns are deeper:** 84R to 118R for the four Keltner strategies, against 44R to 50R in 2024–2026. Only N51 stays at 40R.
- **Not fully blind.** Round 2 had run N21’s and N26’s hold-out before round 3 built on them, and both were positive. The top 5 themselves were run on 2019–2023 once, after all 27 round-3 strategies had run.
- **One caveat is shared with the main test.** The model’s price level was fitted on 2025–2026 quotes and reaches earlier years only through VXN, and 0DTE QQQ options did not trade every weekday before late 2022.

## All 54 strategies

<p align="center">
  <img src="docs/assets/scoreboard.png" alt="All 54 naked 0DTE strategies: 2024 net R against the +115R kill line, with the January 2024 to November 2026 total for the survivors and the +200R goal" width="900">
</p>

| Strategy | Round | Trade | 2024 (kill test) | 2025 | 2026 | Jan 2024 – Nov 2026 | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| N01 First half hour, at the money | 1 | bought | +52.2R |  |  |  | killed |
| N02 First half hour, half a move out, closed at 15:30 | 1 | bought | +87.8R |  |  |  | killed |
| N03 Stop-and-reverse (OptionsBacktests S29), a quarter move out | 1 | bought | +86.4R |  |  |  | killed |
| N04 Two playbooks (OptionsBacktests S30), a quarter move out (up to two open) | 1 | bought | +168.9R | +57.0R | −25.4R | +200.4R | over +200R |
| N05 Noise-area breakouts with a band exit | 1 | bought | +42.2R |  |  |  | killed |
| N06 NasdaqBacktests' five-condition entry with its ATR stop and trail | 1 | bought | +44.3R |  |  |  | killed |
| N07 Opening-range breakout at 09:35 | 1 | bought | +28.7R |  |  |  | killed |
| N08 Into-the-close momentum, held to expiry | 1 | bought | −6.4R |  |  |  | killed |
| N09 Gap and go | 1 | bought | +12.1R |  |  |  | killed |
| N10 Held trend, bought for the afternoon | 1 | bought | +0.3R |  |  |  | killed |
| N11 Volatility-expansion breakout | 1 | bought | +6.2R |  |  |  | killed |
| N12 Lottery ticket: first half hour, one move out, held to expiry | 1 | bought | +58.0R |  |  |  | killed |
| N13 First half hour with a double-or-half bracket | 1 | bought | +23.5R |  |  |  | killed |
| N14 Long straddle on fast mornings | 1 | bought pair | −1.6R |  |  |  | killed |
| N15 Sell the other side of the first half hour | 1 | sold | −2.0R |  |  |  | killed |
| N16 Sell against the stop-and-reverse direction | 1 | sold | −10.3R |  |  |  | killed |
| N17 Short strangle every day at 10:00 (benchmark) | 1 | sold pair | −18.0R |  |  |  | killed |
| N18 Calm-day short strangle | 1 | sold pair | +3.4R |  |  |  | killed |
| N19 Afternoon short straddle on range days | 1 | sold pair | −25.5R |  |  |  | killed |
| N20 Last-hour short strangle | 1 | sold pair | −8.1R |  |  |  | killed |
| N21 Keltner channel breakouts, out at the EMA | 2 | bought | +125.6R | +60.4R | +0.5R | +186.6R | survived |
| N22 15-minute opening-range breakouts, stop at the midpoint | 2 | bought | +72.0R |  |  |  | killed |
| N23 Standardised-move momentum, every 15 minutes | 2 | bought | +100.3R |  |  |  | killed |
| N24 NasdaqBacktests' five conditions plus an EMA cross (up to two open) | 2 | bought | +142.7R | +65.0R | −8.6R | +199.1R | survived |
| N25 NasdaqBacktests' five conditions plus noise-area breakouts (up to two open) | 2 | bought | +120.6R | +46.2R | +28.7R | +195.5R | survived |
| N26 Standardised-move momentum, threshold 0.65 | 2 | bought | +94.5R |  |  |  | killed |
| N27 Z-score momentum plus a trend-filtered 15-minute opening range (up to two open) | 2 | bought | +119.2R | +63.8R | +36.5R | +219.6R | over +200R, every year positive |
| N28 Donchian channel breakout (Turtle rules, on 5-minute candles) | 3 | bought | +79.1R |  |  |  | killed |
| N29 Bollinger band breakout, out at the middle band | 3 | bought | +90.5R |  |  |  | killed |
| N30 TTM Squeeze release | 3 | bought | +34.7R |  |  |  | killed |
| N31 MACD signal-line cross above or below zero | 3 | bought | +43.3R |  |  |  | killed |
| N32 RSI range shift: 60 in, 50 out | 3 | bought | +57.0R |  |  |  | killed |
| N33 ADX/DMI trend start | 3 | bought | +29.2R |  |  |  | killed |
| N34 Parabolic SAR stop-and-reverse | 3 | bought | +55.1R |  |  |  | killed |
| N35 Heikin-Ashi trend candles | 3 | bought | +21.9R |  |  |  | killed |
| N36 Larry Williams volatility breakout | 3 | bought | +84.7R |  |  |  | killed |
| N37 Floor pivot breakout (R1 / S1) | 3 | bought | +85.6R |  |  |  | killed |
| N38 Camarilla H4 / L4 breakout | 3 | bought | +87.1R |  |  |  | killed |
| N39 NR7 opening-range breakout | 3 | bought | +30.8R |  |  |  | killed |
| N40 Regression-slope t-statistic | 3 | bought | +43.4R |  |  |  | killed |
| N41 Elder impulse system | 3 | bought | +85.5R |  |  |  | killed |
| N42 Hull moving average turn | 3 | bought | +33.6R |  |  |  | killed |
| N43 TWAP reclaim with the session trend | 3 | bought | −34.6R |  |  |  | killed |
| N44 Ichimoku cloud breakout | 3 | bought | +60.4R |  |  |  | killed |
| N45 Gap fill fade | 3 | bought | +8.5R |  |  |  | killed |
| N46 Connors RSI(2) pullback in the trend | 3 | bought | −11.8R |  |  |  | killed |
| N47 Keltner breakouts on trending stretches only | 3 | bought | +120.8R | +65.3R | −1.3R | +184.8R | survived |
| **N48** Keltner breakouts with a pyramid add at 3 ATR (up to two open) | 3 | bought | +179.1R | +110.6R | +15.0R | **+304.8R** | over +200R, every year positive |
| N49 Z-score momentum with a 45-minute time stop | 3 | bought | +94.9R |  |  |  | killed |
| **N50** Keltner plus z-score momentum (up to two open) | 3 | bought | +220.1R | +106.7R | +2.0R | **+328.8R** | over +200R, every year positive |
| **N51** Z-score momentum with a pyramid add at 1.3 (up to two open) | 3 | bought | +149.5R | +71.7R | +3.9R | **+225.0R** | over +200R, every year positive |
| N52 Bollinger breakouts with a pyramid add at 3 standard deviations (up to two open) | 3 | bought | +129.3R | +80.3R | +8.4R | +218.0R | over +200R, every year positive |
| **N53** Keltner breakouts plus noise-area breakouts (up to two open) | 3 | bought | +194.3R | +90.1R | +12.5R | **+296.9R** | over +200R, every year positive |
| **N54** Keltner breakouts with two pyramid adds, at 3 and 4 ATR (up to three open) | 3 | bought | +223.8R | +137.1R | +15.7R | **+376.6R** | over +200R, every year positive |

Every row is under the +115R kill line; killed strategies are not run on 2025–2026. Under round 1’s +25R line, N01–N03, N05–N07 and N12 survived (best N03, +95.1R; worst N12, −106.2R). Under round 2’s lines, N22 (+150.0R), N23 (+144.7R) and N26 (+142.2R, every year positive) were kept. Every strategy’s idea, source and exact rules are in [`strategies.py`](strategies.py) and on the dashboard’s All 54 tab.

## Round 3: popular rules and position rules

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
- entries at the open of the minute after the signal candle closes, from 10:00, the last signal at or before 15:00;
- full NYSE sessions only.

All five **buy** the option: a call for a long signal, a put for a short one, **0.25 expected moves out of the money**, sold at **15:30** at the latest. None has a stop on the option: the premium is the stop. Each playbook holds one option at a time and closes on its own exit.

| Part | Rule |
| --- | --- |
| Keltner | EMA20 ± k × ATR14 of 5-minute candles, ATR the simple average of true range. A close above the upper line opens a call, below the lower line a put; a close back through EMA20 closes it. Re-armed after a close back inside the channel. N21 uses k = 2. |
| Z-score | Every 15 minutes, z = ln(close ÷ 09:30 open) ÷ (VXN × √(variance time since 09:30)): the move measured against what the options price in. Above +threshold a call, below −threshold a put; z back through 0 at a 15-minute mark closes it. The next signal can open at once. N26 uses 0.65. |
| Noise band | `m` = mean of \|close at this clock time ÷ 09:30 open − 1\| over the last 14 sessions that have that clock time. Upper = max(O, P) × (1 + m), lower = min(O, P) × (1 − m), with O the 09:30 open and P the previous 16:00 close. NasdaqBacktests’ boundary. |
| Strike | Expected move = spot × at-the-money vol × √(variance left to 16:00). Strikes rounded to $1. |
| Costs | $0.01 half bid/ask plus $0.40 commission and fees per contract, on each side ($0.014 per option per side). |

| Strategy | Playbooks | Open at once |
| --- | --- | --- |
| **N54** | Keltner at 2 ATR; the same at 3 ATR; the same at 4 ATR. The 3- and 4-ATR playbooks open only when a close stretches that far, and each closes on its own EMA20 cross. | up to 3 |
| **N50** | Keltner at 2 ATR; z-score at 0.65. | up to 2 |
| **N48** | Keltner at 2 ATR; the same at 3 ATR. | up to 2 |
| **N53** | Keltner at 2 ATR; at each half-hour mark from 10:00 to 14:30, a close outside the noise band, closed at a half-hour close back inside it and re-armed inside it. | up to 2 |
| **N51** | Z-score at 0.65; the same at 1.3. | up to 2 |

## How a backtest runs

```mermaid
flowchart TB
    DATA["Nasdaq-QQQ-Options-Data<br/>rebuild.py"] -->|"qqq_m1.pkl · daily.csv · OPRA grid"| OB["../OptionsBacktests/data<br/>(or QQQ_DATA)"]
    OB --> PREP["engine.prepare()<br/>M5 candles · sessions · realised variance"]
    CLK["data/vol_profile.json<br/>the variance clock"] --> PREP
    PREP --> ENG["engine.run(strategy)<br/>signals · strike · option value each minute"]
    SRCH["search.py (round 2)<br/>77 variants → results/search.jsonl"] -->|"picks N21–N27"| STR
    ENG --> SRCH
    STR["strategies.py<br/>54 strategies, in the order written"] --> RUN["run.py<br/>kill rule +115R in 2024 · then to Nov 2026"]
    ENG --> RUN
    RUN --> RES["results/results.json<br/>all 54 · the top 5"]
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
3. **Walk each session.** One position at a time per playbook. At a signal the engine picks the strike, prices the option, and values it at every minute’s open, high, low and close until the exit.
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
| 0.25 moves out (all of the top 5) | 564 | +0.106 / +0.108 | −0.011 / −0.024 | 1.06 |
| 0.5 moves out | 564 | +0.146 / +0.150 | +0.016 / −0.067 | 1.12 |
| 1 move out | 555 | +0.213 / +0.268 | −0.233 / −0.303 | 1.26 |

- **At the top 5’s strike, the model’s R is within 0.002R a trade of the real R.** Up to half a move out it is within 0.015R; one move out it is kinder by 0.055R.
- **The model is not cheap.** It prices calls at or above the real ask (median 1.03× at the money, 1.26× one move out).
- **What the free data cannot check:** puts (the grid has calls only), which make nearly all of the top 5’s profit; exits before expiry, which is how every top-5 trade ends; and the price level before November 2025. End-of-day one-day options sat at 0.82 × VXN in 2024 and 0.76 in 2026, so the volatility × 1.1 stress is the fair test for 2024.

## Fills, costs and measurement

| Item | Model |
| --- | --- |
| Entry | Model mid at the open of the minute after the signal candle, plus $0.01 half bid/ask and $0.40 per contract. |
| Mark | Model value at every minute’s close, with that minute’s volatility, same-day factor and sticky-strike smile. |
| Option stops and targets | Checked on the option’s value at the minute’s high and low (its worst and best price). They fill at the level, or at the minute’s open if it gapped past. |
| Time stop | An option still worth less than its entry this many minutes after entry is sold at that minute’s open (N49 only). |
| Exit | Model value at the exit minute less the same costs. A bought option not worth its closing costs is left to expire; held to 16:00, it settles at intrinsic value. |
| R, bought | (proceeds − premium) ÷ premium, costs included: never below −1R, no cap above. |
| R, sold | (credit − buy-back) ÷ 1R, with 1R = (stop − 1) × credit + both sides’ costs. The worst sold trade lost 1.02R. |
| Drawdown | Peak to trough of equity marked at every minute close, open options included; overlapping options add up. |

## The verification suite

[`verify.py`](verify.py) runs these on the top 5 and writes [`results/verify.json`](results/verify.json); [`holdout.py`](holdout.py) writes [`results/holdout.json`](results/holdout.json):

| Test | What it asks |
| --- | --- |
| Hold-out | 2019–2023, run once on the top 5 after round 3 had run. |
| Costs | $0.02 half spreads with $0.65 fees; $0.05 half spreads (a fast market); a $0.005 / $0.10 low-cost broker. |
| Volatility level | Every option priced at 0.9×, 1.1× and 1.2× the calibrated volatility. |
| Opening volatility | 09:35 volatility 20% above the 10:00 level (real quotes start at 10:00); the top 5 enter at 10:00 or later, so this changes nothing. |
| Smile and wings | Flat smile, 1.5× the smile, the one-day put wing (c = 0.06), a flat call wing. |
| Strike | One step (0.25 expected moves) nearer and further. |
| Exit time | 15:00 and 15:55 against the base 15:30. |
| Coin flips | 200 runs with a random direction at the same entries. |
| Weekly bootstrap | 10,000 resamples of weeks; 95% range of R per trade, for 2024–2026 and for 2025–2026 alone. |
| Deflated Sharpe | Bailey & López de Prado, at 124 trials (round 1’s 20, round 2’s 77 searched variants, round 3’s 27) and 200. |

## Results in detail

### By year

<p align="center">
  <img src="docs/assets/yearly.png" alt="Net R by year 2024, 2025 and 2026 for the top 5" width="900">
</p>

Each strategy earns most in 2024, half to two thirds of that in 2025, and between +2R and +16R in 2026.

### Under stress

<p align="center">
  <img src="docs/assets/stress.png" alt="Net R under every stress test for the top 5: green over +200R, teal positive, red a loss" width="900">
</p>

| Stress, Jan 2024 – Nov 2026 net R | N54 | N50 | N48 | N53 | N51 |
| --- | --- | --- | --- | --- | --- |
| Base (calibrated model) | **+376.6R** | **+328.8R** | **+304.8R** | **+296.9R** | **+225.0R** |
| $0.02 half spread and $0.65 fees | **+318.1R** | +268.8R | **+250.4R** | **+241.1R** | +196.7R |
| $0.05 half spread and $0.65 fees (a fast market) | +188.9R | +136.6R | +130.2R | +117.2R | +134.3R |
| Low-cost broker ($0.005, $0.10) | **+415.7R** | **+368.9R** | **+341.1R** | **+334.1R** | **+244.0R** |
| Volatility × 0.9 | **+502.1R** | **+500.2R** | **+416.1R** | **+427.6R** | **+354.6R** |
| Volatility × 1.1 | +264.7R | +177.1R | +202.1R | +183.7R | +108.0R |
| Volatility × 1.2 | +176.8R | +58.3R | +121.3R | +93.8R | +15.9R |
| Opening volatility 20% dearer | **+376.6R** | **+328.8R** | **+304.8R** | **+296.9R** | **+225.0R** |
| Flat smile | **+395.5R** | **+351.7R** | **+315.8R** | **+311.1R** | **+261.8R** |
| 1.5 × the smile | **+376.9R** | **+327.7R** | **+307.3R** | **+298.1R** | **+216.4R** |
| One-day put wing (c = 0.06) | **+389.8R** | **+344.7R** | **+312.6R** | **+307.4R** | **+249.9R** |
| Flat call wing | **+370.8R** | **+323.3R** | **+299.8R** | **+291.3R** | **+220.6R** |
| Strike 0.25 nearer | **+298.2R** | **+274.6R** | **+233.6R** | **+234.7R** | **+213.7R** |
| Strike 0.25 further | **+442.5R** | +312.6R | **+353.8R** | +300.7R | +195.5R |
| Exit 15:00 | **+305.0R** | +277.1R | **+256.6R** | **+246.8R** | +172.0R |
| Exit 15:55 | **+318.1R** | +240.7R | **+246.2R** | +223.1R | +151.0R |

Bold marks a run that still clears +200R with every year positive.
- **N54 holds up best.** It keeps the goal under every cost, smile, wing, strike and exit test except the $0.05 fast-market spread, and dearer volatility turns its 2026 negative.
- **N51 has the least room.** $0.02 half spreads, a strike further out or another exit time put it under +200R.
- **Only volatility × 0.9 lifts all five well clear**, N54 to +502.1R. That is the direction the model would have to be wrong in; the real 2024 prices point the other way.

### Luck tests

<p align="center">
  <img src="docs/assets/random-direction.png" alt="Histograms of 200 coin-flip runs for each of the top 5 with each strategy's result marked" width="900">
</p>

On the same entries, the direction call adds +182R to N54 (+376.6R against a +195.1R coin-flip median), +148R to N50, +153R to N48, +168R to N53 and +80R to N51. N54, N50, N48 and N53 beat all 200 coin-flip runs, N51 197.

## What moved the results

1. **Holding more options on the biggest candles.** Every strategy over +200R holds two or three options at a time. N48’s add at 3 ATR made +118.2R over 371 options and N54’s add at 4 ATR +71.9R over 79; a third of the adds opened on the same minute as the first option, so they often double the bet on one extreme candle rather than add to a trade already working.
2. **Puts did the work, and puts are the unchecked part of the model.** N54’s puts made +343.1R and its calls +33.5R; N50’s puts +332.4R and its calls −3.6R. The real-money check covers calls only; put prices come from the calibrated put wing through put-call parity. If 0DTE puts on fast down days cost more than the model says, the totals fall.
3. **The same few days pay for all five.** Their daily results correlate at 0.73 to 0.99. Each strategy’s 5 best days are 54–68% of its total, and the 10 best days of the five together are 83% of their combined profit. 4 April 2024 gave N54 +88.6R: three puts bought into a sharp afternoon drop, one of them a 445 put at $0.19 that was worth $9.20 at 15:30.
4. **Popular indicators alone did not get there.** 19 well-known rules made between +90.5R and −34.6R in 2024. The best three (Bollinger +90.5R, Camarilla +87.1R, floor pivots +85.6R) are breakouts closed on a close back through a level, the same shape as N21. The mean-reversion rules made +8.5R (gap fade) and −11.8R (RSI(2)).
5. **Cutting a loser at the average, not at a stop.** The Keltner, Bollinger and pivot rules sell on the first close back through their average or level: many small losses, and the options held to 15:30 earn the profit. NasdaqBacktests’ own 2 × ATR stop and 3.5 × ATR trail, on its entry, made +44.3R in 2024 (N06).
6. **Filters and the time stop cost R or did nothing.** The Choppiness Index filter, the daily-trend filter (round 2) and a 45-minute time stop all left their strategies flat or lower.
7. **A quarter move out and out by 15:30.** Round 1 found both; every family since agreed.
8. **Selling naked 0DTE premium did not pay** (round 1). All six sellers lost or barely made money in 2024, from +3.4R down to −25.5R.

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
| Verdict | Headline metrics for the selected strategy, the bottom line, the top 5 side by side, the equity curve against the goal and kill line, results by period, net R by year, and the 2019–2023 hold-out. |
| All 54 | Every strategy’s 2024 result against the kill line, its total if it survived, its round, trade type and source; then every variant round 2 searched, best first. |
| Robustness | The real-money check, then every stress test with a bar against +200R, by family. |
| Luck tests | Coin-flip histogram, weekly bootstrap (2024–2026 and 2025–2026 alone), deflated Sharpe, how the strategy trades, and the distribution of R per option. |
| Trades | Every option, filterable by year, type, result and playbook. Click one to draw that session’s QQQ candles with EMA16, the noise band, the strike, entry and exit. Deep link: `#trades=2024-04-04`. |
| Rules and data | The selected strategy’s exact rules, the protocol and the data sources. |

The **strategy picker** switches every tab. Add `?s=N50` to the URL to open on a strategy. The session chart always draws the noise band and EMA16; the Keltner channel and the z-score are not drawn.

<p align="center">
  <img src="docs/assets/dashboard-all.png" alt="Dashboard All 54 tab: every strategy's 2024 result against the kill line and its total if it survived" width="900">
</p>

| Endpoint | Behaviour |
| --- | --- |
| `GET /dashboard.json` | Everything the UI shows, written by `report.py`. |
| `GET /api/day?key=N54&date=YYYY-MM-DD` | QQQ M5 candles, EMA16, noise band, VXN and the strategy’s options for one full session. |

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
├── strategies.py        all 54 strategies, in the order written, with the idea, source and exact rules of each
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
python run.py             # the kill-rule protocol for all 54 strategies (about a minute)
python verify.py          # stress and luck tests for the top 5 (about 40 minutes)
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
| `python run.py [N48 N54 ...]` | Run the protocol for all strategies, or only the named ones; write every row and the top 5 to `results/results.json`. |
| `python search.py <batch> [...]` | Run round 2’s named batches and append each new variant to `results/search.jsonl`; `--count` prints how many have been tried. |
| `python verify.py [N54 ...]` | Stress and luck tests (the top 5 by default); entries in `results/verify.json` are replaced by key. |
| `python holdout.py` | The top 5 on January 2019 – December 2023. |
| `python realcheck.py` | Single calls at real OPRA asks against the model. |
| `python report.py` | Rebuild `results/dashboard.json` and the charts in `docs/assets/`. |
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

- **54 strategies and 77 searched variants.** The top 5 come out of 124 tries on one window, built on winners picked on that window. The deflated Sharpe counts them; the hold-out is the honest test, and it was not fully blind.
- **Puts carry the totals and are not checked.** The real-money check holds calls only; put prices come from the calibrated put wing through put-call parity, including on the sharpest down days.
- **Modelled options.** The intraday calibration covers 96 sessions from November 2025 to June 2026, calls only, from 10:00. Earlier years’ price level and exits before expiry are extrapolated. With options 10% dearer only N54 and N48 keep +200R, and all five lose money in 2026.
- **One bet, not five.** The top 5 win and lose on the same days (daily correlation 0.73–0.99), so running them together is not diversification.
- **More options on the same candle.** Two or three options can open together on one extreme candle; R is per option, and position sizing and margin are not modelled.
- **A flat stretch.** From May 2025 to November 2026 the top 5 made +2R to +37R each.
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
- C. Faith (2007), *Way of the Turtle*. The Donchian breakout.
- A. Elder (2002), *Come Into My Trading Room*. The impulse system.
- L. Williams (1999), *Long-Term Secrets to Short-Term Trading*. The volatility breakout.
- L. Connors & C. Alvarez (2008), *Short Term Trading Strategies That Work*. RSI(2).
- C. Brown (1999), *Technical Analysis for the Trading Professional*. RSI ranges.
- P. J. Kaufman (1995), *Smarter Trading*. The efficiency ratio.
- D. Bailey & M. López de Prado (2014), *The Deflated Sharpe Ratio*, Journal of Portfolio Management 40(5).
- NasdaqBacktests: [github.com/Darthh/NasdaqBacktests](https://github.com/Darthh/NasdaqBacktests). OptionsBacktests: [github.com/Darthh/OptionsBacktests](https://github.com/Darthh/OptionsBacktests).

## Contributing and license

Issues and pull requests are welcome. Add a strategy by appending it to `strategies.py` with its reasoning before its first run, log searched variants through `search.py`, and keep the kill rule (+115R in 2024). MIT, see [LICENSE](LICENSE). Research only; not financial advice.
