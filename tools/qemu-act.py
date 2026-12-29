#!/usr/bin/python3
"""Envia ordenes al monitor HMP de QEMU: move dx dy | click | key NOMBRE | type TEXTO | cmd ORDEN."""
import socket
import sys
import time

SOCK = "/tmp/mios-monitor.sock"


def send(cmd, wait=0.5):
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.settimeout(8)
    s.connect(SOCK)
    time.sleep(0.25)
    try:
        s.recv(65536)
    except Exception:
        pass
    s.sendall((cmd + "\n").encode())
    time.sleep(wait)
    s.settimeout(0.3)
    out = b""
    try:
        while True:
            d = s.recv(65536)
            if not d:
                break
            out += d
    except Exception:
        pass
    s.close()
    return out.decode("utf-8", "replace")


KEYS = {
    # distribucion es (espanol): 7/ 8( 9) 0= 6& ; , ; ; : . ; -_ ; < >
    "-": "slash", "_": "shift-slash", ".": "dot", "/": "shift-7", " ": "spc",
    "\n": "ret", "@": "alt-2", ":": "shift-dot", ";": "shift-comma",
    "=": "shift-0", "&": "shift-6", "(": "shift-8", ")": "shift-9", "?": "shift-apostrophe",
    ">": "shift-less", "<": "less", "$": "shift-4", "%": "shift-5", "|": "alt-1",
    "'": "apostrophe", '"': "shift-apostrophe", "!": "shift-1", "¡": "shift-1",
}


def main():
    a = sys.argv[1:]
    i = 0
    while i < len(a):
        op = a[i]
        if op == "move":
            send("mouse_move %s %s" % (a[i + 1], a[i + 2]))
            i += 3
        elif op == "click":
            send("mouse_button 1", 0.15)
            send("mouse_button 0", 0.15)
            i += 1
        elif op == "dclick":
            send("mouse_button 1", 0.1)
            send("mouse_button 0", 0.1)
            time.sleep(0.15)
            send("mouse_button 1", 0.1)
            send("mouse_button 0", 0.1)
            i += 1
        elif op == "key":
            send("sendkey %s" % a[i + 1], 0.25)
            i += 2
        elif op == "type":
            for ch in a[i + 1]:
                if ch.isupper():
                    send("sendkey shift-%s" % ch.lower(), 0.08)
                else:
                    send("sendkey %s" % KEYS.get(ch, ch), 0.08)
            i += 2
        elif op == "sleep":
            time.sleep(float(a[i + 1]))
            i += 2
        elif op == "cmd":
            print(send(" ".join(a[i + 1:]), 1.0))
            break
        else:
            sys.exit("orden desconocida: " + op)


if __name__ == "__main__":
    main()
