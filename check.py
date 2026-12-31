#!/usr/bin/env python3
"""Checks index.json and the files it names. `python3 check.py --write` fills in the checksums."""

import hashlib
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / "index.json"
# What the app can add, and how such a file ends.
KINDS = {"plugin": ".py", "indicator": ".pine", "strategy": ".pine", "view": ".json", "template": ".json"}
# The names that LumenView knows, from cardIds, ownIds and library in its web/src. A new one there belongs here too.
CARDS = set("""setup bias liquidity depth walls pulse spots divergences execution volume rates sentiment strength cot correlation
    leadLag smt sessions regime expected volatility barrier triggers rules equity sources rulesLog rulesHistory rulesDays
    monteCarlo excursions exposure""".split())
OWN = set("""structure levels sessions orderBlocks gaps ote ema vwap profile atrBands volume delta dots absorption sweeps anchored
    us10y cot divergences barriers heatmap tracker imbalance""".split())
PINE = {f"builtin:{name}" for name in "sma ema bb rsi macd stoch atr supertrend vwap".split()}
# What a view or a template lists, and how long its list may be.
LISTS = {"view": ("cards", len(CARDS)), "template": ("indicators", 30)}
RIGHTS = {"candles", "trades"}
LICENSES = {"0BSD", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "CC0-1.0", "GPL-3.0-only", "GPL-3.0-or-later", "ISC", "MIT", "MPL-2.0", "Unlicense"}
FIELDS = {"id", "kind", "title", "author", "about", "license", "version", "date", "file", "sha256", "rights"}
LARGEST = 256 * 1024
# What the first lines of a plugin may say, and of what type it is.
OWN_FIELDS = {"id": str, "title": str, "version": str, "author": str, "about": str, "license": str, "overlay": bool, "card": bool, "draws": bool, "rights": list, "inputs": list}


def short(text, most):
    """A text without characters that nobody sees, as they can hide what it says."""
    return isinstance(text, str) and len(text) <= most and not re.search("[\x00-\x1f\x7f-\x9f\u200e\u200f\u202a-\u202e\u2066-\u2069]", text)


def manifest(text):
    """What a Python plugin says about itself in its first lines."""
    found = re.match(r"# /// lumenview\n((?:#.*\n)+?)# ///\n", text)
    return json.loads("".join(line[1:] for line in found[1].splitlines())) if found else None


def is_number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def mistakes(own):
    """What LumenView would refuse in the first lines of a plugin."""
    if not isinstance(own, dict):
        return ["has to be an object"]
    out = [f"{k}: there is no such field" for k in own if k not in OWN_FIELDS]
    out += [f"{k}: has the wrong type" for k, v in own.items() if k in OWN_FIELDS and not isinstance(v, OWN_FIELDS[k])]
    out += [f"{k}: is missing" for k in ("id", "title", "version", "rights") if k not in own]
    if out:
        return out
    if not short(own.get("about", ""), 500):
        out.append("about: at most 500 characters, none of them hidden")
    if "candles" not in own["rights"]:
        out.append("rights: candles is always needed")
    if own.get("draws") is False and not own.get("card"):
        out.append("draws: without it there has to be a card")
    if len(own["inputs"] if "inputs" in own else []) > 30:
        out.append("inputs: at most 30")
    for field in own.get("inputs", []):
        fine = isinstance(field, dict) and set(field) <= {"key", "title", "default", "min", "max"}
        fine = fine and short(field.get("key"), 40) and 0 < len(field["key"].encode()) <= 40 and short(field.get("title", ""), 80)
        fine = fine and (isinstance(field.get("default"), (bool, int, float)) or short(field.get("default"), 200))
        if not fine or not all(field[k] is None or is_number(field[k]) for k in ("min", "max") if k in field):
            out.append(f"inputs: {json.dumps(field)[:80]} has a wrong form")
    return out


def is_input(x):
    return isinstance(x, bool) or (isinstance(x, str) and len(x) <= 200) or (is_number(x) and abs(x) <= 1e6)


def is_indicator(x):
    if not isinstance(x, dict) or not set(x) <= {"id", "inputs"} or x.get("id") not in OWN | PINE:
        return False
    inputs = x.get("inputs", {})
    return isinstance(inputs, dict) and len(inputs) <= 40 and all(map(is_input, inputs.values()))


def shared(kind, text):
    """How long the list of a view or a template is. Whether each input exists only the app knows."""
    name, most = LISTS[kind]
    x = json.loads(text)
    if set(x) != {"format", "kind", name} or x["format"] != 1 or x["kind"] != kind:
        raise ValueError
    items = x[name]
    if not isinstance(items, list) or not 0 < len(items) <= most:
        raise ValueError
    if kind == "view":
        fine = set(items) <= CARDS and len(set(items)) == len(items)
    else:
        once = [i["id"] for i in items if is_indicator(i) and i["id"] in OWN]
        fine = all(map(is_indicator, items)) and len(set(once)) == len(once)
    if not fine:
        raise ValueError
    return len(items)


