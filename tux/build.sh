#!/bin/bash
# ---------------------------------------------------------------------------
# build.sh - Construye Tux Linux 1.0 (i386) a partir de antiX-26.1 386-core.
#
# Punto de partida (ya preparado en /tmp/antix):
#   /tmp/antix/antiX-26.1_386-core.iso        ISO oficial verificada
#   /tmp/antix/iso-tree/                      ISO extraido (sin antiX/linuxfs)
#   /tmp/antix/rootfs/                        sistema antiX + paquetes del
#                                             escritorio Tux (Xorg, IceWM, tint2,
#                                             jgmenu, conky, pcmanfm, falkon,
#                                             connman, dunst, python3-gi...)
#   /tmp/antix/host-tools/                    herramientas amd64 para generar
#                                             caches (gdk-pixbuf, iconos, mime)
#   /tmp/antix/isolinux-extract/              isohdpfx.bin (paquete isolinux)
#
# Uso:  bash tux/build.sh [directorio_trabajo] [ruta_iso_final]
# ---------------------------------------------------------------------------
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(dirname "$HERE")"
W="${1:-/tmp/antix}"
OUT="${2:-$ROOT/Tux-Linux-1.0-i386.iso}"
SYS="$ROOT/tools/sysroot"
R="$W/rootfs"
IT="$W/iso-tree"

log() { printf '\n==> %s\n' "$*"; }

export LD_LIBRARY_PATH="$SYS/usr/lib/x86_64-linux-gnu:$SYS/lib/x86_64-linux-gnu"
T64="$W/host-tools"
LD64="$T64/usr/lib/x86_64-linux-gnu/ld-linux-x86-64.so.2"
LP64="$T64/usr/lib/x86_64-linux-gnu:$T64/lib/x86_64-linux-gnu"
tool64() { env -i PATH=/usr/bin:/bin HOME=/tmp "$LD64" --library-path "$LP64" "$@"; }

# 0. ISO base: descarga y verificacion SHA-256 (build reproducible) --------------
# Si la ISO oficial no esta en el directorio de trabajo, se descarga de un
# espejo de antiX. Siempre se comprueba su SHA-256; si no coincide, el build
# se detiene (asi todos los builds parten de la misma ISO).
BASE_ISO="antiX-26.1_386-core.iso"
BASE_SHA256="5e07ed85acba1d2c33a7e41b089e80ce203eeb11d81af8c830e64e2e058ead7e"
BASE_URLS="
https://sourceforge.net/projects/antix-linux/files/Final/antiX-26.1/${BASE_ISO}/download
https://ftp.cica.es/mirrors/Linux/MX-ISOs/ANTIX/Final/antiX-26.1/${BASE_ISO}
https://mirror.it.ubc.ca/mxlinux-iso/ANTIX/Final/antiX-26.1/${BASE_ISO}
"
mkdir -p "$W"
if [ ! -f "$W/$BASE_ISO" ]; then
	log "Descargando la ISO base: $BASE_ISO"
	for url in $BASE_URLS; do
		if command -v curl >/dev/null 2>&1; then
			curl -fL --retry 2 -o "$W/$BASE_ISO.part" "$url" && break
		elif command -v wget >/dev/null 2>&1; then
			wget -t 2 -O "$W/$BASE_ISO.part" "$url" && break
		fi
		rm -f "$W/$BASE_ISO.part"
	done
	if [ ! -f "$W/$BASE_ISO.part" ]; then
		echo "ERROR: no se pudo descargar $BASE_ISO"
		exit 1
	fi
	mv "$W/$BASE_ISO.part" "$W/$BASE_ISO"
fi
log "Verificando el SHA-256 de la ISO base"
if ! echo "$BASE_SHA256  $W/$BASE_ISO" | sha256sum -c -; then
	echo "ERROR: $W/$BASE_ISO no coincide con el SHA-256 esperado ($BASE_SHA256)."
	echo "Borra el fichero y vuelve a ejecutar el build para descargarlo de nuevo."
	exit 1
fi

