# Trade Journal

Grades: A = all rules met, B = one borderline, C = a rule broken (or 2+ borderline). Crossover trades are read on daily candles; intraday trades (inverse fair value gap, liquidity sweep) on 5-minute candles.

## #1 · 2026-11-17 · SPY · LONG · LOSS -1.11R · Grade C

**Opened:** 2026-11-17 09:40 ET (NY AM)  
**Closed:** 2026-11-17 10:05 ET (Stop hit)

| Entry | Stop | First step | Avg exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 738.01 | 737.44 | 740.77 | 737.38 | -0.63 | -1.11R | -20.84 (33 sh) |

- Exit: 2 sh at 737.35 (10:05, Stop)
- Exit: 1 sh at 737.34 (10:05, Stop)
- Exit: 17 sh at 737.39 (10:05, Stop)
- Exit: 8 sh at 737.38 (10:05, Stop)
- Exit: 4 sh at 737.35 (10:05, Stop)
- Exit: 1 sh at 737.38 (10:05, Stop)

**Setup:** Liquidity sweep and reversal: price traded below the prior-day low (738.07) at 09:35 (extreme 737.49), then a 5-min close 738.12 back above it at 09:40. Market entry, stop behind the sweep extreme, scaling out every 2.66 (first step 3.97R). Order placed 09:40 ET.
- Reclaim: 1 bar(s) after the sweep
- Levels: premarket 735.7–741.73, prior day 738.07–749.82
- Stop distance: 0.67 per share (0.09% of price)

**Higher-timeframe bias:** bearish (weekly). The long goes against with it.

