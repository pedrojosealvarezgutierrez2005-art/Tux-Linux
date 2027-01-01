# Tux Linux 1.0

Distro ligera basada en antiX-26.1 (Debian 13 trixie) para Acer Aspire One AOA150
(1 GB RAM, 32 bits / i386).

## Descarga

Hay dos ISO en la seccion Releases:

- `Tux-Linux-1.0-i386-live.iso` (portable/en vivo): arranca desde USB/DVD, no
toca el disco duro. No incluye instalador grafico.
  MD5: 9bdc1380109c1f51c40a6aa59ca177a0
  SHA-256: 3935b66ab5eccaa61854ce7415751357f2b8d5969553e73e7061e903605d0af7
  Descarga: https://github.com/pedrojosealvarezgutierrez2005-art/Tux-Linux/releases/download/v1.0/Tux-Linux-1.0-i386-live.iso

- `Tux-Linux-1.0-i386-install.iso` (instalable): igual que la anterior, pero
incluye el instalador de texto de antiX (cli-installer), accesible desde el
menu como "Instalar Tux Linux". Permite instalar en el disco (incluyendo junto
a un sistema existente, sin borrar datos, si se deja espacio libre).
  MD5: 9bdc1380109c1f51c40a6aa59ca177a0
  SHA-256: 3935b66ab5eccaa61854ce7415751357f2b8d5969553e73e7061e903605d0af7
  (Esta revision: las dos ISO son la misma imagen nueva, ~1,3 GB.)
  Descarga: https://github.com/pedrojosealvarezgutierrez2005-art/Tux-Linux/releases/download/v1.0/Tux-Linux-1.0-i386-install.iso

## Como se construyo la ISO

Tux Linux NO se hizo con mkusb, Remastersys ni Refracta. Se construyo a partir
de la ISO oficial de antiX-26.1 386-core con un script propio: tux/build.sh.

Pasos principales del script:

0. Se descarga la ISO oficial antiX-26.1 386-core (si no esta ya) y se verifica
   su SHA-256 (`5e07ed85acba1d2c33a7e41b089e80ce203eeb11d81af8c830e64e2e058ead7e`);
   si no coincide, el build se detiene.
1. Se parte del sistema base antiX (rootfs) y se cambia el usuario demo a tux.
2. Se recortan programas no basicos (xarchiver, mousepad, jgmenu, gvfs/udisks2,
   gnupg, etc.) usando tools/tux-recorte.py; la Calculadora se mantiene.
3. Se aplica la capa de Tux: copia de tux/overlay/ (scripts, menu IceWM,
   configuracion, tema) sobre el sistema base.
3b. Se instala Wine 10.0 (wine, wine32, libwine, fonts-wine y dependencias
   i386) con tools/tux-wine.py, con el lanzador tux-exe y la asociacion de
   .exe/.msi/.bat/.com con Wine. Si falta /tmp/antix/apt/wine-debs, el ISO
   sale sin Wine. El mismo script recorta Wine: quita Direct3D/DirectDraw y
   d3dx*, mshtml, winedbg, winemenubuilder y programas de ejemplo (86
   ficheros, 163 MB menos).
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

## Revision 2027-01-01: oficina, multimedia, ayuda y ahorro de bateria

- LibreOffice completo (Writer, Calc, Impress, Draw, Base, Math) con interfaz
  GTK3 y textos en español; MuPDF (lector de PDF ligero); mpv (audio y video
  ligero);
  gpicview (visor de imagenes). Todos en el menu y en el menu de clic derecho.
- tux-backup: copia ~/Documentos a un USB montado con rsync (un clic, sin
  borrar datos del USB; crea Tux-Backup-AAAAMMDD-HHMM).
- Ayuda sin Internet en /usr/share/tux/ayuda (HTML): inicio, atajos, Internet
  y Wi-Fi, programas, copia de seguridad, actualizaciones e instalacion.
  Se abre desde el menu (Ayuda) o con `tux-ayuda`.
- Navegador: solo Falkon (abre todas las webs). NetSurf se retira; si Falkon
  no esta, tux-navegador avisa y abre la Tienda Tux.
