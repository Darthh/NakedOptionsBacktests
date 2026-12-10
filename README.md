<p align="center">
  <img src="docs/assets/dashboard-verdict.png" alt="NakedOptionsBacktests dashboard: verdict tab with the top 3 naked 0DTE strategies by net R, their yearly results and the equity curve against the goal" width="900">
</p>

<h1 align="center">NakedOptionsBacktests</h1>

<p align="center"><strong>Can a single same-day QQQ option, bought or sold naked, earn +160R from January 2024 to November 2026, with every year positive?</strong><br>20 strategies built on NasdaqBacktests’ and OptionsBacktests’ rules. 8 passed the 2024 kill line; none reached the goal. All six that sold premium were killed. The top 3 by net R are stress-tested here.</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-22c3ab" alt="MIT license"></a>
  <img src="https://img.shields.io/badge/Python-%3E%3D3.10-333333" alt="Python 3.10 or newer">
  <img src="https://img.shields.io/badge/options-modelled%2C_checked_on_real_OPRA_quotes-22c3ab" alt="Option prices modelled, checked on real OPRA quotes">
  <img src="https://img.shields.io/badge/goal-%2B160R%2C_every_year_positive-333333" alt="Goal +160R, every year 2024 to 2026 positive">
  <img src="https://img.shields.io/badge/status-research_only-dca94c" alt="Research only">
</p>

