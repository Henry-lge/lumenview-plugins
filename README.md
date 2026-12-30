# LumenView Plugins

*[English below](#english)*

Indikatoren, Strategien und Python-Plugins für LumenView, eine Handelsoberfläche für MetaTrader 5. Alles hier ist kostenlos und
hat offenen Quelltext.

> **Das ist fremder Code. Niemand hat ihn für dich geprüft.** Dass ein Eintrag hier steht, heißt nur, dass er die Form
> einhält. Installiere nur, was du kennst, und lies vorher den Quelltext. Nichts hier ist eine Anlageberatung.

## Was ein Eintrag ist

`index.json` ist die Liste. Jeder Eintrag nennt genau eine Datei in einer festen Version, ihre Prüfsumme (SHA-256), ihre
Lizenz und was sie lesen möchte. LumenView nimmt nur eine Datei an, die zur Prüfsumme passt.

| Art | Datei |
|---|---|
| `indicator` | Pine-Indikator, `.pine` |
| `strategy` | Pine-Strategie, `.pine` |
| `plugin` | Python-Plugin, `.py` |
| `view` | Ansicht der Analyse: welche Karten in welcher Reihenfolge, `.json` |
| `template` | Vorlage: Indikatoren für einen Chart, `.json` |

Ansichten und Vorlagen sind nur Daten. Sie nennen Karten und Indikatoren, die LumenView schon hat, und Werte dafür. `count` im
Eintrag sagt, wie viele es sind. LumenView lehnt die ganze Datei ab, wenn etwas darin unbekannt ist. Beispiele:
[Scalping](plugins/scalping-view/1.0.json) und [Intraday](plugins/intraday-template/1.0.json).

Ein Python-Plugin kann um zwei Dinge bitten: `candles` (die Kerzen des Charts) und `trades` (deine abgeschlossenen Trades des
Symbols). Du entscheidest beim Installieren. Orders, Zugangsdaten, andere Dateien und das Internet gibt es für Plugins nicht.

## Etwas einreichen

1. Datei anlegen: `plugins/<id>/<version>.py`, `.pine` oder `.json`. Ein Beispiel ist [Rolling VWAP](plugins/rolling-vwap/1.0.py).
2. Eintrag in `index.json` ergänzen, nach `id` sortiert.
3. `python3 check.py --write` trägt die Prüfsumme ein und sagt, was noch fehlt.
4. Pull Request öffnen.

Regeln:

- Du hast den Code geschrieben oder darfst ihn unter der genannten Lizenz weitergeben.
- Eine offene Lizenz, zum Beispiel MIT. Welche gehen, steht in `check.py`.
- Lesbarer Quelltext, nichts Verschleiertes und nichts, was Code nachlädt.
- Keine Versprechen über Gewinne, keine Werbung.
- Eine veröffentlichte Version ändert sich nie. Für Änderungen kommt eine neue Datei mit neuer Version dazu.

Etwas ist kaputt oder gefährlich? Dann öffne bitte ein Issue.

## English

Indicators, strategies and Python plugins for LumenView, a trading interface for MetaTrader 5. Everything here is free and open
source.

> **This is code by others. Nobody checked it for you.** An entry here only means that it has the right form. Install only what
> you know, and read the source before. Nothing here is investment advice.

`index.json` is the list. Each entry names one file in a fixed version, its checksum (SHA-256), its license and what it would like
to read. LumenView only takes a file that fits the checksum. The kinds are `indicator` and `strategy` (Pine, `.pine`) and `plugin`
(Python, `.py`). A Python plugin can ask for `candles` (those of the chart) and `trades` (your closed trades of the symbol). You
decide when you install it. There are no orders, no credentials, no other files and no network for plugins.

A `view` (cards of the analysis) and a `template` (indicators for a chart) are only data, `.json`. They name what LumenView has
already, and values for it. `count` in the entry tells how many. LumenView refuses the whole file if anything in it is unknown.

To submit something: add `plugins/<id>/<version>.py`, `.pine` or `.json`, add its entry to `index.json` sorted by `id`, run
`python3 check.py --write` and open a pull request.

- You wrote the code, or may pass it on under the license you name.
- An open license, for example MIT. `check.py` has the list.
- Readable source, nothing obfuscated and nothing that loads code.
- No promises about profits, no advertising.
- A published version never changes. A change is a new file with a new version.

Something is broken or dangerous? Please open an issue.

## License

Each file has the license that it and its entry name. Everything else in this repository is under the [MIT license](LICENSE).