[ -d "$R/usr" ] || { echo "Falta el sistema base en $R"; exit 1; }
[ -f "$W/isolinux-extract/usr/lib/ISOLINUX/isohdpfx.bin" ] || {
	echo "Falta isohdpfx.bin (dpkg-deb -x isolinux.deb $W/isolinux-extract)"; exit 1; }

# 1. Usuario: demo -> tux (el usuario de la sesion viva) ----------------------
log "Ajustando el usuario de la sesion viva (tux)"
# demo -> tux en usuarios y en los grupos (video, audio, sudo...)
for f in passwd shadow group gshadow; do
	[ -f "$R/etc/$f" ] && sed -i 's/\bdemo\b/tux/g' "$R/etc/$f"
done
sed -i 's#^\(tux:x:1000:1000::\)/home/[^:]*:#\1/home/tux:#' "$R/etc/passwd"
# El home lo crea live-init desde /etc/skel al arrancar la sesion viva
rm -rf "$R/home/demo" "$R/home/tux"
mkdir -p "$R/home"
# contraseña de la sesion viva: live
HASH="$(openssl passwd -6 live 2>/dev/null || true)"
if [ -n "$HASH" ] && grep -q '^tux:' "$R/etc/shadow"; then
	awk -F: -v OFS=: -v h="$HASH" '$1=="tux"{$2=h} {print}' "$R/etc/shadow" > "$R/etc/shadow.tmp"
	mv "$R/etc/shadow.tmp" "$R/etc/shadow"
	chmod 640 "$R/etc/shadow"
fi
sed -i 's/^root:[^:]*:/root:$6$TuxLinux1.0$disabled:/' /dev/null 2>/dev/null || true

# 1b. Raiz unificada: /lib, /bin y /sbin deben ser enlaces a usr/ --------------
log "Comprobando la raiz unificada (/lib -> usr/lib)"
for d in lib bin sbin; do
	if [ ! -L "$R/$d" ] && [ -d "$R/$d" ]; then
		cp -a "$R/$d/." "$R/usr/$d/" 2>/dev/null || true
		rm -rf "$R/$d"
		ln -s "usr/$d" "$R/$d"
	fi
done
[ -L "$R/lib" ] || { echo '/lib debe ser un enlace a usr/lib'; exit 1; }

# 1c. Recorte: fuera los programas que no son basicos (xarchiver, mousepad,
# jgmenu, gvfs/udisks2...). Se pueden instalar desde la Tienda Tux.
log "Recortando programas no basicos"
if [ -d "$W/apt/cache/archives" ]; then
	python3 "$ROOT/tools/tux-recorte.py" "$R" "$W/apt/cache/archives"
	# La Calculadora (galculator + libquadmath0) se queda en la imagen
	python3 "$ROOT/tools/tux-reponer.py" "$R" "$W/apt/cache/archives"
else
	echo "AVISO: sin cache de .deb; no se aplica el recorte"
fi

