# Strategy

Trend-following rotation among ETH, SOL and RAY quoted in BTC, one position
at a time.

- **Entry**: an asset's 8-candle average close is above its 32-candle average
  (uptrend filter) and its 4-candle momentum exceeds +0.8%. If several
  assets qualify, only the strongest momentum is bought. Size is 80% of
  total holdings, keeping a BTC buffer that dampens drawdown.
- **Exit**: sell the whole position when the short average falls below the
  long average (trend break) or the close drops 3% below the entry decision
  close (stop), whichever comes first.
- **Otherwise hold BTC.** With a 0.3% fee per trade and a score of final
  BTC times (1 - worst drawdown), avoiding weak trends matters more than
  catching every move.

Parameters were chosen on the practice window (288 steps) from a small grid,
preferring mid-range values over the single best fit to reduce overfitting:
the chosen set scored about 1.03 on practice versus 1.0 for holding BTC.
The bot is deterministic: same candles, same decisions.
