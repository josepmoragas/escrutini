#!/usr/bin/env python3
"""
Descarrega els fitxers de premsa d'Interior (generals 29-N 2026) cada cop que hi ha un enviament nou
i deixa un sol  directe.zip  per arrossegar a la pestanya «Nit electoral» de l'Escrutini.

Només fa servir la llibreria estàndard de Python 3. Ús (Mac/Linux):
    export I29_USER="el_teu_usuari"
    export I29_PASS="la_teva_contrasenya"
    python3 descarrega29n.py
A Windows (PowerShell):  $env:I29_USER="..." ; $env:I29_PASS="..." ; python descarrega29n.py

Opcions (variables d'entorn):
    I29_BASE     web del repositori (per defecte https://prensa.29neleccionesgenerales.es)
    I29_COOKIE   si el web no fa servir usuari/contrasenya HTTP sinó una sessió: enganxa aquí la capçalera Cookie
                 que veus a les eines de desenvolupador del navegador (pestanya Xarxa)
    I29_EVERY    segons entre consultes de l'enviament (per defecte 20; mínim 10)
    I29_OUT      carpeta de sortida (per defecte ./29n)
Ctrl+C per aturar-lo. Respecta el límit d'Interior (3.000 peticions / 5 min per IP): una passada completa són ~106 peticions.
"""
import base64, io, os, re, sys, time, zipfile, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

BASE = os.environ.get('I29_BASE', 'https://prensa.29neleccionesgenerales.es').rstrip('/')
USER, PASS = os.environ.get('I29_USER'), os.environ.get('I29_PASS')
COOKIE = os.environ.get('I29_COOKIE')
EVERY = max(10, int(os.environ.get('I29_EVERY', '20')))
OUT = os.environ.get('I29_OUT', '29n')
UA = 'Mozilla/5.0 (Escrutini 29N; premsa)'
PROVS = ['%02d' % i for i in range(1, 53)]

def get(path, tries=3):
    url = BASE + path
    h = {'User-Agent': UA}
    if USER and PASS:
        h['Authorization'] = 'Basic ' + base64.b64encode(f'{USER}:{PASS}'.encode()).decode()
    if COOKIE:
        h['Cookie'] = COOKIE
    last = None
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (401, 403):
                sys.exit(f'\nHTTP {e.code} a {path}: revisa usuari/contrasenya (o la cookie). No reintento per no ser bloquejat.')
            if e.code == 404:
                return None
        except Exception as e:
            last = e
        time.sleep(2 * (k + 1))
    print('  !', path, last)
    return None

def envio():
    b = get('/descargas/csv/data/getEnvio/2')
    if not b:
        return None
    m = re.search(rb'\d+', b)
    return int(m.group()) if m else None

def passada(n):
    t0 = time.time()
    jobs = {'totales_escrutinio_2_%d.csv' % n: '/descargas/csv/data/getEscrutinioTotales/2/%d' % n,
            'totales_avances_2_%d.csv' % n: '/descargas/csv/data/getAvancesTotales/2/%d' % n}
    for p in PROVS:
        jobs['municipios_escrutinio_%s_2_%d.csv' % (p, n)] = '/descargas/csv/data/getEscrutinioMunicipios/2/%s/%d' % (p, n)
        jobs['municipios_avances_%s_2_%d.csv' % (p, n)] = '/descargas/csv/data/getAvancesMunicipios/2/%s/%d' % (p, n)
    with ThreadPoolExecutor(max_workers=4) as ex:
        res = dict(zip(jobs.keys(), ex.map(get, jobs.values())))
    cand = get('/descargas/csv/fijos/getCandidaturas/2')
    if cand:
        res['candidaturas_2.csv'] = cand
    ok = {k: v for k, v in res.items() if v}
    falten = [k for k, v in res.items() if not v]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        for k, v in ok.items():
            z.writestr(k, v)
    os.makedirs(OUT, exist_ok=True)
    tmp = os.path.join(OUT, 'directe.zip.tmp')
    with open(tmp, 'wb') as f:
        f.write(buf.getvalue())
    os.replace(tmp, os.path.join(OUT, 'directe.zip'))          # escriptura atòmica
    with open(os.path.join(OUT, 'directe_%d.zip' % n), 'wb') as f:  # còpia amb número d'enviament
        f.write(buf.getvalue())
    print(time.strftime('%H:%M:%S'), 'enviament', n, '·', len(ok), 'fitxers ·', round(time.time() - t0), 's ·', os.path.join(OUT, 'directe.zip'))
    if falten:
        print('  Falten', len(falten), 'fitxers (normal abans de les 14:00 o abans que hi hagi recompte):', ', '.join(falten[:4]), '...')

def main():
    if not ((USER and PASS) or COOKIE):
        sys.exit('Cal I29_USER i I29_PASS (o I29_COOKIE). Llegeix la capçalera del fitxer.')
    print('Consultant', BASE, 'cada', EVERY, 's. Ctrl+C per aturar.')
    last = None
    while True:
        try:
            n = envio()
            if n is None:
                print(time.strftime('%H:%M:%S'), 'no he pogut llegir l\'enviament (encara no hi ha dades?)')
            elif n != last:
                passada(n)
                last = n
        except KeyboardInterrupt:
            sys.exit('\nAturat.')
        except SystemExit:
            raise
        except Exception as e:
            print('error:', e)
        time.sleep(EVERY)

if __name__ == '__main__':
    main()
