"""Keep feedback cases and principles in one ledger per project. Judge fixed rules only."""
import argparse
from datetime import date
import json
import os
from pathlib import Path
import re
import sys
import unicodedata

import settings

HERE = Path(__file__).resolve().parent
SHARED = "shared"
MIN_CASES = 2
STATUSES = ("active", "archived", "shared")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,60}")
PROPERTY = re.compile(r"[^\W_][\w-]{0,60}")


def day(value, label):
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError(label + " needs a date like 2026-01-31.") from None


def label_of(value):
    text = unicodedata.normalize("NFC", str(value or "")).strip().casefold()
    if not PROPERTY.fullmatch(text):
        raise ValueError("Name the property with letters of any language, digits and dashes, without spaces, for example next-step.")
    return text


def verify(ledger, name):
    """Stop on a ledger the rules cannot read. Unknown fields are kept."""
    if not isinstance(ledger, dict):
        raise ValueError(name + " is not a ledger.")
    for key in ("cases", "principles"):
        rows = ledger.get(key)
        if not isinstance(rows, list) or not all(isinstance(row, dict) and row.get("id") for row in rows):
            raise ValueError("%s needs a list named %s. Each entry needs an id." % (name, key))
        if len({row["id"] for row in rows}) != len(rows):
            raise ValueError("%s has a repeated id in %s." % (name, key))
        for row in rows:
            label_of(row.get("property"))
    for row in ledger["cases"]:
        day(row.get("date"), "%s %s" % (name, row["id"]))
    for row in ledger["principles"]:
        if row.get("status", "active") not in STATUSES:
            raise ValueError("%s %s has an unknown status." % (name, row["id"]))
        for key in ("last_review", "confirmed"):
            if row.get(key):
                day(row[key], "%s %s %s" % (name, row["id"], key))
    labels = [label_of(row["property"]) for row in ledger["principles"]]
    if len(set(labels)) != len(labels):
        raise ValueError(name + " has two principles for one property. Merge them.")
    return ledger


def covered(ledgers):
    """Properties that the shared ledger already explains."""
    rows = ledgers.get(SHARED, {"principles": []})["principles"]
    return {label_of(row["property"]) for row in rows if row.get("status", "active") == "active"}


def fixes_for(row, found, everyone, shared, cfg, today):
    status = row.get("status", "active")
    review = day(row["last_review"], row["id"]) if row.get("last_review") else None
    newest = max((day(case["date"], case["id"]) for _, case in found), default=None)
    unseen = newest is not None and (review is None or review < newest)
    if status == "shared":
        known = not everyone and label_of(row["property"]) in shared
        return [] if known else ["not active in the shared ledger"]
    if status == "archived":
        return ["a new case arrived, make it active again"] if unseen else []
    out = []
    if everyone:
        projects = len({project for project, _ in found})
        if projects < 2:
            out.append("cases from %d project%s, 2 needed" % (projects, "" if projects == 1 else "s"))
        if not row.get("confirmed"):
            out.append("a person has to confirm it")
    elif len(found) < MIN_CASES:
        out.append("only %d case%s, put it back on hold" % (len(found), "" if len(found) == 1 else "s"))
    question = str(row.get("question") or "").strip()
    if not question:
        out.append("no yes-or-no question")
    elif not question.endswith(("?", "\uff1f")):
        out.append("the question does not end with a question mark")
    if not everyone and (review is None or unseen):
        out.append("check the whole product with its question")
    used = max((d for d in (review, newest) if d), default=None)
    if used and (today - used).days > cfg["archive_after_days"]:
        out.append("unused for %d days, archive it" % (today - used).days)
    return out


