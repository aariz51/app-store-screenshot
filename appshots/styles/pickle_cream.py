"""PICKLE CREAM — reference F (recipe keeper, cream and pickle green).

Warm cream field; the first and last tiles are deep green with white copy,
and the first carries the app's own wordmark above the headline. A short
two-line headline in a rounded geometric sans, centred, in deep green. One
phone, centred, starting about a quarter of the way down and running off the
bottom edge. Enlarged real UI cards float over the phone's edges, a little
tilted, on soft shadows. No third-party marks: the floating tiles are always
crops of the app's own screens.
"""
from PIL import Image

from .. import engine as E
from ._base import default_two_tone, override_lines, unit

NAME = "pickle-cream"
TITLE = "Pickle Cream"
REFERENCE = "F: recipe keeper (cream, pickle green)"
GREEN, CREAM, SHADOW = "#234B32", "#FDF7E7", "#3B3520"


def copy(project, m):
    """Two balanced lines, as in the reference (never a one-word orphan)."""
    return override_lines(project, NAME, m) or default_two_tone(m)


def _fit(lines, fname, size, maxw):
    f = E.font(fname, size)
    widest = max(sum(f.getlength(t) for t, _ in sp) for sp, _ in lines)
    return size * min(1.0, maxw / widest)


def _dark(project, plat, i, n, m):
    return m.get("field") == "dark" or (m.get("field") is None and (i == 0 or i == n - 1))


def _float(cv, project, plat, fl, W, H, s, geo, at, screen):
    """An enlarged real card. Without x/y it floats over its own place on the
    phone (the reference's way), nudged by dx/dy (fractions of the canvas)."""
    img = project.screen(plat, fl["file"])
    c = E.crop_card(img, fl["box"], fl["radius"], 9.0, W * fl.get("w", 0.6), rot=fl.get("rot", 0), hair=False)
    if "x" in fl and "y" in fl:
        cx, cy = W * fl["x"], H * fl["y"]
    else:
        cx, cy = E.map_box(geo, at, fl["box"])
    cx += W * fl.get("dx", 0); cy += H * fl.get("dy", 0)
    E.drop(cv, c, (cx - c.width / 2, cy - c.height / 2), SHADOW, 0.22, 46 * s, (0, 22 * s))


def tile(project, plat, m, dark=False):
    W, H, s, dk = unit(project, plat)
    u = project.ui(plat, m)
    cv = Image.new("RGBA", (W, H), E.hx(GREEN if dark else CREAM))
    ink = "#FFFFFF" if dark else GREEN
    y = H * 0.062
    if m["kind"] == "hero":
        name = project.app.get("name", "")
        E.text(cv, [([(name, None)], 1.0)], "baloo", 132 * s, W * 0.08, y, W * 0.84, align="center",
               lh=1.0, color=ink, accent=ink)
        y += 175 * s
    lines = copy(project, m)
    size = _fit(lines, "manrope-b", 118 * s, W * 0.86)
    b = E.text(cv, lines, "manrope-b", size, W * 0.07, y, W * 0.86, align="center", lh=1.06, color=ink, accent=ink)
    phone_w = W * 0.76  # same on both stores: the reference runs the phone off the bottom
    dev, geo = E.device(project.device_kind(plat), project.screen(plat, u["screen"]), phone_w)
    top = max(b + H * 0.045, H * (0.30 if m["kind"] == "hero" else 0.255))
    at = ((W - dev.width) / 2, top)
    E.drop(cv, dev, at, SHADOW, 0.20 if not dark else 0.35, 50 * s, (0, 30 * s))
    fls = u["floats"]
    if not fls and "callout" in u:
        f, box, r = u["callout"]
        fls = [dict(file=f, box=box, radius=r, w=0.86, rot=-2)]
    for fl in fls:
        _float(cv, project, plat, fl, W, H, s, geo, at, u["screen"])
    return cv


def render(project, plat):
    ms = project.messages_for(plat)
    return [tile(project, plat, m, _dark(project, plat, i, len(ms), m)) for i, m in enumerate(ms)]
