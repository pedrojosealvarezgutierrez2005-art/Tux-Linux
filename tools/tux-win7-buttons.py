#!/usr/bin/env python3
"""Genera los botones de ventana estilo Windows 7 (Aero) para el tema IceWM Tux.

Cada XPM lleva dos imagenes apiladas (21 px cada una): arriba el estado normal
y abajo el pulsado. El fondo es transparente (None) para que se vea la barra
de titulo en las esquinas redondeadas.

Uso: python3 tools/tux-win7-buttons.py [directorio_del_tema]
Salida: closeA/I, minimizeA/I, maximizeA/I, restoreA/I (.xpm)
"""
import os
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    ROOT, "tux", "overlay", "usr", "share", "icewm", "themes", "Tux")

H = 21           # alto de la barra de titulo
SS = 6           # supermuestreo para suavizar bordes y glifos

# Paletas (activo / inactivo) para cada tipo de boton
PAL = {
    "close": {
        True: dict(top=(250, 190, 180), mid=(226, 78, 62), bot=(166, 30, 20),
                   edge=(112, 18, 12), hi=(255, 226, 222), glyph=(255, 255, 255)),
        False: dict(top=(214, 176, 170), mid=(176, 118, 110), bot=(128, 82, 76),
                    edge=(92, 58, 54), hi=(236, 214, 210), glyph=(238, 228, 226)),
    },
    "min": {
        True: dict(top=(206, 220, 234), mid=(120, 143, 168), bot=(74, 96, 120),
                   edge=(44, 58, 76), hi=(244, 250, 255), glyph=(255, 255, 255)),
        False: dict(top=(178, 190, 202), mid=(122, 136, 152), bot=(84, 98, 114),
                    edge=(62, 74, 88), hi=(214, 224, 232), glyph=(232, 238, 244)),
    },
}


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def gradient(y, h, p):
    """Devuelve (color, es_brillo) para la fila y."""
    t = y / float(h - 1)
    if t < 0.10:
        return lerp(p["hi"], p["top"], t / 0.10), True
    if t < 0.45:
        return lerp(p["top"], p["mid"], (t - 0.10) / 0.35), True
    return lerp(p["mid"], p["bot"], (t - 0.45) / 0.55), False


def inside(x, y, w, h, r=2.0):
    """Mascara de rectangulo redondeado (coordenadas enteras)."""
    if x < 0 or y < 0 or x >= w or y >= h:
        return False
    cx = min(max(x, r - 0.5), w - 1 - (r - 0.5))
    cy = min(max(y, r - 0.5), h - 1 - (r - 0.5))
    return (x - cx) ** 2 + (y - cy) ** 2 <= (r + 0.1) ** 2


