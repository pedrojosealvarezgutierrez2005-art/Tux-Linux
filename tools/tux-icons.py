#!/usr/bin/env python3
"""Genera el tema de iconos TuxIcons para Tux Linux 1.0.

Dibuja iconos planos (un color por categoria) con los glifos de
tools/tux-mockups.py y los escribe en la raiz del sistema que se indique.

Uso: python3 tools/tux-icons.py [raiz_del_sistema]
Por defecto: tux/overlay (se copia luego a la raiz viva).
Salida: <raiz>/usr/share/icons/TuxIcons/<tamano>x<tamano>/<categoria>/*.png
"""
import importlib.util
import math
import os
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

spec = importlib.util.spec_from_file_location("tuxm", os.path.join(ROOT, "tools", "tux-mockups.py"))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

AMBER, TEAL_D, SLATE, SKY, CORAL, VIOLET, GREEN, DARKB = (
    M.AMBER, M.TEAL_D, M.SLATE, M.SKY, M.CORAL, M.VIOLET, M.GREEN, M.DARKB)
INK = (255, 255, 255)

# icono: (glifo, color de fondo)  -- None = pingüino Tux
ICONS = {
    # Aplicaciones Tux
    "tux": None, "tux-menu": None, "tux-centro": None, "tux-bienvenida": None,
    "tux-acerca": None, "tux-logo": None, "tux-panel": None,
    "tux-archivos": ("folder", AMBER),
    "tux-tienda": ("bag", VIOLET),
    "tux-asistente": ("chat", SKY),
    "tux-enlace": ("phone", VIOLET),
    "tux-juegos": ("gamepad", GREEN),
    "tux-multimedia": ("video", VIOLET),
    "tux-papelera": ("trash", CORAL),
    "tux-navegador": ("globe", TEAL_D),
    "tux-terminal": ("terminal", DARKB),
    "tux-editor": ("editor", SKY),
    "tux-calculadora": ("calc", SKY),
    "tux-compresor": ("doc", VIOLET),
    "tux-ajustes": ("gear", SLATE),
    "tux-notificaciones": ("bell", AMBER),
    "tux-red": ("wifi", TEAL_D),
    "tux-volumen": ("volume", TEAL_D),
    "tux-energia": ("battery", GREEN),
    "tux-pantalla": ("screen", SKY),
    "tux-apariencia": ("sun", AMBER),
    "tux-ligero": ("bolt", AMBER),
    "tux-actualizaciones": ("download", GREEN),
    "tux-captura": ("capture", GREEN),
    "tux-salir": ("power", CORAL),
    "tux-apagar": ("power", CORAL),
    "tux-bloquear": ("lock", SLATE),
    "tux-buscar": ("search", TEAL_D),
    "tux-usuario": ("user", TEAL_D),
    "tux-ayuda": ("globe", TEAL_D),
    "tux-check": ("check", GREEN),
    "tux-cerrar": ("close", CORAL),
    # Nombres estandar que usan las aplicaciones
    "system-file-manager": ("folder", AMBER),
    "web-browser": ("globe", TEAL_D),
    "netsurf": ("globe", TEAL_D),
    "netsurf-gtk": ("globe", TEAL_D),
    "utilities-terminal": ("terminal", DARKB),
    "lxterminal": ("terminal", DARKB),
    "accessories-text-editor": ("editor", SKY),
    "text-editor": ("editor", SKY),
    "mousepad": ("editor", SKY),
    "org.xfce.mousepad": ("editor", SKY),
    "galculator": ("calc", SKY),
    "system-software-install": ("bag", VIOLET),
    "system-software-store": ("bag", VIOLET),
    "org.gnome.Software": ("bag", VIOLET),
    "accessories-calculator": ("calc", SKY),
    "phone": ("phone", VIOLET),
    "kdeconnect": ("phone", VIOLET),
    "xarchiver": ("doc", VIOLET),
    "preferences-system": ("gear", SLATE),
    "preferences-desktop": ("gear", SLATE),
    "jgmenu": None, "conky": None, "tint2": None, "dunst": ("bell", AMBER),
    "network-wireless": ("wifi", TEAL_D),
    "multimedia-volume-control": ("volume", TEAL_D),
    "video-display": ("screen", SKY),
    "preferences-desktop-theme": ("sun", AMBER),
    "help-browser": ("globe", TEAL_D),
    "system-shutdown": ("power", CORAL),
    "system-run": ("gear", SLATE),
    "dialog-information": ("bell", TEAL_D),
    "dialog-warning": ("bell", AMBER),
    "applications-system": ("gear", SLATE),
    "package-x-generic": ("doc", VIOLET),
    "image-x-generic": ("image", TEAL_D),
    "audio-x-generic": ("note", VIOLET),
    "video-x-generic": ("video", VIOLET),
    "text-x-generic": ("editor", SKY),
    "application-pdf": ("doc", CORAL),
    "folder-txt": ("folder", AMBER),
    # Lugares
    "user-home": ("home", TEAL_D),
    "folder": ("folder", AMBER),
    "folder-open": ("folder", AMBER),
    "inode-directory": ("folder", AMBER),
    "folder-documents": ("doc", SKY),
    "folder-download": ("download", GREEN),
    "folder-downloads": ("download", GREEN),
    "folder-pictures": ("image", TEAL_D),
    "folder-music": ("note", VIOLET),
    "folder-videos": ("video", VIOLET),
    "folder-templates": ("doc", SLATE),
    "folder-publicshare": ("globe", TEAL_D),
    "folder-remote": ("globe", TEAL_D),
    "user-trash": ("trash", SLATE),
    "user-trash-full": ("trash", CORAL),
    "user-desktop": ("screen", SKY),
    "user-bookmarks": ("note", AMBER),
    # Dispositivos y red
    "drive-harddisk": ("drive", SLATE),
    "drive-removable-media": ("usb", SLATE),
    "drive-removable-media-usb": ("usb", SLATE),
    "media-removable": ("usb", SLATE),
    "computer": ("screen", SKY),
    "network-workgroup": ("globe", TEAL_D),
    "network-wired": ("ethernet", TEAL_D),
    "network-wireless-connected": ("wifi", TEAL_D),
    "network-offline": ("wifi", SLATE),
    # Estado
    "network-wireless-signal-excellent": ("wifi", TEAL_D),
    "network-wireless-signal-good": ("wifi", TEAL_D),
    "network-wireless-signal-ok": ("wifi", TEAL_D),
    "network-wireless-signal-weak": ("wifi", SLATE),
    "network-wireless-signal-none": ("wifi", SLATE),
    "audio-volume-high": ("volume", TEAL_D),
    "audio-volume-medium": ("volume", TEAL_D),
    "audio-volume-low": ("volume", TEAL_D),
    "audio-volume-muted": ("volume", SLATE),
    "battery": ("battery", GREEN),
    "battery-full": ("battery", GREEN),
    "battery-good": ("battery", GREEN),
    "battery-low": ("battery", CORAL),
    "battery-caution": ("battery", CORAL),
    "battery-charging": ("battery", AMBER),
    "software-update-available": ("download", GREEN),
    "user-available": ("user", TEAL_D),
    "avatar-default": ("user", TEAL_D),
    "emblem-favorite": ("note", AMBER),
}

