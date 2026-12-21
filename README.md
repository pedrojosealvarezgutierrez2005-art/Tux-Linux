# Tux Linux 1.0

Distro ligera basada en antiX-26.1 (Debian 13 trixie) para Acer Aspire One AOA150
(1 GB RAM, 32 bits / i386).

## Descarga

El ISO esta en la seccion Releases.

- MD5: 98834bbb1d4811a999d61f0df98d8935
- SHA-256: 14846b16b9f2ab86ce5d03fec17f39bfa2d90975a04eef38b03c27b28ffb0202
- Descarga: https://github.com/pedrojosealvarezgutierrez2005-art/Tux-Linux/releases/download/v1.0/Tux-Linux-1.0-i386.iso

## Como se construyo la ISO

Tux Linux NO se hizo con mkusb, Remastersys ni Refracta. Se construyo a partir
de la ISO oficial de antiX-26.1 386-core con un script propio: tux/build.sh.

Pasos principales del script:

1. Se parte del sistema base antiX (rootfs) y se cambia el usuario demo a tux.
2. Se recortan programas no basicos (xarchiver, mousepad, jgmenu, gvfs/udisks2,
   gnupg, etc.) usando tools/tux-recorte.py; la Calculadora se mantiene.
3. Se aplica la capa de Tux: copia de tux/overlay/ (scripts, menu IceWM,
   configuracion, tema) sobre el sistema base.
4. Se configuran servicios runit (ConnMan en lugar de dhcpcd, zRAM con lz4).
5. Se recortan idiomas a solo espanol e ingles (locale, man, help).
6. Se generan caches (iconos, gdk-pixbuf, mime, esquemas GSettings).
7. Se comprime el sistema de archivos con mksquashfs (zstd, nivel 15).
8. Se crea la ISO hibrida (BIOS + UEFI) con xorriso.

Herramientas usadas: bash, python3, mksquashfs, xorriso, dpkg-deb, openssl.
Los iconos, fondos y botones de ventana se generan con scripts Python propios
(tools/tux-icons.py, tools/tux-wallpapers.py, tools/tux-win7-buttons.py).

## Programas incluidos por defecto

Entorno grafico: Xorg, IceWM, tint2 (barra), dunst (notificaciones), pcmanfm
(gestor de archivos), conky (monitor del sistema, se puede apagar con Modo ligero).

Aplicaciones Tux: Calculadora, Tienda (70 784 paquetes), Asistente, Tux Enlace,
Centro de control, Terminal, Captura de pantalla, Navegador (NetSurf),
Administrador de archivos, Bienvenida.

Sistema: ConnMan (red), zRAM (swap comprimido), sudo, bash, python3, apt.

Lo que NO se incluye por defecto (se instala desde la Tienda): xarchiver,
mousepad, jgmenu, gvfs/udisks2, gnupg, correctores ortograficos.

## Rendimiento en Acer Aspire One AOA150

Medido en QEMU con 1024 MB de RAM:

| Sistema | RAM en reposo |
|---|---|
| antiX-26.1 386-core (base) | ~152 MB |
| Tux Linux 1.0 (con Conky) | ~222 MB |
| Tux Linux 1.0 (Conky apagado) | ~219 MB |

CPU objetivo: Intel Atom N270 (32 bits). ISO final: 755 MB.

![Escritorio de Tux Linux](screenshots/escritorio.png)

![Uso de RAM](screenshots/ram.png)

## Actualizaciones

Tux Linux incluye un repositorio apt propio (GitHub Pages).

- URL del repo apt: https://pedrojosealvarezgutierrez2005-art.github.io/Tux-Linux
- Paquete: tux-linux (contiene los scripts y configuracion de Tux).

Para actualizar:

    tux-actualizar

O manualmente: sudo apt-get update && sudo apt-get upgrade.

Las nuevas versiones del ISO se publican en Releases.

## Soporte

- Issues del proyecto: https://github.com/pedrojosealvarezgutierrez2005-art/Tux-Linux/issues
- Sistema base (antiX/Debian): foros de antiX (antixforum.com) y documentacion de Debian.
- Hardware (Acer Aspire One): foros de antiX, que tienen mucha info sobre este modelo.

## Contacto y donaciones

- Telegram: https://t.me/Peterjosep
- Se aceptan donaciones para apoyar el desarrollo de Tux Linux.

## Licencia

Basado en antiX (Debian). Los scripts y configuracion propios de Tux Linux se
distribuyen tal cual, sin garantia.