# 1d. Wine: ejecutar programas de Windows (.exe) --------------------------------
# Los .deb de wine, wine32, libwine, fonts-wine y sus dependencias se
# descargan con APT para i386 (ver README: /tmp/antix/apt/wine-debs).
if [ -d "$W/apt/wine-debs" ] && ls "$W/apt/wine-debs"/*.deb >/dev/null 2>&1; then
	log "Instalando Wine (programas de Windows .exe)"
	python3 "$ROOT/tools/tux-wine.py" "$R" "$W/apt/wine-debs"
else
	echo "AVISO: sin $W/apt/wine-debs; el ISO no llevara Wine"
fi

# 2. Capa de Tux ---------------------------------------------------------------
log "Aplicando la capa de Tux (escritorio, apps, tema, iconos)"
chmod u+w "$R/etc/sudoers.d/tux" "$R/etc/sudoers.d" "$R/etc/shadow" 2>/dev/null || true
# Los directorios del overlay deben ser 755 (si no, la raiz del ISO sale 700
# y el login de tux falla con "no shell: Permission denied").
find "$HERE/overlay" -type d -exec chmod 755 {} +
cp -a "$HERE/overlay/." "$R/"
# Entorno de Windows ya creado en QEMU (opcional): tux-exe lo copia a ~/.wine
# la primera vez, sin esperar a que Wine lo cree (mas rapido, menos RAM).
if [ -d "$W/wine-prefix/drive_c" ]; then
	mkdir -p "$R/usr/share/tux/wine-prefix"
	cp -a "$W/wine-prefix/." "$R/usr/share/tux/wine-prefix/"
fi
# Asociacion de .exe/.msi/.bat/.com con Wine (tux-exe.desktop) y de .apk con
# tux-apk.desktop en mimeinfo.cache (por si no hay update-desktop-database).
python3 - "$R/usr/share/applications/mimeinfo.cache" <<'PY'
import sys
p = sys.argv[1]
mapping = {
    "application/x-msdownload": "tux-exe.desktop",
    "application/x-msi": "tux-exe.desktop",
    "application/x-ms-dos-executable": "tux-exe.desktop",
    "application/x-bat": "tux-exe.desktop",
    "application/vnd.android.package-archive": "tux-apk.desktop",
}
try:
    lines = open(p, encoding="utf-8").read().splitlines()
except OSError:
    lines = []
out, have = [], {}
for l in lines:
    if "=" in l and l.split("=", 1)[0] in mapping:
        k, v = l.split("=", 1)
        app = mapping[k]
        apps = [a for a in v.split(";") if a and a != app] + [app]
        have[k] = k + "=" + ";".join(apps) + ";"
    else:
        out.append(l)
for m, app in mapping.items():
    if m not in have:
        out.append("%s=%s;" % (m, app))
open(p, "w", encoding="utf-8").write("\n".join(out) + "\n")
PY
mkdir -p "$R/usr/share/fonts/truetype/tux"
shopt -s nullglob
for f in "$ROOT"/assets/fonts/NotoSans-*.ttf; do cp -f "$f" "$R/usr/share/fonts/truetype/tux/"; done
shopt -u nullglob
# El synaptics.conf de antiX no sirve: el driver synaptics no esta instalado y
# el touchpad usa libinput (ver overlay/etc/X11/xorg.conf.d/50-tux-touchpad.conf).
rm -f "$R/etc/X11/xorg.conf.d/synaptics.conf"
if [ -f "$ROOT/assets/tux-wallpaper.png" ]; then
	python3 "$ROOT/tools/tux-icons.py" "$R" >/dev/null
else
	echo "AVISO: sin assets; se conservan los iconos del overlay"
fi
if [ -f "$ROOT/assets/tux-wallpaper.png" ]; then
	python3 "$ROOT/tools/tux-wallpapers.py" "$R/usr/share/tux/wallpapers"
else
	echo "AVISO: sin assets/tux-wallpaper.png; se conservan los fondos del overlay"
fi
# Botones de ventana estilo Windows 7 (Aero) para el tema IceWM Tux
python3 "$ROOT/tools/tux-win7-buttons.py" "$R/usr/share/icewm/themes/Tux" >/dev/null

# Carpetas personales en español (esqueleto y usuario)
for d in Escritorio Documentos Descargas Imágenes Música Vídeos Plantillas Público; do
	mkdir -p "$R/etc/skel/$d"
done
mkdir -p "$R/etc/skel/Documentos/Proyectos"
printf 'Bienvenido a Tux Linux 1.0\n\nTus carpetas estan en espanol: Documentos, Descargas, Imagenes, Musica y Videos.\n' \
	> "$R/etc/skel/Documentos/LEEME.txt"

# Registrar el paquete tux-linux en dpkg para que apt-get upgrade lo actualice
# desde el repositorio Tux (GitHub Pages). Los archivos ya estan copiados por
# la capa de Tux; aqui solo se anota la version instalada.
if ! grep -q '^Package: xserver-xorg-legacy$' "$R/var/lib/dpkg/status" 2>/dev/null; then
	cat >> "$R/var/lib/dpkg/status" <<'DPKGEOF'

Package: xserver-xorg-legacy
Status: install ok installed
Priority: optional
Section: x11
Installed-Size: 48
Maintainer: Debian X Strike Force <debian-x@lists.debian.org>
Architecture: i386
Version: 2:21.1.16-1.3+deb13u4
Description: setuid root Xorg server wrapper
 Xorg.wrap: permite lanzar Xorg como root (necesario para el driver vesa
 en el modo seguro de video).
DPKGEOF
fi
if ! grep -q '^Package: tux-linux$' "$R/var/lib/dpkg/status" 2>/dev/null; then
	cat >> "$R/var/lib/dpkg/status" <<'DPKGEOF'

Package: tux-linux
Status: install ok installed
Priority: optional
Section: misc
Maintainer: Pedro Jose Alvarez <pedrojosealvarezgutierrez2005-art@users.noreply.github.com>
Architecture: all
Version: 1.0-8
Description: Tux Linux overlay files (scripts, menu, config)
 Tux Linux 1.0 specific scripts, IceWM menu and configuration files.
DPKGEOF
else
	# El ISO base ya trae la ficha de tux-linux: se pone al dia su version
	sed -i '/^Package: tux-linux$/,/^$/ s/^Version: .*/Version: 1.0-8/' "$R/var/lib/dpkg/status"
