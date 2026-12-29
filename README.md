# Tux Linux 1.0

Distro ligera basada en antiX-26.1 (Debian 13 trixie) para Acer Aspire One AOA150
(1 GB RAM, 32 bits / i386).

## Descarga

El ISO esta en la seccion Releases.

- MD5: 944f360b1e9b69465bf8aaf3f5a5f352
- SHA-256: 237ca85d6f82134e1a636a0b16069ad8f2cae5cf395ce777a5139d6e839f1bf7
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
3b. Se instala Wine 10.0 (wine, wine32, libwine, fonts-wine y dependencias
   i386) con tools/tux-wine.py, con el lanzador tux-exe y la asociacion de
   .exe/.msi/.bat/.com con Wine. Si falta /tmp/antix/apt/wine-debs, el ISO
   sale sin Wine.
4. Se configuran servicios runit (ConnMan en lugar de dhcpcd, zRAM con lz4 y
   seatd; seatd es necesario para que Xorg tenga teclado, raton y consola).
5. Se recortan idiomas a solo espanol e ingles (locale, man, help).
6. Se generan caches (iconos, gdk-pixbuf, mime, esquemas GSettings).
7. Se comprime el sistema de archivos con mksquashfs (zstd, nivel 15).
8. Se crea la ISO hibrida (BIOS + UEFI) con xorriso.

Herramientas usadas: bash, python3, mksquashfs, xorriso, dpkg-deb, openssl.
El indice de la Tienda lo genera tools/tux-indice-tienda.py; los paquetes de
Wine se descargan con APT para i386 en /tmp/antix/apt/wine-debs.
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

## Revision 2026-12-29: Wine (programas .exe)

- Wine 10.0 de serie (32 bits): programas de Windows de 32 bits. Doble clic en
  un .exe (o .msi, .bat, .com, .scr) desde Archivos lo abre con Wine; tambien
  `tux-exe programa.exe`, `tux-exe --config` (winecfg) y `tux-exe --carpeta`
  (unidad C: de Wine).
- La primera vez crea ~/.wine (1-3 minutos en el Atom N270; avisa con una
  notificacion) y no pregunta por Mono ni Gecko. En QEMU (1024 MB) probado con
  notepad.exe: abre el Bloc de notas en espanol. Durante la creacion de ~/.wine
  la RAM llega a ~860 MB de 1024 y se usa el zram.
- Limites: no funcionan programas de 64 bits (sistema de 32 bits), ni los que
  piden .NET moderno, ni juegos 3D pesados; con 1 GB de RAM los programas
  grandes van lentos.
- El ISO pasa de 755 MB a 966 MB (Wine ocupa ~650 MB instalado).
- Paquete tux-linux 1.0-3 en el repo apt (lleva tux-exe, tux-exe.desktop,
  mimeapps.list e indice de la Tienda regenerado con 70 776 paquetes).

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

Aplicaciones Tux: Calculadora, Tienda (70 776 paquetes), Asistente, Tux Enlace,
Centro de control, Terminal, Captura de pantalla, Navegador (NetSurf),
Administrador de archivos, Bienvenida.

Windows: Wine 10.0 (32 bits) con el lanzador tux-exe para programas .exe.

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

CPU objetivo: Intel Atom N270 (32 bits). ISO final: 966 MB.

![Escritorio de Tux Linux](screenshots/escritorio.png)

![Uso de RAM](screenshots/ram.png)

## Programas de Windows (.exe)

Tux Linux trae Wine 10.0 (wine, wine32, libwine, fonts-wine) para ejecutar
programas de Windows de 32 bits.

- Doble clic en un .exe desde Archivos (o boton derecho > Abrir con Wine).
  Tambien .msi, .bat, .com y .scr.
- En la terminal: `tux-exe programa.exe`, `wine programa.exe`,
  `tux-exe --config` (winecfg) y `tux-exe --carpeta` (unidad C:).
- La primera vez crea ~/.wine (1-3 minutos en un Atom N270). No pide Mono ni
  Gecko, asi que no necesita Internet para empezar.
- No funcionan programas de 64 bits, ni los que piden .NET moderno, ni juegos
  3D pesados. Con 1 GB de RAM los programas grandes van lentos.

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
