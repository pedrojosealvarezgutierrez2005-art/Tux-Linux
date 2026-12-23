#!/usr/bin/env python3
"""Recorta Tux Linux 1.0: quita de la raiz los programas que no son basicos.

Los paquetes anadidos a antiX-core se instalaron con `dpkg-deb -x` (sin root),
asi que no tienen ficheros en /var/lib/dpkg/info. Para quitarlos se usa la
lista de ficheros de su .deb (en la cache de apt) y se borra su ficha de
/var/lib/dpkg/status.

Uso: python3 tools/tux-recorte.py <raiz_del_sistema> <directorio_de_debs>
"""
import glob
import os
import re
import shutil
import subprocess
import sys

# Programas que salen (no son basicos): se pueden instalar desde la Tienda.
# OJO: gir1.2-freedesktop NO se quita: trae el typelib de cairo que necesita
# Gdk/Python-GTK (si falta, las apps Tux no arrancan).
QUITAR = """
cpp-14 cpp-14-i686-linux-gnu cpp-i686-linux-gnu
dictionaries-common emacsen-common
gnupg gnupg-l10n gpg gpg-agent gpgsm pinentry-curses
gsettings-desktop-schemas
gvfs gvfs-common gvfs-daemons gvfs-libs udisks2
hunspell-en-us libaspell15 libenchant-2-2 libhunspell-1.7-0
jgmenu
libatasmart4 libblockdev3 libblockdev-crypto3 libblockdev-fs3 libblockdev-loop3
libblockdev-mdraid3 libblockdev-nvme3 libblockdev-part3 libblockdev-swap3
libblockdev-utils3 libbytesize-common libbytesize1 libnvme1t64
libgck-2-2 libgcr-4-4 libgpgme11t64 libsecret-1-0 libsecret-common
libvolume-key1 libpolkit-agent-1-0 libpolkit-gobject-1-0 libpolkit-gobject-elogind-1-0
libgspell-1-3 libgspell-1-common libgtksourceview-4-0 libgtksourceview-4-common
libisl23 liblsof0 libmousepad0 libmpc3 libnspr4 libnss3
libxfce4ui-2-0 libxfce4ui-common libxfce4util-common libxfce4util7
libxfconf-0-3 xfconf lsof
mousepad
xarchiver
""".split()


def deb_for(pkg, adir):
    c = glob.glob(os.path.join(adir, pkg + "_*.deb"))
    return c[0] if c else None


def files_of(deb):
    """Devuelve (ficheros_y_enlaces, directorios) relativos a la raiz."""
    out = subprocess.run(["dpkg-deb", "-c", deb], stdout=subprocess.PIPE,
                         text=True, check=True).stdout
    files, dirs = [], []
    for line in out.splitlines():
        m = re.match(r"^(\S+)\s+(\S+)\s+(\d+)\s+(\S+)\s+(\S+)\s+(.*)$", line)
        if not m:
            continue
        mode, rest = m.group(1), m.group(6)
        path = rest.split(" -> ", 1)[0].strip()
        path = path[2:] if path.startswith("./") else path.lstrip("/")
        if not path or ".." in path.split("/"):
            continue
        if mode.startswith("d"):
            dirs.append(path)
        else:
            files.append(path)
    return files, dirs


def main():
    root, adir = sys.argv[1], sys.argv[2]
    status_path = os.path.join(root, "var/lib/dpkg/status")
    status = open(status_path, encoding="utf-8", errors="replace").read()
    blocks = status.split("\n\n")
    quitados = 0
    missing = []
    for pkg in QUITAR:
        idx = [i for i, b in enumerate(blocks)
               if re.search(r"^Package: %s$" % re.escape(pkg), b, re.M)
               and "Status: install ok installed" in b]
        if not idx:
            continue                      # ya no esta (build repetido)
        deb = deb_for(pkg, adir)
        if deb is None:
            missing.append(pkg)
            continue
        files, dirs = files_of(deb)
        for rel in files:
            p = os.path.join(root, rel)
            try:
                if os.path.islink(p) or os.path.isfile(p):
                    os.unlink(p)
            except OSError as exc:
                print("  aviso: no se pudo borrar %s (%s)" % (rel, exc))
        for rel in sorted(dirs, key=lambda d: d.count("/"), reverse=True):
            try:
                os.rmdir(os.path.join(root, rel))
            except OSError:
                pass
        for i in reversed(idx):
            del blocks[i]
        quitados += 1
    if missing:
        print("AVISO: sin .deb en la cache (no se quitan):", " ".join(missing))
    # Saneado: quita de los Depends las clausulas que ya no cumple nadie
    # (p. ej. x11-xserver-utils -> cpp, que antiX-core no traia). Sin esto,
    # APT se niega a instalar nada nuevo en el sistema vivo.
    def parse_blocks(bl):
        inst = {}
        prov = set()
        for b in bl:
            m = re.search(r"^Package: (.+)$", b, re.M)
            if not m or "Status: install ok installed" not in b:
                continue
            name = m.group(1)
            d = {}
            for k in ("Depends", "Pre-Depends", "Provides"):
                mm = re.search(r"^%s: (.+)$" % k, b, re.M)
                d[k] = mm.group(1) if mm else ""
            inst[name] = d
            for p in d["Provides"].split(","):
                p = p.strip().split(" ")[0]
                if p:
                    prov.add(p)
        return inst, prov

    inst, prov = parse_blocks(blocks)
    saneados = 0
    for i, b in enumerate(blocks):
        m = re.search(r"^Package: (.+)$", b, re.M)
        if not m or m.group(1) not in inst:
            continue
        d = inst[m.group(1)]
        changed = False
        for field in ("Depends", "Pre-Depends"):
            if not d[field]:
                continue
            keep = []
            for clause in d[field].split(","):
                clause = clause.strip()
                if not clause:
                    continue
                alts = []
                for alt in clause.split("|"):
                    mm = re.match(r"\s*([a-z0-9][a-z0-9+.\-]+)", alt)
                    if mm:
                        alts.append(mm.group(1))
                if not alts or any(a in inst or a in prov for a in alts):
                    keep.append(clause)
                else:
                    changed = True
            if changed:
                nb = re.sub(r"^%s: .*$" % field, "%s: %s" % (field, ", ".join(keep)), b, count=1, flags=re.M)
                if not keep:
                    nb = re.sub(r"^%s: .*\n?" % field, "", nb, count=1, flags=re.M)
                blocks[i] = nb
                b = nb
        if changed:
            saneados += 1
    # dpkg exige una linea en blanco al final del status
    open(status_path, "w", encoding="utf-8").write("\n\n".join(blocks).rstrip("\n") + "\n\n")
    if saneados:
        print("Recorte: %d paquetes con dependencias saneadas" % saneados)
    # Restos en /var/lib/dpkg/info si existieran
    for pkg in QUITAR:
        for f in glob.glob(os.path.join(root, "var/lib/dpkg/info", pkg + ".*")):
            os.unlink(f)
    # Limpia cache de debs de los paquetes quitados
    for pkg in QUITAR:
        for d in glob.glob(os.path.join(adir, pkg + "_*.deb")):
            os.unlink(d)
    print("Recorte: %d paquetes quitados de la raiz" % quitados)


if __name__ == "__main__":
    main()