fi
# Saneado de /var/lib/dpkg/status: quita lineas de Conffiles sin md5
# (p. ej. " /etc/vdpau_wrapper.cfg"), que rompen dpkg y apt en el sistema vivo.
python3 - "$R/var/lib/dpkg/status" <<'PY'
import re, sys
p = sys.argv[1]
s = open(p, encoding="utf-8", errors="replace").read()
out, fixed = [], 0
for b in s.split("\n\n"):
    lines, res, cf, inc = b.split("\n"), [], ["Conffiles:"], False
    for l in lines:
        if l.startswith("Conffiles:"):
            inc = True
            continue
        if inc and (l.startswith(" ") or l.startswith("\t")):
            t = l.split()
            if len(t) == 2 and re.fullmatch(r"[0-9a-f]{32}", t[1]):
                cf.append(l)
            else:
                fixed += 1
            continue
        if inc:
            inc = False
            if len(cf) > 1:
                res.extend(cf)
        res.append(l)
    if inc and len(cf) > 1:
        res.extend(cf)
    out.append("\n".join(res))
if fixed:
    open(p, "w", encoding="utf-8").write("\n\n".join(out).rstrip("\n") + "\n\n")
    print("Status de dpkg saneado: %d lineas de Conffiles quitadas" % fixed)
PY