def paint_button(w, kind, active):
    """Dibuja un boton (w x 21) con supermuestreo. Devuelve RGBA."""
    h = H
    pal = PAL["min" if kind != "close" else "close"][active]
    # 1) fondo con degradado dentro de la mascara
    big = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    px = big.load()
    for y in range(h):
        col, _ = gradient(y, h, pal)
        for x in range(w):
            if inside(x, y, w, h):
                px_c = (*col, 255)
                for dy in range(SS):
                    for dx in range(SS):
                        px[x * SS + dx, y * SS + dy] = px_c
    # 2) borde exterior (1 px) y linea de brillo superior
    for y in range(h):
        for x in range(w):
            if not inside(x, y, w, h):
                continue
            borde = (not inside(x - 1, y, w, h) or not inside(x + 1, y, w, h)
                     or not inside(x, y - 1, w, h) or not inside(x, y + 1, w, h))
            if borde:
                col = pal["edge"]
            elif y <= 2:
                col, _ = gradient(y, h, pal)
                col = lerp(col, pal["hi"], 0.35)
            else:
                continue
            for dy in range(SS):
                for dx in range(SS):
                    px[x * SS + dx, y * SS + dy] = (*col, 255)

    # 3) glifo (se dibuja con transparencia y luego se compone)
    g = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    k = SS
    white = pal["glyph"] + (255,)
    shadow = (0, 0, 0, 90)

    def rect(x0, y0, x1, y1, fill):
        d.rectangle([x0 * k, y0 * k, x1 * k, y1 * k], fill=fill)

    def line(x0, y0, x1, y1, width, fill):
        d.line([x0 * k, y0 * k, x1 * k, y1 * k], fill=fill, width=width * k)

    def glyph(dx=0, dy=0, fill=white):
        cx = w / 2.0 + dx
        cy = h / 2.0 + dy
        if kind == "close":
            # X de 9x9
            for t in (0, 1):
                line(cx - 4 + t, cy - 4, cx + 4 + t, cy + 4, 2, fill)
                line(cx + 4 - t, cy - 4, cx - 4 - t, cy + 4, 2, fill)
        elif kind == "min":
            rect(cx - 4.5, cy + 3.0, cx + 4.5, cy + 5.0, fill)
        elif kind == "max":
            # marco 10x8 con la barra superior mas gruesa
            rect(cx - 5.0, cy - 4.5, cx + 5.0, cy - 3.0, fill)
            line(cx - 4.5, cy - 4.0, cx - 4.5, cy + 4.0, 1, fill)
            line(cx + 4.5, cy - 4.0, cx + 4.5, cy + 4.0, 1, fill)
            line(cx - 4.5, cy + 4.0, cx + 4.5, cy + 4.0, 1, fill)
        elif kind == "restore":
            # dos ventanas superpuestas
            rect(cx - 2.0, cy - 4.5, cx + 5.0, cy - 3.2, fill)
            line(cx + 4.5, cy - 3.8, cx + 4.5, cy + 2.6, 1, fill)
            line(cx - 1.0, cy - 3.8, cx + 4.5, cy - 3.8, 1, fill)
            rect(cx - 5.0, cy - 1.8, cx + 2.0, cy - 0.5, fill)
            line(cx - 4.5, cy - 1.2, cx - 4.5, cy + 4.4, 1, fill)
            line(cx + 1.5, cy - 1.2, cx + 1.5, cy + 4.4, 1, fill)
            line(cx - 4.5, cy + 4.0, cx + 1.5, cy + 4.0, 1, fill)

    if kind == "close":
        glyph(0, 0, shadow)
        glyph(0, 0)
    else:
        glyph(0, 1, shadow)
        glyph(0, 0)

    big.alpha_composite(g)
    small = big.resize((w, h), Image.LANCZOS)
    # fondo opaco con el mismo cristal de la barra de titulo (las esquinas
    # redondeadas del boton se funden con la barra; IceWM no necesita None)
    base = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    bp = base.load()
    for y in range(h):
        col = title_color(y, active)
        for x in range(w):
            bp[x, y] = (*col, 255)
    base.alpha_composite(small)
    return base


