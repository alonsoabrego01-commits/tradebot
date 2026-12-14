# Lessons

## Rules
<!--
The bot reads this section at the start of every run and before every entry.
Only rules marked APPROVED are active. Reviews add proposals as PENDING:
  change "- PENDING skip_..." to "- APPROVED skip_..." to activate a rule,
  or to "- REJECTED skip_..." to dismiss it (it won't be proposed again).
Rules can only skip entries. Hard limits (max shares per trade, max daily loss,
stop on every trade, max trades per day) live in config.py and nothing here changes them.
-->
_No rules proposed yet._

## Reviews

### Review after 20 trades (2026-12-14)

Overall: 20 trades, win rate 55%, avg R +0.50, P&L +630.26. Losses by class: {'b': 6, 'c': 3}.

**By setup**

| Setup | Trades | Win rate | Avg R | P&L |
|---|---|---|---|---|
| Inverse fair value gap with the order flow | 9 | 67% | -0.03R | +100.64 |
| Liquidity sweep and reversal | 11 | 45% | +0.93R | +529.62 |

**By Fib level**

| Fib level | Trades | Win rate | Avg R | P&L |
|---|---|---|---|---|
| n/a | 20 | 55% | +0.50R | +630.26 |

**By session**

| Session | Trades | Win rate | Avg R | P&L |
|---|---|---|---|---|
| NY AM | 20 | 55% | +0.50R | +630.26 |

**By grade**

| Grade | Trades | Win rate | Avg R | P&L |
|---|---|---|---|---|
| A | 5 | 40% | +0.43R | +51.21 |
| B | 7 | 43% | +0.95R | +199.14 |
| C | 8 | 75% | +0.14R | +379.91 |

**By symbol and direction**

| Symbol and direction | Trades | Win rate | Avg R | P&L |
|---|---|---|---|---|
| QQQ long | 5 | 60% | -0.07R | +46.96 |
| QQQ short | 4 | 75% | +0.02R | +53.68 |
| SPY long | 7 | 57% | +1.25R | +440.49 |
| SPY short | 4 | 25% | +0.36R | +89.13 |

**Patterns in losers vs winners**

| Pattern | Losers with it | Winners with it | Avg R with | Avg R without |
|---|---|---|---|---|
| weekly bias not aligned with the trade direction | 2 | 3 | -0.07R | +0.68R |
| gap formed more than 30 minutes before it was inverted | 0 | 4 | +0.49R | +0.50R |
| stop more than 0.6% of price from entry | 0 | 4 | +0.47R | +0.50R |
| weekly bias not aligned with the trade direction | 3 | 4 | +1.25R | +0.09R |
| level reclaimed one or two bars after the sweep, not on the sweep bar | 2 | 0 | -1.27R | +0.69R |
| stop under 0.08% of price from entry | 1 | 0 | -1.43R | +0.60R |
| entry signal after 10:45 ET | 0 | 1 | +1.27R | +0.46R |

**Proposed rules** (added to Rules as PENDING; only APPROVED rules are active)

None. No pattern shows up in 5+ losers while staying rare in winners.

