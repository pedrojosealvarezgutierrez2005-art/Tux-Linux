#!/usr/bin/env python3
"""Maquetas de Tux Linux 1.0: menu, red, notificaciones y archivos.
Dibuja la interfaz con PIL sobre el fondo de Tux (assets/tux-wallpaper.png)
y reutiliza la barra lateral de docs/idea-tux.png. Salida: docs/idea-tux-*.png.
"""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1392, 752
INK = (234, 244, 244)
MUT = (152, 182, 186)
TEAL = (38, 194, 186)
TEAL_D = (24, 150, 148)
TEAL_L = (188, 236, 232)
CARD = (32, 62, 66)
CARD2 = (42, 78, 82)
PANEL = (19, 43, 47, 244)
TRACK = (46, 78, 82)
AMBER = (242, 178, 51)
CORAL = (224, 104, 80)
GREEN = (104, 182, 92)
VIOLET = (132, 108, 206)
SKY = (58, 150, 192)
SLATE = (92, 126, 134)
DARKB = (28, 46, 52)

BASE = Image.open('assets/tux-wallpaper.png').convert('RGBA')
REF = Image.open('docs/idea-tux.png').convert('RGB')


@lru_cache(None)
def F(s, bold=False):
    path = 'assets/fonts/NotoSans-SemiBold.ttf' if bold else 'assets/fonts/NotoSans-Regular.ttf'
    return ImageFont.truetype(path, s)


def T(im, xy, s, size, fill=INK, anchor='la', bold=False):
    ImageDraw.Draw(im).text(xy, s, font=F(size, bold), fill=fill, anchor=anchor)


def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def panel(im, box, r, fill, outline=None, shadow=16, dy=6):
    if shadow:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((box[0], box[1] + dy, box[2], box[3] + dy), r, fill=(0, 0, 0, 150))
        sh = sh.filter(ImageFilter.GaussianBlur(shadow))
        im.alpha_composite(sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=2 if outline else 0)


