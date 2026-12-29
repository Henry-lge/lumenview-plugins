# /// lumenview
# {"id": "rolling-vwap", "title": "Rolling VWAP", "version": "1.0", "author": "Henry-lge", "license": "MIT",
#  "about": "Average price of the last candles, weighted by their volume.",
#  "overlay": true, "rights": ["candles"],
#  "inputs": [{"key": "length", "title": "Candles", "default": 50, "min": 2, "max": 1000}]}
# ///
"""The average of the last candles, where those with more ticks count more.

A broker for CFDs reports how often the price changed, not how much was traded.
So this is an approximation of a VWAP.
"""


def calculate(bars, inputs):
    length = int(inputs["length"])
    values = [None] * len(bars.close)
    money = ticks = 0.0
    for i, volume in enumerate(bars.volume):
        money += (bars.high[i] + bars.low[i] + bars.close[i]) / 3 * volume
        ticks += volume
        if i >= length:
            j = i - length
            money -= (bars.high[j] + bars.low[j] + bars.close[j]) / 3 * bars.volume[j]
            ticks -= bars.volume[j]
        if i >= length - 1 and ticks > 0:
            values[i] = money / ticks
    return {"plots": [{"title": "Rolling VWAP", "color": "#4c8dff", "values": values}]}
