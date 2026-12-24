"""Lattice Quest core. Toy maths for teaching, not security. Must match spec/vectors.json."""
import json
import re
from importlib.resources import files

SPEC = json.loads(files(__name__).joinpath("spec.json").read_text("utf-8"))
__version__ = SPEC["version"]
_M = 0xFFFFFFFF
_SKEW = [(0, 0), (1, 0), (1, 1), (2, 1), (2, 2), (3, 2)]


class Rng:
    """mulberry32. Predictable on purpose; never use it for keys."""

    def __init__(self, seed):
        self.state = seed & _M

    def next(self):
        self.state = (self.state + 0x6D2B79F5) & _M
        t = self.state
        t = ((t ^ (t >> 15)) * (t | 1)) & _M
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & _M)) & _M
        return t ^ (t >> 14)

    def int(self, n):
        return self.next() % n


def puzzle(seed, level):
    """Closest-vector puzzle. Level 0 hands you the good (private) basis; 1-5 skew it."""
    if level not in range(6):
        raise ValueError("level must be 0 to 5")
    r = Rng(seed ^ (level * 0x9E3779B1 & _M))
    u, v, s1, s2 = 4 + r.int(3), 4 + r.int(3), r.int(3) - 1, r.int(3) - 1
    sign = 1 if r.int(2) else -1
    k, m = (c * sign for c in _SKEW[level])
    b1 = [u + k * s2, s1 + k * v]
    b2 = [s2 + m * b1[0], v + m * b1[1]]
    x, y = r.int(5) - 2, r.int(5) - 2
    if x == 0 and y == 0:
        x = 2
    e = [r.int(3) - 1, r.int(3) - 1]
    point = [x * u + y * s2, x * s1 + y * v]
    a, b = x * (1 + k * m) - y * m, y - x * k
    return {
        "seed": seed & _M, "level": level, "good": [[u, s1], [s2, v]], "basis": [b1, b2],
        "target": [point[0] + e[0], point[1] + e[1]], "point": point,
        "solution": [a, b], "par": abs(a) + abs(b),
    }


def daily(date):
    """The puzzle everyone gets on a date ("YYYY-MM-DD"), in every language."""
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", date):
        raise ValueError("date must be YYYY-MM-DD")
    return puzzle(int(date.replace("-", "")), 3)


def walk(p, a, b):
    (f, g), t = p["basis"], p["target"]
    at = [a * f[0] + b * g[0], a * f[1] + b * g[1]]
    return {"at": at, "distance2": (at[0] - t[0]) ** 2 + (at[1] - t[1]) ** 2, "solved": at == p["point"]}


def keygen(rng, n=4, q=97, m=12, noise=1):
    """Toy learning-with-errors key: b = A*s + e (mod q)."""
    s, A, b = [rng.int(q) for _ in range(n)], [], []
    for _ in range(m):
        row = [rng.int(q) for _ in range(n)]
        e = rng.int(2 * noise + 1) - noise
        A.append(row)
        b.append((sum(c * d for c, d in zip(row, s)) + e) % q)
    return {"q": q, "s": s, "A": A, "b": b}


def encrypt_bit(rng, key, bit):
    q, u, v = key["q"], [0] * len(key["A"][0]), key["q"] // 2 if bit else 0
    for row, b in zip(key["A"], key["b"]):
        if rng.int(2):
            u = [(c + d) % q for c, d in zip(u, row)]
            v = (v + b) % q
    return {"u": u, "v": v}


def decrypt_bit(key, ct):
    q = key["q"]
    raw = (ct["v"] - sum(c * d for c, d in zip(ct["u"], key["s"]))) % q
    return {"raw": raw, "bit": int(q < 4 * raw < 3 * q)}


def mosca(secrecy, migration, threat):
    """Act now if secrecy years + migration years > years until codes fall."""
    gap = secrecy + migration - threat
    return {"at_risk": gap > 0, "gap": gap}


def lookup(name):
    key = name.strip().lower()
    return next((a for a in SPEC["algorithms"] if key in (a["id"], a["name"].lower())), None)


_RULES = [(r, re.compile(r["pattern"], re.I | re.A)) for r in SPEC["rules"]]
_HYBRID = re.compile(SPEC["hybrid"], re.I | re.A)


def scan(text):
    """Flag lines naming public-key algorithms due for replacement. A text match, not proof of use."""
    out = []
    for i, line in enumerate(re.split(r"\r?\n", text), 1):
        hybrid = _HYBRID.search(line)
        for r, rx in _RULES:
            if rx.search(line) and not (r["hybridOk"] and hybrid):
                out.append({"line": i, "rule": r["id"], "use": lookup(r["algorithm"])["use"]})
    return out