# Iconos propios de los programas del catalogo de la Tienda Tux
# (paquete -> glifo). Son dibujos propios, no copias de los logos oficiales.
APP_ICONS = {
    "dillo": ("feather", AMBER),
    "firefox-esr": ("flame", CORAL),
    "transmission-gtk": ("transfer", GREEN),
    "pidgin": ("bubbles", VIOLET),
    "remmina": ("remote", SKY),
    "mousepad": ("notepad", SKY),
    "abiword": ("worddoc", SKY),
    "gnumeric": ("sheet", GREEN),
    "evince": ("book", CORAL),
    "gpicview": ("photos", TEAL_D),
    "parole": ("playc", VIOLET),
    "lxmusic": ("note", VIOLET),
    "audacious": ("headphones", VIOLET),
    "vlc": ("cone", AMBER),
    "ace-of-penguins": ("card", GREEN),
    "gnome-mines": ("mine", SLATE),
    "aisleriot": ("cards", GREEN),
    "gvfs": ("mount", SLATE),
    "gdebi": ("package", AMBER),
    "synaptic": ("nodes", SLATE),
    "gparted": ("partition", GREEN),
    "htop": ("hbars", TEAL_D),
    "galculator": ("calc", SKY),
    "xarchiver": ("archive", VIOLET),
    "file-roller": ("cabinet", VIOLET),
    "mirage": ("zoompic", TEAL_D),
}
for _pkg, (_kind, _col) in APP_ICONS.items():
    ICONS["tux-app-" + _pkg] = (_kind, _col)
