import datetime
import os
import random
import re
import sys

from . import SPEC, daily, lookup, mosca, puzzle, scan, walk

HELP = f"""Lattice Quest {SPEC['version']}

  latticequest play [level 0-5]        find the hidden lattice point
  latticequest daily                   today's puzzle, the same in every language
  latticequest scan <path>             list lines naming algorithms due for replacement
  latticequest check <algorithm>       is this algorithm staying or going?
  latticequest mosca <secret> <move> <threat>   years; should you act now?
"""
SKIP = {"node_modules", ".git", "target", "vendor", "dist", ".venv", "__pycache__"}


def play(p):
    fmt = lambda v: f"({v[0]},{v[1]})"
    print(f"Find the lattice point nearest the target {fmt(p['target'])}.")
    print(f"Step A = {fmt(p['basis'][0])}   Step B = {fmt(p['basis'][1])}")
    print("Type how many of each to take, such as: 2 -1. Type q to give up.")
    tries = 0
    while True:
        try:
            line = input("> ").strip()
        except EOFError:
            line = "q"
        if line == "q":
            print("The answer was", *p["solution"])
            return
        m = re.fullmatch(r"(-?\d+)[\s,]+(-?\d+)", line)
        if not m:
            print("Two whole numbers, please, such as: 2 -1")
            continue
        tries += 1
        w = walk(p, int(m[1]), int(m[2]))
        if w["solved"]:
            print(f"Solved in {tries} {'try' if tries == 1 else 'tries'}.")
            return
        print(f"You are at {fmt(w['at'])}, squared distance {w['distance2']}.")


def scan_path(path):
    if not os.path.exists(path):
        raise ValueError(f"no such path: {path}")
    found = 0
    if os.path.isfile(path):
        names = [path]
    else:
        names = []
        for d, subs, fs in os.walk(path):
            subs[:] = [s for s in subs if s not in SKIP]
            names += [os.path.join(d, f) for f in fs]
    for name in names:
        try:
            if not os.path.isfile(name) or (name != path and os.path.getsize(name) > 1_000_000):
                continue
            with open(name, "rb") as fh:
                data = fh.read()
        except OSError:
            continue
        if b"\0" in data:
            continue
        for h in scan(data.decode("utf-8", "replace")):
            found += 1
            print(f"{name}:{h['line']}: {h['rule']} -> {h['use']}")
    print(f"{found} line{'' if found == 1 else 's'} to review. This matches text; confirm each one before changing it.")
    return 1 if found else 0


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    cmd, rest = (args[0], args[1:]) if args else ("", [])
    try:
        if cmd == "play":
            play(puzzle(random.getrandbits(32), int(rest[0]) if rest else 1))
        elif cmd == "daily":
            play(daily(datetime.date.today().isoformat()))
        elif cmd == "scan" and rest:
            return scan_path(rest[0])
        elif cmd == "check" and rest:
            a = lookup(" ".join(rest))
            if not a:
                raise ValueError("unknown; try: " + ", ".join(x["id"] for x in SPEC["algorithms"]))
            print(f"{a['name']}: {a['verdict']}. {a['why']}\nUse: {a['use']}")
        elif cmd == "mosca" and len(rest) == 3:
            m = mosca(*map(float, rest))
            print(f"Act now: exposed for {m['gap']:g} years." if m["at_risk"] else f"Not yet exposed: {-m['gap']:g} years to spare.")
        else:
            print(HELP)
            return 0 if cmd in ("", "help", "-h", "--help") else 2
    except (ValueError, KeyboardInterrupt) as e:
        print(e, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
