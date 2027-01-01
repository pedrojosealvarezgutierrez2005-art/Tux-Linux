# Changelog

Todos los cambios notables de Tux Linux se documentan aqui.
Formato basado en [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.0] - 2026-12-31

### Added
- ISO portátil (`Tux-Linux-1.0-i386-live.iso`) y ISO instalable (`Tux-Linux-1.0-i386-install.iso`).
- Instalador de texto de antiX (`cli-installer`) accesible desde el menú como "Instalar Tux Linux".
- ZRAM por defecto (50 % de la RAM, lz4) para equipos con 1 GB.
- Navegador Falkon con configuración pre-optimizada; alternativa NetSurf.
- Kit de desarrollo ligero: geany, git, python3, python3-venv, curl, wget, tmux.
- Scripts de automatización: `tux-update`, `tux-clean`, `tux-info`.
- Diccionarios en español: hunspell-es, aspell-es; teclado ES por defecto.
- Pantalla de bienvenida con enlace a GitHub y guías.
- Scripts de rendimiento: deshabilitación de bluetooth y CUPS en hardware antiguo.

### Changed
- Barra vertical de tint2 a 80 px (una columna).
- Menú de clic derecho con opciones útiles (Archivos, Papelera, Navegador, etc.).
- Tema visual TuxIcons + TuxDark (minimalista).

### Fixed
- Bit setuid restaurado en sudo, su, passwd, mount, etc.
- Wi-Fi: arranque de wpa_supplicant antes de connmand.
- Touchpad: configuración libinput.
- Saneado de `/var/lib/dpkg/status` (Conffiles sin md5).

## [Unreleased]

### Added
- Suite LibreOffice completa (con libreoffice-gtk3 y libreoffice-l10n-es).
- MuPDF (lector de PDF ligero), mpv (audio y vídeo ligero), gpicview (visor de imágenes).
- `tux-backup`: copia ~/Documentos a un USB con rsync.
- Ayuda sin Internet en `/usr/share/tux/ayuda` (HTML) y lanzador `tux-ayuda`.
- `tux-bateria`: perfil de CPU automático según la corriente (ahorro con batería).
- `build.sh` descarga la ISO base antiX-26.1 386-core y verifica su SHA-256.

### Changed
- Navegador: solo Falkon (abre todas las webs); se retira NetSurf.
- La pantalla se apaga a los 2 minutos de inactividad.
- Kit de desarrollo sin python3-venv ni tmux.
