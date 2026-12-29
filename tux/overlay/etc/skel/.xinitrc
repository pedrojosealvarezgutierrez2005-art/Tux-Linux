#!/bin/sh
# Tux Linux 1.0 - sesion de escritorio (IceWM + barra tint2 + apps Tux)
export LANG=es_ES.UTF-8
export LANGUAGE=es
export XDG_CURRENT_DESKTOP=TUX
export XDG_SESSION_TYPE=x11
export GTK_THEME=TuxDark
export GTK2_RC_FILES="$HOME/.gtkrc-2.0"
export QT_STYLE_OVERRIDE=gtk2
export NO_AT_BRIDGE=1

# Teclado en español
setxkbmap es 2>/dev/null

# Recursos X
[ -f /etc/X11/Xresources/tux ] && xrdb -merge /etc/X11/Xresources/tux
[ -f "$HOME/.Xresources" ] && xrdb -merge "$HOME/.Xresources"

# Bus de sesion (notificaciones, aplicaciones GTK)
if [ -z "$DBUS_SESSION_BUS_ADDRESS" ]; then
	eval "$(dbus-launch --sh-syntax --exit-with-x11)"
	export DBUS_SESSION_BUS_ADDRESS
fi

# Arranca los componentes de Tux en segundo plano
/usr/local/bin/tux-session &

# Gestor de ventanas
exec icewm