# Permisos de ejecutables
chmod 755 "$R"/usr/local/bin/tux-* "$R"/usr/local/bin/tux/* "$R"/etc/sv/connman/run "$R"/etc/sv/getty-tty1/run "$R"/etc/sv/tux-zram/run
chmod 755 "$R/etc/skel/.xinitrc" "$R/etc/skel/.profile" 2>/dev/null || true
chmod 440 "$R/etc/sudoers.d/tux"
# Xorg.wrap (xserver-xorg-legacy) setuid root: solo lo usa el modo seguro de
# video (xorg=safe) para arrancar Xorg como root con el driver vesa.
chmod 4755 "$R/usr/lib/xorg/Xorg.wrap" 2>/dev/null || true
[ -f "$R/usr/lib/tux/tuxlib.py" ] && chmod 644 "$R/usr/lib/tux/tuxlib.py"

# Binarios con setuid: dpkg-deb -x sin root pierde el bit setuid y sudo/su
# dejaban de funcionar en el sistema live (connmanctl, brillo, modo ligero...)
for b in sudo su passwd chsh chfn newgrp gpasswd mount umount fusermount fusermount3 \
         ping ping6 pkexec runuser wall write chage expiry; do
	for d in "$R/usr/bin" "$R/bin" "$R/usr/sbin" "$R/sbin"; do
		[ -f "$d/$b" ] && chmod u+s "$d/$b"
	done
done
# Comprobacion: sin el bit setuid, sudo/su/passwd/mount dejan de funcionar en
# el sistema vivo (y con ellos Wi-Fi en Centro Tux, apagar, brillo...).
for b in "$R/usr/bin/sudo" "$R/usr/bin/su" "$R/usr/bin/passwd" "$R/usr/bin/mount"; do
	[ -f "$b" ] || continue
	if [ ! -u "$b" ]; then echo "ERROR: $b pierde el bit setuid"; exit 1; fi
done

HOST_ARCH="$(dpkg --print-architecture 2>/dev/null || uname -m)"

# Funcion auxiliar: instala paquetes en el rootfs via chroot (solo si el host
# es i386 y chroot funciona). Monta proc/dev/sys y gestiona resolv.conf.
chroot_install() {
    local logfile="/tmp/antix/$1"; shift
    local pkgs="$*"
    if [ "$HOST_ARCH" != "i386" ] && [ "$HOST_ARCH" != "i686" ]; then
        echo "AVISO: host no es i386; no se instala: $pkgs"
        return 0
    fi
    if ! chroot "$R" /bin/true >/dev/null 2>&1; then
        echo "AVISO: chroot no funciona; no se instala: $pkgs"
        return 0
    fi
    local resolv_target=""
    if [ -L "$R/etc/resolv.conf" ]; then
        resolv_target="$(readlink "$R/etc/resolv.conf")"
        rm -f "$R/etc/resolv.conf"
    fi
    [ -f /etc/resolv.conf ] && cp -L /etc/resolv.conf "$R/etc/resolv.conf" 2>/dev/null || true
    mkdir -p "$R/proc" "$R/dev" "$R/sys"
    mount --bind /proc "$R/proc" 2>/dev/null || true
    mount --bind /dev "$R/dev" 2>/dev/null || true
    mount --bind /sys "$R/sys" 2>/dev/null || true
    if DEBIAN_FRONTEND=noninteractive chroot "$R" apt-get install -y --no-install-recommends $pkgs \
        >"$logfile" 2>&1; then
        echo "Instalado: $pkgs"
    else
        echo "AVISO: primer intento fallo; actualizando listas de apt"
        DEBIAN_FRONTEND=noninteractive chroot "$R" apt-get update >>"$logfile" 2>&1 || true
        if DEBIAN_FRONTEND=noninteractive chroot "$R" apt-get install -y --no-install-recommends $pkgs \
            >>"$logfile" 2>&1; then
            echo "Instalado tras apt-get update: $pkgs"
        else
            echo "AVISO: no se pudo instalar: $pkgs (ver $logfile)"
        fi
    fi
    umount "$R/sys" 2>/dev/null || true
    umount "$R/dev" 2>/dev/null || true
    umount "$R/proc" 2>/dev/null || true
    rm -f "$R/etc/resolv.conf"
    [ -n "$resolv_target" ] && ln -s "$resolv_target" "$R/etc/resolv.conf"
    return 0
}

mkdir -p /tmp/antix

# 2e. Navegador Falkon (ultraligero) en el rootfs -----------------------------
log "Comprobando/instalando Falkon (navegador ultraligero)"
if [ ! -x "$R/usr/bin/falkon" ]; then
    chroot_install "falkon-install.log" falkon
fi
if [ -x "$R/usr/bin/falkon" ]; then
    echo "Falkon disponible en el rootfs"
else
    echo "AVISO: Falkon no instalado; tux-navegador avisara y abrira la Tienda"
fi

# 2f. Kit de desarrollo ligero + diccionarios en espanol ----------------------
# Sin python3-venv ni tmux (se pueden instalar desde la Tienda Tux).
log "Instalando kit de desarrollo ligero (geany, git, python3, ...)"
if [ ! -x "$R/usr/bin/geany" ]; then
    chroot_install "devtools-install.log" geany git python3 curl wget hunspell-es aspell-es
    chroot_install "neofetch-install.log" neofetch
fi

# 2g. Apps de oficina, PDF, video, imagenes y copia de seguridad ----------------
# LibreOffice completo (suite de oficina), MuPDF (lector PDF ligero), mpv
# (audio y video ligero), gpicview (visor de imagenes) y rsync (tux-backup).
log "Instalando LibreOffice, mpv, MuPDF, gpicview y rsync"
if [ ! -x "$R/usr/bin/libreoffice" ] || [ ! -x "$R/usr/bin/mpv" ] || \
   [ ! -x "$R/usr/bin/mupdf" ] || [ ! -x "$R/usr/bin/gpicview" ] || \
   [ ! -x "$R/usr/bin/rsync" ]; then
    chroot_install "apps-install.log" libreoffice libreoffice-gtk3 libreoffice-l10n-es mupdf mpv gpicview rsync
fi
for p in libreoffice mpv mupdf gpicview rsync; do
    if [ -x "$R/usr/bin/$p" ]; then echo "Disponible: $p"
    else echo "AVISO: $p no instalado (se puede instalar desde la Tienda Tux)"; fi
done

# 3. Menu de escritorio limpio: solo se ven las apps de Tux de serie. Las demas
# (herramientas de antiX, conky, tint2, pcmanfm...) quedan ocultas. Lo que se
# instale con la Tienda Tux aparece solo en el menu.
log "Ordenando el menu de aplicaciones"
for f in "$R"/usr/share/applications/*.desktop; do
	b="$(basename "$f")"
	case "$b" in tux-*) continue ;; esac
	grep -q '^NoDisplay=' "$f" && sed -i 's/^NoDisplay=.*/NoDisplay=true/' "$f" || echo "NoDisplay=true" >> "$f"