APP_GLYPHS = set(k for k, _ in APP_ICONS.values())

SIZES = (16, 24, 32, 48, 64, 128)

# Grupos para index.theme
CATS = {"apps": [], "places": [], "status": [], "devices": []}


def cat_of(name):
    if name.startswith(("folder", "user-trash", "user-home", "user-desktop", "user-bookmarks", "inode-directory")):
        return "places"
    if name.startswith(("drive-", "media-", "computer", "network-")):
        return "devices"
    if name.startswith(("audio-", "battery", "dialog-", "software-update", "user-available", "avatar-")):
        return "status"
    return "apps"


def app_glyph(d, S, kind, fg, bg):
    """Pictogramas propios de la Tienda (estilo plano, trazo blanco)."""
    k = S / 100.0
    Lw = lambda w: max(1, int(w * k))
    R = lambda a, b, c, e, r=0: d.rounded_rectangle((a * k, b * k, c * k, e * k), r * k)
    rr_d = lambda box, r, **kw: d.rounded_rectangle(tuple(v * k for v in box), r * k, **kw)
    ln = lambda pts, w: d.line([(x * k, y * k) for x, y in pts], fill=fg, width=Lw(w), joint="curve")
    poly = lambda pts: d.polygon([(x * k, y * k) for x, y in pts], fill=fg)

    if kind == "feather":
        poly([(82, 14), (88, 32), (74, 58), (52, 78), (26, 88), (14, 84), (22, 64),
              (40, 40), (62, 22)])
        d.line((28 * k, 76 * k, 76 * k, 28 * k), fill=bg, width=Lw(5))
    elif kind == "flame":
        poly([(50, 8), (62, 26), (70, 22), (78, 44), (74, 64), (62, 80), (50, 86),
              (38, 80), (26, 64), (22, 44), (32, 28), (40, 34)])
        d.polygon([(50 * k, 44 * k), (58 * k, 58 * k), (54 * k, 72 * k), (50 * k, 76 * k),
                   (46 * k, 72 * k), (42 * k, 58 * k)], fill=bg)
    elif kind == "transfer":
        ln([(34, 16), (34, 60)], 9)
        poly([(20, 50), (48, 50), (34, 72)])
        ln([(66, 84), (66, 40)], 9)
        poly([(52, 50), (80, 50), (66, 28)])
    elif kind == "bubbles":
        rr_d((10, 20, 66, 64), 12, fill=fg)
        poly([(24, 62), (42, 62), (24, 80)])
        for cx in (26, 38, 50):
            d.ellipse(((cx - 4) * k, 38 * k, (cx + 4) * k, 46 * k), fill=bg)
        rr_d((48, 48, 90, 80), 9, fill=bg, outline=fg, width=Lw(5))
    elif kind == "remote":
        rr_d((10, 18, 90, 68), 7, outline=fg, width=Lw(6))
        ln([(50, 68), (50, 82)], 6)
        ln([(30, 86), (70, 86)], 6)
        ln([(26, 36), (62, 36)], 7)
        poly([(56, 26), (74, 36), (56, 46)])
        ln([(74, 54), (38, 54)], 7)
        poly([(44, 44), (26, 54), (44, 64)])
    elif kind == "notepad":
        rr_d((22, 14, 78, 88), 7, outline=fg, width=Lw(6))
        for cx in (32, 45, 58, 68):
            d.ellipse(((cx - 4) * k, 16 * k, (cx + 4) * k, 26 * k), fill=fg)
        for y, x2 in ((44, 68), (58, 68), (72, 54)):
            ln([(32, y), (x2, y)], 6)
    elif kind == "worddoc":
        rr_d((22, 12, 78, 88), 7, outline=fg, width=Lw(6))
        ln([(50, 26), (38, 48)], 5)
        ln([(50, 26), (62, 48)], 5)
        ln([(43, 42), (57, 42)], 5)
        for y in (60, 72):
            ln([(32, y), (68, y)], 5)
    elif kind == "sheet":
        rr_d((14, 22, 86, 80), 7, outline=fg, width=Lw(6))
        rr_d((18, 26, 82, 40), 3, fill=fg)
        ln([(14, 51), (86, 51)], 5)
        ln([(38, 40), (38, 80)], 5)
        ln([(62, 40), (62, 80)], 5)
    elif kind == "book":
        poly([(50, 26), (16, 20), (16, 74), (50, 82)])
        poly([(50, 26), (84, 20), (84, 74), (50, 82)])
        ln([(50, 26), (50, 82)], 5)
        d.line((50 * k, 26 * k, 50 * k, 82 * k), fill=bg, width=Lw(5))
    elif kind == "photos":
        rr_d((26, 14, 88, 68), 6, outline=fg, width=Lw(6))
        rr_d((10, 26, 74, 86), 7, fill=fg)
        d.polygon([(14 * k, 82 * k), (32 * k, 52 * k), (46 * k, 72 * k), (54 * k, 60 * k),
                   (70 * k, 82 * k)], fill=bg)
        d.ellipse((50 * k, 36 * k, 62 * k, 48 * k), fill=bg)
    elif kind == "playc":
        d.ellipse((14 * k, 14 * k, 86 * k, 86 * k), outline=fg, width=Lw(8))
        poly([(42, 32), (68, 50), (42, 68)])
    elif kind == "headphones":
        d.arc((16 * k, 12 * k, 84 * k, 84 * k), 180, 360, fill=fg, width=Lw(8))
        rr_d((10, 48, 32, 84), 7, fill=fg)
        rr_d((68, 48, 90, 84), 7, fill=fg)
    elif kind == "cone":
        poly([(50, 12), (70, 82), (30, 82)])
        d.line((37 * k, 44 * k, 63 * k, 44 * k), fill=bg, width=Lw(8))
        d.line((32 * k, 64 * k, 68 * k, 64 * k), fill=bg, width=Lw(8))
        rr_d((18, 80, 82, 90), 4, fill=fg)
    elif kind == "card":
        rr_d((28, 10, 72, 90), 7, fill=fg)
        poly([(50, 28), (64, 46), (56, 56), (50, 50), (44, 56), (36, 46)])
        d.polygon([(50 * k, 28 * k), (64 * k, 46 * k), (56 * k, 56 * k), (50 * k, 50 * k),
                   (44 * k, 56 * k), (36 * k, 46 * k)], fill=bg)
        d.line((50 * k, 48 * k, 50 * k, 66 * k), fill=bg, width=Lw(5))
    elif kind == "mine":
        for i in range(8):
            a = i * math.pi / 4
            ln([(50 + 18 * math.cos(a), 50 + 18 * math.sin(a)),
                (50 + 40 * math.cos(a), 50 + 40 * math.sin(a))], 7)
        d.ellipse((26 * k, 26 * k, 74 * k, 74 * k), fill=fg)
        d.ellipse((38 * k, 36 * k, 48 * k, 46 * k), fill=bg)
    elif kind == "cards":
        rr_d((10, 22, 48, 84), 6, outline=fg, width=Lw(6))
        rr_d((52, 22, 90, 84), 6, outline=fg, width=Lw(6))
        rr_d((30, 14, 70, 88), 7, fill=fg)
        d.polygon([(50 * k, 34 * k), (61 * k, 50 * k), (50 * k, 66 * k), (39 * k, 50 * k)], fill=bg)
    elif kind == "mount":
        poly([(50, 6), (34, 24), (66, 24)])
        ln([(50, 18), (50, 38)], 7)
        rr_d((12, 36, 88, 72), 7, fill=fg)
        d.ellipse((68 * k, 48 * k, 82 * k, 62 * k), fill=bg)
        rr_d((12, 76, 88, 88), 5, fill=fg)
    elif kind == "package":
        rr_d((16, 16, 84, 34), 4, fill=fg)
        rr_d((20, 32, 80, 86), 6, fill=fg)
        d.line((50 * k, 18 * k, 50 * k, 38 * k), fill=bg, width=Lw(7))
        d.line((50 * k, 44 * k, 50 * k, 66 * k), fill=bg, width=Lw(7))
        d.polygon([(36 * k, 58 * k), (64 * k, 58 * k), (50 * k, 76 * k)], fill=bg)
    elif kind == "nodes":
        ln([(50, 30), (30, 64)], 7)
        ln([(50, 30), (70, 64)], 7)
        ln([(30, 68), (70, 68)], 7)
        for cx, cy, r in ((50, 24, 15), (26, 72, 15), (74, 72, 15)):
            d.ellipse(((cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k), fill=fg)
    elif kind == "partition":
        rr_d((12, 28, 88, 72), 8, outline=fg, width=Lw(6))
        rr_d((17, 33, 52, 67), 3, fill=fg)
        rr_d((56, 33, 83, 67), 3, fill=fg)
    elif kind == "hbars":
        d.line((14 * k, 86 * k, 86 * k, 86 * k), fill=fg, width=Lw(6))
        rr_d((18, 54, 34, 84), 3, fill=fg)
        rr_d((42, 34, 58, 84), 3, fill=fg)
        rr_d((66, 16, 82, 84), 3, fill=fg)
    elif kind == "archive":
        rr_d((18, 32, 82, 86), 6, fill=fg)
        rr_d((12, 16, 88, 36), 5, fill=fg)
        d.rectangle((46 * k, 22 * k, 54 * k, 44 * k), fill=bg)
        d.rectangle((46 * k, 52 * k, 54 * k, 60 * k), fill=bg)
        d.rectangle((46 * k, 68 * k, 54 * k, 76 * k), fill=bg)
    elif kind == "cabinet":
        rr_d((16, 16, 84, 86), 7, outline=fg, width=Lw(6))
        d.line((16 * k, 51 * k, 84 * k, 51 * k), fill=fg, width=Lw(5))
        ln([(38, 36), (62, 36)], 7)
        ln([(38, 66), (62, 66)], 7)
    elif kind == "zoompic":
        rr_d((10, 16, 78, 76), 7, outline=fg, width=Lw(6))
        d.ellipse((20 * k, 26 * k, 32 * k, 38 * k), fill=fg)
        d.polygon([(14 * k, 72 * k), (30 * k, 48 * k), (42 * k, 62 * k), (50 * k, 54 * k),
                   (64 * k, 72 * k)], fill=fg)
        d.ellipse((52 * k, 48 * k, 86 * k, 82 * k), fill=bg)
        d.ellipse((52 * k, 48 * k, 86 * k, 82 * k), outline=fg, width=Lw(7))
        d.line((79 * k, 75 * k, 92 * k, 88 * k), fill=fg, width=Lw(8))
    elif kind == "note":
        M.glyph(d, S, "note", fg, bg)
    elif kind == "calc":
        M.glyph(d, S, "calc", fg, bg)


def app_badge(kind, bg, fg, px):
    S = px * 4
    t = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rounded_rectangle((0, 0, S - 1, S - 1), S * 0.24, fill=bg)
    app_glyph(d, S, kind, fg, bg)
    return t.resize((px, px), Image.LANCZOS)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "tux", "overlay")
    base = os.path.join(out, "usr", "share", "icons", "TuxIcons")
    for name, spec_ in ICONS.items():
        if spec_ is None:
            img = M.badge("penguin", TEAL_D, INK, 128)
            kind, col = "penguin", None
        else:
            kind, col = spec_
            img = M.badge(kind, col, INK, 128)
        # el badge ya viene a 128x128; se generan todos los tamanos desde el
        # glifo original para maxima nitidez
        cat = cat_of(name)
        for s in SIZES:
            if spec_ is None:
                im = M.badge("penguin", TEAL_D, INK, s)
            elif kind in APP_GLYPHS:
                im = app_badge(kind, col, INK, s)
            else:
                im = M.badge(kind, col, INK, s)
            d = os.path.join(base, f"{s}x{s}", cat)
            os.makedirs(d, exist_ok=True)
            im.save(os.path.join(d, name + ".png"))
    # index.theme
    lines = ["[Icon Theme]", "Name=TuxIcons", "Comment=Iconos planos de Tux Linux 1.0",
             "Inherits=Adwaita,hicolor", "Directories=" +
             ",".join(f"{s}x{s}/{c}" for s in SIZES for c in CATS)]
    for s in SIZES:
        for c in CATS:
            lines += ["", f"[{s}x{s}/{c}]", f"Size={s}", "Type=Threshold", f"Context={c.capitalize()}"]
    with open(os.path.join(base, "index.theme"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"TuxIcons: {len(ICONS)} iconos x {len(SIZES)} tamanos -> {base}")


if __name__ == "__main__":
    main()
