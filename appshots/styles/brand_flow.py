"""BRAND FLOW — the app's own colours, one background across the whole set.

Built for an owner brief rather than a reference: the app's brand colours
(ink, lime, sky, paper) painted as ONE panorama as wide as all the tiles
together, then cut into tiles, so the ribbons run from one screenshot into
the next. One sentence per tile, the key phrase in lime. Each phone sits at
its own angle (in-plane rotation only, so the UI is never distorted). Real UI
regions are enlarged and float out over the phone's edge as "widgets".
Decorations are abstract (sparkles, rings, dot grids, a highlighter swipe
under the key phrase): no faces, characters, logos or music symbols.

Per-message options (all optional):
  angle    phone rotation in degrees (default alternates)
  phone_x  phone centre as a fraction of the width (default 0.5)
  phone_y  phone top as a fraction of the height (default under the headline)
  phone_w  phone width as a fraction of the width (default 0.74)
  ui.<plat>.floats  [{file, box, radius, x, y, w, rot}] real UI widgets
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from .. import engine as E
from ._base import key_spans, unit

NAME = "brand-flow"
TITLE = "Brand Flow"
REFERENCE = "Owner brief: brand colours flowing across every screenshot"
INK, INK2, LIME, LIME_HI, SKY, PAPER = "#0D0D0C", "#1A1B16", "#D4F34E", "#F2FE6E", "#73DDFF", "#F7F7F5"
ANGLES = [-7, 6, -5, 8, -6, 5, -8, 7, -4, 6]


def _ribbon(mask_draw, Wp, H, base, amp, period, phase, thick, steps=900):
    top, bot = [], []
    for i in range(steps + 1):
        x = Wp * i / steps
        y = base + amp * math.sin(2 * math.pi * x / period + phase) + amp * 0.35 * math.sin(2 * math.pi * x / (period * 0.47) + phase * 1.7)
        t = thick * (0.75 + 0.25 * math.sin(2 * math.pi * x / (period * 1.3) + phase))
        top.append((x, y - t / 2)); bot.append((x, y + t / 2))
    mask_draw.polygon(top + bot[::-1], fill=255)


def panorama(n, W, H, s):
    """One continuous background for n tiles."""
    Wp = n * W
    pano = E.linear(Wp, H, "#151612", INK)
    # soft colour fields that straddle tile seams
    rnd = random.Random(7)
    for i in range(n + 1):
        E.blob(pano, i * W + rnd.uniform(-0.2, 0.2) * W, H * rnd.uniform(0.25, 0.8), 520 * s,
               LIME if i % 2 == 0 else SKY, 0.16, 260 * s)
    for (col, alpha, base, amp, period, phase, thick) in (
        (LIME, 0.95, H * 0.62, H * 0.16, W * 2.3, 0.4, 150 * s),
        (SKY, 0.80, H * 0.70, H * 0.13, W * 3.1, 2.1, 70 * s),
        (LIME_HI, 0.35, H * 0.55, H * 0.20, W * 1.7, 4.0, 26 * s),
    ):
        m = Image.new("L", (Wp, H), 0)
        _ribbon(ImageDraw.Draw(m), Wp, H, base, amp, period, phase, thick)
        m = m.filter(ImageFilter.GaussianBlur(1.6 * s)).point(lambda v, a=alpha: int(v * a))
        lay = Image.new("RGBA", (Wp, H), E.hx(col)[:3] + (0,))
        lay.putalpha(m)
        pano.alpha_composite(lay)
    E.grain(pano, 4)
    return pano


def _dots(cv, x, y, cols, rows, gap, r, color, alpha=110):
    d = ImageDraw.Draw(cv)
    c = E.hx(color)[:3] + (alpha,)
    for i in range(cols):
        for j in range(rows):
            cx, cy = x + i * gap, y + j * gap
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)


def _ring(cv, cx, cy, r, w, color, alpha=200):
    lay = Image.new("RGBA", cv.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([cx - r, cy - r, cx + r, cy + r], outline=E.hx(color)[:3] + (alpha,), width=int(w))
    cv.alpha_composite(lay)


def _decorate(cv, i, W, H, s, head_bottom):
    """Small personality marks, placed so they never sit on the headline or the UI focus."""
    rnd = random.Random(100 + i)
    side = 1 if i % 2 == 0 else -1
    # sparkles near the headline corner
    sx = W * (0.88 if side > 0 else 0.12)
    E.sparkle(cv, sx, head_bottom + 40 * s, 46 * s, LIME)
    E.sparkle(cv, sx - side * 80 * s, head_bottom + 120 * s, 22 * s, PAPER)
    # a dot grid low on the far side
    _dots(cv, W * (0.06 if side > 0 else 0.80), H * rnd.uniform(0.80, 0.86), 5, 4, 30 * s, 5 * s, PAPER, 90)
    # an outlined ring peeking off an edge
    _ring(cv, W * (1.02 if side < 0 else -0.02), H * rnd.uniform(0.38, 0.5), 120 * s, 10 * s, SKY, 170)


def _headline(cv, m, W, H, s):
    spans = key_spans(m)
    x, maxw, y = W * 0.08, W * 0.84, H * 0.055
    lines, fs = E.fit_wrap(spans, "manrope", 150 * s, maxw, max_lines=3)
    # highlighter swipe behind the key phrase (drawn first, like a marker under ink)
    f = E.font("manrope", fs)
    asc = f.getbbox("H")[1]; cap = f.getbbox("H")[3] - asc
    cy = y
    lay = Image.new("RGBA", cv.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for l in lines:
        cx = x
        for t, g in l:
            tw = f.getlength(t)
            if g == "k":
                wt = f.getlength(t.rstrip())
                d.rounded_rectangle([cx - fs * 0.08, cy + cap * 0.55, cx + wt + fs * 0.08, cy + cap * 1.12],
                                    radius=fs * 0.12, fill=E.hx(LIME)[:3] + (70,))
            cx += tw
        cy += cap + fs * (1.04 - 0.72)
    cv.alpha_composite(lay)
    return E.text(cv, [(l, 1.0) for l in lines], "manrope", fs, x, y, maxw, align="left", lh=1.04,
                  color=PAPER, accent=LIME)


def _rot_point(px, py, cx, cy, deg):
    a = math.radians(-deg)  # PIL rotates counter-clockwise for positive angles
    dx, dy = px - cx, py - cy
    return cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a)


def tile(project, plat, m, bg, i):
    W, H, s, dk = unit(project, plat)
    u = project.ui(plat, m)
    cv = bg.copy()
    hb = _headline(cv, m, W, H, s)
    _decorate(cv, i, W, H, s, hb)
    pw = W * m.get("phone_w", 0.74) * (1.0 if dk == 1.0 else 0.92)
    dev, geo = E.device(project.device_kind(plat), project.screen(plat, u["screen"]), pw)
    ang = m.get("angle", ANGLES[i % len(ANGLES)])
    rot = dev.rotate(ang, resample=Image.BICUBIC, expand=True)
    cx = W * m.get("phone_x", 0.5)
    top = H * m["phone_y"] if "phone_y" in m else hb + H * 0.05
    ox, oy = cx - rot.width / 2, top - (rot.height - dev.height) / 2
    # lime glow under the phone, then a deep shadow
    E.blob(cv, cx, oy + rot.height * 0.45, rot.width * 0.55, LIME, 0.20, 140 * s)
    E.drop(cv, rot, (ox, oy), "#000000", 0.55, 60 * s, (0, 36 * s))
    # real UI widgets popping out
    dcx, dcy = ox + rot.width / 2, oy + rot.height / 2
    for fl in u["floats"]:
        img = project.screen(plat, fl["file"])
        c = E.crop_card(img, fl["box"], fl["radius"], 9.0, W * fl.get("w", 0.62), rot=fl.get("rot", 0), hair=False)
        if "x" in fl and "y" in fl:
            fx, fy = W * fl["x"], H * fl["y"]
        else:  # over its own place on the rotated phone
            px, py = E.map_box(geo, (dcx - dev.width / 2, dcy - dev.height / 2), fl["box"])
            fx, fy = _rot_point(px, py, dcx, dcy, ang)
        fx += W * fl.get("dx", 0); fy += H * fl.get("dy", 0)
        E.blob(cv, fx, fy, c.width * 0.42, LIME, 0.18, 70 * s)
        E.drop(cv, c, (fx - c.width / 2, fy - c.height / 2), "#000000", 0.50, 44 * s, (0, 26 * s))
    return cv


def render(project, plat):
    ms = project.messages_for(plat)
    W, H, s, _ = unit(project, plat)
    pano = panorama(len(ms), W, H, s)
    return [tile(project, plat, m, pano.crop((i * W, 0, (i + 1) * W, H)), i) for i, m in enumerate(ms)]
