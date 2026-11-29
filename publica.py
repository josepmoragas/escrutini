#!/usr/bin/env python3
"""
PUBLICA EL DIRECTE A GITHUB  (perquè altra gent el vegi)

Què fa: cada 45 s mira si 29n/directe.zip ha canviat (el deixa descarrega29n.py / arrenca.py) i, si sí, el puja
a la branca «live» del teu repositori de GitHub. Sempre es sobreescriu el mateix commit, així el repositori no creix.

Preparació (un sol cop, a la carpeta escrutini; cal tenir git i estar identificat a GitHub):
    cd 29n
    git init -b live
    git remote add origin https://github.com/EL_TEU_USUARI/EL_TEU_REPO.git
    cd ..
Després, en una segona finestra (arrenca.py ha d'estar funcionant a l'altra):
    python3 publica.py          (Windows: python publica.py)

La gent hi accedeix amb:  https://EL_TEU_USUARI.github.io/EL_TEU_REPO/?directe=EL_TEU_USUARI/EL_TEU_REPO
"""
import hashlib, os, subprocess, sys, time

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '29n')
F = os.path.join(D, 'directe.zip')

def git(*a):
    return subprocess.run(['git', *a], cwd=D, capture_output=True, text=True)

if not os.path.isdir(os.path.join(D, '.git')):
    sys.exit('Falta preparar el repositori a 29n/ (mira les instruccions al principi d\'aquest fitxer).')

last = None
print('Publicant el directe a GitHub cada 45 s. Ctrl+C per aturar.')
while True:
    try:
        if os.path.exists(F):
            h = hashlib.md5(open(F, 'rb').read()).hexdigest()
            if h != last:
                git('add', 'directe.zip')
                has = git('rev-parse', '--verify', 'HEAD').returncode == 0
                r = git('commit', '--amend', '-m', 'directe', '--date=now') if has else git('commit', '-m', 'directe')
                p = git('push', '-f', 'origin', 'live')
                if p.returncode == 0:
                    last = h
                    print(time.strftime('%H:%M:%S'), 'pujat', len(open(F, 'rb').read()) // 1024, 'KB')
                else:
                    print(time.strftime('%H:%M:%S'), 'error en pujar:', (p.stderr or r.stderr).strip()[:300])
    except KeyboardInterrupt:
        break
    except Exception as e:
        print('error:', e)
    time.sleep(45)
