# Tux Linux 1.0

Distro ligera basada en antiX-26.1 (Debian 13 trixie) para Acer Aspire One AOA150
(1 GB RAM, 32 bits / i386).

## Descarga

El ISO esta en la seccion Releases.

- MD5: c33c9dcb61b1d09914aa29266a953c13
- SHA-256: 7f39fa7f26542750535e915eee2ec086898ee95235fc780f40cbcf86b0921e1d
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
4. Se configuran servicios runit (ConnMan en lugar de dhcpcd, zRAM con lz4 y
   seatd; seatd es necesario para que Xorg tenga teclado, raton y consola).
5. Se recortan idiomas a solo espanol e ingles (locale, man, help).
6. Se generan caches (iconos, gdk-pixbuf, mime, esquemas GSettings).
7. Se comprime el sistema de archivos con mksquashfs (zstd, nivel 15).
8. Se crea la ISO hibrida (BIOS + UEFI) con xorriso.

Herramientas usadas: bash, python3, mksquashfs, xorriso, dpkg-deb, openssl.
Los iconos, fondos y botones de ventana se generan con scripts Python propios
(tools/tux-icons.py, tools/tux-wallpapers.py, tools/tux-win7-buttons.py).

## Arranque en el Acer Aspire One

El menu de arranque tiene cuatro opciones:

- Tux Linux 1.0 (escritorio): arranque normal.
- Tux Linux 1.0 - modo seguro de video (vesa): usa el driver vesa (Xorg como
  root) si el escritorio no arranca bien.
- Tux Linux 1.0 - consola (sin escritorio): consola de texto (usuario tux,
  contrasena live) para diagnosticos.
- Comprobar la memoria (memtest).

## Revision 2026-12-23

- Corregido: el escritorio salia pero el teclado y el raton no respondian y
  Ctrl+Alt+F2 no hacia nada. Causa: faltaba el servicio seatd y el Xorg de
  antiX-26 lo necesita para coger la consola y los dispositivos de entrada.
- Corregido: el modo seguro de video (vesa) fallaba con "no screens found".
  Ahora Xorg arranca como root solo en ese modo (Xorg.wrap de
  xserver-xorg-legacy).
- La opcion de consola ya no abre el escritorio (parametro tux.consola).
- Comprobado en QEMU: teclado, raton, Ctrl+Alt+T, Ctrl+Alt+F2, modo seguro y
  consola. En el Acer real falta confirmarlo.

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