def to_xpm(name, images):
    """images: lista de imagenes RGBA del mismo tamano (se apilan)."""
    w = images[0].width
    h = sum(im.height for im in images)
    full = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    y = 0
    for im in images:
        full.paste(im, (0, y))
        y += im.height
    # imagen RGB opaca, cuantizada a <= 56 colores (claves de 1 caracter)
    rgb = Image.new("RGB", (w, h), (0, 0, 0))
    rp, fp = rgb.load(), full.load()
    for yy in range(h):
        for xx in range(w):
            r, g, b, a = fp[xx, yy]
            rp[xx, yy] = (r, g, b)
    q = rgb.quantize(colors=56, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    qp = q.load()
    pal = q.getpalette()
    chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    colors = []
    index = {}
    rows = []
    for yy in range(h):
        row = []
        for xx in range(w):
            ci = qp[xx, yy]
            key = tuple(pal[ci * 3:ci * 3 + 3])
            if key not in index:
                if len(colors) >= len(chars):
                    key = min(colors, key=lambda c: sum((c[i] - key[i]) ** 2 for i in range(3)))
                else:
                    colors.append(key)
                index[key] = chars[len(index)]
            row.append(index[key])
        rows.append("".join(row))
    out = ["/* XPM */", "static char *%s0[] = {" % name,
           "/* width height num_colors chars_per_pixel */",
           "\"  %d  %d  %d  1\"," % (w, h, len(colors)),
           "/* colors */"]
    for i, c in enumerate(colors):
        out.append("\"%s c #%02x%02x%02x\"," % (chars[i], *c))
    out.append("/* pixels */")
    for row in rows:
        out.append("\"" + row + "\",")
    out[-1] = out[-1].rstrip(",")
    out.append("};")
    return "\n".join(out) + "\n"


TITLE_ACT = [(53, 195, 187), (38, 178, 170), (26, 153, 149), (18, 134, 131),
             (14, 118, 115), (12, 106, 103)]
TITLE_INA = [(49, 95, 100), (41, 83, 88), (35, 72, 77), (29, 60, 64),
             (25, 52, 56), (21, 45, 49)]


def title_color(y, active, height=H):
    """Degradado vertical del cristal de la barra de titulo."""
    stops = TITLE_ACT if active else TITLE_INA
    t = y / float(height - 1) * (len(stops) - 1)
    i = min(int(t), len(stops) - 2)
    f = t - i
    return tuple(int(round(stops[i][c] + (stops[i + 1][c] - stops[i][c]) * f)) for c in range(3))


def write_plain_xpm(path, name, w, rows_rgb):
    """XPM sencillo (sin transparencia) a partir de filas de tuplas RGB."""
    h = len(rows_rgb)
    out = ["/* XPM */", "static char *%s[] = {" % name,
           "/* width height num_colors chars_per_pixel */",
           "\"  %d  %d  %d  1\"," % (w, h, h),
           "/* colors */"]
    cmap = {}
    for y, row in enumerate(rows_rgb):
        cmap[row[0]] = chr(ord("a") + y)
    for y, row in enumerate(rows_rgb):
        out.append("\"%s c #%02x%02x%02x\"," % (cmap[row[0]], *row[0]))
    out.append("/* pixels */")
    for y, row in enumerate(rows_rgb):
        out.append("\"" + cmap[row[0]] * w + "\",")
    out[-1] = out[-1].rstrip(",")
    out.append("};")
    with open(path, "w", encoding="ascii") as fh:
        fh.write("\n".join(out) + "\n")


def make_titlebars(dest):
    """Barra de titulo con degradado limpio (estilo cristal de Windows 7)."""
    parts = [("titleAT", 1), ("titleIT", 1), ("titleAB", 4), ("titleIB", 4),
             ("titleAL", 2), ("titleIL", 2), ("titleAR", 3), ("titleIR", 3),
             ("titleAM", 5), ("titleIM", 5), ("titleAP", 5), ("titleIP", 5),
             ("titleAS", 5), ("titleIS", 5)]
    for fname, w in parts:
        active = fname[5] == "A"
        rows = [[title_color(y, active)] * w for y in range(H)]
        write_plain_xpm(os.path.join(dest, fname + ".xpm"), fname + "0", w, rows)


def main():
    os.makedirs(DEST, exist_ok=True)
    make_titlebars(DEST)
    specs = [
        ("close", "close", 28),
        ("minimize", "min", 20),
        ("maximize", "max", 20),
        ("restore", "restore", 20),
    ]
    for fname, kind, w in specs:
        for suffix, active in (("A", True), ("I", False)):
            normal = paint_button(w, kind, active)
            # las dos mitades (normal y pulsado) van iguales: el fondo tiene
            # que casar con el cristal de la barra de titulo
            data = to_xpm(fname + suffix, [normal, normal])
            with open(os.path.join(DEST, fname + suffix + ".xpm"), "w", encoding="ascii") as fh:
                fh.write(data)
    # vista previa ampliada para revisar el diseno
    prev = Image.new("RGBA", (4 * (28 + 20 * 3 + 40), 21 + 20), (24, 96, 94, 255))
    x = 10
    for fname, kind, w in specs:
        im = paint_button(w, kind, True)
        prev.alpha_composite(im, (x, 10))
        x += w + 6
    x += 10
    for fname, kind, w in specs:
        im = paint_button(w, kind, False)
        prev.alpha_composite(im, (x, 10))
        x += w + 6
    prev.resize((prev.width * 3, prev.height * 3), Image.NEAREST).save("/tmp/tux-win7-buttons.png")
    print("Botones Win7 escritos en", DEST)


if __name__ == "__main__":
    main()