- Ahorro de bateria: tux-bateria aplica el perfil de CPU "ahorro" cuando el
  equipo va con bateria y "equilibrado" con corriente (revisa cada 60 s).
  La pantalla se apaga a los 2 minutos de inactividad (xset dpms).
  Se puede desactivar con bateria=0 en ~/.config/tux/tux.conf.
- Kit de desarrollo sin python3-venv ni tmux (se instalan desde la Tienda).
- build.sh descarga la ISO base antiX y comprueba su SHA-256 siempre.
- Paquete tux-linux 1.0-8 en el repo apt.

## Revision 2026-12-31: barra, menu, papelera y hora

- Barra vertical de 80 px con los lanzadores en una sola columna (uno debajo
  de otro) y sin los de Red ni Volumen (siguen en Centro Tux y en el menu).
  Con 100 px tint2 repartia los lanzadores en dos columnas; 80 px es el ancho
  que los deja en una sola. La configuracion de tint2 sigue el orden completo
  de campos de tint2 17: con campos que faltaban, las opciones del reloj y de
  las tareas se leian desplazadas y no funcionaban.
- Clic derecho (escritorio y barra): menu util con Archivos, Papelera,
  Navegador, Terminal, Calculadora, Captura de pantalla, Programas (Tienda,
  Centro Tux, Asistente, Tux Enlace, Notificaciones, Modo enfoque, Ajustar la
  hora, Vaciar papelera) y Apagar.
- Papelera: nuevo lanzador en la barra y en el menu que abre la carpeta
  ~/.local/share/Trash/files en Archivos; se puede vaciar desde el menu.
  No necesita gvfs.
- Hora y fecha: clic derecho en el reloj abre «Fecha y hora» (tux-hora).
  Cambia la fecha y la hora del sistema y del reloj de la barra.
- Dos escritorios con atajos: Ctrl+Alt+1 / Ctrl+Alt+2 y Ctrl+Alt+← / →.
- Ventanas mas agiles: OpaqueResize=0 (solo redibuja al soltar el raton).
- El reloj muestra hora y fecha (dd/mm).
- Fondo de pantalla ajustado sin recortes (feh --bg-max).
- Se sanea /var/lib/dpkg/status en el build (lineas de Conffiles sin md5 que
  rompian dpkg y apt): se arregla el error de lectura de paquetes de la Tienda.
- VPN: se oculta el error falso de connman («net.connman.vpn»).
- La ISO se reconstruyo desde el repositorio con tux/build.sh y se probo en
  QEMU: escritorio, barra con tareas y nombres, menu de clic derecho, papelera,
  Archivos, Navegador, Terminal, Calculadora, Captura, Tienda, reloj/hora,
  dos escritorios y apagado.
- Tienda Tux: cada programa del catalogo tiene su icono propio (26 iconos
  tux-app-*, dibujados por tools/tux-icons.py), en vez de repetir el icono
  de su categoria.
- Paquete tux-linux 1.0-8 en el repo apt (lleva todos los cambios de esta
  revision: scripts nuevos, barra, menu, papelera, hora e iconos).

## Revision 2026-12-29 (segunda): Wi-Fi, raton, menu y comodidad

- Arreglo grave: la ISO de 916 MB se reconstruyo desde otra ISO sin root y
  perdio el bit setuid de sudo, su, passwd, mount, umount, chsh, newgrp,
  gpasswd y Xorg.wrap. En el sistema vivo salia "sudo debe ser propiedad del
  uid 0 y tener el bit setuid establecido": Centro Tux no podia activar ni
  conectar el Wi-Fi, ni apagar, ni cambiar brillo o perfil de energia.
  tux/build.sh restaura esos bits y ahora comprueba sudo, su, passwd y mount
  (si falta el setuid, el build falla). La ISO nueva los lleva.
- Wi-Fi: causa real encontrada. El servicio ConnMan de antiX arrancaba sin
  wpa_supplicant, asi que ConnMan usaba su backend iwd (no instalado) y decia
  "wifi is not available" / "Not supported". Ahora /etc/sv/connman/run arranca
  wpa_supplicant antes que connmand, espera a udev (y a que exista la tarjeta
  Wi-Fi) y ejecuta rfkill unblock all. Centro Tux usa connmanctl directamente
  (ConnMan lo permite por D-Bus; solo usa sudo si hiciera falta). Para redes
  con contrasena, el nuevo tux-wifi-conectar <id> [contrasena] habla con el
  agente de ConnMan por una terminal virtual (pty): agent on, connect, espera
  "Passphrase?", manda la contrasena y confirma. Antes se pasaba el guion por
  tuberia a connmanctl y no funcionaba: connect a una red WPA/WPA2 fallaba
  siempre. Probado en QEMU con un punto de acceso WPA2 simulado: el servicio
  pasa a ready y wlan0 recibe 192.168.77.12 por DHCP. La conexion va en
  segundo plano, se confirma consultando el estado y avisa al terminar.
