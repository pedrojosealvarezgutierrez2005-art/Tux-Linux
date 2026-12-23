#!/usr/bin/env python3
"""Genera el tema de iconos TuxIcons para Tux Linux 1.0.

Dibuja iconos planos (un color por categoria) con los glifos de
tools/tux-mockups.py y los escribe en la raiz del sistema que se indique.

Uso: python3 tools/tux-icons.py [raiz_del_sistema]
Por defecto: tux/overlay (se copia luego a la raiz viva).
Salida: <raiz>/usr/share/icons/TuxIcons/<tamano>x<tamano>/<categoria>/*.png
"""
import importlib.util
import os
import sys

from PIL import Image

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
