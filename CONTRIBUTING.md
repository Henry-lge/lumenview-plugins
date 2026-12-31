# Contributing

Indicators, strategies, Python plugins, views and templates are welcome. The [code of conduct](CODE_OF_CONDUCT.md) applies.

## Submit something

1. Add the file: `plugins/<id>/<version>.py`, `.pine` or `.json`. How it has to look is in [docs/writing.md](docs/writing.md).
2. Add its entry to `index.json`, sorted by `id`.
3. Run `python3 check.py --write`. It fills in the checksum and tells what is still missing.
4. Open a pull request.

`about` needs a text in English and one in German, because LumenView has both languages. If you do not know German, put the
English text in both places and say so in the pull request.

## Rules

- You wrote the code, or may pass it on under the license you name.
- An open license, for example MIT. `check.py` has the list.
- Readable source, nothing obfuscated and nothing that loads code.
- No promises about profits, no advertising.
- No account data, passwords or access keys, also not in pictures.
- A published version never changes. A change is a new file with a new version.

Everything outside of `plugins` is published under the [MIT license](LICENSE), changes to it included.
