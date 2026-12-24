"""Cleans the raw renders and writes apps/web/art. Usage: python3 pack.py <render-dir>"""
import pathlib, sys
import numpy as np
from PIL import Image, ImageEnhance
src = pathlib.Path(sys.argv[1]); out = pathlib.Path(__file__).parents[2] / "apps/web/art"; out.mkdir(parents=True, exist_ok=True)

def clean(im, fade=True):
    """Drop the faint, wide part of the caught shadow so sprites have no visible square."""
    a = np.asarray(im.convert("RGBA")).astype(np.float32); al = a[..., 3] / 255; dark = a[..., :3].max(-1) < 40; h, w = al.shape
    y, x = np.mgrid[0:h, 0:w]; d = np.minimum(np.minimum(x, w - 1 - x) / w, np.minimum(y, h - 1 - y) / h)
    sh = np.clip((al - .16) / .84, 0, 1) * np.clip(d / .08, 0, 1); a[..., 3] = np.where(dark & (al < .97), sh, al) * 255
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")
def save(im, name, q=88): im.save(out / f"{name}.webp", quality=q, method=6)

for n in ("laptop", "server", "stack", "router", "phone", "chip"): save(clean(Image.open(src / f"{n}.png")), n, 86)
save(Image.open(src / "magpie.png"), "magpie", 86)
m = clean(Image.open(src / "mole.png")); save(m, "mole", 86)
for k in ("setup", "key", "proof", "data"): save(Image.open(src / f"letter-{k}.png").resize((156, 120), Image.LANCZOS), f"letter-{k}")
for n, s in (("gem", 160), ("gemoff", 160), ("salt", 96), ("seal", 180)):
    im = Image.open(src / f"{n}.png").resize((s, s), Image.LANCZOS)
    if n == "gem": im = ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(1.45)).enhance(1.1)
    save(im, n)
save(Image.open(src / "gauge.png").rotate(180), "gauge", 84)
for n in ("lattice", "noise", "signing", "assay", "migration"): save(Image.open(src / f"{n}.png").convert("RGB"), f"room-{n}", 80)
save(Image.open(src / "magpie-room.png").convert("RGB"), "room-magpie", 80); save(Image.open(src / "hero.png").convert("RGB"), "hero", 80)
for n in ("wide", "tall"):
    # pull the floor toward the panel colour, darker at the edges, so it sits behind the devices
    f = np.asarray(Image.open(src / f"floor-{n}.png").convert("RGB")).astype(np.float32); h, w, _ = f.shape; g = f.mean(-1, keepdims=True); f = g + (f - g) * .62
    y, x = np.mgrid[0:h, 0:w]; v = np.clip(1.25 - (((x / w - .5) / .62) ** 2 + ((y / h - .5) / .62) ** 2), 0, 1)[..., None]
    f = np.array([42, 8, 18.]) + (f * [1, .92, 1.06] * .95 - [22, 6, 10]) * v * .9; save(Image.fromarray(f.clip(0, 255).astype(np.uint8)), f"floor-{n}", 72)
ic = Image.open(src / "icon.png").convert("RGB"); ic.save(out / "icon-512.png"); ic.resize((192, 192), Image.LANCZOS).save(out / "icon-192.png")
print(sum(f.stat().st_size for f in out.iterdir()) // 1024, "KB in", len(list(out.iterdir())), "files")