done

# 4. Servicios runit: ConnMan en lugar de dhcpcd --------------------------------
log "Configurando servicios runit (ConnMan, entrada automatica)"
ln -sfn ../../../sv/connman "$R/etc/runit/runsvdir/default/connman"
# seatd es OBLIGATORIO: el Xorg 21.1.16 de antiX-26 usa libseat para coger la
# consola y los dispositivos de entrada. Sin seatd, el escritorio sale pero el
# teclado y el raton no responden y Ctrl+Alt+F2 no funciona.
ln -sfn ../../../sv/seatd "$R/etc/runit/runsvdir/default/seatd"
# Swap comprimido (zram + lz4): ~512 MiB (50 % de la RAM) que ocupan ~2-3 veces menos RAM
ln -sfn ../../../sv/tux-zram "$R/etc/runit/runsvdir/default/tux-zram"
rm -f "$R/etc/runit/runsvdir/default/dhcpcd"
chmod 755 "$R/etc/sv/connman/run" "$R/etc/sv/getty-tty1/run" "$R/etc/sv/tux-zram/run"
# Menos procesos en reposo: tty1 (escritorio) y tty2 (consola de texto).
# seatd se queda (ver arriba): lo necesita Xorg, no solo Wayland.
for t in getty-tty3 getty-tty4 getty-tty5 getty-tty6 getty-ttyS0 getty-ttyv0; do
	rm -f "$R/etc/runit/runsvdir/default/$t"
done

# Deshabilitar servicios pesados que no se usan en hardware antiguo (1 GB RAM):
# Bluetooth y la cola de impresion (CUPS) consumen RAM y CPU en reposo.
# Se quitan de runit (init por defecto) y de sysvinit, por si se arranca
# con ese init. Los paquetes siguen instalados por si se necesitan despues.
for svc in bluetooth cups; do
	rm -f "$R/etc/runit/runsvdir/default/$svc"
	for rc in 2 3 4 5; do
		rm -f "$R/etc/rc${rc}.d/"*"${svc}"* 2>/dev/null || true
	done
done
mkdir -p "$R/run/connman"
[ -e "$R/etc/resolv.conf" ] && [ ! -L "$R/etc/resolv.conf" ] && rm -f "$R/etc/resolv.conf"
ln -sfn /run/connman/resolv.conf "$R/etc/resolv.conf"

# 4b. Indice de la Tienda: todos los paquetes del repositorio para buscar al
# instante (sin ejecutar apt-cache en el equipo, que en un Atom N270 tarda).
if [ -d "$W/apt/live-lists" ]; then
	log "Generando el indice de la Tienda (todos los paquetes)"
	python3 "$ROOT/tools/tux-indice-tienda.py" "$W/apt/live-lists" \
		"$R/usr/share/tux/tienda/indice.txt.gz" || true
