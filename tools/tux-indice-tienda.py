#!/usr/bin/env python3
"""Genera el indice de la Tienda Tux (todos los paquetes de los repositorios).

Lee la lista de paquetes que ya lleva el ISO (/tmp/antix/apt/live-lists, la misma
que usa APT en el sistema vivo) con apt-cache del equipo de compilacion, y
escribe un indice compacto comprimido (gzip) con una linea por paquete:

    nombre <TAB> tamano_instalado_KB <TAB> descripcion corta

Asi la Tienda puede buscar en todo el repositorio al instante y sin ejecutar
apt-cache en un equipo lento (Atom N270 / QEMU).

Uso: python3 tools/tux-indice-tienda.py [dir_live-lists] [salida.txt.gz]
"""
import gzip
import os
import stat
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = "/tmp/antix"


def main():
    lists = sys.argv[1] if len(sys.argv) > 1 else os.path.join(W, "apt", "live-lists")
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
        ROOT, "tux", "overlay", "usr", "share", "tux", "tienda", "indice.txt.gz")
    A = os.path.join(W, "apt")
    cmd = ["apt-cache",
           "-o", "Dir::State=%s/state" % A,
           "-o", "Dir::State::status=%s/rootfs/var/lib/dpkg/status" % W,
           "-o", "Dir::Cache=%s/cache" % A,
           "-o", "Dir::Etc::sourcelist=%s/sources-live.list" % A,
           "-o", "Dir::Etc::sourceparts=-",
           "-o", "APT::Architecture=i386",
           "-o", "APT::Architectures::=i386",
           "-o", "APT::Sandbox::User=root",
           "-o", "Debug::NoLocking=1",
           "-o", "Dir::State::lists=%s" % lists,
           "dumpavail"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    pkgs = {}
    cur = None
    for line in p.stdout:
        if line.startswith("Package: "):
            cur = line.split(":", 1)[1].strip()
            if cur not in pkgs:
                pkgs[cur] = ["0", ""]
        elif cur is None:
            continue
        elif line.startswith("Installed-Size: "):
            try:
                pkgs[cur][0] = str(int(line.split(":", 1)[1].strip()))
            except ValueError:
                pass
        elif line.startswith("Description: "):
            if not pkgs[cur][1]:
                pkgs[cur][1] = line.split(":", 1)[1].strip().replace("\t", " ")
        elif line.startswith("Description-es: "):
            pass
        elif line.startswith(" ") and pkgs[cur][1] == "":
            pass
        elif line.startswith(" "):
            # continuacion de la descripcion larga: no se usa
            pass
    p.wait()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    # gzip con fecha fija para que el ISO sea reproducible
    with open(out, "wb") as fh:
        raw = gzip.GzipFile(filename="", mode="wb", fileobj=fh, mtime=0, compresslevel=9)
        for name in sorted(pkgs):
            kb, desc = pkgs[name]
            raw.write(("%s\t%s\t%s\n" % (name, kb, desc)).encode("utf-8", "replace"))
        raw.close()
    os.chmod(out, 0o644)
    print("Indice de la tienda: %d paquetes -> %s (%d KB)" % (len(pkgs), out, os.path.getsize(out) // 1024))


if __name__ == "__main__":
    main()
