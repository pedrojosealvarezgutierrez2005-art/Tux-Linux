Tux Linux 1.0 "Pingüino" - live i386 (32 bits)
==============================================

Base: antiX-26.1 386-core (Debian 13 trixie, sin systemd, runit, kernel 5.10).
Escritorio propio: IceWM + barra vertical tint2 + dock superior oculto,
Tux Menú (estilo Windows 10), Centro Tux, Notificaciones, PCManFM con
iconos TuxIcons, navegador Falkon y red con ConnMan. Oficina: LibreOffice;
PDF: MuPDF; imagen: gpicview; audio y video: VLC. Ayuda sin Internet en
/usr/share/tux/ayuda (menu: Ayuda).

Cómo arrancar
-------------
1. Graba esta ISO en un USB con dd/Rufus/balenaEtcher, o en un DVD.
2. Enciende el Acer Aspire One con F12 pulsado y elige el USB o DVD.
3. En el menú elige "Tux Linux 1.0 (escritorio)".
   Si la pantalla se ve mal, elige "modo seguro de video (nomodeset)".
4. El escritorio se abre solo: usuario "tux", contraseña "live".
   (sudo no pide contraseña.)

Uso rápido
----------
- Botón del pingüino (barra izquierda) o tecla Windows: Tux Menú.
- Pasa el ratón por el borde superior: dock oculto con tus programas.
- Campana / reloj de la barra: Notificaciones (No molestar, Borrar todas).
- Icono de red o Centro Tux: Red Wi-Fi (ConnMan), Pantalla, Sonido,
  Energía, Apariencia y Modo ligero.
- Impr Pant: captura de pantalla en ~/Imágenes.
- En terminal: tux-info (estado del equipo), sudo apt update / upgrade.

La sesión es en vivo: no toca el disco duro. Este ISO no incluye instalador
gráfico; es para probar y usar Tux Linux desde USB o DVD.

Licencia: GNU GPL v3 o posterior para los programas propios de Tux Linux.
El software de terceros conserva su licencia (ver /usr/share/doc/*/copyright).