fi

# 4c. Idiomas: solo español e inglés (ahorra ~120 MB en el ISO y en cache)
log "Recortando idiomas no usados (solo es/en)"
for d in "$R"/usr/share/locale/*; do
	[ -d "$d" ] || continue
	b="$(basename "$d")"
	case "$b" in en|en_*|es|es_*|C|POSIX) continue ;; esac
	rm -rf "$d"
done
for d in "$R"/usr/share/man/*; do
	[ -d "$d" ] || continue
	b="$(basename "$d")"
	case "$b" in man*|en|en_*|es|es_*) continue ;; esac
	rm -rf "$d"
done
rm -rf "$R"/usr/share/locale/locale.alias 2>/dev/null || true
# Ayuda localizada: solo es/en
for d in "$R"/usr/share/help/*; do
	[ -d "$d" ] || continue
	b="$(basename "$d")"
	case "$b" in C|en|en_*|es|es_*) continue ;; esac
	rm -rf "$d"
done

# 5. Caches del sistema (iconos, gdk-pixbuf, mime, esquemas GSettings) ---------
log "Generando caches (gdk-pixbuf, iconos, mime, esquemas)"
PBDIR="$R/usr/lib/i386-linux-gnu/gdk-pixbuf-2.0/2.10.0"
if [ -f "$W/loaders.amd64.cache" ]; then
	python3 - "$W/loaders.amd64.cache" "$PBDIR/loaders.cache" "$PBDIR/loaders" <<'PY'
import os, re, sys
src, dst, ldir = sys.argv[1:4]
have = set(os.listdir(ldir))
out = []
for block in open(src, encoding="utf-8").read().strip().split("\n\n"):
    m = re.search(r'libpixbufloader[_-]?([a-z0-9]+)\.so', block)
    if m and ("libpixbufloader-%s.so" % m.group(1)) not in have and \
             ("libpixbufloader_%s.so" % m.group(1)) not in have:
        continue
    block = re.sub(r'"[^"]*/gdk-pixbuf[^"]*/(libpixbufloader[_-]?[a-z0-9]+\.so)"',
                   r'"/usr/lib/i386-linux-gnu/gdk-pixbuf-2.0/2.10.0/loaders/\1"', block)
    out.append(block)
open(dst, "w", encoding="utf-8").write("\n\n".join(out) + "\n")
print("loaders.cache:", len(out), "modulos")
PY
fi
if [ -x "$LD64" ]; then
	tool64 "$T64/usr/bin/glib-compile-schemas" --targetdir="$R/usr/share/glib-2.0/schemas" \
		"$R/usr/share/glib-2.0/schemas" 2>/dev/null || true
	tool64 "$T64/usr/bin/update-mime-database" "$R/usr/share/mime" 2>/dev/null || true
	tool64 "$T64/usr/bin/update-desktop-database" "$R/usr/share/applications" 2>/dev/null || true
	for t in TuxIcons Adwaita hicolor; do
		[ -d "$R/usr/share/icons/$t" ] && \
			tool64 "$T64/usr/bin/gtk-update-icon-cache" -f -t -q "$R/usr/share/icons/$t" 2>/dev/null || true
	done
	FONTCONFIG_FILE="$R/etc/fonts/fonts.conf" tool64 "$T64/usr/bin/fc-cache" -f \
		"$R/usr/share/fonts/truetype" 2>/dev/null || true
fi