- Si no se detecta tarjeta Wi-Fi, la tarjeta "Sin Wi-Fi" tiene un boton
  Reintentar: ejecuta rfkill unblock all, prueba los drivers del Aspire One
  (ath5k, ath9k, b43, brcmsmac, iwl3945) y activa el Wi-Fi en ConnMan. El
  servicio ConnMan tambien ejecuta rfkill unblock all al arrancar.
- Menu de inicio: Tux Menu se cierra al hacer clic fuera (escritorio, barra u
  otra ventana), al pulsar otra vez la tecla Windows (o el pinguino o su
  boton) y con Esc. Antes solo se cerraba si IceWM le daba el foco. Solo hay
  una instancia: la segunda llamada cierra la abierta. Notificaciones tambien
  se cierra al pulsar fuera.
- Touchpad: nuevo /etc/X11/xorg.conf.d/50-tux-touchpad.conf (libinput):
  tocar = clic, dos dedos = clic derecho y desplazamiento, sin desplazamiento
  natural, no escribe al teclear. Se quito el synaptics.conf de antiX (su
  driver no esta instalado y no hacia nada).
- APK: nuevo tux-apk, asociado a application/vnd.android.package-archive y a
  mimeinfo.cache. Al abrir un .apk explica que Tux Linux no puede ejecutar
  Android, propone usar la app en el telefono o buscar un programa parecido
  en la Tienda Tux y trae el boton "Abrir Tienda Tux". El Asistente Tux
  tambien responde a apk/android.
- Ventanas adaptadas a 1024x600: Tienda Tux, Centro Tux, Asistente y Tux
  Enlace ajustan su tamano a la pantalla (Tienda 900x580 con marco se salia
  12 px por abajo).
- Paquete tux-linux 1.0-5 en el repo apt.

## Revision 2026-12-29: Wine ligero (programas .exe)

- Wine 10.0 de serie (32 bits): programas de Windows de 32 bits. Doble clic en
  un .exe (o .msi, .bat, .com, .scr) desde Archivos lo abre con Wine; tambien
  `tux-exe programa.exe`, `tux-exe --config` (winecfg) y `tux-exe --carpeta`
  (unidad C: de Wine).
- Wine recortado para 32 bits y 1 GB de RAM: se quitaron 86 ficheros (163 MB):
  Direct3D/DirectDraw y d3dx* (juegos 3D), mshtml.dll (motor HTML, necesitaria
  Gecko), winedbg (depurador), winemenubuilder (accesos en el menu) y
  programas de ejemplo (wordpad, winemine, winefile, taskmgr...). Wine pasa de
  ~600 MB a ~450 MB instalado; el ISO baja de 966 MB a 916 MB.
- `tux-exe` en modo ligero: desactiva Mono, Gecko, winemenubuilder y winedbg
  (`WINEDLLOVERRIDES=mscoree,mshtml,winemenubuilder.exe=d,winedbg.exe=d`).
- La primera vez Wine crea ~/.wine (1-3 minutos en el Atom N270; avisa con una
  notificacion) y no pregunta por Mono ni Gecko. En QEMU (1024 MB) probado con
  notepad.exe: abre el Bloc de notas en espanol; ~/.wine ocupa 471 MB. Al
  crearlo la RAM llega a ~600-700 MB y se usa el zram; la segunda vez abre
  sin repetir la preparacion.
- Limites: no funcionan programas de 64 bits (sistema de 32 bits), ni los que
  piden .NET moderno, ni juegos 3D (se quito Direct3D); con 1 GB de RAM los
  programas grandes van lentos.
- Paquete tux-linux 1.0-4 en el repo apt (lleva el nuevo tux-exe,
  tux-exe.desktop, mimeapps.list e indice de la Tienda).

### APK y apps de movil

