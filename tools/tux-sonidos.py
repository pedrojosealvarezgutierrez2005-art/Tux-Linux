#!/usr/bin/env python3
"""Genera el sonido de inicio de Tux Linux 1.0: un tema corto y calido
(pad suave, arpegio de campanas y brillo final), al estilo de los
arranques clasicos de escritorio.

Uso: python3 tools/tux-sonidos.py [carpeta_destino]
Crea tux-inicio.wav (estereo, 16 bits, 44100 Hz, ~6 s).
"""
import math
import os
import struct
import sys
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DST = os.path.join(ROOT, "tux", "overlay", "usr", "share", "tux", "sonidos")

SR = 44100
DUR = 6.0
N = int(DUR * SR)

# Frecuencias (Hz)
C3, E3, G3 = 130.81, 164.81, 196.00
F3, A3, Bb3 = 174.61, 220.00, 233.08
G3b, D4 = 196.00, 293.66
C4, E4, G4, A4, B4, D5 = 261.63, 329.63, 392.00, 440.00, 493.88, 587.33
C5, E5, G5, A5, B5, C6, E6, G6 = 523.25, 659.25, 783.99, 880.00, 987.77, 1046.50, 1318.51, 1567.98

L = [0.0] * N
R = [0.0] * N


def env_adsr(i, n, a=0.05, d=0.2, s=0.7, r=0.25):
    """Envolvente simple ataque/decaimiento/sostenido/liberacion."""
    t = i / SR
    ta = a
    td = a + d
    tr = max(0.0, n / SR - r)
    if t < ta:
        return t / ta
    if t < td:
        return 1.0 - (1.0 - s) * (t - ta) / d
    if t < tr:
        return s
    return max(0.0, s * (1.0 - (t - tr) / r))


def pad(freq, start, dur, vol, pan=0.5, detune=0.0025, harm=0.22):
    """Teclado/pad calido con dos osciladores desafinados y armonico suave."""
    i0 = int(start * SR)
    n = int(dur * SR)
    for j in range(n):
        idx = i0 + j
        if idx >= N:
            break
        t = j / SR
        e = env_adsr(j, n, a=min(0.6, dur * 0.25), d=0.3, s=0.75, r=min(1.2, dur * 0.35))
        # vibrato muy leve para dar vida
        vib = 1.0 + 0.0015 * math.sin(2 * math.pi * 0.6 * t)
        w = 2 * math.pi * freq * vib * t
        v = (math.sin(w) + 0.55 * math.sin(2 * math.pi * freq * (1.0 + detune) * vib * t)
             + harm * math.sin(2 * math.pi * 2 * freq * t))
        v *= vol * e / 1.8
        L[idx] += v * (1.0 - pan)
        R[idx] += v * pan


def campana(freq, start, dur, vol, pan=0.5):
    """Campana brillante: seno con armonicos y caida exponencial."""
    i0 = int(start * SR)
    n = int(dur * SR)
    for j in range(n):
        idx = i0 + j
        if idx >= N:
            break
        t = j / SR
        e = min(1.0, j / (0.006 * SR)) * math.exp(-t * (3.2 / max(0.15, dur)))
        v = (math.sin(2 * math.pi * freq * t)
             + 0.42 * math.sin(2 * math.pi * 2 * freq * t) * math.exp(-t * 4.0)
             + 0.18 * math.sin(2 * math.pi * 3 * freq * t) * math.exp(-t * 7.0))
        v *= vol * e / 1.6
        L[idx] += v * (1.0 - pan)
        R[idx] += v * pan


def brillo(start, dur, vol):
    """Barrido de aire suave (ruido filtrado) para el brillo final."""
    i0 = int(start * SR)
    n = int(dur * SR)
    estado = 0.0
    for j in range(n):
        idx = i0 + j
        if idx >= N:
            break
        t = j / SR
        e = math.sin(math.pi * min(1.0, t / dur)) ** 2
        # ruido de baja frecuencia (filtro paso bajo sencillo)
        x = math.sin(2 * math.pi * 0.013 * (idx * 7919 % 1000)) * 0.5
        estado = estado * 0.97 + x * 0.03
        v = estado * vol * e
        L[idx] += v * 0.9
        R[idx] += v * 1.0