# Limpieza (se conservan las listas de APT para que la Tienda Tux abra
# con el catalogo listo sin tener que descargarlo en cada arranque vivo)
rm -rf "$R"/tmp/* "$R"/var/cache/apt/archives/*.deb 2>/dev/null || true
# Listas de APT generadas con las MISMAS fuentes (URL) que usa el sistema
# vivo (live-lists; ver apt/sources-live.list); si no, APT no las reconoce.
SRCLISTS=""
[ -d "$W/apt/live-lists" ] && SRCLISTS="$W/apt/live-lists"
[ -z "$SRCLISTS" ] && [ -d "$W/apt/state/lists" ] && SRCLISTS="$W/apt/state/lists"
if [ -n "$SRCLISTS" ]; then
	rm -rf "$R"/var/lib/apt/lists/* 2>/dev/null || true
	cp -a "$SRCLISTS/." "$R/var/lib/apt/lists/" 2>/dev/null || true
	rm -rf "$R"/var/lib/apt/lists/partial/* "$R"/var/lib/apt/lists/lock 2>/dev/null || true
fi
: > "$R/etc/tux-version" 2>/dev/null || true
echo "1.0" > "$R/etc/tux-version"
rm -f "$R/etc/tux-version"

# 6. Menu de arranque (BIOS syslinux + rotulos UEFI) ---------------------------
log "Preparando el menu de arranque y metadatos"
cp "$HERE/iso/isolinux.cfg" "$IT/boot/isolinux/isolinux.cfg"
cp "$HERE/iso/isolinux.cfg" "$IT/boot/syslinux/syslinux.cfg"
rm -f "$IT/boot/isolinux/isolinux.cat" "$IT/boot/isolinux/boot.cat"
printf 'Tux Linux 1.0 (Pingüino) - 2026-12-21\n' > "$IT/.disk/info"
printf 'Tux Linux 1.0 i386 - 21 December 2026\n' > "$IT/version"
cp "$HERE/iso/README.txt" "$IT/README.txt"
# Rotulos del menu GRUB/UEFI
for f in "$IT"/boot/grub/config/*.cfg; do
	sed -i -e 's/antiX-26\.1_386-core (Stephen Kapos)/Tux Linux 1.0/g' \
	       -e 's/antiX-26\.1_386-core/Tux Linux 1.0/g' \
	       -e 's/antiX-26\.1/Tux Linux 1.0/g' "$f" 2>/dev/null || true
done
# Quitar idiomas del menu gfxboot que no sean es/en (el menu BIOS es propio)
rm -rf "$IT/boot/grub/config/locale"/*.mo 2>/dev/null || true

# 7. Sistema de archivos squashfs ----------------------------------------------
log "Comprimiendo el sistema de archivos (zstd; tarda unos minutos)"
rm -f "$W/linuxfs.new"
"$SYS/usr/bin/mksquashfs" "$R" "$W/linuxfs.new" -noappend -comp zstd \
	-Xcompression-level 15 -b 262144 -all-root -no-xattrs -processors "$(nproc)" -no-progress
rm -f "$IT/antiX/linuxfs"
mv "$W/linuxfs.new" "$IT/antiX/linuxfs"
( cd "$IT/antiX" && md5sum linuxfs > linuxfs.md5 )

# 8. md5sum y ISO hibrida (BIOS + UEFI) ----------------------------------------
log "Generando md5sum.txt"
( cd "$IT" && find . -type f ! -name md5sum.txt ! -name boot.cat -print0 \
		| sort -z | xargs -0 md5sum > md5sum.txt 2>/dev/null || true )

log "Creando la imagen ISO final: $OUT"
rm -f "$OUT"
"$SYS/usr/bin/xorriso" -as mkisofs \
	-r -J -joliet-long -l -iso-level 3 \
	-isohybrid-mbr "$W/isolinux-extract/usr/lib/ISOLINUX/isohdpfx.bin" \
	-partition_offset 16 -A "Tux Linux 1.0" -V "Tux Linux 1.0 i386" \
	-b boot/isolinux/isolinux.bin -c boot/isolinux/boot.cat -no-emul-boot \
	-boot-load-size 4 -boot-info-table \
	-eltorito-alt-boot -e boot/grub/efi.img -no-emul-boot \
	-isohybrid-gpt-basdat \
	-o "$OUT" "$IT" 2>&1 | tail -3

( cd "$(dirname "$OUT")" && md5sum "$(basename "$OUT")" > "$(basename "$OUT").md5" \
	&& sha256sum "$(basename "$OUT")" > "$(basename "$OUT").sha256" )
log "Listo: $OUT ($(du -h "$OUT" | cut -f1))"
cat "$OUT.md5" "$OUT.sha256"