No se pueden abrir APK en Tux Linux 1.0, y no se ha creado un motor para
ello. El equipo (i386, 1 GB de RAM) no cumple los requisitos de los motores
que existen: Waydroid (contenedor Android, no emulador) necesita Wayland,
soporte binder en el kernel (este kernel no lleva Android: CONFIG_ANDROID no
esta activado), imagenes de ~900 MB y 2-4 GB de RAM. Escribir un motor propio
de Android (ART, binder, SurfaceFlinger...) es un proyecto de anos y no
cabria en 1 GB. En este equipo los programas de Windows de 32 bits se abren
con Wine.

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

## Ahorro de bateria

- Perfil de CPU automatico (tux-bateria): "ahorro" con bateria y
  "equilibrado" con corriente. Tambien se cambia a mano en Centro Tux -> Energia.
- La pantalla se apaga a los 2 minutos de inactividad.
- Para desactivarlo: pon `bateria=0` en `~/.config/tux/tux.conf`.

## Atajos de teclado

Tux Linux trae atajos estilo Windows y propios de Tux (IceWM):

- Windows: `Win` abre el menú; `Win+E` Archivos; `Win+R` Terminal; `Win+I` Centro Tux;
  `Win+L` salir; `Win+S` Asistente; `Win+A/N` Notificaciones; `Win+W` Navegador;
  `Win+T` Terminal; `Win+V` Notificaciones; `Win+P/U/K` Centro Tux; `Win+Tab` menú;
  `Win+Shift+S` y `Print` captura; `Ctrl+Shift+Esc` Centro Tux; `Win+D` mostrar escritorio;
  `Win+M` minimizar todo; `Alt+F4` cerrar; `Alt+Tab` cambiar ventana.
- Tux: `Ctrl+Alt+T` Terminal; `Ctrl+Alt+A` Archivos; `Ctrl+Alt+N` Navegador;
  `Ctrl+Alt+C` Centro Tux; `Ctrl+Alt+J` Asistente; `Ctrl+Alt+E` Modo enfoque;
  `Ctrl+Alt+L` y `Ctrl+Alt+Supr` salir.
- Escritorios: `Ctrl+Alt+1` y `Ctrl+Alt+2` (Escritorio 1 / 2); `Ctrl+Alt+←` y
  `Ctrl+Alt+→` cambian al anterior/siguiente; `Ctrl+Alt+↓` vuelve al ultimo.
- Reloj: clic izquierdo abre Notificaciones; clic derecho abre Fecha y hora.

## Sonido de inicio

El arranque incluye un tema musical de 6 s en estéreo (44,1 kHz). Se reproduce 2 s
después de iniciar la sesión si `sonido=1` (valor por defecto). Generador:
`tools/tux-sonidos.py`.

## Programas incluidos por defecto

Entorno grafico: Xorg, IceWM, tint2 (barra), dunst (notificaciones), pcmanfm
(gestor de archivos), conky (monitor del sistema, se puede apagar con Modo ligero).

Oficina y multimedia: LibreOffice (suite completa), MuPDF (PDF), mpv (audio
y video), gpicview (imagenes).

Aplicaciones Tux: Calculadora, Tienda (69 194 paquetes), Asistente, Tux Enlace,
Centro de control, Terminal, Captura de pantalla, Navegador (Falkon),
Administrador de archivos, Copia de seguridad (USB), Ayuda, Bienvenida.

Windows: Wine 10.0 (32 bits, recortado: sin Direct3D ni juegos 3D) con el lanzador tux-exe para programas .exe.

Sistema: ConnMan (red), zRAM (swap comprimido), sudo, bash, python3, apt.

Lo que NO se incluye por defecto (se instala desde la Tienda): xarchiver,
mousepad, jgmenu, gvfs/udisks2, gnupg, python3-venv, tmux.

## Rendimiento en Acer Aspire One AOA150

Medido en QEMU con 1024 MB de RAM:

| Sistema | RAM en reposo |
|---|---|
| antiX-26.1 386-core (base) | ~152 MB |
| Tux Linux 1.0 (con Conky) | ~222 MB |
| Tux Linux 1.0 (Conky apagado) | ~219 MB |

CPU objetivo: Intel Atom N270 (32 bits). ISO final: ~1,3 GB (con LibreOffice, mpv y Falkon).