**Market context:** trend downtrend (price -3.33% vs 50-day MA, 50-day MA -0.39% over 10 days) · volatility normal (daily ATR 1.83% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Level in play at the open: prior-day low 738.07
- MET: Sweep: a 5-min bar traded below it at 09:35 (extreme 737.49)
- MET: Reclaim: 5-min close 738.12 back above it within 3 bars (09:40)
- MET: Entry signal between 09:35 and 11:30 ET
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (33 sh, $24,358); no margin
- MET: Hard limit: daily loss under $250 (today +0.00)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- BORDERLINE: Higher-timeframe (weekly) bias agrees with the trade direction
- BORDERLINE: Level reclaimed on the sweep bar itself
- MET: Stop at least 0.08% of price from entry
- MET: Entry signal by 10:45 ET

**Grade:** C (2 borderline: Higher-timeframe (weekly) bias agrees with the trade direction; Level reclaimed on the sweep bar itself)

**Post-mortem:** **(b) Weak/borderline setup.** Filter that would have kept me out: `skip_sweep_htf_not_aligned` (weekly bias not aligned with the trade direction), `skip_sweep_slow_reclaim` (level reclaimed one or two bars after the sweep, not on the sweep bar).

## #2 · 2026-11-17 · QQQ · SHORT · WIN +0.46R · Grade A

**Opened:** 2026-11-17 11:25 ET (NY AM)  
**Closed:** 2026-11-17 12:05 ET (Breakeven stop after step 1)

| Entry | Stop | First step | Avg exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 653.45 | 656.54 | 651.04 | 652.01 | +1.44 | +0.46R | +54.60 (38 sh) |

- Exit: 19 sh at 650.99 (11:45, Step 1)
- Exit: 10 sh at 653.09 (12:05, Stop)
- Exit: 5 sh at 652.93 (12:05, Stop)
- Exit: 2 sh at 653.01 (12:05, Stop)
- Exit: 1 sh at 653.03 (12:05, Stop)
- Exit: 1 sh at 653.09 (12:05, Stop)

**Setup:** Inverse fair value gap with the order flow: order flow bearish (last break of structure), then a 5-min close 653.21 below the bullish fair value gap 653.39–653.62 (formed 11:10) at 11:25. Limit at the retest of the gap (653.39), stop beyond the leg's extreme (656.49), scaling out every 2.35 (first step 0.75R). Order placed 11:25 ET.
- Gap age when inverted: 3 five-minute bar(s)
- Stop distance: 3.15 per share (0.48% of price)

**Higher-timeframe bias:** bearish (weekly). The short agrees with it.

**Market context:** trend downtrend (price -8.82% vs 50-day MA, 50-day MA -1.03% over 10 days) · volatility normal (daily ATR 2.94% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Order flow bearish: the last break of structure was down
- MET: Bullish fair value gap 653.39-653.62 formed at 11:10, within 12 bars
- MET: Inverted: 5-min close 653.21 below it at 11:25
- MET: Setup completed between 10:00 and 12:00 ET
- MET: Limit entry at the retest of the gap (653.39), good for 45 minutes
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (38 sh, $24,829); no margin
- MET: Hard limit: daily loss under $250 (today -20.94)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- MET: Higher-timeframe (weekly) bias agrees with the trade direction
- MET: Gap formed within the last 30 minutes
- MET: Stop at least 0.08% of price from entry
- MET: Stop at most 0.6% of price from entry

**Grade:** A (all rules met)

## #3 · 2026-11-18 · QQQ · SHORT · WIN +0.69R · Grade C

**Opened:** 2026-11-18 10:59 ET (NY AM)  
**Closed:** 2026-11-18 11:24 ET (Trailing stop after step 2)

| Entry | Stop | First step | Avg exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 658.50 | 662.85 | 656.13 | 655.50 | +3.00 | +0.69R | +83.86 (28 sh) |

- Exit: 14 sh at 656.12 (11:13, Step 1)
- Exit: 7 sh at 653.64 (11:20, Step 2)
- Exit: 4 sh at 656.13 (11:24, Stop)
- Exit: 2 sh at 656.14 (11:24, Stop)
- Exit: 1 sh at 656.18 (11:24, Stop)

**Setup:** Inverse fair value gap with the order flow: order flow bearish (last break of structure), then a 5-min close 657.04 below the bullish fair value gap 658.50–659.49 (formed 10:05) at 10:40. Limit at the retest of the gap (658.50), stop beyond the leg's extreme (662.80), scaling out every 2.37 (first step 0.54R). Order placed 10:40 ET.
- Gap age when inverted: 7 five-minute bar(s)
- Stop distance: 4.35 per share (0.66% of price)

**Higher-timeframe bias:** bearish (weekly). The short agrees with it.

**Market context:** trend downtrend (price -7.95% vs 50-day MA, 50-day MA -1.15% over 10 days) · volatility high (daily ATR 3.04% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Order flow bearish: the last break of structure was down
- MET: Bullish fair value gap 658.50-659.49 formed at 10:05, within 12 bars
- MET: Inverted: 5-min close 657.04 below it at 10:40
- MET: Setup completed between 10:00 and 12:00 ET
- MET: Limit entry at the retest of the gap (658.50), good for 45 minutes
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (28 sh, $18,438); no margin
- MET: Hard limit: daily loss under $250 (today +0.00)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- MET: Higher-timeframe (weekly) bias agrees with the trade direction
- BORDERLINE: Gap formed within the last 30 minutes
- MET: Stop at least 0.08% of price from entry
- BORDERLINE: Stop at most 0.6% of price from entry

**Grade:** C (2 borderline: Gap formed within the last 30 minutes; Stop at most 0.6% of price from entry)

## #4 · 2026-11-18 · SPY · LONG · WIN +1.27R · Grade C

**Opened:** 2026-11-18 11:25 ET (NY AM)  
**Closed:** 2026-11-18 12:26 ET (Closed outside the bot after step 1)

| Entry | Stop | First step | Avg exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 729.40 | 726.85 | 732.25 | 732.64 | +3.25 | +1.27R | +110.33 (34 sh) |

- Exit: 17 sh at 732.29 (12:23, Step 1)
- Exit: 17 sh at 733.00 (12:26, Closed outside the bot)

**Setup:** Liquidity sweep and reversal: price traded below the prior-day low (727.00) at 11:25 (extreme 726.90), then a 5-min close 729.83 back above it at 11:25. Market entry, stop behind the sweep extreme, scaling out every 2.63 (first step 0.95R). Order placed 11:25 ET.
- Reclaim: on the sweep bar
- Levels: premarket 732.54–737.39, prior day 727.0–739.76
- Stop distance: 2.77 per share (0.38% of price)

**Higher-timeframe bias:** bearish (weekly). The long goes against with it.

**Market context:** trend downtrend (price -4.36% vs 50-day MA, 50-day MA -0.46% over 10 days) · volatility normal (daily ATR 1.94% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Level in play at the open: prior-day low 727.00
- MET: Sweep: a 5-min bar traded below it at 11:25 (extreme 726.90)
- MET: Reclaim: 5-min close 729.83 back above it within 3 bars (11:25)
- MET: Entry signal between 09:35 and 11:30 ET
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (34 sh, $24,807); no margin
- MET: Hard limit: daily loss under $250 (today +83.97)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- BORDERLINE: Higher-timeframe (weekly) bias agrees with the trade direction
- MET: Level reclaimed on the sweep bar itself
- MET: Stop at least 0.08% of price from entry
- BORDERLINE: Entry signal by 10:45 ET

**Grade:** C (2 borderline: Higher-timeframe (weekly) bias agrees with the trade direction; Entry signal by 10:45 ET)

## #5 · 2026-11-19 · QQQ · LONG · LOSS -0.95R · Grade B

**Opened:** 2026-11-19 10:06 ET (NY AM)  
**Closed:** 2026-11-19 10:12 ET (Stop hit)

| Entry | Stop | First step | Avg exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 672.15 | 670.08 | 674.60 | 670.18 | -1.97 | -0.95R | -73.03 (37 sh) |

- Exit: 19 sh at 670.17 (10:12, Stop)
- Exit: 9 sh at 670.21 (10:12, Stop)
- Exit: 5 sh at 670.16 (10:12, Stop)
- Exit: 2 sh at 670.14 (10:12, Stop)
- Exit: 1 sh at 670.16 (10:12, Stop)
- Exit: 1 sh at 670.16 (10:12, Stop)

**Setup:** Inverse fair value gap with the order flow: order flow bullish (last break of structure), then a 5-min close 673.09 above the bearish fair value gap 671.81–672.18 (formed 10:00) at 10:05. Limit at the retest of the gap (672.18), stop beyond the leg's extreme (670.13), scaling out every 2.42 (first step 1.15R). Order placed 10:05 ET.
- Gap age when inverted: 1 five-minute bar(s)
- Stop distance: 2.10 per share (0.31% of price)

**Higher-timeframe bias:** bearish (weekly). The long goes against with it.

**Market context:** trend downtrend (price -5.89% vs 50-day MA, 50-day MA -1.25% over 10 days) · volatility normal (daily ATR 2.93% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Order flow bullish: the last break of structure was up
- MET: Bearish fair value gap 671.81-672.18 formed at 10:00, within 12 bars
- MET: Inverted: 5-min close 673.09 above it at 10:05
- MET: Setup completed between 10:00 and 12:00 ET
- MET: Limit entry at the retest of the gap (672.18), good for 45 minutes
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (37 sh, $24,871); no margin
- MET: Hard limit: daily loss under $250 (today +0.00)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- BORDERLINE: Higher-timeframe (weekly) bias agrees with the trade direction
- MET: Gap formed within the last 30 minutes
- MET: Stop at least 0.08% of price from entry
- MET: Stop at most 0.6% of price from entry

**Grade:** B (one borderline: Higher-timeframe (weekly) bias agrees with the trade direction)

**Post-mortem:** **(b) Weak/borderline setup.** Filter that would have kept me out: `skip_ifvg_htf_not_aligned` (weekly bias not aligned with the trade direction).

## #6 · 2026-11-19 · SPY · LONG · WIN +3.35R · Grade B

**Opened:** 2026-11-19 10:40 ET (NY AM)  
**Closed:** 2026-11-19 11:40 ET (Target hit)

| Entry | Stop | Target | Exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 726.96 | 725.62 | 731.34 | 731.45 | +4.49 | +3.35R | +152.66 (34 sh) |

- Exit: 34 sh at 731.45 (11:40, Step 1)

**Setup:** Liquidity sweep and reversal: price traded below the prior-day low (726.79) at 10:40 (extreme 725.67), then a 5-min close 726.89 back above it at 10:40. Market entry, stop behind the sweep extreme, fixed target 3R away (4.29 per share). Order placed 10:40 ET.
- Reclaim: on the sweep bar
- Levels: premarket 734.49–740.25, prior day 726.79–735.06
- Stop distance: 1.43 per share (0.20% of price)

**Higher-timeframe bias:** bearish (weekly). The long goes against with it.

**Market context:** trend downtrend (price -4.62% vs 50-day MA, 50-day MA -0.54% over 10 days) · volatility normal (daily ATR 1.97% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Level in play at the open: prior-day low 726.79
- MET: Sweep: a 5-min bar traded below it at 10:40 (extreme 725.67)
- MET: Reclaim: 5-min close 726.89 back above it within 3 bars (10:40)
- MET: Entry signal between 09:35 and 11:30 ET
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (34 sh, $24,720); no margin
- MET: Hard limit: daily loss under $250 (today -72.91)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- BORDERLINE: Higher-timeframe (weekly) bias agrees with the trade direction
- MET: Level reclaimed on the sweep bar itself
- MET: Stop at least 0.08% of price from entry
- MET: Entry signal by 10:45 ET

**Grade:** B (one borderline: Higher-timeframe (weekly) bias agrees with the trade direction)

## #7 · 2026-11-20 · SPY · SHORT · LOSS -0.99R · Grade A

**Opened:** 2026-11-20 09:50 ET (NY AM)  
**Closed:** 2026-11-20 09:54 ET (Stop hit)

| Entry | Stop | Target | Exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 712.89 | 715.05 | 707.17 | 715.02 | -2.13 | -0.99R | -74.55 (35 sh) |

- Exit: 35 sh at 715.02 (09:54, Stop)

**Setup:** Liquidity sweep and reversal: price traded above the premarket high (714.96) at 09:50 (extreme 715.00), then a 5-min close 713.78 back below it at 09:50. Market entry, stop behind the sweep extreme, fixed target 3R away (5.91 per share). Order placed 09:50 ET.
- Reclaim: on the sweep bar
- Levels: premarket 692.15–714.96, prior day 714.92–739.9
- Stop distance: 1.97 per share (0.28% of price)

**Higher-timeframe bias:** bearish (weekly). The short agrees with it.

**Market context:** trend downtrend (price -6.36% vs 50-day MA, 50-day MA -0.57% over 10 days) · volatility normal (daily ATR 2.06% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Level in play at the open: premarket high 714.96
- MET: Sweep: a 5-min bar traded above it at 09:50 (extreme 715.00)
- MET: Reclaim: 5-min close 713.78 back below it within 3 bars (09:50)
- MET: Entry signal between 09:35 and 11:30 ET
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (35 sh, $24,958); no margin
- MET: Hard limit: daily loss under $250 (today +0.00)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- MET: Higher-timeframe (weekly) bias agrees with the trade direction
- MET: Level reclaimed on the sweep bar itself
- MET: Stop at least 0.08% of price from entry
- MET: Entry signal by 10:45 ET

**Grade:** A (all rules met)

**Post-mortem:** **(c) Valid setup, normal loss.** No change needed.

## #8 · 2026-11-24 · SPY · LONG · WIN +3.57R · Grade B

**Opened:** 2026-11-24 09:35 ET (NY AM)  
**Closed:** 2026-11-24 09:51 ET (Target hit)

| Entry | Stop | Target | Exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 713.73 | 712.12 | 719.40 | 719.48 | +5.75 | +3.57R | +201.25 (35 sh) |

- Exit: 35 sh at 719.48 (09:51, Step 1)

**Setup:** Liquidity sweep and reversal: price traded below the prior-day low (713.53) at 09:35 (extreme 712.16), then a 5-min close 714.35 back above it at 09:35. Market entry, stop behind the sweep extreme, fixed target 3R away (5.46 per share). Order placed 09:35 ET.
- Reclaim: on the sweep bar
- Levels: premarket 711.4–725.16, prior day 713.53–727.98
- Stop distance: 1.82 per share (0.26% of price)

**Higher-timeframe bias:** bearish (weekly). The long goes against with it.

**Market context:** trend downtrend (price -5.97% vs 50-day MA, 50-day MA -0.73% over 10 days) · volatility normal (daily ATR 2.58% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Level in play at the open: prior-day low 713.53
- MET: Sweep: a 5-min bar traded below it at 09:35 (extreme 712.16)
- MET: Reclaim: 5-min close 714.35 back above it within 3 bars (09:35)
- MET: Entry signal between 09:35 and 11:30 ET
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (35 sh, $24,988); no margin
- MET: Hard limit: daily loss under $250 (today +0.00)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- BORDERLINE: Higher-timeframe (weekly) bias agrees with the trade direction
- MET: Level reclaimed on the sweep bar itself
- MET: Stop at least 0.08% of price from entry
- MET: Entry signal by 10:45 ET

**Grade:** B (one borderline: Higher-timeframe (weekly) bias agrees with the trade direction)

## #9 · 2026-11-24 · QQQ · LONG · WIN +0.66R · Grade C

**Opened:** 2026-11-24 11:50 ET (NY AM)  
**Closed:** 2026-11-24 12:52 ET (Trailing stop after step 2)

| Entry | Stop | First step | Avg exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 635.71 | 631.10 | 638.01 | 638.76 | +3.05 | +0.66R | +82.43 (27 sh) |

- Exit: 14 sh at 638.30 (12:10, Step 1)
- Exit: 7 sh at 640.36 (12:33, Step 2)
- Exit: 3 sh at 637.98 (12:52, Stop)
- Exit: 2 sh at 637.98 (12:52, Stop)
- Exit: 1 sh at 637.98 (12:52, Stop)

**Setup:** Inverse fair value gap with the order flow: order flow bullish (last break of structure), then a 5-min close 635.76 above the bearish fair value gap 635.00–635.72 (formed 10:50) at 11:50. Limit at the retest of the gap (635.72), stop beyond the leg's extreme (631.15), scaling out every 2.29 (first step 0.5R). Order placed 11:50 ET.
- Gap age when inverted: 12 five-minute bar(s)
- Stop distance: 4.62 per share (0.73% of price)

**Higher-timeframe bias:** bearish (weekly). The long goes against with it.

**Market context:** trend downtrend (price -10.43% vs 50-day MA, 50-day MA -1.43% over 10 days) · volatility high (daily ATR 3.79% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Order flow bullish: the last break of structure was up
- MET: Bearish fair value gap 635.00-635.72 formed at 10:50, within 12 bars
- MET: Inverted: 5-min close 635.76 above it at 11:50
- MET: Setup completed between 10:00 and 12:00 ET
- MET: Limit entry at the retest of the gap (635.72), good for 45 minutes
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (27 sh, $17,164); no margin
- MET: Hard limit: daily loss under $250 (today +201.25)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- BORDERLINE: Higher-timeframe (weekly) bias agrees with the trade direction
- BORDERLINE: Gap formed within the last 30 minutes
- MET: Stop at least 0.08% of price from entry
- BORDERLINE: Stop at most 0.6% of price from entry

**Grade:** C (3 borderline: Higher-timeframe (weekly) bias agrees with the trade direction; Gap formed within the last 30 minutes; Stop at most 0.6% of price from entry)

## #10 · 2026-11-25 · QQQ · LONG · WIN +0.46R · Grade C

**Opened:** 2026-11-25 10:00 ET (NY AM)  
**Closed:** 2026-11-25 12:21 ET (Trailing stop after step 3)

| Entry | Stop | First step | Avg exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 616.65 | 607.76 | 619.14 | 620.70 | +4.05 | +0.46R | +52.64 (13 sh) |

- Exit: 7 sh at 619.47 (12:09, Step 1)
- Exit: 3 sh at 621.43 (12:15, Step 2)
- Exit: 2 sh at 623.63 (12:18, Step 3)
- Exit: 1 sh at 621.25 (12:21, Stop)

**Setup:** Inverse fair value gap with the order flow: order flow bullish (last break of structure), then a 5-min close 618.22 above the bearish fair value gap 612.97–616.92 (formed 09:40) at 10:00. Limit at the retest of the gap (616.92), stop beyond the leg's extreme (607.81), scaling out every 2.22 (first step 0.24R). Order placed 10:00 ET.
- Gap age when inverted: 4 five-minute bar(s)
- Stop distance: 9.16 per share (1.49% of price)

**Higher-timeframe bias:** bearish (weekly). The long goes against with it.

**Market context:** trend downtrend (price -12.92% vs 50-day MA, 50-day MA -1.50% over 10 days) · volatility high (daily ATR 3.95% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Order flow bullish: the last break of structure was up
- MET: Bearish fair value gap 612.97-616.92 formed at 09:40, within 12 bars
- MET: Inverted: 5-min close 618.22 above it at 10:00
- MET: Setup completed between 10:00 and 12:00 ET
- MET: Limit entry at the retest of the gap (616.92), good for 45 minutes
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (13 sh, $8,020); no margin
- MET: Hard limit: daily loss under $250 (today +0.00)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- BORDERLINE: Higher-timeframe (weekly) bias agrees with the trade direction
- MET: Gap formed within the last 30 minutes
- MET: Stop at least 0.08% of price from entry
- BORDERLINE: Stop at most 0.6% of price from entry

**Grade:** C (2 borderline: Higher-timeframe (weekly) bias agrees with the trade direction; Stop at most 0.6% of price from entry)

## #11 · 2026-11-30 · SPY · LONG · WIN +3.64R · Grade B

**Opened:** 2026-11-30 10:35 ET (NY AM)  
**Closed:** 2026-11-30 11:18 ET (Target hit)

| Entry | Stop | Target | Exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 729.77 | 728.90 | 732.90 | 732.94 | +3.17 | +3.64R | +107.78 (34 sh) |

- Exit: 34 sh at 732.94 (11:18, Step 1)

**Setup:** Liquidity sweep and reversal: price traded below the premarket low (729.26) at 10:35 (extreme 728.95), then a 5-min close 729.59 back above it at 10:35. Market entry, stop behind the sweep extreme, fixed target 3R away (3.00 per share). Order placed 10:35 ET.
- Reclaim: on the sweep bar
- Levels: premarket 729.26–734.57, prior day 719.61–731.04
- Stop distance: 1.00 per share (0.14% of price)

**Higher-timeframe bias:** bearish (weekly). The long goes against with it.

**Market context:** trend downtrend (price -3.61% vs 50-day MA, 50-day MA -0.94% over 10 days) · volatility normal (daily ATR 2.34% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Level in play at the open: premarket low 729.26
- MET: Sweep: a 5-min bar traded below it at 10:35 (extreme 728.95)
- MET: Reclaim: 5-min close 729.59 back above it within 3 bars (10:35)
- MET: Entry signal between 09:35 and 11:30 ET
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (34 sh, $24,817); no margin
- MET: Hard limit: daily loss under $250 (today +0.00)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- BORDERLINE: Higher-timeframe (weekly) bias agrees with the trade direction
- MET: Level reclaimed on the sweep bar itself
- MET: Stop at least 0.08% of price from entry
- MET: Entry signal by 10:45 ET

**Grade:** B (one borderline: Higher-timeframe (weekly) bias agrees with the trade direction)

## #12 · 2026-12-02 · QQQ · LONG · WIN +0.52R · Grade C

**Opened:** 2026-12-02 11:21 ET (NY AM)  
**Closed:** 2026-12-02 15:55 ET (End-of-day flatten (15:55) after step 1)

| Entry | Stop | First step | Avg exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 665.58 | 661.96 | 668.02 | 667.46 | +1.87 | +0.52R | +63.75 (34 sh) |

- Exit: 17 sh at 668.02 (12:39, Step 1)
- Exit: 17 sh at 666.89 (15:55, End-of-day flatten (15:55))

**Setup:** Inverse fair value gap with the order flow: order flow bullish (last break of structure), then a 5-min close 665.67 above the bearish fair value gap 665.17–665.62 (formed 10:25) at 11:10. Limit at the retest of the gap (665.62), stop beyond the leg's extreme (662.01), scaling out every 2.40 (first step 0.66R). Order placed 11:10 ET.
- Gap age when inverted: 9 five-minute bar(s)
- Stop distance: 3.66 per share (0.55% of price)

**Higher-timeframe bias:** bearish (weekly). The long goes against with it.

**Market context:** trend downtrend (price -5.32% vs 50-day MA, 50-day MA -1.89% over 10 days) · volatility high (daily ATR 3.32% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Order flow bullish: the last break of structure was up
- MET: Bearish fair value gap 665.17-665.62 formed at 10:25, within 12 bars
- MET: Inverted: 5-min close 665.67 above it at 11:10
- MET: Setup completed between 10:00 and 12:00 ET
- MET: Limit entry at the retest of the gap (665.62), good for 45 minutes
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (34 sh, $22,631); no margin
- MET: Hard limit: daily loss under $250 (today +15.90)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- BORDERLINE: Higher-timeframe (weekly) bias agrees with the trade direction
- BORDERLINE: Gap formed within the last 30 minutes
- MET: Stop at least 0.08% of price from entry
- MET: Stop at most 0.6% of price from entry

**Grade:** C (2 borderline: Higher-timeframe (weekly) bias agrees with the trade direction; Gap formed within the last 30 minutes)

## #13 · 2026-12-02 · SPY · SHORT · WIN +4.90R · Grade A

**Opened:** 2026-12-02 10:00 ET (NY AM)  
**Closed:** 2026-12-03 09:31 ET (Closed outside the bot)

| Entry | Stop | Target | Exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 740.09 | 741.29 | 736.01 | 734.21 | +5.88 | +4.90R | +194.04 (33 sh) |

- Exit: 33 sh at 734.21 (09:31, Closed outside the bot)

**Setup:** Liquidity sweep and reversal: price traded above the premarket high (741.23) at 10:00 (extreme 741.24), then a 5-min close 739.93 back below it at 10:00. Market entry, stop behind the sweep extreme, fixed target 3R away (3.96 per share). Order placed 10:00 ET.
- Reclaim: on the sweep bar
- Levels: premarket 735.58–741.23, prior day 733.44–740.24
- Stop distance: 1.32 per share (0.18% of price)

**Higher-timeframe bias:** bearish (weekly). The short agrees with it.

**Market context:** trend downtrend (price -2.11% vs 50-day MA, 50-day MA -0.99% over 10 days) · volatility normal (daily ATR 2.18% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Level in play at the open: premarket high 741.23
- MET: Sweep: a 5-min bar traded above it at 10:00 (extreme 741.24)
- MET: Reclaim: 5-min close 739.93 back below it within 3 bars (10:00)
- MET: Entry signal between 09:35 and 11:30 ET
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (33 sh, $24,419); no margin
- MET: Hard limit: daily loss under $250 (today +0.00)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- MET: Higher-timeframe (weekly) bias agrees with the trade direction
- MET: Level reclaimed on the sweep bar itself
- MET: Stop at least 0.08% of price from entry
- MET: Entry signal by 10:45 ET

**Grade:** A (all rules met)

## #14 · 2026-12-08 · SPY · LONG · LOSS -0.98R · Grade B

**Opened:** 2026-12-08 09:35 ET (NY AM)  
**Closed:** 2026-12-08 10:02 ET (Stop hit)

| Entry | Stop | Target | Exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 723.73 | 722.04 | 727.20 | 722.07 | -1.66 | -0.98R | -56.44 (34 sh) |

- Exit: 34 sh at 722.07 (10:02, Stop)

**Setup:** Liquidity sweep and reversal: price traded below the premarket low (722.29) at 09:35 (extreme 722.09), then a 5-min close 723.95 back above it at 09:35. Market entry, stop behind the sweep extreme, fixed target 3R away (3.87 per share). Order placed 09:35 ET.
- Reclaim: on the sweep bar
- Levels: premarket 722.29–725.32, prior day 718.92–725.64
- Stop distance: 1.29 per share (0.18% of price)

**Higher-timeframe bias:** bearish (weekly). The long goes against with it.

**Market context:** trend downtrend (price -3.93% vs 50-day MA, 50-day MA -0.94% over 10 days) · volatility normal (daily ATR 2.08% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Level in play at the open: premarket low 722.29
- MET: Sweep: a 5-min bar traded below it at 09:35 (extreme 722.09)
- MET: Reclaim: 5-min close 723.95 back above it within 3 bars (09:35)
- MET: Entry signal between 09:35 and 11:30 ET
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (34 sh, $24,593); no margin
- MET: Hard limit: daily loss under $250 (today +0.00)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- BORDERLINE: Higher-timeframe (weekly) bias agrees with the trade direction
- MET: Level reclaimed on the sweep bar itself
- MET: Stop at least 0.08% of price from entry
- MET: Entry signal by 10:45 ET

**Grade:** B (one borderline: Higher-timeframe (weekly) bias agrees with the trade direction)

**Post-mortem:** **(b) Weak/borderline setup.** Filter that would have kept me out: `skip_sweep_htf_not_aligned` (weekly bias not aligned with the trade direction).

## #15 · 2026-12-09 · QQQ · LONG · LOSS -1.02R · Grade B

**Opened:** 2026-12-09 11:21 ET (NY AM)  
**Closed:** 2026-12-09 11:57 ET (Stop hit)

| Entry | Stop | First step | Avg exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 652.86 | 650.82 | 655.21 | 650.79 | -2.07 | -1.02R | -78.83 (38 sh) |

- Exit: 19 sh at 650.77 (11:57, Stop)
- Exit: 10 sh at 650.81 (11:57, Stop)
- Exit: 5 sh at 650.79 (11:57, Stop)
- Exit: 2 sh at 650.80 (11:57, Stop)
- Exit: 1 sh at 650.80 (11:57, Stop)
- Exit: 1 sh at 650.77 (11:57, Stop)

**Setup:** Inverse fair value gap with the order flow: order flow bullish (last break of structure), then a 5-min close 653.25 above the bearish fair value gap 651.76–652.86 (formed 10:35) at 10:45. Limit at the retest of the gap (652.86), stop beyond the leg's extreme (650.87), scaling out every 2.35 (first step 1.15R). Order placed 10:45 ET.
- Gap age when inverted: 2 five-minute bar(s)
- Stop distance: 2.04 per share (0.31% of price)

**Higher-timeframe bias:** bearish (weekly). The long goes against with it.

**Market context:** trend downtrend (price -6.00% vs 50-day MA, 50-day MA -2.14% over 10 days) · volatility high (daily ATR 3.09% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Order flow bullish: the last break of structure was up
- MET: Bearish fair value gap 651.76-652.86 formed at 10:35, within 12 bars
- MET: Inverted: 5-min close 653.25 above it at 10:45
- MET: Setup completed between 10:00 and 12:00 ET
- MET: Limit entry at the retest of the gap (652.86), good for 45 minutes
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (38 sh, $24,809); no margin
- MET: Hard limit: daily loss under $250 (today +0.00)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- BORDERLINE: Higher-timeframe (weekly) bias agrees with the trade direction
- MET: Gap formed within the last 30 minutes
- MET: Stop at least 0.08% of price from entry
- MET: Stop at most 0.6% of price from entry

**Grade:** B (one borderline: Higher-timeframe (weekly) bias agrees with the trade direction)

**Post-mortem:** **(b) Weak/borderline setup.** Filter that would have kept me out: `skip_ifvg_htf_not_aligned` (weekly bias not aligned with the trade direction).

## #16 · 2026-12-10 · SPY · SHORT · LOSS -1.05R · Grade A

**Opened:** 2026-12-10 09:40 ET (NY AM)  
**Closed:** 2026-12-10 09:40 ET (Stop hit)

| Entry | Stop | Target | Exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 723.73 | 724.48 | 721.52 | 724.52 | -0.79 | -1.05R | -26.86 (34 sh) |

- Exit: 34 sh at 724.52 (09:40, Stop)

**Setup:** Liquidity sweep and reversal: price traded above the premarket high (724.00) at 09:40 (extreme 724.43), then a 5-min close 723.44 back below it at 09:40. Market entry, stop behind the sweep extreme, fixed target 3R away (2.22 per share). Order placed 09:40 ET.
- Reclaim: on the sweep bar
- Levels: premarket 716.96–724.0, prior day 714.55–727.64
- Stop distance: 0.74 per share (0.10% of price)

**Higher-timeframe bias:** bearish (weekly). The short agrees with it.

**Market context:** trend downtrend (price -3.67% vs 50-day MA, 50-day MA -0.96% over 10 days) · volatility normal (daily ATR 2.06% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Level in play at the open: premarket high 724.00
- MET: Sweep: a 5-min bar traded above it at 09:40 (extreme 724.43)
- MET: Reclaim: 5-min close 723.44 back below it within 3 bars (09:40)
- MET: Entry signal between 09:35 and 11:30 ET
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (34 sh, $24,607); no margin
- MET: Hard limit: daily loss under $250 (today +0.00)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- MET: Higher-timeframe (weekly) bias agrees with the trade direction
- MET: Level reclaimed on the sweep bar itself
- MET: Stop at least 0.08% of price from entry
- MET: Entry signal by 10:45 ET

**Grade:** A (all rules met)

**Post-mortem:** **(c) Valid setup, normal loss.** No change needed.

## #17 · 2026-12-10 · QQQ · SHORT · WIN +0.09R · Grade C

**Opened:** 2026-12-10 10:29 ET (NY AM)  
**Closed:** 2026-12-10 10:43 ET (Breakeven stop after step 1)

| Entry | Stop | First step | Avg exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 645.37 | 657.48 | 643.00 | 644.25 | +1.12 | +0.09R | +11.24 (10 sh) |

- Exit: 5 sh at 642.96 (10:31, Step 1)
- Exit: 3 sh at 645.54 (10:43, Stop)
- Exit: 1 sh at 645.51 (10:43, Stop)
- Exit: 1 sh at 645.53 (10:43, Stop)

**Setup:** Inverse fair value gap with the order flow: order flow bearish (last break of structure), then a 5-min close 643.82 below the bullish fair value gap 645.32–646.56 (formed 09:35) at 10:25. Limit at the retest of the gap (645.32), stop beyond the leg's extreme (657.43), scaling out every 2.32 (first step 0.19R). Order placed 10:25 ET.
- Gap age when inverted: 10 five-minute bar(s)
- Stop distance: 12.16 per share (1.88% of price)

**Higher-timeframe bias:** bearish (weekly). The short agrees with it.

**Market context:** trend downtrend (price -6.86% vs 50-day MA, 50-day MA -2.20% over 10 days) · volatility high (daily ATR 3.17% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Order flow bearish: the last break of structure was down
- MET: Bullish fair value gap 645.32-646.56 formed at 09:35, within 12 bars
- MET: Inverted: 5-min close 643.82 below it at 10:25
- MET: Setup completed between 10:00 and 12:00 ET
- MET: Limit entry at the retest of the gap (645.32), good for 45 minutes
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (10 sh, $6,453); no margin
- MET: Hard limit: daily loss under $250 (today -26.86)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- MET: Higher-timeframe (weekly) bias agrees with the trade direction
- BORDERLINE: Gap formed within the last 30 minutes
- MET: Stop at least 0.08% of price from entry
- BORDERLINE: Stop at most 0.6% of price from entry

**Grade:** C (2 borderline: Gap formed within the last 30 minutes; Stop at most 0.6% of price from entry)

## #18 · 2026-12-11 · SPY · LONG · LOSS -0.98R · Grade B

**Opened:** 2026-12-11 09:50 ET (NY AM)  
**Closed:** 2026-12-11 09:59 ET (Stop hit)

| Entry | Stop | Target | Exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 703.86 | 702.28 | 709.00 | 702.31 | -1.55 | -0.98R | -54.25 (35 sh) |

- Exit: 35 sh at 702.31 (09:59, Stop)

**Setup:** Liquidity sweep and reversal: price traded below the prior-day low (702.64) at 09:50 (extreme 702.33), then a 5-min close 703.30 back above it at 09:50. Market entry, stop behind the sweep extreme, fixed target 3R away (5.04 per share). Order placed 09:50 ET.
- Reclaim: on the sweep bar
- Levels: premarket 697.95–706.84, prior day 702.64–725.58
- Stop distance: 1.68 per share (0.24% of price)

**Higher-timeframe bias:** bearish (weekly). The long goes against with it.

**Market context:** trend downtrend (price -6.15% vs 50-day MA, 50-day MA -1.02% over 10 days) · volatility normal (daily ATR 2.11% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Level in play at the open: prior-day low 702.64
- MET: Sweep: a 5-min bar traded below it at 09:50 (extreme 702.33)
- MET: Reclaim: 5-min close 703.30 back above it within 3 bars (09:50)
- MET: Entry signal between 09:35 and 11:30 ET
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (35 sh, $24,639); no margin
- MET: Hard limit: daily loss under $250 (today +0.00)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- BORDERLINE: Higher-timeframe (weekly) bias agrees with the trade direction
- MET: Level reclaimed on the sweep bar itself
- MET: Stop at least 0.08% of price from entry
- MET: Entry signal by 10:45 ET

**Grade:** B (one borderline: Higher-timeframe (weekly) bias agrees with the trade direction)

**Post-mortem:** **(b) Weak/borderline setup.** Filter that would have kept me out: `skip_sweep_htf_not_aligned` (weekly bias not aligned with the trade direction).

## #19 · 2026-12-11 · QQQ · SHORT · LOSS -1.16R · Grade A

**Opened:** 2026-12-11 10:03 ET (NY AM)  
**Closed:** 2026-12-11 10:13 ET (Stop hit)

| Entry | Stop | First step | Avg exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 634.20 | 636.32 | 631.76 | 636.66 | -2.46 | -1.16R | -96.02 (39 sh) |

- Exit: 20 sh at 636.72 (10:13, Stop)
- Exit: 10 sh at 636.51 (10:13, Stop)
- Exit: 5 sh at 636.71 (10:13, Stop)
- Exit: 2 sh at 636.70 (10:13, Stop)
- Exit: 1 sh at 636.67 (10:13, Stop)
- Exit: 1 sh at 636.70 (10:13, Stop)

**Setup:** Inverse fair value gap with the order flow: order flow bearish (last break of structure), then a 5-min close 632.26 below the bullish fair value gap 634.04–634.47 (formed 09:55) at 10:00. Limit at the retest of the gap (634.04), stop beyond the leg's extreme (636.27), scaling out every 2.28 (first step 1R). Order placed 10:00 ET.
- Gap age when inverted: 1 five-minute bar(s)
- Stop distance: 2.28 per share (0.36% of price)

**Higher-timeframe bias:** bearish (weekly). The short agrees with it.

**Market context:** trend downtrend (price -8.21% vs 50-day MA, 50-day MA -2.30% over 10 days) · volatility high (daily ATR 3.16% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Order flow bearish: the last break of structure was down
- MET: Bullish fair value gap 634.04-634.47 formed at 09:55, within 12 bars
- MET: Inverted: 5-min close 632.26 below it at 10:00
- MET: Setup completed between 10:00 and 12:00 ET
- MET: Limit entry at the retest of the gap (634.04), good for 45 minutes
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (39 sh, $24,728); no margin
- MET: Hard limit: daily loss under $250 (today -54.39)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- MET: Higher-timeframe (weekly) bias agrees with the trade direction
- MET: Gap formed within the last 30 minutes
- MET: Stop at least 0.08% of price from entry
- MET: Stop at most 0.6% of price from entry

**Grade:** A (all rules met)

**Post-mortem:** **(c) Valid setup, normal loss.** No change needed.

## #20 · 2026-12-14 · SPY · SHORT · LOSS -1.43R · Grade C

**Opened:** 2026-12-14 09:45 ET (NY AM)  
**Closed:** 2026-12-14 09:45 ET (Stop hit)

| Entry | Stop | Target | Exit | Points | R | P&L |
|---|---|---|---|---|---|---|
| 710.87 | 710.94 | 709.50 | 710.97 | -0.10 | -1.43R | -3.50 (35 sh) |

- Exit: 35 sh at 710.97 (09:45, Stop)

**Setup:** Liquidity sweep and reversal: price traded above the premarket high (710.38) at 09:40 (extreme 710.80), then a 5-min close 710.21 back below it at 09:45. Market entry, stop behind the sweep extreme, fixed target 3R away (1.08 per share). Order placed 09:45 ET.
- Reclaim: 1 bar(s) after the sweep
- Levels: premarket 706.08–710.38, prior day 701.79–711.43
- Stop distance: 0.36 per share (0.05% of price)

**Higher-timeframe bias:** bearish (weekly). The short agrees with it.

**Market context:** trend downtrend (price -5.12% vs 50-day MA, 50-day MA -1.09% over 10 days) · volatility normal (daily ATR 1.87% of price) · news: 0 headline(s) in the prior 24h

**Checklist:**
- MET: Level in play at the open: premarket high 710.38
- MET: Sweep: a 5-min bar traded above it at 09:40 (extreme 710.80)
- MET: Reclaim: 5-min close 710.21 back below it within 3 bars (09:45)
- MET: Entry signal between 09:35 and 11:30 ET
- MET: One trade per day for this model
- MET: Hard limit: max 100 shares and $50,000 per position (35 sh, $24,870); no margin
- MET: Hard limit: daily loss under $250 (today +0.00)
- MET: Hard limit: max 3 trades per day
- MET: Hard limit: stop at entry (bracket order on every lot)
- MET: No APPROVED lessons.md rule blocks the entry
- MET: Higher-timeframe (weekly) bias agrees with the trade direction
- BORDERLINE: Level reclaimed on the sweep bar itself
- BORDERLINE: Stop at least 0.08% of price from entry
- MET: Entry signal by 10:45 ET

**Grade:** C (2 borderline: Level reclaimed on the sweep bar itself; Stop at least 0.08% of price from entry)

**Post-mortem:** **(b) Weak/borderline setup.** Filter that would have kept me out: `skip_sweep_slow_reclaim` (level reclaimed one or two bars after the sweep, not on the sweep bar), `skip_sweep_tight_stop` (stop under 0.08% of price from entry).

