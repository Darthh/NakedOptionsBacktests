<p align="center">
  <img src="docs/assets/dashboard-verdict.png" alt="NakedOptionsBacktests dashboard: verdict tab with the top 5 naked 0DTE strategies, their yearly results, the equity curve against the +560R goal and the 2019-2023 hold-out" width="900">
</p>

<h1 align="center">NakedOptionsBacktests</h1>

<p align="center"><strong>Can same-day QQQ options, bought or sold naked, earn +260R in 2024 and +560R from January 2024 to November 2026?</strong><br>94 strategies in five rounds. Twenty clear both bars, and the top 5 are positive on 2019–2023, five years no test saw before they were written. But they get there by holding six to eight options at once: per option slot they earn less than the one-option Keltner breakout they are built on. They are close to one strategy, bought in puts on fast down days, and with options priced 10% dearer three of them fall just under +560R and all five lose money in 2026.</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-22c3ab" alt="MIT license"></a>
  <img src="https://img.shields.io/badge/Python-%3E%3D3.10-333333" alt="Python 3.10 or newer">
  <img src="https://img.shields.io/badge/options-modelled%2C_checked_on_real_OPRA_quotes-22c3ab" alt="Option prices modelled, checked on real OPRA quotes">
  <img src="https://img.shields.io/badge/goal-%2B560R%2C_kill_line_%2B260R_in_2024-333333" alt="Goal +560R, kill line +260R in 2024">
  <img src="https://img.shields.io/badge/status-research_only-dca94c" alt="Research only">
</p>