def judge(name, ledgers, cfg, today):
    """Return principle rows, held groups, the active count and the number of things to fix."""
    ledger = ledgers[name]
    everyone = name == SHARED
    shared = covered(ledgers)
    pool = [(project, case) for project, other in ledgers.items()
            if project != SHARED and (everyone or project == name) for case in other["cases"]]
    rows = []
    for row in ledger["principles"]:
        label = label_of(row["property"])
        found = [pair for pair in pool if label_of(pair[1]["property"]) == label]
        rows.append((row, len(found), fixes_for(row, found, everyone, shared, cfg, today)))
    held = {}
    if not everyone:
        known = shared | {label_of(row["property"]) for row in ledger["principles"]}
        for _, case in pool:
            label = label_of(case["property"])
            if label not in known:
                held.setdefault(label, []).append(case["id"])
    active = sum(row.get("status", "active") == "active" for row, _, _ in rows)
    problems = sum(bool(fixes) for _, _, fixes in rows)
    problems += sum(len(ids) >= MIN_CASES for ids in held.values())
    problems += active > cfg["max_principles"]
    return rows, held, active, problems


def report(name, ledgers, cfg, today):
    rows, held, active, problems = judge(name, ledgers, cfg, today)
    print("Project %s | as of %s" % (json.dumps(name), today))
    print("ID | Principle | Cases | Last review | Verdict" if rows else "No principles yet")
    for row, count, fixes in rows:
        verdict = "FIX: " + "; ".join(fixes) if fixes else "ok"
        if not fixes and row.get("status", "active") != "active":
            verdict = row["status"]
        print("%s | %s | %d | %s | %s" % (row["id"], row.get("text") or "-", count, row.get("last_review") or "-", verdict))
    if held:
        print("Cases without a principle")
    for label, ids in held.items():
        note = "keep on hold, 1 case is not a principle"
        if len(ids) >= MIN_CASES:
            note = "FIX: %d cases share this, write one principle" % len(ids)
        print("%s | %s | %s" % (", ".join(ids), label, note))
    limit = cfg["max_principles"]
    if active > limit:
        print("FIX: %d active principles, the limit is %d. Merge the closest ones." % (active, limit))
    print("Active %d of %d | To fix %d" % (active, limit, problems))
    return not problems


def ledger_path(cfg, name):
    if not name or not NAME.fullmatch(name):
        raise ValueError("Use letters, digits, dot, dash or underscore for the project name.")
    return Path(cfg["directory"]) / (name + ".json")


def load_ledger(path):
    if path.is_symlink():
        raise ValueError(path.name + " is a link. Use a regular file.")
    return verify(json.loads(path.read_text(encoding="utf-8")), path.stem)


def ledger_files(cfg):
    return sorted(p for p in Path(cfg["directory"]).glob("*.json") if p.is_file() and not p.is_symlink())


def load_all(cfg, name=None):
    """One project needs its own ledger and the shared one. Everything else needs them all."""
    if name and name != SHARED:
        paths = [ledger_path(cfg, name)]
        extra = ledger_path(cfg, SHARED)
        paths += [extra] if extra.exists() else []
    else:
        paths = ledger_files(cfg)
        if name and ledger_path(cfg, name) not in paths:
            raise ValueError("There is no shared ledger yet.")
    return {path.stem: load_ledger(path) for path in paths}


def new(cfg, name):
    path = ledger_path(cfg, name)
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        stream.write(json.dumps({"project": name, "cases": [], "principles": []}, indent=2) + "\n")
    print("Created %s. %s" % (path.name, "Write the confirmed principles into it." if name == SHARED else "Add the first case."))


