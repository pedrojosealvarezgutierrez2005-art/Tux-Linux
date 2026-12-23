#!/usr/bin/env python3
"""Genera el sonido de inicio de Tux Linux 1.0 (un saludo suave de pingüino).

Uso: python3 tools/tux-sonidos.py [carpeta_destino]
Crea tux-inicio.wav (mono, 16 bits, 22050 Hz, ~0,9 s).
"""
import math
import os
import struct
import sys
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DST = os.path.join(ROOT, "tux", "overlay", "usr", "share", "tux", "sonidos")


def tono(notas, sr=22050):
    """notas: lista de (frecuencia_hz, inicio_s, duracion_s, volumen)."""
    dur = max(i + d for _, i, d, _ in notas) + 0.05
    n = int(dur * sr)
    buf = [0.0] * n
    for f, ini, d, vol in notas:
        i0 = int(ini * sr)
        nn = int(d * sr)
        for j in range(nn):
            if i0 + j >= n:
                break
            t = j / sr
            # ataque y caida suaves (evita clics)
            env = min(1.0, j / (0.02 * sr)) * min(1.0, (nn - j) / (0.12 * sr))
            # tono base + armonico suave (mas calido)
            v = math.sin(2 * math.pi * f * t) + 0.25 * math.sin(2 * math.pi * 2 * f * t)
            buf[i0 + j] += vol * env * v / 1.25
    pico = max(1e-6, max(abs(x) for x in buf))
    esc = 0.82 / pico
    return b"".join(struct.pack("<h", int(max(-1.0, min(1.0, x * esc)) * 32767)) for x in buf)


def main():
    dst = sys.argv[1] if len(sys.argv) > 1 else DST
    os.makedirs(dst, exist_ok=True)
    # Dos notas que suben (do - sol) y un toque final agudo: "hola"
    notas = [(523.25, 0.00, 0.30, 0.9),   # C5
             (783.99, 0.22, 0.34, 0.8),   # G5
             (1046.50, 0.50, 0.38, 0.55)]  # C6
    datos = tono(notas)
    out = os.path.join(dst, "tux-inicio.wav")
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(22050)
        w.writeframes(datos)
    print("sonido:", out, len(datos) // 2, "muestras")


if __name__ == "__main__":
    main()