[OptionsBacktests](https://github.com/Darthh/OptionsBacktests) traded [NasdaqBacktests](https://github.com/Darthh/NasdaqBacktests)’ rules as same-day (0DTE) QQQ **debit spreads**. This repository trades them, and many other rules, as **naked 0DTE options**: a call or put bought on its own, with no short leg to cap the gain, or an option sold with nothing to cap the loss. It ran in five rounds:
- **Round 1, written first (N01–N20).** 20 strategies, with their rules, strikes and exits, went into [`strategies.py`](strategies.py) before the first one ran, and none was changed after. Then the kill line was +25R; 8 survived and none reached OptionsBacktests’ goal of +160R with every year positive. Their 2025–2026 results are in the [first README](https://github.com/Darthh/NakedOptionsBacktests/blob/fd9ba64/README.md).
- **Round 2, a search (N21–N27).** [`search.py`](search.py) tried **77 variants** of 10 signal families and logged every one in [`results/search.jsonl`](results/search.jsonl), as the bar rose from +140R to +180R with every year positive. Seven were kept.
- **Round 3, written in two batches (N28–N54).** 23 strategies written before any of them ran: 19 popular quant and trading-desk rules, and round 2’s winners with a filter, a time stop, a pyramid add or a second playbook. After they ran, 4 more tried the pyramid add on the other strong signals.
- **Round 4, written as one batch (N55–N74).** 20 strategies that hold more options on the same signals: the Turtles’ unit-every-half-ATR pyramid on Keltner, z-score and Bollinger, cheaper adds, and up to five playbooks side by side.
- **Round 5, written as one batch (N75–N94).** 20 strategies: stacks of up to eight playbooks chosen by what each earned per option on its own, cheaper adds on round 4’s winners, and a filter that takes breakouts only in the direction of the day so far.

**The bars now.** A strategy must earn **+260R in 2024** or it is killed and never run on 2025–2026. The goal is **+560R summed over January 2024 to 30 November 2026** (+200R in round 3, +320R in round 4). Every year positive ranks first but is not required. The top 5 are the survivors over +560R with every year positive, then the rest, each by net R.

**1R** for a **bought** option is the premium paid, costs included: the most a trade can lose. For a **sold** option it is the loss at the option stop, (stop − 1) × credit plus both sides’ costs; a jump through the stop can lose more. Every strategy in the top 5 buys.

**Status: research.** QQQ option prices are **modelled** with OptionsBacktests’ calibration (9,544 real OPRA 0DTE quotes), and checked here against single calls bought at real OPRA asks ([the option model](#the-option-model)). The results describe one model on one dataset, after 164 tries. They are not a forecast, a trading recommendation or financial advice.

## Contents

- [The verdict](#the-verdict)
- [The hold-out: 2019–2023](#the-hold-out-20192023)
- [All 94 strategies](#all-94-strategies)
- [Round 5: the biggest stacks](#round-5-the-biggest-stacks)
- [Round 4: more options on the same signals](#round-4-more-options-on-the-same-signals)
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

**Twenty strategies clear +260R in 2024 and +560R in total; eighteen of them are positive in every year.** The top 5 are N82, N84, N85, N81 and N76, each holding up to six to eight options at once. All five are built on round 2’s Keltner breakout (N21). N82 stacks the seven playbooks that earned the most per option on their own; N84 and N85 run two four-unit Turtle pyramids each; N81 runs fast, standard and slow Keltner channels with an add on each; N76 is N74 plus a slow channel.

| Strategy | 2024 (kill test) | 2025 | 2026 to 30 Nov | **Jan 2024 – Nov 2026** | Open at once | Per option slot | PF | Max DD | Hold-out 2019–2023 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **N82** All-stars: the seven playbooks with the most R per option | +643.9R | +338.3R | +16.6R | **+998.8R** | 7 | +142.7R | 1.41 | 164.6R | +1294.7R |
| **N84** Keltner and Bollinger Turtle pyramids | +546.2R | +332.0R | +55.6R | **+933.8R** | 8 | +116.7R | 1.55 | 134.6R | +927.9R |
| **N85** Keltner and z-score Turtle pyramids | +551.8R | +332.1R | +26.8R | **+910.7R** | 8 | +113.8R | 1.52 | 127.9R | +1225.6R |
| **N81** Fast, standard and slow Keltner, each with a 3-ATR add | +533.5R | +315.1R | +24.1R | **+872.7R** | 6 | +145.4R | 1.56 | 108.1R | +993.2R |
| **N76** N74 plus a slow Keltner channel on EMA40 | +513.4R | +289.9R | +33.3R | **+836.6R** | 6 | +139.4R | 1.51 | 112.6R | +1033.8R |

**How to read it:**
- **"Per option slot" is the fair comparison.** It is net R divided by the most options open at once. The top 5 make +114R to +145R per slot. N21, the one-option Keltner breakout they all contain, makes +186.6R; the best of round 5 per slot is N94, +150.2R with four open. The totals rose with the number of options held, not with the edge per option.
- **Written before they ran, but not before 2024–2026 was known.** Their parts were picked on this window in rounds 2 to 4, so 2025–2026 are not a clean test. 2019–2023 is the better one.
- **Up to 8R at risk at once.** Their playbooks often open on the same candle, so on a fast day a top-5 strategy can hold six to eight options bought within minutes of each other. Their worst single day was a loss of 7R to 10R; their worst drawdowns, 108R to 165R.

**What holds and what doesn’t:**

| Strategy | Net R | Coin flips at or above | Coin-flip median | Bootstrap R/trade 2024–26 | Same, 2025–26 only | Deflated Sharpe (164 trials) | Options 10% dearer | $0.02 half spread + $0.65 fees | Without the best 20 trades |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **N82** | +998.8R | 0 of 200 | +469.6R | +0.061 to +0.306 | −0.033 to +0.247 | 0.2% | +557.0R | +798.3R | +568.8R |
| **N84** | +933.8R | 0 of 200 | +486.9R | +0.068 to +0.373 | −0.012 to +0.312 | 0.0% | +627.8R | +762.2R | +495.7R |
| **N85** | +910.7R | 0 of 200 | +515.1R | +0.073 to +0.412 | −0.030 to +0.351 | 0.0% | +550.7R | +777.8R | +514.6R |
| **N81** | +872.7R | 0 of 200 | +440.4R | +0.079 to +0.400 | −0.017 to +0.324 | 0.0% | +569.9R | +726.4R | +422.1R |
| **N76** | +836.6R | 0 of 200 | +407.4R | +0.082 to +0.375 | −0.019 to +0.310 | 0.1% | +511.0R | +701.5R | +430.9R |

- **The direction call beats every coin flip, but buying options at those moments paid either way.** On the same entries with a coin choosing call or put, all five beat all 200 runs. The coin flips themselves earn a median of +407R (N76) to +515R (N85): 47% to 57% of each total comes from buying 0DTE options when these rules fire, whichever way.
- **The option price decides the goal.** With every option 10% dearer, closer to where 2024’s real one-day options sat, N84 keeps +627.8R and N81 +569.9R; N82 (+557.0R), N85 (+550.7R) and N76 (+511.0R) fall just under +560R. All five then lose money in 2026, 11R to 90R. 20% dearer, they make +205R to +394R.
- **Costs matter more with more options.** $0.02 half spreads and $0.65 fees cost 133R to 201R. N84, N85 and N76 keep +560R with every year positive; N82 and N81 stay over +700R with a losing 2026. $0.05 half spreads leave +355R to +484R, with a losing 2026 for all five.
- **The tail is wider than before.** Without their 20 best trades, they keep +422R (N81) to +569R (N82).
- **2025–2026 alone are not distinguishable from zero, and the deflated Sharpe is at most 0.2%.** The bootstrap interval for 2025–2026 spans zero for all five. Counting all 164 strategies and variants tried, none of the five beats what the luckiest of 164 tries would show; 95% would be convincing.

<p align="center">
  <img src="docs/assets/equity-curve.png" alt="Cumulative R from January 2024 to 30 November 2026 for the top 5 naked 0DTE strategies, with the +260R kill line and the +560R goal" width="900">
</p>

**Most of the money was made by April 2025.** Every curve climbs steeply through 2024 and the April 2025 sell-off, then much more slowly. From 1 May 2025 to 30 November 2026, 19 months, each made less than a sixth of its total:

| Since 1 May 2025 | N82 | N84 | N85 | N81 | N76 |
| --- | --- | --- | --- | --- | --- |
| Net R | +46.2R | +123.1R | +59.8R | +89.2R | +62.3R |

**Five strategies, one bet.** Their daily results correlate at 0.91 to 0.99, and the 10 best days of the five together are 85% of their combined profit. Nearly all of it is made on **puts** on fast down days: N82’s puts made +982.5R and its calls +16.3R. Puts are the part of the option model the real OPRA quotes here cannot check. One afternoon, 4 April 2024, gave N81 +181.4R and N85 +167.3R.

## The hold-out: 2019–2023

The same rules, strikes, exits and option model on 1,241 sessions from January 2019 to December 2023. No test or search ran on them before the top 5 were written.

<p align="center">
  <img src="docs/assets/holdout.png" alt="Net R by year 2019 to 2023 for the top 5" width="900">
</p>

| Strategy | 2019 | 2020 | 2021 | 2022 | 2023 | **2019–2023** | PF | Max DD | Options |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **N82** | −195.1R | +166.9R | +124.8R | +554.0R | +644.1R | **+1294.7R** | 1.30 | 281.3R | 10,006 |
| **N84** | −186.2R | +49.4R | +127.7R | +375.4R | +561.5R | **+927.9R** | 1.30 | 316.8R | 7,798 |
| **N85** | −109.0R | +122.0R | +108.6R | +538.4R | +565.5R | **+1225.6R** | 1.40 | 216.2R | 6,807 |
| **N81** | −144.8R | +89.5R | +123.3R | +362.9R | +562.3R | **+993.2R** | 1.36 | 223.6R | 6,644 |
| **N76** | −127.2R | +154.7R | +107.6R | +425.6R | +473.1R | **+1033.8R** | 1.35 | 188.1R | 6,745 |

- **All five end positive on five unseen years, and all five lost 109R to 195R in 2019,** a calm rising year.
- **2022 and 2023 carry it.** The 2022 bear market and 2023’s rally give each strategy most of its hold-out total.
- **The hold-out drawdowns are deeper:** 188R to 317R, against 108R to 165R in 2024–2026.
- **Not fully blind.** Round 4’s top 5, which round 5 builds on, had already run on 2019–2023, and all five were positive. The round-5 top 5 themselves were run on 2019–2023 once, after all 20 round-5 strategies had run.
- **One caveat is shared with the main test.** The model’s price level was fitted on 2025–2026 quotes and reaches earlier years only through VXN, and 0DTE QQQ options did not trade every weekday before late 2022.

## All 94 strategies

<p align="center">
  <img src="docs/assets/scoreboard.png" alt="All 94 naked 0DTE strategies: 2024 net R against the +260R kill line, with the January 2024 to November 2026 total for the survivors and the +560R goal" width="900">
</p>

| Strategy | Round | Trade | 2024 (kill test) | 2025 | 2026 | Jan 2024 – Nov 2026 | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| N01 First half hour, at the money | 1 | bought | +52.2R |  |  |  | killed |
| N02 First half hour, half a move out, closed at 15:30 | 1 | bought | +87.8R |  |  |  | killed |
| N03 Stop-and-reverse (OptionsBacktests S29), a quarter move out | 1 | bought | +86.4R |  |  |  | killed |
| N04 Two playbooks (OptionsBacktests S30), a quarter move out (up to two open) | 1 | bought | +168.9R |  |  |  | killed |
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
| N21 Keltner channel breakouts, out at the EMA | 2 | bought | +125.6R |  |  |  | killed |
| N22 15-minute opening-range breakouts, stop at the midpoint | 2 | bought | +72.0R |  |  |  | killed |
| N23 Standardised-move momentum, every 15 minutes | 2 | bought | +100.3R |  |  |  | killed |
| N24 NasdaqBacktests' five conditions plus an EMA cross (up to two open) | 2 | bought | +142.7R |  |  |  | killed |
| N25 NasdaqBacktests' five conditions plus noise-area breakouts (up to two open) | 2 | bought | +120.6R |  |  |  | killed |
| N26 Standardised-move momentum, threshold 0.65 | 2 | bought | +94.5R |  |  |  | killed |
| N27 Z-score momentum plus a trend-filtered 15-minute opening range (up to two open) | 2 | bought | +119.2R |  |  |  | killed |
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
| N47 Keltner breakouts on trending stretches only | 3 | bought | +120.8R |  |  |  | killed |
| N48 Keltner breakouts with a pyramid add at 3 ATR (up to two open) | 3 | bought | +179.1R |  |  |  | killed |
| N49 Z-score momentum with a 45-minute time stop | 3 | bought | +94.9R |  |  |  | killed |
| N50 Keltner plus z-score momentum (up to two open) | 3 | bought | +220.1R |  |  |  | killed |
| N51 Z-score momentum with a pyramid add at 1.3 (up to two open) | 3 | bought | +149.5R |  |  |  | killed |
| N52 Bollinger breakouts with a pyramid add at 3 standard deviations (up to two open) | 3 | bought | +129.3R |  |  |  | killed |
| N53 Keltner breakouts plus noise-area breakouts (up to two open) | 3 | bought | +194.3R |  |  |  | killed |
| N54 Keltner breakouts with two pyramid adds, at 3 and 4 ATR (up to three open) | 3 | bought | +223.8R |  |  |  | killed |
| N55 Turtle pyramid on Keltner: a unit every half ATR, up to four | 4 | bought | +311.9R | +198.6R | +18.1R | +528.6R | survived |
| N56 Keltner, z-score and noise-area breakouts side by side (up to three open) | 4 | bought | +288.8R | +136.3R | +14.1R | +439.1R | survived |
| N57 N54's Keltner pyramid plus z-score momentum (up to four open) | 4 | bought | +318.3R | +183.3R | +17.2R | +518.8R | survived |
| N58 Z-score Turtle pyramid: 0.65, 1.0, 1.3 and 1.6 | 4 | bought | +239.9R |  |  |  | killed |
| N59 Bollinger Turtle pyramid: 2, 2.5, 3 and 3.5 standard deviations | 4 | bought | +234.4R |  |  |  | killed |
| N60 Keltner pyramid plus noise-area breakouts (up to three open) | 4 | bought | +247.7R |  |  |  | killed |
| N61 Keltner pyramid plus Camarilla breakouts (up to three open) | 4 | bought | +266.1R | +131.4R | +10.6R | +408.1R | survived |
| N62 Keltner and z-score, each with its pyramid add (up to four open) | 4 | bought | +328.6R | +182.3R | +18.9R | +529.8R | survived |
| N63 Fast and slow Keltner channels with a 3-ATR add (up to three open) | 4 | bought | +260.4R | +171.6R | +26.3R | +458.3R | survived |
| N64 Keltner pyramid with the adds half a move out of the money (up to three open) | 4 | bought | +269.6R | +151.7R | +15.2R | +436.5R | survived |
| N65 Donchian pyramid: 20-, 40- and 80-candle breakouts (up to three open) | 4 | bought | +262.3R | +141.6R | −22.6R | +381.4R | survived |
| N66 Keltner pyramid plus Elder impulse (up to three open) | 4 | bought | +264.6R | +76.8R | −61.3R | +280.1R | survived |
| N67 Keltner pyramid plus Larry Williams' volatility breakout (up to three open) | 4 | bought | +263.8R | +138.6R | +8.5R | +410.8R | survived |
| N68 Four signals: Keltner, z-score, noise area and Bollinger (up to four open) | 4 | bought | +379.3R | +183.2R | +4.7R | +567.1R | over +560R, every year positive |
| N69 Keltner pyramid plus the opening range with the trend (up to three open) | 4 | bought | +208.2R |  |  |  | killed |
| N70 Keltner at 3 ATR on its own | 4 | bought | +53.5R |  |  |  | killed |
| N71 Extreme Keltner pyramid: 3, 4 and 5 ATR (up to three open) | 4 | bought | +134.7R |  |  |  | killed |
| N72 Z-score pyramid plus noise-area breakouts (up to three open) | 4 | bought | +218.1R |  |  |  | killed |
| N73 Keltner and z-score pyramids together: five units (up to five open) | 4 | bought | +373.3R | +208.7R | +19.6R | +601.6R | over +560R, every year positive |
| N74 Keltner pyramid, z-score and noise-area breakouts (up to five open) | 4 | bought | +386.9R | +213.0R | +29.3R | +629.1R | over +560R, every year positive |
| N75 N74 plus Bollinger breakouts (up to six open) | 5 | bought | +477.5R | +259.8R | +19.9R | +757.1R | over +560R, every year positive |
| **N76** N74 plus a slow Keltner channel on EMA40 (up to six open) | 5 | bought | +513.4R | +289.9R | +33.3R | **+836.6R** | over +560R, every year positive |
| N77 Turtle Keltner pyramid plus the z-score pyramid (up to six open) | 5 | bought | +461.4R | +270.2R | +22.0R | +753.6R | over +560R, every year positive |
| N78 Turtle Keltner pyramid plus z-score and noise-area breakouts (up to six open) | 5 | bought | +475.0R | +274.4R | +31.7R | +781.1R | over +560R, every year positive |
| N79 N73 plus noise-area breakouts (up to six open) | 5 | bought | +441.9R | +238.4R | +31.6R | +712.0R | over +560R, every year positive |
| N80 N68 plus the z-score add (up to five open) | 5 | bought | +434.2R | +208.6R | +7.0R | +649.9R | over +560R, every year positive |
| **N81** Fast, standard and slow Keltner, each with a 3-ATR add (up to six open) | 5 | bought | +533.5R | +315.1R | +24.1R | **+872.7R** | over +560R, every year positive |
| **N82** All-stars: the seven playbooks with the most R per option (up to seven open) | 5 | bought | +643.9R | +338.3R | +16.6R | **+998.8R** | over +560R, every year positive |
| N83 Keltner pyramid plus Bollinger pyramid (up to four open) | 5 | bought | +308.4R | +190.9R | +23.5R | +522.7R | survived |
| **N84** Keltner and Bollinger Turtle pyramids (up to eight open) | 5 | bought | +546.2R | +332.0R | +55.6R | **+933.8R** | over +560R, every year positive |
| **N85** Keltner and z-score Turtle pyramids (up to eight open) | 5 | bought | +551.8R | +332.1R | +26.8R | **+910.7R** | over +560R, every year positive |
| N86 Keltner breakouts with the day's direction | 5 | bought | +121.3R |  |  |  | killed |
| N87 N74 with every breakout taken in the day's direction (up to five open) | 5 | bought | +379.7R | +183.1R | +46.4R | +609.2R | over +560R, every year positive |
| N88 Keltner pyramid plus Camarilla and Williams breakouts (up to four open) | 5 | bought | +350.8R | +159.4R | +4.0R | +514.2R | survived |
| N89 N62 plus noise-area and Bollinger breakouts (up to six open) | 5 | bought | +487.7R | +258.8R | +21.6R | +768.1R | over +560R, every year positive |
| N90 Slow Keltner pyramid (EMA40) plus z-score (up to four open) | 5 | bought | +396.8R | +210.9R | −6.7R | +601.0R | over +560R |
| N91 N74 with its adds half a move out of the money (up to five open) | 5 | bought | +432.7R | +227.5R | +28.7R | +689.0R | over +560R, every year positive |
| N92 N91 plus Bollinger breakouts (up to six open) | 5 | bought | +523.3R | +274.4R | +19.4R | +817.0R | over +560R, every year positive |
| N93 N74 with every option half a move out of the money (up to five open) | 5 | bought | +453.8R | +220.2R | −3.4R | +670.7R | over +560R |
| N94 Turtle Keltner pyramid with its adds half a move out (up to four open) | 5 | bought | +376.4R | +211.9R | +12.3R | +600.7R | over +560R, every year positive |

Every row is under the +260R kill line; killed strategies are not run on 2025–2026, so every single-option strategy is now killed. Under round 1’s +25R line, N01–N03, N05–N07 and N12 survived (best N03, +95.1R; worst N12, −106.2R). Under round 2’s lines, N22 (+150.0R), N23 (+144.7R) and N26 (+142.2R, every year positive) were kept; under round 3’s +200R goal, N27, N48, N51, N52 and N53 met it, and under round 4’s +115R line and +320R goal, 19 strategies did. Every strategy’s idea, source and exact rules are in [`strategies.py`](strategies.py) and on the dashboard’s All 94 tab.

## Round 5: the biggest stacks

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

## Round 4: more options on the same signals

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
| Keltner | EMA20 ± k × ATR14 of 5-minute candles, ATR the simple average of true range. A close above the upper line opens a call, below the lower line a put; a close back through the EMA closes it. Re-armed after a close back inside the channel. N21 uses k = 2. The fast and slow channels use EMA10 and EMA40. |
| Bollinger | SMA20 ± k standard deviations of 5-minute closes. A close outside opens that way; a close back through SMA20 closes it. Re-armed inside the bands. |
| Z-score | Every 15 minutes, z = ln(close ÷ 09:30 open) ÷ (VXN × √(variance time since 09:30)): the move measured against what the options price in. Above +threshold a call, below −threshold a put; z back through 0 at a 15-minute mark closes it. The next signal can open at once. N26 uses 0.65. |
| Noise band | `m` = mean of \|close at this clock time ÷ 09:30 open − 1\| over the last 14 sessions that have that clock time. Upper = max(O, P) × (1 + m), lower = min(O, P) × (1 − m), with O the 09:30 open and P the previous 16:00 close. NasdaqBacktests’ boundary. |
| Strike | Expected move = spot × at-the-money vol × √(variance left to 16:00). Strikes rounded to $1. |
| Costs | $0.01 half bid/ask plus $0.40 commission and fees per contract, on each side ($0.014 per option per side). |

| Strategy | Playbooks | Open at once |
| --- | --- | --- |
| **N82** | Keltner at 2 ATR (EMA20); Keltner at 2 ATR on EMA40; z-score 0.65; Bollinger 2 standard deviations; Keltner at 3 ATR; noise-area breakouts; Larry Williams’ breakout (open ± 0.5 × the previous session’s range, stop at the open, one a day). | up to 7 |
| **N84** | Keltner at 2, 2.5, 3 and 3.5 ATR; Bollinger at 2, 2.5, 3 and 3.5 standard deviations. | up to 8 |
| **N85** | Keltner at 2, 2.5, 3 and 3.5 ATR; z-score at 0.65, 1.0, 1.3 and 1.6. | up to 8 |
| **N81** | Keltner on EMA10, EMA20 and EMA40, each at 2 and 3 ATR. | up to 6 |
| **N76** | Keltner at 2, 3 and 4 ATR; z-score 0.65; noise-area breakouts; Keltner at 2 ATR on EMA40. | up to 6 |

## How a backtest runs

```mermaid
flowchart TB
    DATA["Nasdaq-QQQ-Options-Data<br/>rebuild.py"] -->|"qqq_m1.pkl · daily.csv · OPRA grid"| OB["../OptionsBacktests/data<br/>(or QQQ_DATA)"]
    OB --> PREP["engine.prepare()<br/>M5 candles · sessions · realised variance"]
    CLK["data/vol_profile.json<br/>the variance clock"] --> PREP
    PREP --> ENG["engine.run(strategy)<br/>signals · strike · option value each minute"]
    SRCH["search.py (round 2)<br/>77 variants → results/search.jsonl"] -->|"picks N21–N27"| STR
    ENG --> SRCH
    STR["strategies.py<br/>94 strategies, in the order written"] --> RUN["run.py<br/>kill rule +260R in 2024 · then to Nov 2026"]
    ENG --> RUN
    RUN --> RES["results/results.json<br/>all 94 · the top 5"]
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
| Hold-out | 2019–2023, run once on the top 5 after round 5 had run. |
| Costs | $0.02 half spreads with $0.65 fees; $0.05 half spreads (a fast market); a $0.005 / $0.10 low-cost broker. |
| Volatility level | Every option priced at 0.9×, 1.1× and 1.2× the calibrated volatility. |
| Opening volatility | 09:35 volatility 20% above the 10:00 level (real quotes start at 10:00); the top 5 enter at 10:00 or later, so this changes nothing. |
| Smile and wings | Flat smile, 1.5× the smile, the one-day put wing (c = 0.06), a flat call wing. |
| Strike | One step (0.25 expected moves) nearer and further. |
| Exit time | 15:00 and 15:55 against the base 15:30. |
| Coin flips | 200 runs with a random direction at the same entries. |
| Weekly bootstrap | 10,000 resamples of weeks; 95% range of R per trade, for 2024–2026 and for 2025–2026 alone. |
| Deflated Sharpe | Bailey & López de Prado, at 164 trials (round 1’s 20, round 2’s 77 searched variants, rounds 3 to 5’s 67) and 200. |

## Results in detail

### By year

<p align="center">
  <img src="docs/assets/yearly.png" alt="Net R by year 2024, 2025 and 2026 for the top 5" width="900">
</p>

Each strategy earns most in 2024, a little over half of that in 2025, and between +17R and +56R in 2026.

### Under stress

<p align="center">
  <img src="docs/assets/stress.png" alt="Net R under every stress test for the top 5: green over +560R, teal positive, red a loss" width="900">
</p>

| Stress, Jan 2024 – Nov 2026 net R | N82 | N84 | N85 | N81 | N76 |
| --- | --- | --- | --- | --- | --- |
| Base (calibrated model) | **+998.8R** | **+933.8R** | **+910.7R** | **+872.7R** | **+836.6R** |
| $0.02 half spread and $0.65 fees | +798.3R | **+762.2R** | **+777.8R** | +726.4R | **+701.5R** |
| $0.05 half spread and $0.65 fees (a fast market) | +355.0R | +382.5R | +484.2R | +403.4R | +402.7R |
| Low-cost broker ($0.005, $0.10) | **+1132.6R** | **+1048.3R** | **+999.4R** | **+970.3R** | **+926.7R** |
| Volatility × 0.9 | **+1520.1R** | **+1269.1R** | **+1312.1R** | **+1214.7R** | **+1219.2R** |
| Volatility × 1.1 | +557.0R | +627.8R | +550.7R | +569.9R | +511.0R |
| Volatility × 1.2 | +205.4R | +394.1R | +267.6R | +335.5R | +254.9R |
| Opening volatility 20% dearer | **+998.8R** | **+933.8R** | **+910.7R** | **+872.7R** | **+836.6R** |
| Flat smile | **+1033.5R** | **+940.5R** | **+1004.5R** | **+897.0R** | **+872.1R** |
| 1.5 × the smile | **+1011.0R** | **+951.4R** | **+894.5R** | **+881.4R** | **+841.0R** |
| One-day put wing (c = 0.06) | **+1025.1R** | **+939.7R** | **+974.8R** | **+889.4R** | **+861.9R** |
| Flat call wing | **+979.3R** | **+919.9R** | **+894.7R** | **+861.0R** | **+823.4R** |
| Strike 0.25 nearer | **+850.9R** | **+740.6R** | **+787.0R** | **+680.5R** | **+710.0R** |
| Strike 0.25 further | +1077.3R | **+1169.8R** | +948.7R | +992.2R | +884.5R |
| Exit 15:00 | +829.2R | **+806.2R** | **+725.1R** | **+728.9R** | **+673.1R** |
| Exit 15:55 | +673.7R | **+711.6R** | +699.6R | +645.6R | +614.0R |

Bold marks a run that still clears +560R with every year positive.
- **N84 holds up best.** It keeps the goal with $0.02 spreads, a low-cost broker, every smile and wing test, either strike change and either exit time. Only the $0.05 fast-market spread and dearer volatility turn its 2026 negative.
- **A strike further out raises most totals but turns 2026 negative for four of the five;** a strike nearer the money lowers them and keeps every year positive.
- **N82 has the least room.** $0.02 half spreads or either other exit time turn its 2026 negative.
- **Only volatility × 0.9 lifts all five far clear**, N82 to +1,520.1R. That is the direction the model would have to be wrong in; the real 2024 prices point the other way.

### Luck tests

<p align="center">
  <img src="docs/assets/random-direction.png" alt="Histograms of 200 coin-flip runs for each of the top 5 with each strategy's result marked" width="900">
</p>

On the same entries, the direction call adds +529R to N82 (+998.8R against a +469.6R coin-flip median), +447R to N84, +396R to N85, +432R to N81 and +429R to N76. All five beat all 200 coin-flip runs.

## What moved the results

1. **Holding more options raised the totals, not the edge.** Every strategy over +560R holds four to eight options at a time, and the totals climb with that number. Per option slot, the one-option Keltner breakout (N21, +186.6R) still beats them all; the one filter meant to raise R per option (round 5’s day-direction filter) did not. A third of the adds open on the same minute as the first option, so they often double or triple the bet on one extreme candle.
2. **Puts did the work, and puts are the unchecked part of the model.** N82’s puts made +982.5R and its calls +16.3R; N81’s puts +822.0R and its calls +50.6R. The real-money check covers calls only; put prices come from the calibrated put wing through put-call parity. If 0DTE puts on fast down days cost more than the model says, the totals fall.
3. **The same few days pay for all five.** Their daily results correlate at 0.91 to 0.99. Each strategy’s 5 best days are 55–65% of its total, and the 10 best days of the five together are 85% of their combined profit. 4 April 2024 gave N81 +181.4R: puts bought into a sharp afternoon drop, one of them a 445 put at $0.19 that was worth $9.20 at 15:30.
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
| All 94 | Every strategy’s 2024 result against the kill line, its total if it survived, its round, trade type and source; then every variant round 2 searched, best first. |
| Robustness | The real-money check, then every stress test with a bar against +560R, by family. |
| Luck tests | Coin-flip histogram, weekly bootstrap (2024–2026 and 2025–2026 alone), deflated Sharpe, how the strategy trades, and the distribution of R per option. |
| Trades | Every option, filterable by year, type, result and playbook. Click one to draw that session’s QQQ candles with EMA16, the noise band, the strike, entry and exit. Deep link: `#trades=2024-04-04`. |
| Rules and data | The selected strategy’s exact rules, the protocol and the data sources. |

The **strategy picker** switches every tab. Add `?s=N81` to the URL to open on a strategy. The session chart always draws the noise band and EMA16; the Keltner channel and the z-score are not drawn.

<p align="center">
  <img src="docs/assets/dashboard-all.png" alt="Dashboard All 94 tab: every strategy's 2024 result against the kill line and its total if it survived" width="900">
</p>

| Endpoint | Behaviour |
| --- | --- |
| `GET /dashboard.json` | Everything the UI shows, written by `report.py`. |
| `GET /api/day?key=N82&date=YYYY-MM-DD` | QQQ M5 candles, EMA16, noise band, VXN and the strategy’s options for one full session. |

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
├── strategies.py        all 94 strategies, in the order written, with the idea, source and exact rules of each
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
python run.py             # the kill-rule protocol for all 94 strategies (about three minutes)
python verify.py          # stress and luck tests for the top 5 (about two hours)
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
| `python run.py [N75 N94 ...]` | Run the protocol for all strategies, or only the named ones; write every row and the top 5 to `results/results.json`. |
| `python search.py <batch> [...]` | Run round 2’s named batches and append each new variant to `results/search.jsonl`; `--count` prints how many have been tried. |
| `python verify.py [N82 ...]` | Stress and luck tests (the top 5 by default); entries in `results/verify.json` are replaced by key. |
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

- **94 strategies and 77 searched variants.** The top 5 come out of 164 tries on one window, built on winners picked on that window. The deflated Sharpe counts them; the hold-out is the honest test, and it was not fully blind.
- **Puts carry the totals and are not checked.** The real-money check holds calls only; put prices come from the calibrated put wing through put-call parity, including on the sharpest down days.
- **Modelled options.** The intraday calibration covers 96 sessions from November 2025 to June 2026, calls only, from 10:00. Earlier years’ price level and exits before expiry are extrapolated. With options 10% dearer, N82, N85 and N76 fall under +560R and all five lose money in 2026.
- **One bet, not five.** The top 5 win and lose on the same days (daily correlation 0.91–0.99), so running them together is not diversification.
- **More options on the same candle.** Up to eight options can open together on one extreme candle. R is per option: a +1,000R strategy holding seven options is not seven times a +140R one. Position sizing and margin are not modelled.
- **A slower stretch.** From May 2025 to November 2026 the top 5 made +46R to +123R each, against +774R to +953R before it.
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

Issues and pull requests are welcome. Add a strategy by appending it to `strategies.py` with its reasoning before its first run, log searched variants through `search.py`, and keep the kill rule (+260R in 2024). MIT, see [LICENSE](LICENSE). Research only; not financial advice.
