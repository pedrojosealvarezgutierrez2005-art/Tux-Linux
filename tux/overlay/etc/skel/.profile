# ~/.profile - Tux Linux 1.0 (se ejecuta al entrar en la consola)

if [ -n "$BASH_VERSION" ]; then
    [ -f "$HOME/.bashrc" ] && . "$HOME/.bashrc"
fi
[ -d "$HOME/bin" ] && PATH="$HOME/bin:$PATH"
[ -d "$HOME/.local/bin" ] && PATH="$HOME/.local/bin:$PATH"

# Consola de texto: los parametros de arranque "3" o "tux.consola" no abren
# el escritorio. Sirve para diagnosticar (dmesg, /var/log/Xorg.0.log...).
CONSOLA=0
case " $(cat /proc/cmdline 2>/dev/null) " in
    *" 3 "*|*" tux.consola "*) CONSOLA=1 ;;
esac

# Entrada automatica en el escritorio por la consola 1 (sin gestor de sesiones).
# Si existe ~/.config/tux/sin-autologin se muestra la consola (Cerrar sesion).
if [ "$CONSOLA" != "1" ] && [ -z "$DISPLAY" ] && [ "$(tty 2>/dev/null)" = "/dev/tty1" ]; then
    if [ -e "$HOME/.config/tux/sin-autologin" ]; then
        rm -f "$HOME/.config/tux/sin-autologin"
        echo "Sesion cerrada. Escribe «exit» para volver al escritorio de Tux."
    else
        exec startx /usr/local/bin/tux-xinit -- -nolisten tcp
    fi
fi
