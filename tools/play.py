"""Plays every chamber in a real browser. Usage: python3 tools/play.py [screenshot-dir]"""
import pathlib, re, sys
from playwright.sync_api import sync_playwright
url = (pathlib.Path(__file__).parents[1] / "apps/web/index.html").resolve().as_uri()
shots = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
ACT = {"kem": "ML-KEM hybrid", "dsa": "ML-DSA", "keep": "Leave it"}

def explorer(page, snap):
    """Every mission, with one wrong answer checked, then both views and the inspector."""
    ids = page.evaluate("PROTOCOLS.map(p => p.id)")
    page.click('[data-c="speed"]')
    for n, pid in enumerate(ids):
        page.evaluate("h => location.hash = h", pid)
        page.click('[data-m="start"]')
        count = page.evaluate("p => PROTOCOLS.find(x => x.id === p).packets.filter(k => !k.only).length", pid)
        for i in range(count):
            text = page.evaluate("([p,i]) => { const q = PROTOCOLS.find(x => x.id === p), k = q.packets.filter(k => !k.only)[i]; return q.nodes[k.from][1] + ': ' + (Array.isArray(k.info) ? k.info[0] : k.info) }", [pid, i])
            page.locator("#side [data-o]", has_text=text).first.click()
            page.wait_for_function("n => document.querySelector('#prog').textContent.startsWith(n + ' of') && document.querySelector('#side [data-o]:not([disabled])')", arg=str(i + 1))
            if n == 5 and i == 2: snap("mission")
        for r in page.evaluate("p => { const q = PROTOCOLS.find(x => x.id === p); return [q.hunt.right, ...q.slots.map(s => s.right)] }", pid):
            page.get_by_role("button", name=r, exact=True).click(); page.click('[data-m="cont"]')
        assert page.inner_text("#side h2") == "Flawless", (pid, page.inner_text("#side"))
        page.click('[data-c="play"]')
        for m in "01":
            page.click(f'[data-mode="{m}"]') if page.locator(f'[data-mode="{m}"]').is_enabled() else None
    page.reload(); page.evaluate("location.hash = 'signal'"); page.click('[data-mode="1"]')
    for _ in range(4): page.click('[data-c="next"]'); page.wait_for_timeout(1700)
    snap("explorer2"); page.click('[data-view="seq"]'); snap("sequence"); page.click('[data-view="net"]')
    page.evaluate("location.hash = 'tls'"); page.click('[data-mode="1"]'); page.click('[data-k="0"]')
    page.wait_for_function("document.querySelector('#side code').textContent.includes('more')"); snap("packet")
    page.click('#tab-about'); snap("about")

def diagrams(page):
    """Both views of every protocol: no text cut off, and packets only between devices that really talk."""
    talks = {"signal": {"ac", "bc"}, "smime": {"ac", "ad", "bd", "bc"}, "dnssec": {"ac", "cd", "bc"}, "firmware": {"ac", "bc"}, "jwt": {"ac", "ab", "bc"}}
    for pid in page.evaluate("PROTOCOLS.map(p => p.id)"):
        pairs = page.evaluate("p => PROTOCOLS.find(x => x.id === p).packets.map(k => [k.from, k.to].sort().join(''))", pid)
        assert set(pairs) == talks.get(pid, {"ab"}), (pid, pairs)
        page.evaluate("h => location.hash = h", pid)
        for m in "01":
            page.click(f'[data-mode="{m}"]')
            for view in ("net", "seq"):
                page.click(f'[data-view="{view}"]')
                cut = page.evaluate("""() => { const s = document.querySelector('#net'), b = s.getBoundingClientRect();
                    return [...s.querySelectorAll('text')].filter(t => t.textContent).filter(t => { const r = t.getBoundingClientRect(); return r.left < b.left - 1 || r.right > b.right + 1 || r.top < b.top - 1 || r.bottom > b.bottom + 1; }).map(t => t.textContent) }""")
                assert not cut, (pid, m, view, cut)
        page.click('[data-view="net"]')

