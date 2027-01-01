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
- Diccionarios británicos: hunspell-en-gb, aspell-en-gb; teclado UK por defecto.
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

### Planned
- Fase 4: profesionalización del proyecto (README, CHANGELOG, GitHub Projects).
- Mejoras de rendimiento y nuevas herramientas.
