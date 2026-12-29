#!/usr/bin/env python3
"""Instala en la raiz de Tux Linux 1.0 los paquetes .deb de Wine (sin root).

Wine (wine, wine32, libwine, fonts-wine y sus dependencias) se descarga con
APT y se instala aqui con `dpkg-deb -x`, anotando cada paquete en
/var/lib/dpkg/status y en /var/lib/dpkg/info. Hace lo mismo que los scripts
postinst importantes:

- update-alternatives de wine: enlaces /usr/bin/wine -> wine-stable, etc.
- zlib1.dll: libwine copia el zlib de mingw a i386-windows con la cabecera
  "Wine builtin DLL" (si no, wine no reconoce la DLL).

Uso: python3 tools/tux-wine.py <raiz_del_sistema> <directorio_de_debs>
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

# Aplicaciones que el postinst de wine enlaza en /usr/bin (slaves de la
# alternativa "wine"): /usr/bin/<app> -> /usr/bin/<app>-stable.
APPS = """wineserver msiexec regedit winecfg wineboot winepath
regsvr32 wineconsole""".split()

# Recorte de Wine para que ocupe lo menos posible en un equipo de 1 GB:
# - Direct3D/DirectDraw y d3dx*: juegos 3D (en un Atom con 1 GB no van);
# - mshtml.dll: motor HTML de Wine, que necesita Gecko (no se instala);
# - winedbg: depurador; winemenubuilder: crea accesos en el menu;
# - programas de ejemplo o poco utiles (wordpad, winemine, winefile...).
DLL_3D = ("d3d8.dll", "d3d8thk.dll", "d3d9.dll", "d3d10.dll", "d3d10_1.dll",
          "d3d10core.dll", "d3d11.dll", "d3d12.dll", "d3d12core.dll",
          "d2d1.dll", "wined3d.dll", "dxgi.dll", "ddraw.dll", "ddrawex.dll",
          "d3drm.dll", "d3dim.dll", "d3dim700.dll", "d3dxof.dll", "dcomp.dll")
PREF_3D = ("d3dx9_", "d3dx10_", "d3dx11_", "d3dcompiler_")
DLL_QUITAR = ("mshtml.dll",)
EXE_QUITAR = ("winedbg.exe", "winemenubuilder.exe", "winemine.exe",
              "wordpad.exe", "winefile.exe", "taskmgr.exe", "oleview.exe",
              "winhlp32.exe", "dxdiag.exe", "iexplore.exe", "progman.exe",
              "uninstaller.exe", "wscript.exe", "cscript.exe", "mshta.exe",
              "winebrowser.exe", "clock.exe", "hh.exe")
BIN_QUITAR = ("winedbg", "winedbg-stable")


def trim(root):
    """Borra de la raiz los ficheros de Wine que no hacen falta (idempotente)."""
    w = os.path.join(root, "usr/lib/i386-linux-gnu/wine/i386-windows")
    libres = 0
    n = 0
    if os.path.isdir(w):
        for name in sorted(os.listdir(w)):
            if (name in DLL_3D or name in DLL_QUITAR or name in EXE_QUITAR
                    or name.startswith(PREF_3D)):
                p = os.path.join(w, name)
                if os.path.isfile(p) or os.path.islink(p):
                    libres += os.path.getsize(p)
                    os.unlink(p)
                    n += 1
    for name in BIN_QUITAR:
        for d in ("usr/bin", "usr/lib/i386-linux-gnu/wine/i386-unix"):
            p = os.path.join(root, d, name)
            if os.path.isfile(p) or os.path.islink(p):
                libres += os.path.getsize(p) if os.path.isfile(p) and not os.path.islink(p) else 0
                os.unlink(p)
                n += 1
    for d in ("usr/share/doc/libwine", "usr/share/doc/fonts-wine",
              "usr/share/doc/wine", "usr/share/doc/wine32"):
        p = os.path.join(root, d)
        if os.path.isdir(p):
            shutil.rmtree(p, ignore_errors=True)
    return n, libres

SCRIPTS = ("preinst", "postinst", "prerm", "postrm", "config")


def run(*cmd):
    return subprocess.run(cmd, stdout=subprocess.PIPE, text=True,
                          check=True).stdout


def deb_paths(deb):
    """Entradas del .deb: lista de rutas relativas (con "./" quitado)."""
    out = run("dpkg-deb", "-c", deb)
    paths = []
    for line in out.splitlines():
        m = re.match(r"^(\S+)\s+(\S+)\s+(\d+)\s+(\S+)\s+(\S+)\s+(.*)$", line)
        if not m:
            continue
        p = m.group(6).split(" -> ", 1)[0].strip()
        p = p[2:] if p.startswith("./") else p.lstrip("/")
        if p and p != ".":
            paths.append(p)
    return paths


def deb_control(deb):
    """Devuelve (texto de control, dict de ficheros extra del control.tar)."""
    control = run("dpkg-deb", "-f", deb)
    extra = {}
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["dpkg-deb", "-e", deb, td], check=True)
        for name in ("conffiles", "md5sums") + SCRIPTS + ("triggers",):
            f = os.path.join(td, name)
            if os.path.isfile(f):
                extra[name] = open(f, encoding="utf-8", errors="replace").read()
    return control, extra


def field(control, name):
    m = re.search(r"^%s: (.+)$" % re.escape(name), control, re.M)
    return m.group(1).strip() if m else ""


def stanza(control, extra):
    """Ficha de /var/lib/dpkg/status a partir del control del .deb."""
    lines = []
    for line in control.splitlines():
        lines.append(line.rstrip())
        if line.startswith("Package:"):
            lines.append("Status: install ok installed")
            lines.append("Essential: no")
    if "conffiles" in extra:
        conf = [l.strip() for l in extra["conffiles"].splitlines() if l.strip()]
        if conf:
            lines.append("Conffiles:")
            lines.extend(" " + c for c in conf)
    return "\n".join(lines)


def status_blocks(status):
    return re.split(r"\n[ \t]*\n", status.strip("\n"))


def block_pkg(block):
    m = re.search(r"^Package: (.+)$", block, re.M)
    return m.group(1).strip() if m else ""


def install_deb(root, deb):
    control, extra = deb_control(deb)
    pkg = field(control, "Package")
    ver = field(control, "Version")
    info = os.path.join(root, "var/lib/dpkg/info")
    os.makedirs(info, exist_ok=True)
    paths = deb_paths(deb)

    # Si se actualiza un paquete ya instalado: fuera sus ficheros viejos que
    # ya no estan en el nuevo.
    oldlist = os.path.join(info, pkg + ".list")
    if os.path.isfile(oldlist):
        nuevos = set(paths)
        conff = set()
        if "conffiles" in extra:
            conff = set(l.strip().lstrip("/") for l in extra["conffiles"].splitlines() if l.strip())
        for old in open(oldlist, encoding="utf-8", errors="replace"):
            old = old.strip().lstrip("/")
            if not old or old in nuevos or old in conff:
                continue
            p = os.path.join(root, old)
            if os.path.islink(p) or os.path.isfile(p):
                try:
                    os.unlink(p)
                except OSError:
                    pass

    subprocess.run(["dpkg-deb", "-x", deb, root], check=True)

    with open(oldlist, "w", encoding="utf-8") as f:
        f.write("\n".join("/" + p for p in paths) + "\n")
    if "md5sums" in extra:
        with open(os.path.join(info, pkg + ".md5sums"), "w", encoding="utf-8") as f:
            f.write(extra["md5sums"])
    if "conffiles" in extra:
        with open(os.path.join(info, pkg + ".conffiles"), "w", encoding="utf-8") as f:
            f.write(extra["conffiles"])
    if "triggers" in extra:
        with open(os.path.join(info, pkg + ".triggers"), "w", encoding="utf-8") as f:
            f.write(extra["triggers"])
    for s in SCRIPTS:
        if s in extra:
            p = os.path.join(info, "%s.%s" % (pkg, s))
            with open(p, "w", encoding="utf-8") as f:
                f.write(extra[s])
            os.chmod(p, 0o755)
    return pkg, ver, stanza(control, extra)


def patch_zlib(root):
    """Como el postinst de libwine: zlib1.dll de mingw como DLL interna."""
    src = os.path.join(root, "usr/i686-w64-mingw32/lib/zlib1.dll")
    dst = os.path.join(root, "usr/lib/i386-linux-gnu/wine/i386-windows/zlib1.dll")
    if not (os.path.isfile(src) and os.path.isdir(os.path.dirname(dst))):
        return False
    data = open(src, "rb").read()
    out = data[:64] + b"Wine builtin DLL" + b"\0" * 16 + data[96:]
    with open(dst, "wb") as f:
        f.write(out)
    os.chmod(dst, 0o755)
    return True


def alternatives(root):
    """Enlaces de update-alternatives del paquete wine."""
    n = 0
    b = os.path.join(root, "usr/bin")
    for app in ["wine"] + APPS:
        tgt = os.path.join(b, app + "-stable")
        dst = os.path.join(b, app)
        if os.path.isfile(tgt) and not os.path.exists(dst):
            os.symlink(app + "-stable", dst)
            n += 1
    svg = os.path.join(root, "usr/share/icons/hicolor/scalable/apps/wine-stable.svg")
    svg2 = os.path.join(root, "usr/share/icons/hicolor/scalable/apps/wine.svg")
    if os.path.isfile(svg) and not os.path.exists(svg2):
        os.symlink("wine-stable.svg", svg2)
    return n


def main():
    root, adir = sys.argv[1], sys.argv[2]
    debs = sorted(glob.glob(os.path.join(adir, "*.deb")))
    if not debs:
        print("Wine: no hay .deb en %s" % adir)
        return
    spath = os.path.join(root, "var/lib/dpkg/status")
    status = open(spath, encoding="utf-8", errors="replace").read()
    blocks = status_blocks(status)
    hechos = 0
    for deb in debs:
        control, _ = deb_control(deb)
        pkg = field(control, "Package")
        ver = field(control, "Version")
        idx = [i for i, b in enumerate(blocks) if block_pkg(b) == pkg]
        if idx and "Status: install ok installed" in blocks[idx[0]] and \
                re.search(r"^Version: %s$" % re.escape(ver), blocks[idx[0]], re.M):
            continue
        pkg, ver, st = install_deb(root, deb)
        if idx:
            blocks[idx[0]] = st
        else:
            blocks.append(st)
        hechos += 1
    open(spath, "w", encoding="utf-8").write("\n\n".join(blocks).rstrip("\n") + "\n\n")
    z = patch_zlib(root)
    alt = alternatives(root)
    n, libres = trim(root)
    print("Wine: %d paquetes instalados/actualizados, enlaces: %d, zlib: %s, "
          "recorte: %d ficheros (%.0f MB)"
          % (hechos, alt, "si" if z else "no", n, libres / 1048576.0))


if __name__ == "__main__":
    main()
