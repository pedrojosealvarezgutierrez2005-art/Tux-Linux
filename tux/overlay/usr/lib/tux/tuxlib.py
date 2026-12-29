# -*- coding: utf-8 -*-
"""Tux Linux 1.0 - utilidades compartidas por las aplicaciones Tux (GTK 3)."""
import os
import shlex
import subprocess
import time

import gi
gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, GLib, Gtk  # noqa: E402

HOME = os.environ.get("HOME") or "/home/tux"
CONF_DIR = os.path.join(HOME, ".config", "tux")
CONF_FILE = os.path.join(CONF_DIR, "tux.conf")

TEAL = "#26c2ba"
TEAL_D = "#189694"
INK = "#eaf4f4"
MUTED = "#98b6ba"
CARD = "#203e42"
PANEL = "#132b2f"


class Result:
    returncode = 1
    stdout = ""


def run(cmd, timeout=8, inp=None):
    """Ejecuta un comando y devuelve el resultado (nunca lanza excepcion)."""
    try:
        if isinstance(cmd, str):
            cmd = shlex.split(cmd)
        return subprocess.run(cmd, input=inp, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True,
                              timeout=timeout)
    except Exception as exc:  # archivo no encontrado, timeout...
        r = Result()
        r.stdout = str(exc)
        return r


def out(cmd, timeout=8):
    return (run(cmd, timeout).stdout or "").strip()


def read(path, default=""):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return default


def write(path, data):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(data)
        return True
    except OSError:
        return False


def conf_get(key, default=""):
    for line in read(CONF_FILE).splitlines():
        if line.strip().startswith(key + "="):
            return line.split("=", 1)[1].strip()
    return default


def conf_set(key, value):
    os.makedirs(CONF_DIR, exist_ok=True)
    lines = read(CONF_FILE).splitlines()
    found = False
    res = []
    for line in lines:
        if line.strip().startswith(key + "="):
            res.append("%s=%s" % (key, value))
            found = True
        else:
            res.append(line)
    if not found:
        res.append("%s=%s" % (key, value))
    write(CONF_FILE, "\n".join(res) + "\n")


def spawn(cmd):
    """Lanza un programa en segundo plano, sin esperar a que termine."""
    try:
        args = cmd if isinstance(cmd, list) else shlex.split(cmd)
        subprocess.Popen(args, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
        return True
    except Exception:
        return False


def notify(title, body="", icon="tux-notificaciones", urgency="normal"):
    cmd = ["notify-send", "-a", "Tux Linux", "-i", icon, "-u", urgency, title]
    if body:
        cmd.append(body)
    spawn(cmd)


def mem_mb():
    vals = {}
    for line in read("/proc/meminfo").splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1].isdigit():
            vals[parts[0].rstrip(":")] = int(parts[1])
    total = vals.get("MemTotal", 0) / 1024.0
    avail = vals.get("MemAvailable", vals.get("MemFree", 0)) / 1024.0
    return total, max(total - avail, 0.0)


def cpu_model():
    for line in read("/proc/cpuinfo").splitlines():
        if line.lower().startswith("model name"):
            return line.split(":", 1)[1].strip()
    return "Desconocido"


def battery():
    """Devuelve (porcentaje, estado) de la bateria o None si no hay."""
    base = "/sys/class/power_supply"
    try:
        names = sorted(os.listdir(base))
    except OSError:
        return None
    for name in names:
        if name.upper().startswith("BAT"):
            cap = read(os.path.join(base, name, "capacity")).strip()
            st = read(os.path.join(base, name, "status")).strip()
            if cap.isdigit():
                return int(cap), st
    return None


def ipv4_list():
    """Lista de (interfaz, direccion) IPv4 globales."""
    res = []
    for line in out(["ip", "-o", "-4", "addr", "show", "scope", "global"]).splitlines():
        parts = line.split()
        if len(parts) >= 4:
            res.append((parts[1], parts[3]))
    return res


def load_icon(name, size):
    theme = Gtk.IconTheme.get_default()
    for nm in (name, "tux", "application-x-executable", "image-missing"):
        try:
            pb = theme.load_icon(nm, size, Gtk.IconLookupFlags.FORCE_SIZE)
            if pb is not None:
                return pb
        except Exception:
            continue
    return None


def icon_image(name, size):
    img = Gtk.Image()
    pb = load_icon(name, size)
    if pb is not None:
        img.set_from_pixbuf(pb)
    else:
        img.set_from_icon_name("image-missing", Gtk.IconSize.DIALOG)
    return img