def eco(mezcla, retardo_s=0.13, ganancia=0.28, repeticiones=3):
    """Reverb sencillo por ecos con atenuacion."""
    d = int(retardo_s * SR)
    out = list(mezcla)
    for k in range(1, repeticiones + 1):
        g = ganancia ** k
        off = d * k
        for i in range(N - off):
            out[i + off] += mezcla[i] * g
    return out


# --- Acorde inicial: Do mayor con novena (C3 G3 C4 E4) ---
pad(C3, 0.05, 3.6, 0.30, pan=0.45)
pad(G3, 0.08, 3.6, 0.24, pan=0.55)
pad(C4, 0.10, 3.5, 0.22, pan=0.50)
pad(E4, 0.12, 3.4, 0.18, pan=0.60)
pad(D4, 0.30, 2.6, 0.09, pan=0.40)  # novena, color

# --- Arpegio de campanas: C5 E5 G5 B5 C6 E6 ---
arpegio = [(C5, 0.00, 0.9, 0.20, 0.40),
           (E5, 0.16, 0.9, 0.18, 0.55),
           (G5, 0.32, 0.9, 0.17, 0.45),
           (B5, 0.48, 0.9, 0.15, 0.60),
           (C6, 0.66, 1.1, 0.16, 0.50),
           (E6, 0.86, 1.2, 0.12, 0.42)]
for f, ini, d, v, p in arpegio:
    campana(f, ini, d, v, p)

# --- Segunda frase: Fa mayor -> Sol -> Do (resolucion) ---
pad(F3, 2.05, 2.0, 0.22, pan=0.45)
pad(A3, 2.08, 2.0, 0.18, pan=0.55)
pad(C4, 2.10, 2.0, 0.18, pan=0.50)
campana(C5, 2.05, 0.8, 0.14, 0.42)
campana(A5, 2.22, 0.8, 0.13, 0.58)
campana(C6, 2.40, 0.8, 0.12, 0.48)

pad(G3, 3.10, 1.6, 0.20, pan=0.50)
pad(D4, 3.12, 1.6, 0.16, pan=0.45)
pad(G4, 3.14, 1.6, 0.14, pan=0.55)
campana(B5, 3.12, 0.7, 0.12, 0.45)
campana(D5 * 2, 3.30, 0.7, 0.11, 0.55)

pad(C3, 4.05, 1.9, 0.28, pan=0.45)
pad(G3, 4.05, 1.9, 0.22, pan=0.55)
pad(C4, 4.07, 1.9, 0.20, pan=0.50)
pad(E4, 4.09, 1.9, 0.17, pan=0.60)
pad(G4, 4.11, 1.8, 0.14, pan=0.45)
campana(C6, 4.08, 1.5, 0.16, 0.50)
campana(E6, 4.26, 1.4, 0.11, 0.42)
campana(G6, 4.44, 1.3, 0.08, 0.58)

# --- Brillo de aire ---
brillo(0.7, 1.6, 0.10)
brillo(4.1, 1.7, 0.12)

# Reverb y normalizacion suave con limitador
L = eco(L)
R = eco(R, retardo_s=0.17, ganancia=0.25, repeticiones=3)

# Fade out final
for i in range(N):
    t = i / SR
    if t > 5.5:
        g = max(0.0, 1.0 - (t - 5.5) / 0.5)
        L[i] *= g
        R[i] *= g

pico = max(1e-6, max(max(abs(x) for x in L), max(abs(x) for x in R)))
esc = 0.86 / pico

# Limitador suave (tanh) para que no sature
datos = bytearray()
for i in range(N):
    l = math.tanh(L[i] * esc * 1.05) * 0.92
    r = math.tanh(R[i] * esc * 1.05) * 0.92
    datos += struct.pack("<hh", int(l * 32767), int(r * 32767))

out = os.path.join(sys.argv[1] if len(sys.argv) > 1 else DST, "tux-inicio.wav")
os.makedirs(os.path.dirname(out), exist_ok=True)
with wave.open(out, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(bytes(datos))
print("sonido:", out, N, "muestras", len(datos), "bytes")
