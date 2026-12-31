# Writing an entry

How each kind of file has to look. How to hand it in is in [CONTRIBUTING.md](../CONTRIBUTING.md).

## Indicators and strategies

One Pine file with `indicator(...)` or `strategy(...)`, starting with `//@version=6`. Examples:
[Inside bars](../plugins/inside-bars/1.0.pine) and [Channel breakout](../plugins/channel-breakout/1.0.pine). A strategy is
only tested on past candles. It sends no orders.

## Python plugins

One file that begins with what it is, as JSON in comments, and has the function `calculate`. Example:
[Rolling VWAP](../plugins/rolling-vwap/1.0.py).

```python
# /// lumenview
# {"id": "sma", "title": "SMA", "version": "1.0", "author": "Me", "license": "MIT",
#  "overlay": true, "rights": ["candles"],
#  "inputs": [{"key": "length", "title": "Length", "default": 20, "min": 1, "max": 500}]}
# ///

def calculate(bars, inputs):
    n = inputs["length"]
    values = [None] * len(bars)
    for i in range(n - 1, len(bars)):
        values[i] = sum(bars.close[i - n + 1:i + 1]) / n
    return {"plots": [{"title": "SMA", "color": "#4c8dff", "values": values}]}
```

| Field | Meaning |
|---|---|
| `id`, `title`, `version`, `author`, `license` | the same as in `index.json` |
| `about` | optional, what it does |
| `rights` | `candles` always, and `trades` for your closed trades of the symbol |
| `overlay` | `true` draws over the candles, otherwise below them |
| `inputs` | at most 30 settings with `key` and `default` (a number, a text or `true`/`false`), optional `title`, `min`, `max` |
| `card` | `true` adds a card to the analysis |
| `draws` | `false` if there is only the card |

LumenView refuses a file with any other field. What `calculate` gets and returns, the card and the limits of the sandbox
are described in the [documentation of LumenView](https://github.com/Henry-lge/LumenView/blob/main/docs/plugins.md).

To try it, open the options of LumenView, "Plugins", and load the file.

## Views

Which cards of the analysis, in which order. Each at most once. Example: [Scalping](../plugins/scalping-view/1.0.json).

```json
{ "format": 1, "kind": "view", "cards": ["setup", "pulse"] }
```

| About | Cards |
|---|---|
| Trade and market | `setup`, `bias`, `liquidity`, `depth`, `walls`, `pulse`, `spots`, `divergences`, `execution`, `volume` |
| Other markets | `rates`, `sentiment`, `strength`, `cot`, `correlation`, `leadLag`, `smt` |
| Statistics | `sessions`, `regime`, `expected`, `volatility`, `barrier`, `triggers` |
| Account | `rules`, `rulesLog`, `rulesHistory`, `rulesDays`, `equity`, `sources`, `monteCarlo`, `excursions`, `exposure` |

## Templates

Which indicators, at most 30. Example: [Intraday](../plugins/intraday-template/1.0.json).

```json
{ "format": 1, "kind": "template", "indicators": [{ "id": "levels", "inputs": { "week": false } }, { "id": "builtin:rsi" }] }
```

- Of LumenView, each at most once: `structure`, `levels`, `sessions`, `orderBlocks`, `gaps`, `ote`, `ema`, `vwap`, `profile`,
  `atrBands`, `volume`, `delta`, `dots`, `absorption`, `sweeps`, `anchored`, `us10y`, `cot`, `divergences`, `barriers`,
  `heatmap`, `tracker`, `imbalance`. Their `inputs` have the keys in
  [own.ts](https://github.com/Henry-lge/LumenView/blob/main/web/src/analysis/own.ts), under `specs`.
- In Pine: `builtin:sma`, `builtin:ema`, `builtin:bb`, `builtin:rsi`, `builtin:macd`, `builtin:stoch`, `builtin:atr`,
  `builtin:supertrend`, `builtin:vwap`. Leave out `inputs` here.

`check.py` knows these names, but not every value of `inputs`. So install nothing blindly: try a template or a view in
LumenView before you hand it in.