BASE_CSS = b"""
.tux-side { background-color: #0e2327; }
.tux-side-title { font-size: 17px; font-weight: bold; color: #eaf4f4; }
.tux-h1 { font-size: 20px; font-weight: bold; color: #eaf4f4; }
.tux-h2 { font-size: 13px; font-weight: bold; color: #eaf4f4; }
.tux-body { font-size: 12px; color: #eaf4f4; }
.tux-muted { color: #98b6ba; font-size: 11px; }
.tux-tiny { color: #98b6ba; font-size: 9px; }
.tux-teal { color: #26c2ba; }
.tux-warn { color: #f2b233; }
.tux-card { background-color: #203e42; border-radius: 12px; padding: 10px 12px; }
.tux-card-on { background-color: #145454; border: 1px solid #26c2ba; border-radius: 12px; padding: 10px 12px; }
.tux-nav { background-color: transparent; background-image: none; border: none; box-shadow: none; border-radius: 10px; padding: 8px 10px; color: #cee0e2; font-size: 12px; }
.tux-nav:hover { background-color: #1a3a3f; color: #ffffff; }
.tux-nav-active, .tux-nav-active:hover { background-color: #189694; color: #ffffff; font-weight: bold; }
.tux-sep { background-color: #2e5256; min-height: 1px; min-width: 1px; }
.tux-big-clock { font-size: 52px; font-weight: bold; color: #eaf4f4; }
.tux-date { font-size: 13px; color: #26c2ba; }
.tux-menu-root { background-color: #132b2f; border: 1px solid #3b6b6e; border-radius: 14px; }
.tux-footer { background-color: #0e2327; border-radius: 14px; padding: 6px 10px; }
.tux-tile { border-radius: 10px; border: none; padding: 6px; color: #ffffff; background-image: none; }
.tux-tile:hover { border: 1px solid #ffffff; }
.tux-tile-nav { background-color: #169894; }
.tux-tile-arch { background-color: #f2b233; color: #1c2e34; }
.tux-tile-tienda { background-color: #6650b0; }
.tux-tile-asistente { background-color: #1b6b8f; }
.tux-tile-enlace { background-color: #5b4a9a; }
.tux-tile-captura { background-color: #1a7078; }
.tux-tile-fotos { background-color: #1a7078; }
.tux-tile-musica { background-color: #6650b0; }
.tux-tile-ajustes { background-color: #3e6068; }
.tux-tile-term { background-color: #1c2e34; }
.tux-tile-centro { background-color: #104e4c; }
.tux-row { background-color: #203e42; border-radius: 12px; padding: 8px 10px; }
.tux-row-on { background-color: #145454; border: 1px solid #26c2ba; border-radius: 12px; padding: 8px 10px; }
.tux-app-row { background-color: transparent; border-radius: 8px; padding: 4px 6px; }
.tux-app-row:hover { background-color: #1a3a3f; }
.tux-swal { background-color: #0f2428; border-radius: 10px; padding: 6px 8px; color: #eaf4f4; border: 1px solid #2e5256; }
.tux-master { background-color: #189694; border: 1px solid #26c2ba; border-radius: 10px; padding: 10px 14px; color: #ffffff; font-size: 13px; font-weight: bold; }
.tux-badge { background-color: #203e42; border-radius: 18px; padding: 2px 10px; color: #26c2ba; font-size: 10px; }
"""


def screen_size():
    """Tamano de la pantalla principal (sin avisos de funciones obsoletas)."""
    try:
        disp = Gdk.Display.get_default()
        mon = disp.get_primary_monitor() or disp.get_monitor(0)
        g = mon.get_geometry()
        return g.width, g.height
    except Exception:
        return 1280, 800


def install_css(extra=b""):
    """Aplica el aspecto Tux (y el tema de iconos TuxIcons) a la aplicacion."""
    try:
        st = Gtk.Settings.get_default()
        if st is not None:
            for key, val in (("gtk-theme-name", "TuxDark"),
                             ("gtk-icon-theme-name", "TuxIcons"),
                             ("gtk-font-name", "Noto Sans 10"),
                             ("gtk-enable-animations", False),
                             ("gtk-application-prefer-dark-theme", True)):
                try:
                    st.set_property(key, val)
                except Exception:
                    pass
    except Exception:
        pass
    prov = Gtk.CssProvider()
    prov.load_from_data(BASE_CSS + extra)
    Gtk.StyleContext.add_provider_for_screen(
        Gdk.Screen.get_default(), prov,
        Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 1)
    # Avisa a las aplicaciones GTK del tema de iconos TuxIcons
    try:
        sp = Gtk.Settings.get_default()
        if sp is not None and not os.environ.get("GTK_ICON_THEME_SET"):
            sp.set_property("gtk-icon-theme-name", "TuxIcons")
    except Exception:
        pass
    return prov


def label(text, css="tux-body", xalign=0.0, wrap=False, maxw=None):
    lb = Gtk.Label(label=text)
    lb.set_xalign(xalign)
    lb.set_line_wrap(wrap)
    if maxw:
        lb.set_max_width_chars(maxw)
    if css:
        lb.get_style_context().add_class(css)
    return lb


def clear(container):
    for child in container.get_children():
        container.remove(child)


def button(text, icon=None, css=None, size=18, onclick=None):
    b = Gtk.Button()
    box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
    if icon:
        box.pack_start(icon_image(icon, size), False, False, 0)
    if text:
        box.pack_start(Gtk.Label(label=text), True, True, 0)
    b.add(box)
    if css:
        b.get_style_context().add_class(css)
    if onclick:
        b.connect("clicked", lambda _w: onclick())
    return b


def close_on_outside_click(win, delay=0.25):
    """Cierra una ventana tipo menú/panel al pulsar el ratón fuera de ella.

    No depende de que el gestor de ventanas dé el foco: se comprueba el botón
    del ratón cada 120 ms. Uso: close_on_outside_click(ventana) tras show_all().
    """
    start = time.time()

    def tick():
        if time.time() - start < delay:
            return True
        try:
            seat = Gdk.Display.get_default().get_default_seat()
            ptr = seat.get_pointer()
            root = Gdk.get_default_root_window()
            st = ptr.get_state(root)
            mask = st[0] if isinstance(st, tuple) else st
            pressed = bool(mask & (Gdk.ModifierType.BUTTON1_MASK |
                                   Gdk.ModifierType.BUTTON2_MASK |
                                   Gdk.ModifierType.BUTTON3_MASK))
            if pressed:
                pos = ptr.get_position()
                px, py = int(pos[1]), int(pos[2])
                wx, wy = win.get_position()
                ww, wh = win.get_size()
                if not (wx <= px < wx + ww and wy <= py < wy + wh):
                    win.close()
                    return False
        except Exception:
            pass
        return True

    GLib.timeout_add(120, tick)