def add(cfg, name, said, need, label, when):
    """Record one case. Whether it becomes a principle depends on the data, not on a choice."""
    if name == SHARED:
        raise ValueError("Cases belong to a project, not to the shared ledger.")
    if not (said or "").strip() or not (need or "").strip():
        raise ValueError("Give both --said and --need.")
    label = label_of(label)
    path = ledger_path(cfg, name)
    ledgers = load_all(cfg, name)
    ledger = ledgers[name]
    numbers = [int(m.group(1)) for m in (re.fullmatch(r"C(\d+)", str(c["id"])) for c in ledger["cases"]) if m]
    case = {"id": "C%d" % (max(numbers, default=0) + 1), "date": day(when, "--date").isoformat(),
            "said": said.strip(), "need": need.strip(), "property": label}
    ledger["cases"].append(case)
    draft = path.with_name("." + path.name + ".tmp")
    draft.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(str(draft), str(path))
    print("Added %s to %s." % (case["id"], name))
    own = [row for row in ledger["principles"] if label_of(row["property"]) == label]
    if own and own[0].get("status", "active") == "archived":
        print("It matches archived %s. Make it active again and check the whole product." % own[0]["id"])
    elif own and own[0].get("status", "active") == "active":
        print("%s should have caught this. Check the whole product, not only this spot." % own[0]["id"])
        print("Ask: %s" % (own[0].get("question") or "(no question yet)"))
    elif label in covered(ledgers):
        print("A shared principle should have caught this. Check the whole product, not only this spot.")
    else:
        same = [c["id"] for c in ledger["cases"] if label_of(c["property"]) == label]
        if len(same) >= MIN_CASES:
            print("%s share %s. Write one principle with a yes-or-no question." % (", ".join(same), label))
        else:
            print("On hold. One case is not a principle.")


def listing(cfg, today):
    ledgers, broken = {}, []
    for path in ledger_files(cfg):
        try:
            ledgers[path.stem] = load_ledger(path)
        except (ValueError, OSError) as exc:
            broken.append((path.stem, str(exc)))
    print("Project | Active | Held cases | To fix")
    for name in ledgers:
        _, held, active, problems = judge(name, ledgers, cfg, today)
        print("%s | %d | %d | %d" % (name, active, sum(map(len, held.values())), problems))
    for name, reason in broken:
        print("%s | unreadable | %s" % (name, reason))
    seen = {}
    for name, ledger in ledgers.items():
        for case in ledger["cases"] if name != SHARED else []:
            seen.setdefault(label_of(case["property"]), set()).add(name)
    for label, names in sorted(seen.items()):
        if len(names) > 1 and label not in covered(ledgers):
            print("Seen in %d projects: %s (%s). Ask a person before you share it." % (len(names), label, ", ".join(sorted(names))))


def example():
    sample = json.loads((HERE / "example.json").read_text(encoding="utf-8"))
    name = sample["project"]
    cfg = settings.read(settings.DEFAULTS)
    report(name, {name: verify(sample, name)}, cfg, day(sample["as_of"], "as_of"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["setup", "config", "example", "new", "add", "check", "list"])
    parser.add_argument("--directory")
    parser.add_argument("--project")
    parser.add_argument("--said", help="the feedback in the words that were used")
    parser.add_argument("--need", help="what the person could not do")
    parser.add_argument("--property", help="short label for what the case has in common with others, without spaces")
    parser.add_argument("--date", help="date of the feedback, today if omitted")
    args = parser.parse_args()
    if args.command == "example":
        example()
        return 0
    if args.command == "setup":
        settings.setup(args.directory)
        return 0
    cfg = settings.load(args.directory)
    if args.command == "config":
        print(json.dumps(cfg, ensure_ascii=False, indent=2))
        return 0
    for key in ("max_principles", "archive_after_days"):
        if type(cfg[key]) is not int or cfg[key] < 1:
            raise ValueError("Set %s to a whole number of 1 or more." % key)
    today = date.today()
    if args.command == "new":
        new(cfg, args.project)
    elif args.command == "add":
        add(cfg, args.project, args.said, args.need, args.property, args.date or today.isoformat())
    elif args.command == "list":
        listing(cfg, today)
    else:
        ledgers = load_all(cfg, args.project)
        names = [args.project] if args.project else list(ledgers)
        if not names:
            raise ValueError("There is no ledger yet. Run new first.")
        return 0 if all([report(name, ledgers, cfg, today) for name in names]) else 1
    return 0


if __name__ == "__main__":
    try:
        code = main()
    except (ValueError, OSError, TypeError, KeyError) as exc:
        sys.exit("Check the ledger and the configuration before retrying. " + str(exc))
    sys.exit(code)