[OptionsBacktests](https://github.com/Darthh/OptionsBacktests) traded [NasdaqBacktests](https://github.com/Darthh/NasdaqBacktests)’ rules as same-day (0DTE) QQQ **debit spreads**. This repository trades them, and a few new ideas, as **one naked 0DTE option**: a call or put bought on its own, with no short leg to cap the gain, or an option sold with nothing to cap the loss. The rules were the same:
- **Written first.** All 20 strategies, with their rules, strikes and exits, were in [`strategies.py`](strategies.py) before the first one ran. None was changed after.
- **The kill line.** A strategy that earns less than **+25R in 2024** is killed on the spot and never run on 2025–2026.
- **The goal.** At least **+160R** summed over January 2024 to 30 November 2026, **with each of 2024, 2025 and 2026 positive**: OptionsBacktests’ final bar, kept for comparison.

**1R** for a **bought** option is the premium paid, costs included: the most a trade can lose. For a **sold** option it is the loss at the option stop, (stop − 1) × credit plus both sides’ costs; a jump through the stop can lose more.

**Status: research.** QQQ option prices are **modelled** with OptionsBacktests’ calibration (9,544 real OPRA 0DTE quotes), and checked here against single calls bought at real OPRA asks ([the option model](#the-option-model)). The results describe one model on one dataset. They are not a forecast, a trading recommendation or financial advice.

## Contents

- [The verdict](#the-verdict)
- [All 20 strategies](#all-20-strategies)
- [Why this exists](#why-this-exists)
- [What the project implements](#what-the-project-implements)
- [The top 3, exactly](#the-top-3-exactly)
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

**No strategy reached +160R with every year positive. N04 passed +200R but lost money in 2026; the other two finished under +100R.** All three buy options, and all three come from rules that worked before: OptionsBacktests’ two best spread strategies and the noise-area breakout. Their totals rest on 2024 and on how 0DTE options are priced.

| Strategy | 2024 (kill test) | 2025 | 2026 to 30 Nov | **Jan 2024 – Nov 2026** | PF | Max DD | Win rate | Open at once |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **N04** Two playbooks (OptionsBacktests S30), a quarter move out | +168.9R | +57.0R | −25.4R | **+200.4R** | 1.32 | 58.1R | 34% | up to 2 |
| **N03** Stop-and-reverse (OptionsBacktests S29), a quarter move out | +86.4R | +34.1R | −25.4R | **+95.1R** | 1.22 | 44.6R | 32% | 1 |
| **N05** Noise-area breakouts with a band exit | +42.2R | +30.9R | +1.2R | **+74.4R** | 1.39 | 20.6R | 33% | 1 |

**How to read it:**
- **The top 3 are ranked by net R** among the 8 strategies that survived 2024. 2025 and 2026 are out of sample for all of them: no rule was changed after its first run.
- **"Open at once"** is the most options held at the same moment. N04 runs two playbooks side by side, so it can have 2R at risk, and part of its total comes from that.
- **N03 and N04 losing the same 25.4R in 2026 is a coincidence** (25.42R and 25.43R).

**What holds and what doesn’t:**

| Strategy | Net R | Coin flips at or above | Coin-flip median | Bootstrap R/trade 2024–26 | Same, 2025–26 only | Deflated Sharpe (20 trials) | Options 10% dearer | $0.02 half spread + $0.65 fees | Without the best 20 trades |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **N04** | +200.4R | 24 of 200 | +146.2R | +0.025 to +0.331 | −0.111 to +0.206 | 0.4% | +66.6R | +171.5R | +2.6R |
| **N03** | +95.1R | 21 of 200 | +48.4R | −0.001 to +0.262 | −0.119 to +0.160 | 0.1% | +7.6R | +78.2R | −61.8R |
| **N05** | +74.4R | 0 of 200 | +18.0R | +0.005 to +0.314 | −0.078 to +0.309 | 0.0% | +43.9R | +63.1R | −48.1R |

- **Only N05’s direction call clearly beats chance.** It beats all 200 coin-flip runs on the same entries. N04 and N03 beat 176 and 179 of them, but the coin flips themselves earn a median +146R and +48R: buying 0DTE options at those moments paid whichever way, so much of their total is a volatility bet, not a direction call.
- **The option price decides the top two.** With every option 10% dearer, closer to where 2024’s real one-day options sat, N04 keeps +66.6R and N03 +7.6R. N05 keeps +43.9R, and still +18.9R with options 20% dearer.
- **Costs matter less.** $0.02 half spreads and $0.65 fees cost 11–29R; even $0.05 half spreads, a fast market, leave all three positive.
- **A few days carry them.** Without their 20 best trades, N04 is flat and N03 and N05 lose money.
- **2025–2026 alone are not distinguishable from zero.** The bootstrap interval spans zero for all three, and the deflated Sharpe is under 1% at 20 trials; 95% would be convincing.

<p align="center">
  <img src="docs/assets/equity-curve.png" alt="Cumulative R from January 2024 to 30 November 2026 for the top 3 naked 0DTE strategies, with the +25R kill line and the +160R goal" width="900">
</p>

**N05 is the sturdiest of the three, not the biggest.** It is the only one positive in every year, the only one whose direction beats every coin flip, the one with the smallest drawdown (20.6R), and the one that survives options 20% dearer. N04 made the most, but it made it in 2024, and it has given back 41R since its peak in April 2025.

## All 20 strategies

<p align="center">
  <img src="docs/assets/scoreboard.png" alt="All 20 naked 0DTE strategies: 2024 net R against the +25R kill line, with the January 2024 to November 2026 total for the 8 that survived" width="900">
</p>

| Strategy | Trade | 2024 (kill test) | Result | Jan 2024 – Nov 2026 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- |
| N01 First half hour, at the money | bought | +52.2R | survived | +65.8R | +32.0R | −18.4R |
| N02 First half hour, half a move out, closed at 15:30 | bought | +87.8R | survived | +67.6R | +17.5R | −37.7R |
| **N03** Stop-and-reverse (OptionsBacktests S29), a quarter move out | bought | +86.4R | survived | **+95.1R** | +34.1R | −25.4R |
| **N04** Two playbooks (OptionsBacktests S30), a quarter move out | bought | +168.9R | survived | **+200.4R** | +57.0R | −25.4R |
| **N05** Noise-area breakouts with a band exit | bought | +42.2R | survived | **+74.4R** | +30.9R | +1.2R |
| N06 NasdaqBacktests’ five-condition entry with its ATR stop and trail | bought | +44.3R | survived | +71.4R | +17.7R | +9.5R |
| N07 Opening-range breakout at 09:35 | bought | +28.7R | survived | +55.8R | +20.9R | +6.2R |
| N08 Into-the-close momentum, held to expiry | bought | −6.4R | killed | | | |
| N09 Gap and go | bought | +12.1R | killed | | | |
| N10 Held trend, bought for the afternoon | bought | +0.3R | killed | | | |
| N11 Volatility-expansion breakout | bought | +6.2R | killed | | | |
| N12 Lottery ticket: first half hour, one move out, held to expiry | bought | +58.0R | survived | −106.2R | −63.7R | −100.5R |
| N13 First half hour with a double-or-half bracket | bought | +23.5R | killed | | | |
| N14 Long straddle on fast mornings | bought pair | −1.6R | killed | | | |
| N15 Sell the other side of the first half hour | sold | −2.0R | killed | | | |
| N16 Sell against the stop-and-reverse direction | sold | −10.3R | killed | | | |
| N17 Short strangle every day at 10:00 (benchmark) | sold pair | −18.0R | killed | | | |
| N18 Calm-day short strangle | sold pair | +3.4R | killed | | | |
| N19 Afternoon short straddle on range days | sold pair | −25.5R | killed | | | |
| N20 Last-hour short strangle | sold pair | −8.1R | killed | | | |

Every strategy’s idea, source and exact rules are in [`strategies.py`](strategies.py) and on the dashboard’s All 20 tab.

## Why this exists

A debit spread caps both sides of a trade: the loss at the debit, the gain at the width. OptionsBacktests found that a trend-day rule earned well inside that box. A naked option removes one of the two caps:
- **bought**, the loss is still capped at the premium, but the gain is not: a trend day can pay 10–20 times the premium;
- **sold**, the gain is capped at the credit and the loss is open, so the trade lives or dies by its stop.

The question here is whether either shape, on the same rules and the same option model, can earn **+160R by November 2026 without a losing year**, judged by a kill rule that does not allow rescue tuning.

## What the project implements

| Capability | Implementation |
| --- | --- |
| Naked-option engine | Single 0DTE calls and puts, bought or sold, and call-and-put pairs, with strikes in expected moves, minute-bar exits, QQQ stops and trails, option stops and targets on each minute’s worst and best price, reversals and two-playbook portfolios ([`engine.py`](engine.py)). |
| Option model fitted to real quotes | OptionsBacktests’ VXN-based Black–Scholes with its measured intraday clock, time-of-day level, same-day volatility factor, two-sided smile and sticky strike ([`engine.py`](engine.py)). |
| Real-money check | Single calls bought at real OPRA asks and held to expiry, against the model’s R for the same trades ([`realcheck.py`](realcheck.py)). |
| Kill-rule protocol | One run on 2024 per strategy; survivors run on 2025 to November 2026 ([`run.py`](run.py), [`strategies.py`](strategies.py)). |
| Verification suite | 15 stress tests, 200 coin-flip controls, a weekly bootstrap and the deflated Sharpe for each of the top 3 ([`verify.py`](verify.py)). |
| Interactive dashboard | FearGreedFlow dark theme: verdict, all 20, robustness, luck tests, trades with session charts, rules ([`app.py`](app.py), [`ui/`](ui)). |
| Works without data | The committed `results/dashboard.json` opens the dashboard straight after cloning. |

## The top 3, exactly

All three share NasdaqBacktests’ definitions:
- completed 5-minute candles, overnight history in the indicators;
- entries at the open of the minute after the signal candle closes;
- full NYSE sessions only.

All three **buy** the option: a call for a long signal, a put for a short one. None has a stop on the option; the premium is the stop.

| Part | Rule |
| --- | --- |
| Noise band | `m` = mean of \|close at this clock time ÷ 09:30 open − 1\| over the last N sessions that have that clock time (N = 14 unless stated). Upper = max(O, P) × (1 + k·m), lower = min(O, P) × (1 − k·m), with O the 09:30 open, P the previous 16:00 close and k the band width (1 unless stated). NasdaqBacktests’ boundary. |
| Morning trade | At 10:00: long if the 10:00 close is above the 09:30 open, short if below. |
| Reversal | At each check mark, a close outside the band against the open option sells it; 5 minutes later the other side is bought (or one is bought if flat). |
| Strike | **0.25 expected moves out of the money** (N05: at the money). Expected move = spot × at-the-money vol × √(variance left to 16:00). Strikes rounded to $1. |
| Costs | $0.01 half bid/ask plus $0.40 commission and fees per contract, on each side ($0.014 per option per side). |

| Strategy | Signals | Exit | Positions |
| --- | --- | --- | --- |
| **N04** | Playbook A: the 10:00 morning trade, reversed on band breaks checked every 15 minutes from 10:30 to 15:00, on a 10-session band × 1.25. Playbook B: the first half-hour close outside the 20-session noise band from 10:30 to 15:00, held. | 15:30 | up to 2 |
| **N03** | The 10:00 morning trade, reversed on band breaks checked at 11:00, 12:00, 13:00 and 14:00 only, on a 14-session band × 1.25. | 15:30 | one |
| **N05** | At each half-hour mark from 10:00 to 14:30, long above the noise band, short below it. Out at a half-hour close back inside the band; re-armed after a close inside it. | the band, or 15:55 | one |

N04 and N03 are OptionsBacktests’ S30 and S29 with the spread replaced by one option. N05 is Zarattini, Aziz & Barbon’s noise-area rule, the boundary NasdaqBacktests uses, with Gao, Han, Li & Zhou’s first-half-hour momentum behind the morning trade of the other two ([Sources](#sources)).

## How a backtest runs

```mermaid
flowchart TB
    DATA["Nasdaq-QQQ-Options-Data<br/>rebuild.py"] -->|"qqq_m1.pkl · daily.csv · OPRA grid"| OB["../OptionsBacktests/data<br/>(or QQQ_DATA)"]
    OB --> PREP["engine.prepare()<br/>M5 candles · sessions · realised variance"]
    CLK["data/vol_profile.json<br/>the variance clock"] --> PREP
    PREP --> ENG["engine.run(strategy)<br/>signals · strike · option value each minute"]
    STR["strategies.py<br/>20 strategies, written before any ran"] --> RUN["run.py<br/>kill rule · 2024 · then to Nov 2026"]
    ENG --> RUN
    RUN --> RES["results/results.json<br/>all 20 · the top 3"]
    RES --> VER["verify.py<br/>stress · coin flips · bootstrap · DSR"]
    OB -->|"OPRA 0DTE call asks"| RC["realcheck.py<br/>calls at real asks vs the model"]
    VER --> REP["report.py"]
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
4. **Measure.** Each trade records its strike, premium, exit value, R and exit reason, and its minute-by-minute mark-to-market, so drawdown includes open losses. For N04 the marks of overlapping options add up.

## The option model

No free source has intraday QQQ option quotes for 2024–2026, so the engine prices every option. The model is OptionsBacktests’, unchanged; its calibration is documented there ([the option model](https://github.com/Darthh/OptionsBacktests#the-option-model)).

| Piece | What it is |
| --- | --- |
| Volatility level | The previous session’s VXN close × 0.791 at 10:00, falling to 0.633 at 14:00 (flat outside 10:00–14:45), fitted to OPRA at-the-money asks |
| Same-day factor | × 1.096 · q^0.343, with q = variance QQQ realised since 09:30 ÷ what VXN expected by then |
| The clock | A session holds 55.2% of a close-to-close day’s variance, 17.8% of it by 10:00 |
| Smile | Leg vol ÷ at-the-money vol = 1 + c · min(\|z\| − z₀, cap)²: puts c = 0.192 from the money, calls c = 0.159 past one move, capped at 1.40 and 2.20 moves |
| Sticky strike | The smile is centred on spot^0.75 × open^0.25 |

**The real-money check for single options.** OptionsBacktests checked spreads against real prices. [`realcheck.py`](realcheck.py) checks what this repository trades: **single 0DTE calls bought at real OPRA asks** (plus the $0.40 fee) at every grid hour from 10:00 to 14:45 on 94 sessions, November 2025 to June 2026, held to the 16:00 expiry, against the engine’s R for the same strike at the same minute.

<p align="center">
  <img src="docs/assets/real-check.png" alt="R per call held to expiry: real OPRA asks against the model, at the money and 0.25, 0.5 and 1 expected moves out" width="900">
</p>

| Strike | Calls | Real R / model R, all hours | At 10:00 only | Model price ÷ real ask |
| --- | --- | --- | --- | --- |
| At the money | 564 | +0.067 / +0.080 | +0.018 / +0.031 | 1.03 |
| 0.25 moves out (N03, N04) | 564 | +0.106 / +0.108 | −0.011 / −0.024 | 1.06 |
| 0.5 moves out | 564 | +0.146 / +0.150 | +0.016 / −0.067 | 1.12 |
| 1 move out | 555 | +0.213 / +0.268 | −0.233 / −0.303 | 1.26 |

- **Up to half a move out, the model’s R is within 0.015R a trade of the real R.** One move out it is kinder by 0.055R.
- **The model is not cheap.** It prices calls at or above the real ask (median 1.03× at the money, 1.26× one move out), so the buyers here are not profiting from options the model underprices in this window.
- **What the free data cannot check:** puts (the grid has calls only); anything before 10:00; exits before expiry; and the 2024 price level. End-of-day one-day options sat at 0.82 × VXN in 2024 and 0.76 in 2026, so the volatility × 1.1 stress is the fair test for 2024.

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

[`verify.py`](verify.py) runs these on the top 3 and writes [`results/verify.json`](results/verify.json):

| Test | What it asks |
| --- | --- |
| Costs | $0.02 half spreads with $0.65 fees; $0.05 half spreads (a fast market); a $0.005 / $0.10 low-cost broker. |
| Volatility level | Every option priced at 0.9×, 1.1× and 1.2× the calibrated volatility. |
| Opening volatility | 09:35 volatility 20% above the 10:00 level (real quotes start at 10:00); the top 3 enter at 10:00 or later, so this changes nothing. |
| Smile and wings | Flat smile, 1.5× the smile, the one-day put wing (c = 0.06), a flat call wing. |
| Strike | One step (0.25 expected moves) nearer and further. |
| Exit time | 15:00, 15:30 and 15:55 (one of them is each strategy’s own exit). |
| Coin flips | 200 runs with a random direction at the same entries. |
| Weekly bootstrap | 10,000 resamples of weeks; 95% range of R per trade, for 2024–2026 and for 2025–2026 alone. |
| Deflated Sharpe | Bailey & López de Prado, at 20 trials (every strategy written) and 100. |

## Results in detail

### By year

<p align="center">
  <img src="docs/assets/yearly.png" alt="Net R by year 2024, 2025 and 2026 for the top 3" width="900">
</p>

Each strategy earns most in 2024 and less every year after. N03 and N04 lose 25R in 2026; N05 is flat.

### Under stress

<p align="center">
  <img src="docs/assets/stress.png" alt="Net R under every stress test for the top 3" width="900">
</p>

| Stress, Jan 2024 – Nov 2026 net R | N04 | N03 | N05 |
| --- | --- | --- | --- |
| Base (calibrated model) | +200.4R | +95.1R | +74.4R |
| $0.02 half spread and $0.65 fees | +171.5R | +78.2R | +63.1R |
| $0.05 half spread and $0.65 fees | +107.2R | +40.7R | +37.2R |
| Low-cost broker ($0.005, $0.10) | +219.9R | +106.4R | +81.8R |
| Volatility × 0.9 | +362.7R | +199.8R | +112.0R |
| Volatility × 1.1 | +66.6R | +7.6R | +43.9R |
| Volatility × 1.2 | −47.2R | −67.0R | +18.9R |
| Flat smile | +244.1R | +105.9R | +74.4R |
| 1.5 × the smile | +187.6R | +92.3R | +76.0R |
| One-day put wing (c = 0.06) | +229.4R | +102.5R | +74.5R |
| Flat call wing | +197.4R | +94.0R | +73.3R |
| Strike 0.25 nearer | +198.2R | +100.5R | +58.4R |
| Strike 0.25 further | +174.0R | +76.8R | +76.5R |
| Exit 15:00 | +152.2R | +81.1R | +75.1R |
| Exit 15:30 | +200.4R | +95.1R | +101.4R |
| Exit 15:55 | +124.9R | +62.9R | +74.4R |

Only volatility × 0.9 lifts any of them over +160R with every year positive: N04 to +362.7R and N03 to +199.8R. That is the direction the model would have to be wrong in for the goal to be met; the real 2024 prices point the other way.

### Luck tests

<p align="center">
  <img src="docs/assets/random-direction.png" alt="Histograms of 200 coin-flip runs for each of the top 3 with each strategy's result marked" width="900">
</p>

On the same entries, the direction call adds +54R to N04 (+200.4R against a +146.2R coin-flip median), +47R to N03 and +56R to N05. N05 beats all 200 coin-flip runs; N04 and N03 beat 176 and 179.

## What moved the results

1. **Selling naked 0DTE premium did not pay on the calibrated model.** All six sellers were killed in 2024, from +3.4R (N18) down to −25.5R (N19). Their stops were hit on 27–48% of days, and a win averaged +0.38R to +0.85R. Priced 10% dearer, the level 2024’s real one-day options suggest, the best seller would still have made +14.9R (N15), under the line. The stops held: the worst sold trade lost 1.02R.
2. **2024 was a buyer’s year.** The 8 survivors made +568R between them in 2024, +147R in 2025 and −191R in 2026. Five of them lost money in 2026.
3. **Far-out lottery tickets were the plainest case.** N12, one expected move out of the money and held to expiry, made +58.0R in 2024 (17% of tickets paid, the best +22.8R), then −63.7R and −100.5R.
4. **Capping the winner kills a bought option.** N13 took N01’s entries with a double-or-half bracket: no trade could earn more than +1R, and 2024 fell from +52.2R to +23.5R, under the kill line. N01’s best trade held to 15:55 paid +9.4R.
5. **A handful of days pay for everything.** N04’s best trades were a 530 put bought at $0.46 at 14:20 on 18 December 2024 and sold at $8.16 (+16.3R), and a 423 call on 9 April 2025 (+15.2R). Without its 20 best trades, N04 is flat.
6. **OptionsBacktests’ 15:30 lesson carried over.** N04 and N03 close at 15:30 by design; at 15:55 they would have made +124.9R and +62.9R. N05, written with a 15:55 exit, would have made +101.4R closing at 15:30. That is reported, not applied: changing it now would be tuning.
7. **NasdaqBacktests’ own rule is the steadiest survivor outside the top 3.** N06 (+71.4R) is positive in every year, including +9.5R in 2026, but finished fourth by net R.

## Dashboard and API

```sh
python app.py
```

Opens `http://127.0.0.1:8767`. The server binds to localhost only, and answers only requests addressed to `127.0.0.1` or `localhost` on its own port from its own pages (other Hosts or Origins get 403, which blocks DNS rebinding and cross-site requests).

<p align="center">
  <img src="docs/assets/dashboard-trades.png" alt="Dashboard trades tab: QQQ five-minute candles on 18 December 2024 with the noise band, EMA16, N04's strikes, entries and exits" width="900">
</p>

| Tab | What it shows |
| --- | --- |
| Verdict | Headline metrics for the selected strategy, the bottom line, the top 3 side by side, the equity curve against the goal and kill line, results by period, net R by year. |
| All 20 | Every strategy’s 2024 result against the kill line, its total if it survived, its trade type and source. |
| Robustness | The real-money check, then every stress test with a bar against the goal, by family. |
| Luck tests | Coin-flip histogram, weekly bootstrap (2024–2026 and 2025–2026 alone), deflated Sharpe, how the strategy trades, and the distribution of R per option. |
| Trades | Every option, filterable by year, type, result and playbook. Click one to draw that session’s QQQ candles with EMA16, the noise band, the strike, entry and exit. Deep link: `#trades=2024-12-18`. |
| Rules and data | The selected strategy’s exact rules, the protocol and the data sources. |

The **strategy picker** switches every tab. Add `?s=N05` to the URL to open on a strategy.

<p align="center">
  <img src="docs/assets/dashboard-all.png" alt="Dashboard All 20 tab: every strategy's 2024 result against the kill line and its total if it survived" width="900">
</p>

| Endpoint | Behaviour |
| --- | --- |
| `GET /dashboard.json` | Everything the UI shows, written by `report.py`. |
| `GET /api/day?key=N04&date=YYYY-MM-DD` | QQQ M5 candles, EMA16, noise band, VXN and the strategy’s options for one full session. |

Without downloaded market data, the dashboard shows the committed results; `/api/day` returns 503 with instructions.

## Data

| Input | Source | Coverage |
| --- | --- | --- |
| QQQ minute bars | NAS100 bid bars from NasdaqBacktests (HistData, gaps filled from Dukascopy), scaled to QQQ by the previous session’s NAS100/QQQ close ratio | 2 Jan 2024 – 13 Nov 2026 |
| | Real QQQ 1-minute bars from Yahoo Finance | 13 – 30 Nov 2026 |
| VXN and QQQ daily closes | Yahoo Finance | Dec 2023 – Nov 2026 |
| OPRA 0DTE call asks (calibration and real-money check) | [aymanokoji/0DTE_QQQ_OPTIONS](https://github.com/aymanokoji/0DTE_QQQ_OPTIONS), built from Databento OPRA | 96 sessions, Nov 2025 – Jun 2026 |

All of it is built by OptionsBacktests’ `fetch_data.py` and published month by month in [Nasdaq-QQQ-Options-Data](https://github.com/Darthh/Nasdaq-QQQ-Options-Data). The engine reads `../OptionsBacktests/data/` (or the folder in `QQQ_DATA`); only the variance clock, `data/vol_profile.json`, is committed here.

**Untraded sessions:** 10 sessions in the test span are short in both minute feeds and are not traded (7 Mar, 12 Aug and 26 Aug 2024; 1 Jul, 27 Aug and 26 Sep 2025; 24 Mar, 28 May, 5 Jun and 8 Jun 2026). They are listed in [`data/sources.json`](data/sources.json). 714 sessions are tradable.

## Repository map

```text
NakedOptionsBacktests/
├── engine.py            option model, single-option and pair pricing, the trade loop, portfolios, statistics
├── strategies.py        all 20 strategies, in the order written, with the idea, source and exact rules of each
├── run.py               the kill-rule protocol -> results/results.json
├── verify.py            stress and luck tests for the top 3 -> results/verify.json
├── realcheck.py         single calls at real OPRA asks vs the model -> results/realcheck.json
├── report.py            dashboard data and README charts -> results/dashboard.json, docs/assets/
├── app.py               the local dashboard server and its API
├── test_engine.py       self-checks: parity, intrinsic value, no strike arbitrage, R bounds, stops, one position
├── ui/                  index.html, app.js, style.css (FearGreedFlow dark), Chart.js, Inter
├── data/                vol_profile.json and sources.json; the bars are read from OptionsBacktests' data folder
├── results/             results.json, verify.json, realcheck.json, dashboard.json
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
python run.py             # the kill-rule protocol for all 20 strategies (seconds)
python verify.py          # stress and luck tests for the top 3 (about 6 minutes)
python realcheck.py       # single calls at real OPRA asks vs the model
python report.py          # dashboard data and README charts
python app.py
```

Set `QQQ_DATA` to use another folder holding `qqq_m1.pkl`, `daily.csv` and `raw/opra-0dte/`.

To try a new strategy, append it to `STRATEGIES` in [`strategies.py`](strategies.py), with its idea, source and exact rules, before running it. Leave the others in place: together they are the trial count.

## Commands

| Command | Purpose / effect |
| --- | --- |
| `python app.py [--port PORT] [--no-browser]` | Start the dashboard on localhost. By default, try ports 8767 through 8786. |
| `python run.py [N03 N04 ...]` | Run the protocol for all strategies, or only the named ones; write every row and the top 3 to `results/results.json`. |
| `python verify.py [N03 ...]` | Stress and luck tests (the top 3 by default); entries in `results/verify.json` are replaced by key. |
| `python realcheck.py` | Single calls at real OPRA asks against the model. |
| `python report.py` | Rebuild `results/dashboard.json` and the charts in `docs/assets/`. |
| `python test_engine.py` | Put-call parity, intrinsic value, no strike arbitrage, bought options never below −1R, stops fill at their level or worse, one position at a time. |

## Troubleshooting

| Symptom | Check / next step |
| --- | --- |
| `... qqq_m1.pkl not found` | Run Nasdaq-QQQ-Options-Data’s `rebuild.py`, or set `QQQ_DATA` to a folder holding the files. |
| Session chart says “No market data yet” | The dashboard is showing committed results; see [Reproduce everything](#reproduce-everything). |
| `realcheck.py` cannot find the grid | It reads `raw/opra-0dte/0dte_real_opra_v6_grid.csv` in the data folder; `rebuild.py` writes it. |
| `... is not a full NYSE session in the data` | The date is a weekend, holiday or early close, or falls outside the data. |
| `key must be one of the top 3 strategies` | `/api/day` only serves the strategies in `results.json`’s top 3. |
| `403 forbidden` from the dashboard | Open it at `127.0.0.1` or `localhost` on the port it printed; other hostnames are refused. |
| `a sold option needs stop > 1` | A sold option’s stop defines its 1R; give it one. |

## Limitations

- **Modelled options.** The intraday calibration covers 96 sessions from November 2025 to June 2026, calls only, from 10:00. Puts, the minutes before 10:00 and the 2024 price level are extrapolated, and the top two strategies depend on that level.
- **Exits are not checked against real bids.** The real-money check holds calls to expiry; the strategies sell at 15:30 or 15:55 at model value less costs.
- **One family at the top.** N03 and N04 share the morning-trade-and-reverse rule, and N04’s playbook B is close to N05, so the top 3 win and lose on many of the same days.
- **Fills at model mid ± costs.** Real fills on a fast trend day can be worse than a $0.01 half spread; the $0.05 stress is the check.
- **Sold-option stops fill at the level.** Minute bars cannot show a fast market inside a minute, beyond its high and low.
- **Equity from a CFD.** Minute bars are NAS100 CFD bid prices scaled to QQQ until 13 November 2026.
- **R is per option.** N04 can have 2R open at once; position sizing and margin are not modelled. Selling naked options needs margin this model does not track.

## Sources

- C. Zarattini, A. Aziz & A. Barbon (2024), *Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)*, SSRN 4824172. The noise area.
- L. Gao, Y. Han, S. Z. Li & G. Zhou (2018), *Market intraday momentum*, Journal of Financial Economics 129(2). The first half hour’s direction.
- G. Baltussen, Z. Da, S. Lammers & M. Martens (2021), *Hedging demand and market intraday momentum*, Journal of Financial Economics 142(1).
- C. Zarattini & A. Aziz (2023), *Can Day Trading Really Be Profitable?*, SSRN working paper. The opening-range breakout.
- D. Bailey & M. López de Prado (2014), *The Deflated Sharpe Ratio*, Journal of Portfolio Management 40(5).
- NasdaqBacktests: [github.com/Darthh/NasdaqBacktests](https://github.com/Darthh/NasdaqBacktests). OptionsBacktests: [github.com/Darthh/OptionsBacktests](https://github.com/Darthh/OptionsBacktests).

## Contributing and license

Issues and pull requests are welcome. Add a strategy by appending it to `strategies.py` with its reasoning before its first run, and keep the kill rule. MIT, see [LICENSE](LICENSE). Research only; not financial advice.
