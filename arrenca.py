#!/usr/bin/env python3
"""
ARRENCA L'ESCRUTINI AMB EL DIRECTE D'INTERIOR  (un sol programa, res a instal·lar a part de Python 3)

Què fa:
  1. Et demana l'usuari i la contrasenya de prensa.29neleccionesgenerales.es
  2. Cada pocs segons mira si Interior ha publicat un enviament nou i, si sí, el descarrega a la carpeta 29n/
  3. Obre l'Escrutini al teu ordinador a  http://localhost:8000  (és la mateixa eina, però dins del teu ordinador)

Després, dins l'Escrutini:  Nit electoral > Font automàtica (URL) > escriu  http://localhost:8000/29n/directe.zip
i tria «Cada 30 s». Ja no cal arrossegar res.
Per aturar-ho: Ctrl+C.
"""
import os, sys, getpass, threading, http.server, socketserver, webbrowser

def demana(text, defecte=None, secret=False):
    v = (getpass.getpass(text) if secret else input(text)).strip()
    return v or defecte

if not (os.environ.get('I29_USER') and os.environ.get('I29_PASS')) and not os.environ.get('I29_COOKIE'):
    os.environ['I29_USER'] = demana('Usuari: ')
    os.environ['I29_PASS'] = demana('Contrasenya (no es veurà mentre l\'escrius): ', secret=True)
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.getcwd())
import descarrega29n

class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()
    def log_message(self, *a):
        pass

PORT = int(os.environ.get('PORT', '8000'))
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
print(f'\nL\'Escrutini és a  http://localhost:{PORT}\n')
try:
    webbrowser.open(f'http://localhost:{PORT}')
except Exception:
    pass
descarrega29n.main()      # bucle de descàrrega (Ctrl+C per aturar)
