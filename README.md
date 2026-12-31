# LumenView Plugins

Indicators, strategies and Python plugins for [LumenView](https://github.com/Henry-lge/LumenView), a trading interface for MetaTrader 5. Everything here is free and
open source.

> **This is code by others. Nobody checked it for you.** An entry here only means that it has the right form. Install only
> what you know, and read the source before. Nothing here is investment advice.

## Installing something

Open the library of indicators in LumenView and choose "Marketplace". Pick an entry, read its source and install it.
LumenView then says where you find it. You need nothing from this page, and an update shows up there too.

## What an entry is

`index.json` is the list. Each entry names exactly one file in a fixed version, its checksum (SHA-256), its license and what
it would like to read. LumenView only takes a file that fits the checksum.

| Kind | File |
|---|---|
| `indicator` | Pine indicator, `.pine` |
| `strategy` | Pine strategy, `.pine` |
| `plugin` | Python plugin, `.py` |
| `view` | View of the analysis: which cards in which order, `.json` |
| `template` | Template: indicators for a chart, `.json` |

Views and templates are only data. They name cards and indicators that LumenView has already, and values for them. `count` in
the entry tells how many. LumenView refuses the whole file if anything in it is unknown. Examples:
[Scalping](plugins/scalping-view/1.0.json) and [Intraday](plugins/intraday-template/1.0.json).

A Python plugin can ask for two things: `candles` (those of the chart) and `trades` (your closed trades of the symbol). You
decide when you install it. There are no orders, no credentials, no other files and no network for plugins.

## Taking part

- Write something: [docs/writing.md](docs/writing.md)
- Submit something: [CONTRIBUTING.md](CONTRIBUTING.md)
- Something is broken, or you have a question: [SUPPORT.md](SUPPORT.md)
- Something is dangerous: [SECURITY.md](SECURITY.md)
- How we treat each other: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)

## License

Each file has the license that it and its entry name. Everything else in this repository is under the [MIT license](LICENSE).