def toggle(im, x, y, on=True, w=52, h=26, label=None):
    d = ImageDraw.Draw(im)
    rr(d, (x, y, x + w, y + h), h // 2, fill=TEAL_D if on else (70, 98, 102))
    kx = x + w - h + 3 if on else x + 3
    d.ellipse((kx, y + 3, kx + h - 6, y + h - 3), fill=(250, 252, 252))
    if label:
        T(im, (x - 10, y + h // 2), label, 14, MUT, anchor='rm')


def signal_bars(im, x, y, level, color=MUT, h=18):
    d = ImageDraw.Draw(im)
    for i in range(4):
        bh = 5 + i * 4
        c = color if i < level else (66, 94, 98)
        rr(d, (x + i * 6, y + h - bh, x + i * 6 + 4, y + h), 1, fill=c)


# ----------------------------------------------------------------- iconos
PENG_SRC = REF.crop((24, 30, 110, 130))


def _peng_rgba():
    src = PENG_SRC.convert('RGBA')
    px = src.load()
    for yy in range(src.height):
        for xx in range(src.width):
            r, g, b, _ = px[xx, yy]
            t = g - r
            if t > 42 and g > 52:
                px[xx, yy] = (r, g, b, 0)
            elif t > 22 and g > 40:
                px[xx, yy] = (r, g, b, int(255 * (42 - t) / 20))
    bb = src.getbbox()
    return src.crop(bb) if bb else src


PENG = _peng_rgba()


def paste_fit(im, src, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    sc = min(w / src.width, h / src.height)
    nw, nh = max(1, int(src.width * sc)), max(1, int(src.height * sc))
    s = src.resize((nw, nh), Image.LANCZOS)
    im.alpha_composite(s, (x0 + (w - nw) // 2, y0 + (h - nh) // 2))


def badge(kind, bg, fg=(255, 255, 255), px=26, r=0.24):
    S = px * 4
    t = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    if kind == 'penguin':
        d = ImageDraw.Draw(t)
        d.rounded_rectangle((0, 0, S - 1, S - 1), S * r, fill=(12, 76, 76))
        paste_fit(t, PENG, (int(S * .1), int(S * .1), int(S * .9), int(S * .9)))
    elif kind == 'folder':
        d = ImageDraw.Draw(t)
        d.rounded_rectangle((0, 0, S - 1, S - 1), S * r, fill=bg)
        glyph(d, S, kind, (86, 56, 14))
    else:
        d = ImageDraw.Draw(t)
        d.rounded_rectangle((0, 0, S - 1, S - 1), S * r, fill=bg)
        glyph(d, S, kind, fg, bg)
    return t.resize((px, px), Image.LANCZOS)


def glyph(d, S, kind, fg, bg=None):
    k = S / 100.0
    if bg is None:
        bg = (0, 0, 0, 0)
    P = lambda x, y: (x * k, y * k)
    Lw = lambda w: max(1, int(w * k))

    if kind == 'folder':
        d.rounded_rectangle((12 * k, 24 * k, 50 * k, 42 * k), 4 * k, fill=fg)
        d.rounded_rectangle((12 * k, 32 * k, 88 * k, 82 * k), 7 * k, fill=fg)
        d.line((22 * k, 44 * k, 78 * k, 44 * k), fill=(255, 255, 255, 90), width=Lw(3))
    elif kind == 'gear':
        for i in range(8):
            a = i * math.pi / 4
            c, s = math.cos(a), math.sin(a)
            pts = [(50 * k + dx * c - dy * s, 50 * k + dx * s + dy * c)
                   for dx, dy in [(-8, -41), (8, -41), (8, -24), (-8, -24)]]
            d.polygon(pts, fill=fg)
        d.ellipse((24 * k, 24 * k, 76 * k, 76 * k), fill=fg)
        d.ellipse((39 * k, 39 * k, 61 * k, 61 * k), fill=bg)
    elif kind == 'globe':
        d.ellipse((14 * k, 14 * k, 86 * k, 86 * k), outline=fg, width=Lw(7))
        d.ellipse((33 * k, 14 * k, 67 * k, 86 * k), outline=fg, width=Lw(6))
        d.line((14 * k, 50 * k, 86 * k, 50 * k), fill=fg, width=Lw(6))
    elif kind == 'terminal':
        d.rounded_rectangle((10 * k, 18 * k, 90 * k, 82 * k), 8 * k, outline=fg, width=Lw(6))
        d.line([(26 * k, 38 * k), (42 * k, 50 * k), (26 * k, 62 * k)], fill=fg, width=Lw(7), joint='curve')
        d.line((50 * k, 64 * k, 70 * k, 64 * k), fill=fg, width=Lw(7))
    elif kind == 'calc':
        d.rounded_rectangle((22 * k, 10 * k, 78 * k, 90 * k), 8 * k, outline=fg, width=Lw(6))
        rr(d, (32 * k, 20 * k, 68 * k, 36 * k), 3 * k, fill=fg)
        for r in range(3):
            for c in range(2):
                x, y = 35 * k + c * 18 * k, 47 * k + r * 12 * k
                rr(d, (x, y, x + 9 * k, y + 9 * k), 2 * k, fill=fg)
    elif kind == 'calendar':
        d.rounded_rectangle((12 * k, 20 * k, 88 * k, 86 * k), 8 * k, outline=fg, width=Lw(6))
        rr(d, (12 * k, 20 * k, 88 * k, 40 * k), 6 * k, fill=fg)
        for r in range(2):
            for c in range(4):
                x, y = 24 * k + c * 15 * k, 50 * k + r * 16 * k
                rr(d, (x, y, x + 9 * k, y + 9 * k), 2 * k, fill=fg)
    elif kind == 'camera':
        rr(d, (10 * k, 28 * k, 90 * k, 82 * k), 10 * k, fill=fg)
        rr(d, (34 * k, 18 * k, 62 * k, 34 * k), 5 * k, fill=fg)
        d.ellipse((34 * k, 38 * k, 66 * k, 70 * k), fill=bg)
        d.ellipse((41 * k, 45 * k, 59 * k, 63 * k), fill=fg)
        d.ellipse((72 * k, 36 * k, 80 * k, 44 * k), fill=bg)
    elif kind == 'capture':
        for poly in ([(14, 42), (14, 14), (42, 14)], [(58, 14), (86, 14), (86, 42)],
                     [(86, 58), (86, 86), (58, 86)], [(42, 86), (14, 86), (14, 58)]):
            d.line([P(*p) for p in poly], fill=fg, width=Lw(8), joint='curve')
        d.ellipse((42 * k, 42 * k, 58 * k, 58 * k), fill=fg)
    elif kind == 'editor' or kind == 'doc':
        d.rounded_rectangle((20 * k, 10 * k, 80 * k, 90 * k), 8 * k, outline=fg, width=Lw(6))
        for i, y in enumerate((34, 48, 62, 76)):
            d.line((32 * k, y * k, (68 if i < 3 else 54) * k, y * k), fill=fg, width=Lw(6))
    elif kind == 'mic':
        rr(d, (38 * k, 10 * k, 62 * k, 56 * k), 12 * k, fill=fg)
        d.arc((26 * k, 32 * k, 74 * k, 72 * k), 0, 180, fill=fg, width=Lw(7))
        d.line((50 * k, 72 * k, 50 * k, 86 * k), fill=fg, width=Lw(7))
        d.line((34 * k, 88 * k, 66 * k, 88 * k), fill=fg, width=Lw(7))
    elif kind == 'tasks':
        for y in (26, 50, 74):
            d.line([(14 * k, (y - 5) * k), (24 * k, (y + 5) * k), (40 * k, (y - 13) * k)],
                   fill=fg, width=Lw(7), joint='curve')
            d.line((52 * k, y * k, 86 * k, y * k), fill=fg, width=Lw(7))
    elif kind == 'pin':
        d.ellipse((24 * k, 12 * k, 76 * k, 64 * k), fill=fg)
        d.polygon([P(36, 54), P(64, 54), P(50, 90)], fill=fg)
        d.ellipse((40 * k, 28 * k, 60 * k, 48 * k), fill=bg)
    elif kind == 'note':
        d.ellipse((16 * k, 64 * k, 42 * k, 86 * k), fill=fg)
        d.ellipse((56 * k, 56 * k, 82 * k, 78 * k), fill=fg)
        d.rectangle((36 * k, 20 * k, 43 * k, 76 * k), fill=fg)
        d.rectangle((75 * k, 14 * k, 82 * k, 68 * k), fill=fg)
        d.polygon([P(36, 20), P(82, 12), P(82, 25), P(36, 33)], fill=fg)
    elif kind == 'clock':
        d.ellipse((14 * k, 14 * k, 86 * k, 86 * k), outline=fg, width=Lw(7))
        d.line((50 * k, 50 * k, 50 * k, 29 * k), fill=fg, width=Lw(7))
        d.line((50 * k, 50 * k, 67 * k, 60 * k), fill=fg, width=Lw(7))
    elif kind == 'wifi':
        d.ellipse((42 * k, 72 * k, 58 * k, 88 * k), fill=fg)
        for rad in (26, 44, 62):
            d.arc((50 * k - rad * k, 72 * k - rad * k, 50 * k + rad * k, 72 * k + rad * k),
                  225, 315, fill=fg, width=Lw(8))
    elif kind == 'home':
        d.polygon([P(50, 10), P(90, 46), P(79, 46), P(79, 88), P(21, 88), P(21, 46), P(10, 46)], fill=fg)
        rr(d, (41 * k, 58 * k, 59 * k, 88 * k), 2 * k, fill=bg)
    elif kind == 'download':
        d.line((50 * k, 12 * k, 50 * k, 60 * k), fill=fg, width=Lw(8))
        d.line([P(31, 43), P(50, 62), P(69, 43)], fill=fg, width=Lw(8), joint='curve')
        d.line((20 * k, 82 * k, 80 * k, 82 * k), fill=fg, width=Lw(8))
    elif kind == 'image':
        d.rounded_rectangle((10 * k, 18 * k, 90 * k, 82 * k), 8 * k, outline=fg, width=Lw(7))
        d.ellipse((60 * k, 29 * k, 74 * k, 43 * k), fill=fg)
        d.polygon([P(18, 78), P(38, 48), P(56, 70), P(66, 58), P(84, 78)], fill=fg)
    elif kind == 'video':
        d.rounded_rectangle((10 * k, 20 * k, 90 * k, 80 * k), 8 * k, outline=fg, width=Lw(7))
        d.polygon([P(42, 35), P(67, 50), P(42, 65)], fill=fg)
    elif kind == 'trash':
        rr(d, (22 * k, 30 * k, 78 * k, 88 * k), 8 * k, fill=fg)
        rr(d, (14 * k, 18 * k, 86 * k, 28 * k), 5 * k, fill=fg)
        d.rounded_rectangle((38 * k, 9 * k, 62 * k, 22 * k), 4 * k, outline=fg, width=Lw(6))
        for x in (36, 50, 64):
            d.line((x * k, 42 * k, x * k, 78 * k), fill=bg, width=Lw(6))
    elif kind == 'drive':
        rr(d, (10 * k, 30 * k, 90 * k, 68 * k), 8 * k, fill=fg)
        d.ellipse((68 * k, 43 * k, 80 * k, 55 * k), fill=bg)
    elif kind == 'usb':
        rr(d, (32 * k, 10 * k, 68 * k, 42 * k), 4 * k, fill=fg)
        rr(d, (20 * k, 44 * k, 80 * k, 90 * k), 8 * k, fill=fg)
        rr(d, (38 * k, 56 * k, 62 * k, 64 * k), 2 * k, fill=bg)
        d.ellipse((44 * k, 72 * k, 56 * k, 84 * k), fill=bg)
    elif kind == 'screen':
        d.rounded_rectangle((10 * k, 16 * k, 90 * k, 68 * k), 8 * k, outline=fg, width=Lw(7))
        d.line((50 * k, 68 * k, 50 * k, 82 * k), fill=fg, width=Lw(7))
        d.line((32 * k, 84 * k, 68 * k, 84 * k), fill=fg, width=Lw(7))
    elif kind == 'volume':
        d.polygon([P(12, 40), P(31, 40), P(52, 22), P(52, 78), P(31, 60), P(12, 60)], fill=fg)
        for rad in (18, 32):
            d.arc((52 * k - rad * k, 50 * k - rad * k, 52 * k + rad * k, 50 * k + rad * k),
                  -50, 50, fill=fg, width=Lw(7))
    elif kind == 'battery':
        d.rounded_rectangle((10 * k, 32 * k, 82 * k, 68 * k), 7 * k, outline=fg, width=Lw(6))
        rr(d, (84 * k, 42 * k, 92 * k, 58 * k), 3 * k, fill=fg)
        rr(d, (21 * k, 42 * k, 60 * k, 58 * k), 3 * k, fill=fg)
    elif kind == 'sun':
        d.ellipse((32 * k, 32 * k, 68 * k, 68 * k), fill=fg)
        for i in range(8):
            a = i * math.pi / 4
            d.line((50 * k + 39 * k * math.cos(a), 50 * k + 39 * k * math.sin(a),
                    50 * k + 48 * k * math.cos(a), 50 * k + 48 * k * math.sin(a)), fill=fg, width=Lw(7))
    elif kind == 'bolt':
        d.polygon([P(58, 6), P(20, 56), P(46, 56), P(40, 94), P(80, 42), P(54, 42)], fill=fg)
    elif kind == 'search':
        d.ellipse((14 * k, 14 * k, 62 * k, 62 * k), outline=fg, width=Lw(9))
        d.line((56 * k, 56 * k, 86 * k, 86 * k), fill=fg, width=Lw(11))
    elif kind == 'chevron':
        d.line([P(38, 20), P(64, 50), P(38, 80)], fill=fg, width=Lw(10), joint='curve')
    elif kind == 'back':
        d.line([P(56, 14), P(22, 50), P(56, 86)], fill=fg, width=Lw(11), joint='curve')
    elif kind == 'fwd':
        d.line([P(44, 14), P(78, 50), P(44, 86)], fill=fg, width=Lw(11), joint='curve')
    elif kind == 'power':
        d.arc((18 * k, 20 * k, 82 * k, 84 * k), -55, 235, fill=fg, width=Lw(9))
        d.line((50 * k, 10 * k, 50 * k, 48 * k), fill=fg, width=Lw(9))
    elif kind == 'lock':
        rr(d, (22 * k, 44 * k, 78 * k, 88 * k), 8 * k, fill=fg)
        d.arc((30 * k, 12 * k, 70 * k, 62 * k), 180, 360, fill=fg, width=Lw(8))
        d.ellipse((44 * k, 58 * k, 56 * k, 70 * k), fill=bg)
    elif kind == 'close':
        d.line((22 * k, 22 * k, 78 * k, 78 * k), fill=fg, width=Lw(10))
        d.line((78 * k, 22 * k, 22 * k, 78 * k), fill=fg, width=Lw(10))
    elif kind == 'bell':
        rr(d, (26 * k, 24 * k, 74 * k, 72 * k), 22 * k, fill=fg)
        d.polygon([P(16, 66), P(84, 66), P(88, 78), P(12, 78)], fill=fg)
        d.ellipse((42 * k, 78 * k, 58 * k, 92 * k), fill=fg)
        d.ellipse((45 * k, 8 * k, 55 * k, 18 * k), fill=fg)
    elif kind == 'check':
        d.line([P(16, 52), P(40, 76), P(84, 24)], fill=fg, width=Lw(11), joint='curve')
    elif kind == 'grid':
        for x in (14, 54):
            for y in (14, 54):
                rr(d, (x * k, y * k, (x + 32) * k, (y + 32) * k), 5 * k, fill=fg)
    elif kind == 'list':
        for y in (22, 50, 78):
            d.ellipse((12 * k, (y - 7) * k, 26 * k, (y + 7) * k), fill=fg)
            d.line((36 * k, y * k, 88 * k, y * k), fill=fg, width=Lw(8))
    elif kind == 'plus':
        d.line((50 * k, 18 * k, 50 * k, 82 * k), fill=fg, width=Lw(10))
        d.line((18 * k, 50 * k, 82 * k, 50 * k), fill=fg, width=Lw(10))
    elif kind == 'minus':
        d.line((18 * k, 50 * k, 82 * k, 50 * k), fill=fg, width=Lw(10))
    elif kind == 'ethernet':
        rr(d, (36 * k, 8 * k, 64 * k, 32 * k), 4 * k, fill=fg)
        rr(d, (8 * k, 64 * k, 34 * k, 90 * k), 4 * k, fill=fg)
        rr(d, (66 * k, 64 * k, 92 * k, 90 * k), 4 * k, fill=fg)
        d.line((50 * k, 32 * k, 50 * k, 50 * k), fill=fg, width=Lw(6))
        d.line([P(21, 64), P(21, 50), P(79, 50), P(79, 64)], fill=fg, width=Lw(6), joint='curve')
    elif kind == 'plane':
        d.polygon([P(50, 6), P(58, 36), P(94, 56), P(94, 66), P(58, 56), P(56, 80), P(70, 90),
                   P(70, 96), P(50, 90), P(30, 96), P(30, 90), P(44, 80), P(42, 56), P(6, 66),
                   P(6, 56), P(42, 36)], fill=fg)
    elif kind == 'user':
        d.ellipse((34 * k, 12 * k, 66 * k, 44 * k), fill=fg)
        d.pieslice((16 * k, 52 * k, 84 * k, 120 * k), 180, 360, fill=fg)
    elif kind == 'globe_white':
        glyph(d, S, 'globe', fg, bg)
    elif kind == 'bag':
        # bolsa de la tienda: asa y cuerpo
        d.arc((31 * k, 8 * k, 69 * k, 48 * k), 180, 360, fill=fg, width=Lw(7))
        d.rounded_rectangle((14 * k, 30 * k, 86 * k, 90 * k), 9 * k, fill=fg)
        d.ellipse((37 * k, 50 * k, 47 * k, 60 * k), fill=bg)
        d.ellipse((53 * k, 50 * k, 63 * k, 60 * k), fill=bg)
        d.arc((37 * k, 50 * k, 63 * k, 72 * k), 0, 180, fill=bg, width=Lw(5))
    elif kind == 'gamepad':
        d.rounded_rectangle((8 * k, 32 * k, 92 * k, 76 * k), 18 * k, fill=fg)
        d.line((22 * k, 54 * k, 42 * k, 54 * k), fill=bg, width=Lw(8))
        d.line((32 * k, 44 * k, 32 * k, 64 * k), fill=bg, width=Lw(8))
        d.ellipse((62 * k, 45 * k, 75 * k, 58 * k), fill=bg)
        d.ellipse((76 * k, 51 * k, 89 * k, 64 * k), fill=bg)
    elif kind == 'chat':
        # burbuja de conversacion del asistente, con destello
        rr(d, (12 * k, 16 * k, 88 * k, 68 * k), 14 * k, fill=fg)
        d.polygon([P(28, 66), P(48, 66), P(30, 86)], fill=fg)
        for cx in (32, 50, 68):
            d.ellipse(((cx - 6) * k, 36 * k, (cx + 6) * k, 48 * k), fill=bg)
        d.polygon([P(80, 8), P(84, 18), P(94, 22), P(84, 26), P(80, 36), P(76, 26),
                   P(66, 22), P(76, 18)], fill=fg)
    elif kind == 'phone':
        # telefono movil
        d.rounded_rectangle((29 * k, 8 * k, 71 * k, 92 * k), 9 * k, outline=fg, width=Lw(7))
        d.line((42 * k, 20 * k, 58 * k, 20 * k), fill=fg, width=Lw(5))
        d.ellipse((45 * k, 77 * k, 55 * k, 85 * k), fill=fg)


def icon(im, kind, cx, cy, size, color=INK, bg=None):
    t = Image.new('RGBA', (size * 4, size * 4), (0, 0, 0, 0))
    glyph(ImageDraw.Draw(t), size * 4, kind, color, bg)
    t = t.resize((size, size), Image.LANCZOS)
    im.alpha_composite(t, (int(cx - size / 2), int(cy - size / 2)))


def check_peng():
    pass


# ------------------------------------------------------------ piezas de UI
def base(with_conky=True, with_bar=True):
    im = BASE.copy()
    if with_bar:
        im.paste(REF.crop((0, 150, 87, 752)), (0, 150))
        im.paste(REF.crop((0, 0, 130, 150)), (0, 0))
    if with_conky:
        conky(im)
    return im


def conky(im):
    panel(im, (1025, 20, 1368, 228), 20, (17, 37, 40, 226), outline=(70, 112, 114, 110), shadow=14)
    rows = [('CPU', 12, (56, 170, 248)), ('RAM', 35, (52, 214, 214)), ('SWAP', 1, (150, 205, 60)),
            ('DISK', 72, (255, 160, 30)), ('TEMP', 45, (232, 52, 52))]
    d = ImageDraw.Draw(im)
    for i, (name, val, col) in enumerate(rows):
        y = 58 + i * 38
        T(im, (1050, y), name, 17, INK, anchor='lm')
        rr(d, (1118, y - 4, 1280, y + 4), 4, fill=TRACK)
        if val > 0:
            rr(d, (1118, y - 4, 1118 + max(8, int(162 * val / 100)), y + 4), 4, fill=col)
        T(im, (1346, y), f'{val}%' if name != 'TEMP' else f'{val}°C', 17, INK, anchor='rm')


def pill_button(im, box, text, fill=CARD2, outline=None, fg=INK, size=13.5, bold=False):
    rr(ImageDraw.Draw(im), box, (box[3] - box[1]) // 2, fill=fill, outline=outline, width=2 if outline else 0)
    T(im, ((box[0] + box[2]) // 2, (box[1] + box[3]) // 2 - 1), text, size, fg, anchor='mm', bold=bold)


def draw_folder(im, cx, top, w, h, col, label):
    hi = tuple(min(255, c + 34) for c in col)
    d = ImageDraw.Draw(im)
    x = cx - w // 2
    rr(d, (x, top, x + int(w * .46), top + int(h * .30)), 8, fill=col)
    rr(d, (x, top + int(h * .16), x + w, top + h), 12, fill=col)
    d.rectangle((x + 2, top + int(h * .16) + 12, x + w - 2, top + int(h * .17) + 22), fill=hi)
    d.rectangle((x + 2, top + int(h * .16) + 12, x + w - 2, top + int(h * .16) + 14), fill=hi)
    T(im, (cx, top + h + 22), label, 15, INK, anchor='mm')


def draw_page(im, cx, top, w, h, label, body=(240, 244, 244), edge=None, lines=(150, 166, 170),
              header=None, pdf=False, dark=False):
    d = ImageDraw.Draw(im)
    x = cx - w // 2
    f = 16
    pts = [(x, top), (x + w - f, top), (x + w, top + f), (x + w, top + h), (x, top + h)]
    d.polygon(pts, fill=body)
    d.polygon([(x + w - f, top), (x + w - f, top + f), (x + w, top + f)], fill=tuple(max(0, c - 34) for c in body))
    if header:
        rr(d, (x + 12, top + 12, x + w - 12, top + 26), 4, fill=header)
    if pdf:
        for i, y in enumerate((top + 44, top + 56, top + 68)):
            d.line((x + 14, y, x + w - (14 if i < 2 else 30), y), fill=(255, 232, 230), width=5)
        T(im, (cx, top + h - 14), 'PDF', 14, (255, 240, 238), anchor='mm', bold=True)
    elif dark:
        d.rectangle((x + 1, top + 1, x + w - 1, top + h - 1), outline=(74, 112, 116), width=2)
        for i, y in enumerate((top + 16, top + 28, top + 40, top + 52)):
            col = (86, 200, 150) if i != 2 else (120, 150, 154)
            d.line((x + 12, y, x + w - (14 if i % 2 else 28), y), fill=col, width=5)
    else:
        for i, y in enumerate((top + 44, top + 56, top + 68)):
            d.line((x + 14, y, x + w - (14 if i < 2 else 30), y), fill=lines, width=5)
    T(im, (cx, top + h + 22), label, 15, INK, anchor='mm')


def draw_thumb(im, cx, top, w, h, label):
    d = ImageDraw.Draw(im)
    x = cx - w // 2
    rr(d, (x, top, x + w, top + h), 8, fill=(120, 202, 224))
    d.rectangle((x + 2, top + 2, x + w - 2, top + int(h * .55)), fill=(116, 200, 224))
    d.ellipse((x + w - 34, top + 8, x + w - 12, top + 30), fill=(255, 240, 196))
    d.polygon([(x, top + int(h * .62)), (x + int(w * .35), top + int(h * .28)), (x + int(w * .66), top + int(h * .6))], fill=(64, 136, 122))
    d.rectangle((x, top + int(h * .6), x + w, top + int(h * .82)), fill=(52, 150, 176))
    d.rectangle((x, top + int(h * .8), x + w, top + h), fill=(244, 222, 164))
    T(im, (cx, top + h + 22), label, 15, INK, anchor='mm')


# --------------------------------------------------------------- pantalla 1
def screen_menu():
    im = base()
    X0, Y0, X1, Y1 = 148, 222, 604, 734
    panel(im, (X0, Y0, X1, Y1), 18, PANEL, outline=(64, 104, 108, 120), shadow=20)
    d = ImageDraw.Draw(im)
    # buscador
    rr(d, (160, 236, 394, 274), 10, fill=CARD2)
    icon(im, 'search', 178, 255, 16, MUT)
    T(im, (194, 254), 'Buscar', 15, MUT, anchor='lm')
    # lista de apps
    apps = [('folder', AMBER, 'Archivos'), ('gear', SLATE, 'Ajustes'), ('penguin', TEAL_D, 'Centro Tux'),
            ('calc', SKY, 'Calculadora'), ('calendar', CORAL, 'Calendario'), ('camera', VIOLET, 'Cámara'),
            ('capture', GREEN, 'Captura de pantalla'), ('editor', SKY, 'Editor de texto'), ('mic', CORAL, 'Grabadora'),
            ('tasks', GREEN, 'Lista de tareas'), ('pin', GREEN, 'Mapas'), ('note', VIOLET, 'Música'),
            ('globe', TEAL_D, 'Navegador'), ('clock', SLATE, 'Reloj'), ('terminal', DARKB, 'Terminal')]
    y = 286
    for kind, col, name in apps:
        ic = badge(kind, col, INK, 24)
        im.alpha_composite(ic, (168, y))
        T(im, (202, y + 12), name, 15, INK, anchor='lm')
        y += 28
    rr(d, (398, 288, 402, 704), 2, fill=(58, 92, 96))
    rr(d, (398, 288, 402, 430), 2, fill=(96, 150, 152))
    # cabecera y mosaicos
    T(im, (412, 252), 'Inicio', 19, INK, anchor='lm', bold=True)

    def tile(box, col, kind=None, label='', wide=False, sub=None, ic=None, small=False):
        rr(d, box, 10, fill=col)
        x0, y0, x1, y1 = box
        if ic == 'penguin':
            paste_fit(im, PENG, (x0 + 12, y0 + 12, x0 + 12 + (46 if wide else 32), y0 + 12 + (46 if wide else 32)))
        elif kind:
            icon(im, kind, x0 + 12 + (23 if wide else 16), y0 + 12 + (23 if wide else 16), 46 if wide else 32, INK, col)
        if wide:
            T(im, (x0 + 64, (y0 + y1) // 2 - (8 if sub else 0)), label, 19, INK, anchor='lm', bold=True)
            if sub:
                T(im, (x0 + 64, (y0 + y1) // 2 + 12), sub, 12.5, (214, 240, 238), anchor='lm')
        else:
            T(im, (x0 + 12, y1 - 22), label, 12.5 if small else 14, INK, anchor='lm')

    tile((410, 270, 594, 356), (22, 152, 148), 'globe', 'Navegador', True, 'Internet ligero')
    tile((410, 364, 498, 448), AMBER, 'folder', 'Archivos')
    tile((506, 364, 594, 448), (26, 112, 120), 'image', 'Fotos')
    tile((410, 456, 498, 540), (102, 80, 176), 'note', 'Música')
    tile((506, 456, 594, 540), (62, 96, 104), 'gear', 'Ajustes')
    tile((410, 548, 498, 632), DARKB, 'terminal', 'Terminal')
    tile((506, 548, 594, 632), (16, 78, 76), None, 'Centro Tux', ic='penguin', small=True)
    # pie: usuario y encendido
    d.ellipse((416, 660, 452, 696), fill=(30, 120, 122))
    icon(im, 'user', 434, 678, 20, INK)
    T(im, (462, 678), 'tux', 15, INK, anchor='lm')
    icon(im, 'power', 534, 678, 22, INK)
    icon(im, 'lock', 562, 678, 20, INK)
    icon(im, 'gear', 588, 678, 20, INK)
    im.convert('RGB').save('docs/idea-tux-menu.png')


# --------------------------------------------------------------- pantalla 2
def screen_red():
    im = base(with_conky=False)
    X0, Y0, X1, Y1 = 300, 56, 1340, 692
    panel(im, (X0, Y0, X1, Y1), 18, PANEL, outline=(64, 104, 108, 120), shadow=22)
    d = ImageDraw.Draw(im)
    T(im, (366, 86), 'Centro Tux', 22, INK, anchor='lm', bold=True)
    icon(im, 'back', 322, 86, 22, INK)
    icon(im, 'close', 1304, 86, 20, MUT)
    d.line((300, 118, 1340, 118), fill=(48, 80, 84), width=2)
    # barra lateral
    items = [('wifi', 'Red'), ('screen', 'Pantalla'), ('volume', 'Sonido'), ('battery', 'Energía'),
             ('sun', 'Apariencia'), ('bolt', 'Modo ligero')]
    y = 136
    for i, (kind, name) in enumerate(items):
        if i == 0:
            rr(d, (316, y, 542, y + 44), 10, fill=TEAL_D)
        icon(im, kind, 340, y + 22, 20, INK if i == 0 else MUT)
        T(im, (372, y + 22), name, 16, INK if i == 0 else (206, 224, 226), anchor='lm', bold=(i == 0))
        y += 44
    d.line((320, 420, 540, 420), fill=(48, 80, 84), width=2)
    T(im, (340, 440), 'SISTEMA', 12, MUT, anchor='lm')
    for kind, name, yy in (('download', 'Actualizaciones', 462), ('penguin', 'Acerca de Tux', 506)):
        ic = badge(kind, (60, 92, 98) if kind != 'penguin' else TEAL_D, INK, 22)
        im.alpha_composite(ic, (330, yy))
        T(im, (366, yy + 11), name, 15, (206, 224, 226), anchor='lm')
    # cabecera principal
    T(im, (566, 148), 'Red', 26, INK, anchor='lm', bold=True)
    d.line((566, 168, 1318, 168), fill=(48, 80, 84), width=2)
    # tarjeta Wi-Fi
    rr(d, (566, 184, 1318, 236), 12, fill=CARD)
    icon(im, 'wifi', 594, 210, 24, TEAL)
    T(im, (628, 210), 'Wi-Fi', 17, INK, anchor='lm', bold=True)
    T(im, (700, 210), 'Activado', 13.5, TEAL_L, anchor='lm')
    toggle(im, 1250, 197, True)
    T(im, (570, 258), 'Redes disponibles', 13, MUT, anchor='lm')
    # red conectada
    rr(d, (566, 276, 1318, 352), 12, fill=(20, 84, 84), outline=(46, 190, 184), width=2)
    icon(im, 'wifi', 594, 304, 26, INK)
    T(im, (630, 300), 'Casa_Tux', 18, INK, anchor='lm', bold=True)
    T(im, (630, 326), 'Conectado  ·  IP 192.168.1.42  ·  72 Mbps', 13.5, TEAL_L, anchor='lm')
    signal_bars(im, 1112, 294, 4, TEAL)
    icon(im, 'lock', 1160, 303, 16, TEAL_L)
    pill_button(im, (1190, 297, 1310, 331), 'Desconectar', fill=(14, 60, 62), outline=(96, 182, 180), fg=INK)
    # otras redes
    nets = [('Vecino_5G', 3, True), ('Cafetería Central', 2, True), ('Tux_Guest', 1, False)]
    y = 358
    for name, lvl, locked in nets:
        rr(d, (566, y, 1318, y + 48), 12, fill=CARD)
        icon(im, 'wifi', 594, y + 24, 24, (210, 226, 228))
        T(im, (630, y + 23), name, 16, INK, anchor='lm')
        signal_bars(im, 1112, y + 15, lvl, (200, 220, 222))
        if locked:
            icon(im, 'lock', 1160, y + 24, 16, MUT)
        pill_button(im, (1190, y + 8, 1310, y + 40), 'Conectar', fill=TEAL_D, fg=INK)
        y += 56
    # otras conexiones
    T(im, (570, 544), 'Otras conexiones', 13, MUT, anchor='lm')
    rr(d, (566, 562, 934, 620), 12, fill=CARD)
    icon(im, 'ethernet', 594, 591, 22, (210, 226, 228))
    T(im, (628, 591), 'Cable (Ethernet)', 16, INK, anchor='lm')
    T(im, (872, 591), 'Desconectado', 12.5, MUT, anchor='rm')
    toggle(im, 878, 578, False, 46, 24)
    rr(d, (952, 562, 1318, 620), 12, fill=CARD)
    icon(im, 'plane', 980, 591, 22, (210, 226, 228))
    T(im, (1014, 591), 'Modo avión', 16, INK, anchor='lm')
    T(im, (1250, 591), 'Apagado', 12.5, MUT, anchor='rm')
    toggle(im, 1262, 578, False, 46, 24)
    T(im, (570, 646), 'Wi-Fi gestionado por ConnMan  ·  sin Bluetooth ni servicios que no uses', 12.5, MUT, anchor='lm')
    im.convert('RGB').save('docs/idea-tux-red.png')


# --------------------------------------------------------------- pantalla 3
def screen_notif():
    im = base(with_conky=False)
    X0, Y0, X1, Y1 = 946, 24, 1430, 738
    panel(im, (X0, Y0, X1, Y1), 18, PANEL, outline=(64, 104, 108, 120), shadow=22)
    d = ImageDraw.Draw(im)
    for i, yy in enumerate((58, 67, 76)):
        d.line((978, yy, (994 if i else 1002), yy), fill=MUT, width=3)
    icon(im, 'close', 1346, 66, 18, MUT)
    T(im, (1168, 136), '15:57', 70, INK, anchor='mm')
    T(im, (1168, 194), 'lunes, 21 de diciembre', 19, TEAL, anchor='mm')
    # no molestar
    rr(d, (972, 222, 1360, 264), 12, fill=(28, 58, 62))
    icon(im, 'bell', 998, 243, 18, TEAL_L)
    T(im, (1022, 243), 'No molestar', 16, INK, anchor='lm')
    T(im, (1276, 243), 'Desactivado', 12.5, MUT, anchor='rm')
    toggle(im, 1296, 231, False, 48, 24)
    # notificaciones
    notifs = [('penguin', TEAL_D, 'Tux Linux', 'Bienvenido a Tux Linux 1.0 · Pulsa para más'),
              ('battery', AMBER, 'Batería al 20 %', 'Conecta el cargador para seguir sin cortes.'),
              ('download', GREEN, 'Actualizaciones', 'El sistema está al día.'),
              ('camera', CORAL, 'Captura guardada', 'Captura_2026-12-21.png'),
              ('wifi', TEAL_D, 'Red', 'Conectado a Casa_Tux')]
    y = 280
    for kind, col, title, body in notifs:
        rr(d, (972, y, 1360, y + 66), 12, fill=CARD)
        ic = badge(kind, col, INK, 42)
        im.alpha_composite(ic, (986, y + 12))
        T(im, (1042, y + 22), title, 16, INK, anchor='lm', bold=True)
        T(im, (1042, y + 44), body, 13, MUT, anchor='lm')
        icon(im, 'close', 1338, y + 24, 12, MUT)
        y += 76
    rr(d, (972, 664, 1360, 706), 12, fill=TEAL_D)
    T(im, (1166, 684), 'Borrar todas', 16, INK, anchor='mm', bold=True)
    im.convert('RGB').save('docs/idea-tux-notificaciones.png')


# --------------------------------------------------------------- pantalla 4
def screen_archivos():
    im = base()
    X0, Y0, X1, Y1 = 130, 56, 1228, 712
    panel(im, (X0, Y0, X1, Y1), 18, PANEL, outline=(64, 104, 108, 120), shadow=22)
    d = ImageDraw.Draw(im)
    # barra de titulo
    paste_fit(im, PENG, (152, 72, 184, 110))
    T(im, (194, 90), 'Archivos', 21, INK, anchor='lm', bold=True)
    d.line((1120, 90, 1136, 90), fill=MUT, width=2)
    d.rectangle((1160, 82, 1176, 98), outline=MUT, width=2)
    icon(im, 'close', 1204, 90, 14, MUT)
    # barra de herramientas
    icon(im, 'back', 160, 132, 20, INK)
    icon(im, 'fwd', 194, 132, 20, (100, 130, 134))
    rr(d, (224, 114, 610, 150), 10, fill=CARD2)
    ic = badge('folder', AMBER, INK, 18, .22)
    im.alpha_composite(ic, (238, 123))
    T(im, (266, 131), 'Inicio  /  Documentos  /  Proyectos', 15, INK, anchor='lm')
    rr(d, (872, 114, 1150, 150), 10, fill=CARD2)
    icon(im, 'search', 896, 132, 16, MUT)
    T(im, (914, 131), 'Buscar en Archivos', 14.5, MUT, anchor='lm')
    rr(d, (1166, 118, 1198, 146), 7, fill=TEAL_D)
    icon(im, 'grid', 1182, 132, 18, INK)
    icon(im, 'list', 1212, 132, 18, MUT)
    T(im, (1208, 132), '', 10, MUT)
    d.line((X0, 164, X1, 164), fill=(48, 80, 84), width=2)
    # barra lateral
    side = [('home', 'Inicio', True), ('doc', 'Documentos', False), ('download', 'Descargas', False),
            ('image', 'Imágenes', False), ('note', 'Música', False), ('video', 'Vídeos', False),
            ('trash', 'Papelera', False)]
    y = 180
    for kind, name, sel in side:
        if sel:
            rr(d, (144, y, 342, y + 40), 10, fill=TEAL_D)
        icon(im, kind, 166, y + 20, 19, INK if sel else MUT)
        T(im, (192, y + 19), name, 15.5, INK if sel else (206, 224, 226), anchor='lm', bold=sel)
        y += 40
    d.line((148, 470, 340, 470), fill=(48, 80, 84), width=2)
    T(im, (166, 490), 'Dispositivos', 13, MUT, anchor='lm')
    for kind, name, yy in (('drive', 'Disco Tux', 512), ('usb', 'USB 16 GB', 552)):
        icon(im, kind, 166, yy + 20, 19, MUT)
        T(im, (192, yy + 19), name, 15.5, (206, 224, 226), anchor='lm')
    d.line((356, 164, 356, 640), fill=(48, 80, 84), width=2)
    # contenido
    T(im, (382, 194), 'Proyectos', 18, INK, anchor='lm', bold=True)
    T(im, (1204, 195), '4 carpetas  ·  4 archivos', 13, MUT, anchor='rm')
    cols = [470, 686, 902, 1118]
    Yf = 240
    for cx, (name, col) in zip(cols, [('Universidad', (242, 190, 60)), ('Trabajo', (46, 170, 166)),
                                      ('Recetas', (118, 186, 84)), ('Música', (242, 140, 48))]):
        draw_folder(im, cx, Yf, 96, 74, col, name)
    Yc = 408
    draw_page(im, cols[0], Yc, 74, 88, 'Presupuesto.ods', body=(240, 244, 244), header=(70, 168, 104))
    dr = ImageDraw.Draw(im)
    for r in range(2):
        for c in range(3):
            dr.rectangle((cols[0] - 26 + c * 18, Yc + 34 + r * 16, cols[0] - 14 + c * 18, Yc + 44 + r * 16), fill=(190, 226, 200))
    draw_thumb(im, cols[1], Yc, 96, 74, 'Playa.png')
    draw_page(im, cols[2], Yc, 74, 88, 'Carta.pdf', body=(224, 82, 82), pdf=True)
    draw_page(im, cols[3], Yc, 74, 88, 'notas.txt', body=(32, 50, 54), dark=True)
    # barra de estado
    d.line((X0, 640, X1, 640), fill=(48, 80, 84), width=2)
    T(im, (382, 676), '8 elementos  ·  45,2 GB libres', 13.5, MUT, anchor='lm')
    icon(im, 'minus', 1072, 676, 14, MUT)
    rr(d, (1092, 673, 1164, 679), 3, fill=TRACK)
    rr(d, (1092, 673, 1134, 679), 3, fill=TEAL)
    d.ellipse((1128, 668, 1140, 680), fill=INK)
    icon(im, 'plus', 1184, 676, 14, MUT)
    im.convert('RGB').save('docs/idea-tux-archivos.png')


if __name__ == '__main__':
    screen_menu()
    screen_red()
    screen_notif()
    screen_archivos()
    print('ok')
