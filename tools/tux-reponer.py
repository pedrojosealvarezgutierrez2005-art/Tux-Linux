#!/usr/bin/env python3
"""Repone en la raiz de Tux Linux 1.0 paquetes basicos que se quitaron antes.

Lee los .deb de la cache de apt, los extrae en la raiz (sin root), anade su
ficha a /var/lib/dpkg/status (si no esta) y genera su fichero .list en
/var/lib/dpkg/info para que dpkg y APT los vean como instalados.

Uso: python3 tools/tux-reponer.py <raiz_del_sistema> <directorio_de_debs>
"""
import glob
import os
import re
import subprocess
import sys

# Paquetes que vuelven a la imagen: la Calculadora (galculator) y su
# dependencia libquadmath0.
REPONER = ["galculator", "libquadmath0"]

CAMPOS = ("Package", "Version", "Architecture", "Maintainer", "Installed-Size",
          "Section", "Priority", "Depends", "Provides", "Description")


def status_has(status, pkg):
    return re.search(r"^Package: %s$" % re.escape(pkg), status, re.M) is not None


def ficha(deb):
    """Devuelve (stanza de status, lista de rutas del .deb)."""
    out = subprocess.run(["dpkg-deb", "-f", deb], stdout=subprocess.PIPE,
                         text=True, check=True).stdout
    # dpkg-deb -f sin campos imprime el control entero
    r = subprocess.run(["dpkg-deb", "-f", deb] + list(CAMPOS), stdout=subprocess.PIPE,
                       text=True, check=True).stdout
    lines = []
    for line in r.splitlines():
        if line[:1] in (" ", "\t"):
            lines.append(line.rstrip())
        elif ":" in line:
            k = line.split(":", 1)[0]
            if k in CAMPOS:
                lines.append(line.rstrip())
    stanza = []
    for line in lines:
        stanza.append(line)
        if line.startswith("Package:"):
            stanza.append("Status: install ok installed")
            stanza.append("Essential: no")
    c = subprocess.run(["dpkg-deb", "-c", deb], stdout=subprocess.PIPE,
                       text=True, check=True).stdout
    paths = []
    for line in c.splitlines():
        m = re.match(r"^(\S+)\s+(\S+)\s+(\d+)\s+(\S+)\s+(\S+)\s+(.*)$", line)
        if not m:
            continue
        p = m.group(6).split(" -> ", 1)[0].strip()
        p = p[2:] if p.startswith("./") else p.lstrip("/")
        if p:
            paths.append("/" + p)
    return "\n".join(stanza), paths, out


def main():
    root, adir = sys.argv[1], sys.argv[2]
    spath = os.path.join(root, "var/lib/dpkg/status")
    status = open(spath, encoding="utf-8", errors="replace").read()
    info = os.path.join(root, "var/lib/dpkg/info")
    os.makedirs(info, exist_ok=True)
    nuevos = []
    for pkg in REPONER:
        if status_has(status, pkg):
            continue
        c = glob.glob(os.path.join(adir, pkg + "_*.deb"))
        if not c:
            print("AVISO: falta el .deb de %s en %s" % (pkg, adir))
            continue
        deb = c[0]
        stanza, paths, _ = ficha(deb)
        subprocess.run(["dpkg-deb", "-x", deb, root], check=True)
        nuevos.append(stanza)
        # .list para que dpkg conozca los ficheros (quita el aviso de dpkg)
        if not paths:
            paths = ["/."]
        with open(os.path.join(info, pkg + ".list"), "w", encoding="utf-8") as f:
            f.write("\n".join(paths) + "\n")
        # .md5sums vacio si el .deb no lo trae: se genera a partir de las rutas
        md5 = []
        for p in paths:
            f = os.path.join(root, p.lstrip("/"))
            if os.path.isfile(f) and not os.path.islink(f):
                try:
                    h = subprocess.run(["md5sum", f], stdout=subprocess.PIPE,
                                       text=True).stdout.split()[0]
                    md5.append("%s  %s" % (h, p.lstrip("/")))
                except Exception:
                    pass
        if md5:
            with open(os.path.join(info, pkg + ".md5sums"), "w", encoding="utf-8") as f:
                f.write("\n".join(md5) + "\n")
        print("Repuesto: %s" % pkg)
    if nuevos:
        status = status.rstrip("\n") + "\n\n" + "\n\n".join(nuevos) + "\n\n"
        open(spath, "w", encoding="utf-8").write(status)
    else:
        print("Reponer: nada que reponer")


if __name__ == "__main__":
    main()
