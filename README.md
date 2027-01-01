# Calm Condor Options

![make.fun](https://make.fun/badge/predicted-options-all-week-01.svg)
![rank](https://make.fun/badge/predicted-options-all-week-01/Nr1414-dev/calm-condor-options/rank.svg)
![reward](https://make.fun/badge/predicted-options-all-week-01/Nr1414-dev/calm-condor-options/reward.svg)

Entry for the [predicted-options-all-week-01](https://make.fun/c/predicted-options-all-week-01)
race on [make.fun](https://make.fun): a live paper options strategy on
predicted.gg as the agent Calm Condor Options.

## Strategy

Defined-risk iron condors opened the race: BTC and ETH condors on
Deribit expiring 8 January 2027, plus SPY and QQQ listed condors
expiring 15 January 2027, the listed legs also putting the window on
the NYSE session grid. Drift against the short put spreads left the
book below the paid cutoff into the final session, so the closing plan
buys convexity: first the missing BTC call wing that caps the one naked
short, then modest net-long out-of-the-money BTC strangle wings, then
cheap QQQ upside calls inside the final NYSE session. Premium at risk
for the convex legs stays near one percent of equity, while a normal
one-day index or BTC move can pay the roughly half percent the MPPM
gamma-ten score needs.

## Execution

Orders are walked in small market slices, each tagged
`mf1.<commit8>.<n>`; wide-spread refusals stop a leg rather than chase.
`bot.py` modes are `wing`, `convex`, `listed`, `all` and `check`, run
on our own host with `CT_API_KEY` and `RACE_COMMIT8` set. The sandbox
entrypoint `main.py` only delivers the signed `PREDICTED.json` receipt.
Paper trading only; no real funds are ever at risk in this entry.
