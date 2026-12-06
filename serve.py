#!/usr/bin/env python3
"""Serve Rare Drop on your own machine.

    python3 serve.py           # http://localhost:8000
    python3 serve.py 8080      # pick another port
    python3 serve.py --open    # also open it in your browser
    python3 serve.py --lan     # let phones on the same Wi-Fi join too

Only the Python standard library is needed.
"""
import argparse
import errno
import functools
import http.server
import os
import socket
import sys
import webbrowser

ROOT = os.path.dirname(os.path.abspath(__file__))


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".js": "text/javascript; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".html": "text/html; charset=utf-8",
        ".txt": "text/plain; charset=utf-8",
    }

    def end_headers(self):
        # always serve the latest build of the question bank
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_request(self, code="-", size="-"):
        if isinstance(code, int) and code >= 400:
            super().log_request(code, size)


def lan_address():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))  # no packet is sent; this just picks the outgoing interface
        return s.getsockname()[0]
    except OSError:
        return None
    finally:
        s.close()


def main():
    ap = argparse.ArgumentParser(description="Serve Rare Drop on localhost.")
    ap.add_argument("port", nargs="?", type=int, help="port to use (default 8000, or the next free one)")
    ap.add_argument("--open", action="store_true", help="open the game in your browser")
    ap.add_argument("--lan", action="store_true", help="listen on your network too, not just this computer")
    args = ap.parse_args()

    host = "0.0.0.0" if args.lan else "127.0.0.1"
    handler = functools.partial(Handler, directory=ROOT)
    ports = [args.port] if args.port else range(8000, 8011)
    server = None
    for port in ports:
        try:
            server = http.server.ThreadingHTTPServer((host, port), handler)
            break
        except OSError as e:
            if e.errno != errno.EADDRINUSE:
                raise
    if server is None:
        sys.exit("That port is busy. Try another one, for example: python3 serve.py 8123")

    port = server.server_address[1]
    url = "http://localhost:%d" % port
    print("Rare Drop is live at %s" % url)
    if args.lan:
        ip = lan_address()
        if ip:
            print("On your phone (same Wi-Fi): http://%s:%d" % (ip, port))
    print("Press Ctrl+C to stop.")
    if args.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