def flaws(entry, write):
    fields = FIELDS | ({"count"} if isinstance(entry, dict) and entry.get("kind") in LISTS else set())
    if not isinstance(entry, dict) or set(entry) != fields:
        return [f"needs exactly these fields: {', '.join(sorted(fields))}"]
    out = []
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", entry["id"]) or len(entry["id"]) > 40:
        out.append("id: small letters, digits and single hyphens, at most 40")
    if entry["kind"] not in KINDS:
        return out + [f"kind: one of {', '.join(KINDS)}"]
    if not re.fullmatch(r"\d+(\.\d+){1,2}", entry["version"]):
        out.append("version: like 1.0 or 1.0.2")
    if entry["license"] not in LICENSES:
        out.append(f"license: one of {', '.join(sorted(LICENSES))}")
    for name, most in (("title", 60), ("author", 40)):
        if not short(entry[name], most) or not entry[name].strip():
            out.append(f"{name}: a text of at most {most} characters, none of them hidden")
    about = entry["about"]
    if not isinstance(about, dict) or set(about) != {"de", "en"} or not all(short(x, 300) and x.strip() for x in about.values()):
        out.append("about: de and en, at most 300 characters each, none of them hidden")
    try:
        date.fromisoformat(entry["date"])
    except (TypeError, ValueError):
        out.append("date: like 2026-12-29")
    if not isinstance(entry["rights"], list) or not set(entry["rights"]) <= RIGHTS or (entry["kind"] != "plugin" and entry["rights"]):
        out.append(f"rights: a list of {', '.join(sorted(RIGHTS))}, empty for all but plugins")
    wanted = f"plugins/{entry['id']}/{entry['version']}{KINDS[entry['kind']]}"
    if entry["file"] != wanted:
        return out + [f"file: has to be {wanted}"]
    path = ROOT / wanted
    if path.is_symlink() or not path.is_file():
        return out + [f"file: {wanted} is missing"]
    data = path.read_bytes()
    if len(data) > LARGEST:
        out.append("file: larger than 256 KB")
    checksum = hashlib.sha256(data).hexdigest()
    if write:
        entry["sha256"] = checksum
    elif entry["sha256"] != checksum:
        out.append(f"sha256: has to be {checksum}")
    if entry["kind"] in LISTS:
        try:
            if shared(entry["kind"], data.decode()) != entry["count"]:
                out.append("count: is not how long the list in the file is")
        except (KeyError, TypeError, ValueError):
            out.append("file: has a wrong form or an unknown name, see docs/writing.md")
    if entry["kind"] == "plugin":
        try:
            own = manifest(data.decode())
        except ValueError:
            own = None
        if own is None:
            out.append("file: does not begin with what it is, see docs/writing.md")
        elif found := mistakes(own):
            out += [f"file: {flaw}" for flaw in found]
        else:
            out += [f"{k}: is not the same in the file" for k in ("id", "title", "author", "version", "license") if own.get(k) != entry[k]]
            if sorted(own.get("rights", [])) != sorted(entry["rights"]):
                out.append("rights: are not the same in the file")
    if KINDS[entry["kind"]] == ".pine":
        # As LumenView tells them apart.
        text = data.decode(errors="replace")
        if not re.search(rf"^[ \t]*{entry['kind']}[ \t]*\(", text, re.M):
            out.append(f"file: has no {entry['kind']}(...)")
        if not text.startswith("//@version="):
            out.append("file: does not begin with //@version=6")
    return out


def changed(base):
    """A published version stays as it is. Its checksum is already on other computers."""
    names = subprocess.run(["git", "diff", "--name-status", "--no-renames", base, "--", "plugins"], cwd=ROOT, check=True, capture_output=True, text=True).stdout
    return [line.split("\t")[1] for line in names.splitlines() if line[0] != "A"]


def main(args):
    write = "--write" in args
    index = json.loads(INDEX.read_text())
    problems = []
    if set(index) != {"format", "entries"} or index["format"] != 1:
        problems.append("index.json: format has to be 1, beside it only entries")
    ids = [e.get("id") for e in index["entries"]]
    if ids != sorted(set(ids)):
        problems.append("index.json: every id once, in the order of the alphabet")
    for entry in index["entries"]:
        problems += [f"{entry.get('id', '?')}: {flaw}" for flaw in flaws(entry, write)]
    if "--base" in args:
        problems += [f"{name}: was published, please add a new version instead" for name in changed(args[args.index("--base") + 1])]
    if write:
        INDEX.write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n")
    print("\n".join(problems) or f"{len(ids)} entries, all fine")
    return bool(problems)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
