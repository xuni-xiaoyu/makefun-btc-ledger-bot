import json
import sys

# Trend-following rotation among ETH/SOL/RAY quoted in BTC.
# One position at a time, 80% of holdings, exits on trend break or stop.
MOM = 4          # momentum lookback (candles)
MA_SHORT = 8
MA_LONG = 32
THRESH = 0.008   # minimum 1h momentum to enter
STOP = 0.03      # exit if down 3% from the decision close
PCT = 80


def signal(hist):
    """Return momentum if the trend filter passes, else None."""
    if len(hist) < MA_LONG:
        return None
    short = sum(hist[-MA_SHORT:]) / MA_SHORT
    long = sum(hist[-MA_LONG:]) / MA_LONG
    if short <= long:
        return None
    return hist[-1] / hist[-1 - MOM] - 1.0


def main():
    hist = {}
    held = None
    entry_close = 0.0
    pending_buy = None
    out = sys.stdout
    loads = json.loads  # local binding for the per-line parse
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = loads(line)
            asset = msg["asset"]
            close = float(msg["close"])
        except Exception:
            out.write('{"action":"hold"}\n')
            out.flush()
            continue
        h = hist.setdefault(asset, [])
        h.append(close)
        action = '{"action":"hold"}'
        if pending_buy == asset:
            held = asset
            pending_buy = None
        if held == asset:
            short = sum(h[-MA_SHORT:]) / MA_SHORT if len(h) >= MA_SHORT else close
            long = sum(h[-MA_LONG:]) / MA_LONG if len(h) >= MA_LONG else close
            if close < entry_close * (1.0 - STOP) or short < long:
                action = '{"action":"sell","pct":100}'
                held = None
        elif held is None and pending_buy is None:
            mom = signal(h)
            if mom is not None and mom > THRESH:
                # Only enter the strongest asset seen so far this step:
                # compare against the other assets' latest momentum.
                best = True
                for other, oh in hist.items():
                    if other == asset:
                        continue
                    om = signal(oh)
                    if om is not None and om > mom:
                        best = False
                        break
                if best:
                    action = '{"action":"buy","pct":%d}' % PCT
                    pending_buy = asset
                    entry_close = close
        out.write(action + "\n")
        out.flush()


if __name__ == "__main__":
    main()
