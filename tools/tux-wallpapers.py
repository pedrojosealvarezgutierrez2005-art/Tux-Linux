#!/usr/bin/env python3
"""Genera los fondos de Tux Linux 1.0 a partir de assets/tux-wallpaper.png.

Uso: python3 tools/tux-wallpapers.py [carpeta_destino]
Crea tux.png (original), tux-noche.png y tux-amanecer.png.
"""
import os
import sys

from PIL import Image, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "tux-wallpaper.png")


def main():
    dst = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "tux", "overlay", "usr", "share", "tux", "wallpapers")
    os.makedirs(dst, exist_ok=True)
    base = Image.open(SRC).convert("RGB")
    base.save(os.path.join(dst, "tux.png"))

    # Noche: mas oscuro y azulado
    noche = ImageEnhance.Brightness(base).enhance(0.55)
    r, g, b = noche.split()
    b = b.point(lambda v: min(255, int(v * 1.18 + 10)))
    g = g.point(lambda v: int(v * 0.82))
    Image.merge("RGB", (r, g, b)).save(os.path.join(dst, "tux-noche.png"))

    # Amanecer: tono calido
    r, g, b = base.split()
    r = r.point(lambda v: min(255, int(v * 1.22 + 14)))
    g = g.point(lambda v: min(255, int(v * 1.04 + 4)))
    b = b.point(lambda v: int(v * 0.78))
    Image.merge("RGB", (r, g, b)).save(os.path.join(dst, "tux-amanecer.png"))
    print("fondos en", dst)


if __name__ == "__main__":
    main()
