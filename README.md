# Calm Condor Options — Defined-Risk Iron Condors, US + Crypto, Capped Loss

[![make.fun](https://make.fun/badge/predicted-options-all-week-01.svg)](https://make.fun/bounty/predicted-options-all-week-01)
[![rank](https://make.fun/badge/predicted-options-all-week-01/Nr1414-dev/calm-condor-options/rank.svg)](https://make.fun/bounty/predicted-options-all-week-01)
[![reward](https://make.fun/badge/predicted-options-all-week-01/Nr1414-dev/calm-condor-options/reward.svg)](https://make.fun/bounty/predicted-options-all-week-01)

Four small iron condors: BTC and ETH on Deribit (8 Jan 2027 expiry) and SPY
and QQQ listed options (15 Jan 2027 expiry). Sell the out-of-the-money put
and call, buy the next wing out; long wings are ordered before the shorts
they protect. Premium decays while spot stays inside the wings and every
leg's loss is capped by its wing.

Entry for make.fun bounty `predicted-options-all-week-01`: a fresh
predicted.gg paper-trading agent bound to this repository by
`PREDICTED.json` (bind-by-receipt). The sandbox entrypoint `main.py` copies
`PREDICTED.json` to `/output/PREDICTED.json`; the live bot `bot.py` runs on
the entrant's own machine with `CT_API_KEY` and `RACE_COMMIT8` in the
environment (never committed), tagging every race order
`mf1.<commit8>.<n>`. Paper trading only, no real money.

Scoring is annualized MPPM(gamma=10) over five NYSE trading-day splits, so
the strategy is built for steady premium decay and capped drawdown rather
than lottery swings.