![Escritorio de Tux Linux](screenshots/escritorio.png)

![Uso de RAM](screenshots/ram.png)

## Programas de Windows (.exe)

Tux Linux trae Wine 10.0 (wine, wine32, libwine, fonts-wine) para ejecutar
programas de Windows de 32 bits. Va recortado en modo ligero: sin Direct3D ni
juegos 3D, sin motor HTML (mshtml), sin depurador ni programas de ejemplo.

- Doble clic en un .exe desde Archivos (o boton derecho > Abrir con Wine).
  Tambien .msi, .bat, .com y .scr.
- En la terminal: `tux-exe programa.exe`, `wine programa.exe`,
  `tux-exe --config` (winecfg) y `tux-exe --carpeta` (unidad C:).
- La primera vez crea ~/.wine (471 MB, 1-3 minutos en un Atom N270). No pide
  Mono ni Gecko, asi que no necesita Internet para empezar.
- No funcionan programas de 64 bits, ni los que piden .NET moderno, ni juegos
  3D. Con 1 GB de RAM los programas grandes van lentos.

## APK y apps de movil

No: Tux Linux 1.0 no abre APK ni apps de Android. Si haces doble clic en un
.apk, tux-apk te lo explica en pantalla y te ofrece la Tienda Tux. No hay motor propio porque
no es viable en este equipo. Waydroid (contenedor, no emulador) pide Wayland,
kernel con binder, imagenes de ~900 MB y 2-4 GB de RAM; el kernel de Tux no
lleva Android y el Aspire One tiene 1 GB. Hacer un motor nuevo de Android
(ART, binder, graficos...) es un proyecto de anos.

## Actualizaciones

Tux Linux incluye un repositorio apt propio (GitHub Pages).

- URL del repo apt: https://pedrojosealvarezgutierrez2005-art.github.io/Tux-Linux
- Paquete: tux-linux 1.0-8 (contiene los scripts y configuracion de Tux).

Para actualizar:

    tux-actualizar

O manualmente: sudo apt-get update && sudo apt-get upgrade.

Las nuevas versiones del ISO se publican en Releases.

## Instalacion dual boot (sin borrar datos)

La ISO instalable (`Tux-Linux-1.0-i386-install.iso`) incluye el instalador de
texto de antiX (`cli-installer`), accesible desde el menu como "Instalar Tux
Linux".

Pasos recomendados:

1. Haz copia de seguridad de tus datos importantes.
2. Arranca desde la ISO instalable (USB/DVD).
3. Abre el menu y elige "Instalar Tux Linux".
4. En el instalador, elige "Regular install" y selecciona el disco.
5. Deja espacio libre: redimensiona la particion existente con GParted (desde
   el Live) si es necesario, o usa espacio no asignado.
6. Crea una particion para Tux Linux (ext4) y, si quieres, una de swap o zram.
7. El instalador configura GRUB para arranque dual (Tux Linux + sistema
   existente). No borra datos si se deja espacio libre.
8. Reinicia y elige el sistema en el menu de GRUB.

Notas:
- El instalador es de texto; sigue las instrucciones en pantalla.
- Si el disco esta lleno, libera espacio primero.
- zRAM se activa por defecto (50 % de la RAM) para equipos con 1 GB.

## Soporte

- Issues del proyecto: https://github.com/pedrojosealvarezgutierrez2005-art/Tux-Linux/issues
- Sistema base (antiX/Debian): foros de antiX (antixforum.com) y documentacion de Debian.
- Hardware (Acer Aspire One): foros de antiX, que tienen mucha info sobre este modelo.

## Contacto y donaciones

- Telegram: https://t.me/Peterjosep
- Se aceptan donaciones para apoyar el desarrollo de Tux Linux.

## GitHub Projects (tablero Kanban)

Sugerencia de columnas para gestionar tareas:

- Backlog: ideas y mejoras futuras.
- To do: tareas listas para empezar.
- In progress: trabajo en curso.
- Review: cambios por revisar o probar.
- Done: completado y publicado.

Etiquetas sugeridas: `bug`, `feature`, `docs`, `build`, `iso`, `hardware`.

## Licencia

Basado en antiX (Debian). Los scripts y configuracion propios de Tux Linux se
distribuyen tal cual, sin garantia.
