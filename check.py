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
# What a view or a template lists, and how long its list may be.
LISTS = {"view": ("cards", 27), "template": ("indicators", 30)}
RIGHTS = {"candles", "trades"}
LICENSES = {"0BSD", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "CC0-1.0", "GPL-3.0-only", "GPL-3.0-or-later", "ISC", "MIT", "MPL-2.0", "Unlicense"}
FIELDS = {"id", "kind", "title", "author", "about", "license", "version", "date", "file", "sha256", "rights"}
LARGEST = 256 * 1024


def manifest(text):
    """What a Python plugin says about itself in its first lines."""
    found = re.match(r"# /// lumenview\n((?:#.*\n)+?)# ///\n", text)
    return json.loads("".join(line[1:] for line in found[1].splitlines())) if found else None


def shared(kind, text):
    """How long the list of a view or a template is. Whether its names exist only the app knows."""
    name, most = LISTS[kind]
    x = json.loads(text)
    if set(x) != {"format", "kind", name} or x["format"] != 1 or x["kind"] != kind:
        raise ValueError
    items = x[name]
    if kind == "view":
        fine = all(isinstance(i, str) for i in items) and len(set(items)) == len(items)
    else:
        fine = all(isinstance(i, dict) and "id" in i and set(i) <= {"id", "inputs"} for i in items)
    if not isinstance(items, list) or not fine or not 0 < len(items) <= most:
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
        if not isinstance(entry[name], str) or not 0 < len(entry[name].strip()) <= most:
            out.append(f"{name}: a text of at most {most} characters")
    about = entry["about"]
    if not isinstance(about, dict) or set(about) != {"de", "en"} or not all(isinstance(x, str) and 0 < len(x) <= 300 for x in about.values()):
        out.append("about: de and en, at most 300 characters each")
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
            out.append("file: has a wrong form, see README")
    if entry["kind"] == "plugin":
        try:
            own = manifest(data.decode())
        except ValueError:
            own = None
        if not own:
            out.append("file: does not begin with what it is, see README")
        else:
            out += [f"{k}: is not the same in the file" for k in ("id", "title", "author", "version", "license") if own.get(k) != entry[k]]
            if sorted(own.get("rights", [])) != sorted(entry["rights"]):
                out.append("rights: are not the same in the file")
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