def play(page, snap):
    page.goto(url); snap("explorer")
    go = lambda h: page.evaluate("h => location.hash = h", h)
    done = lambda: page.wait_for_selector(".done h3").inner_text()
    out = {}
    diagrams(page)
    page.evaluate("location.hash = 'tls'"); page.click('[data-mode="0"]')
    explorer(page, snap)
    go("magpie"); snap("magpie")
    for _ in range(7):
        t = page.inner_text(".letter p"); y = int((re.findall(r"\d+", t) or [0])[0])
        page.click(f'[data-a="{int(y + 5 > 8)}"]'); 
        if _ == 1: snap("magpie2")
        page.click("[data-next]")
    out["magpie"] = done()
    go("lattice")
    for seed, level in [(3, 0), (1, 1), (5, 2), (22, 3)]:
        if level == 3: snap("lattice")
        a, b = page.evaluate("([s,l]) => LQ.puzzle(s,l).solution", [seed, level])
        for n, (p, m) in ((a, ("0", "1")), (b, ("2", "3"))):
            for _ in range(abs(n)): page.click(f'#pit [data-i="{p if n > 0 else m}"]')
        if level == 3: snap("lattice2")
        page.click("#n button")
    out["lattice"] = done()
    go("noise"); page.click("#send"); assert "solved the equations" in page.inner_text("#pit .say"); 
    for r, v in enumerate((3, 3, 3)):
        for _ in range(9):
            page.fill("#amt", str(v)); page.click("#send")
            if page.locator("#n button").count(): break
        if r == 1: snap("noise")
        page.click("#n button")
    out["noise"] = done()
    go("signing")
    for i in range(10):
        s = page.inner_text(".sum").replace("−", "-"); n = re.findall(r"([+-]?) ?(\d+)", s)
        z = sum(int(x) * (-1 if g == "-" else 1) for g, x in n)
        page.click(f'[data-a="{int(abs(z) <= 16)}"]')
        assert "Right" in page.inner_text("#pit .say"), (s, z)
        if i == 0: snap("signing")
        page.click("[data-next]")
    snap("signing2"); page.click("#pit button"); out["signing"] = done()
    go("assay")
    for t in ["fresh pair", "Both public", "Encapsulate", "Decapsulate", "different, useless", "A signature"]:
        page.click(f'#q button:has-text("{t}")'); page.wait_for_function("t => ![...document.querySelectorAll('#q button')].some(b => b.textContent.includes(t))", arg=t)
    assert "same secret" in page.inner_text(".log") and "Unexpected" not in page.inner_text(".log")
    page.click("#s"); page.wait_for_selector("#v:enabled"); page.click("#v"); page.wait_for_function("document.querySelector('#q .say').textContent.startsWith('Valid')")
    page.fill("#msg", "Meet at the old shaft at none"); page.click("#v"); page.wait_for_selector("#n button"); snap("assay"); page.click("#n button"); out["assay"] = done()
    go("migration")
    for i, (j, f) in enumerate([(6, "keep"), (0, "kem"), (1, "kem"), (2, "kem"), (4, "dsa"), (3, "dsa"), (5, "dsa")]):
        page.click(f'[data-j="{j}"]')
        if i == 3: snap("migration")
        page.click(f'[data-f="{f}"]')
    page.click("[data-end]"); out["migration"] = done(); snap("done")
    go("facts"); snap("facts"); go("mine"); snap("map"); out["total"] = page.inner_text("#total")
    return out

with sync_playwright() as p:
    b = p.chromium.launch()
    for name, w, scheme in (("wide", 1440, "light"), ("mid", 720, "light"), ("phone", 390, "dark")):
        page = b.new_page(viewport={"width": w, "height": 900}, color_scheme=scheme)
        errors = []; page.on("pageerror", lambda e: errors.append(str(e)))
        def snap(n):
            over = page.evaluate("document.documentElement.scrollWidth - innerWidth")
            assert over <= 0, f"{n} overflows by {over}px at {w}"
            if shots: page.screenshot(path=shots / f"{name}-{n}.png", full_page=True)
        out = play(page, snap); print(name, out)
        assert not errors, errors
        assert out["total"].startswith("48 of 48"), out
    b.close()
