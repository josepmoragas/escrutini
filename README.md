# Escrutini

Eina per seguir la nit electoral de les generals del 29 de novembre de 2026: projecció en directe a partir dels fitxers de premsa d'Interior, escons per circumscripció, participació i predictor.

**Provisional:** abans del recompte real, les xifres són estimacions (a partir de l'avanç de participació i de les enquestes), no resultats.

## Veure el directe
Obre `https://EL_TEU_USUARI.github.io/EL_TEU_REPO/?directe=EL_TEU_USUARI/EL_TEU_REPO`. Es refresca sol cada 30 s.
El directe es llegeix de la branca `live` d'aquest repositori. Pot trigar uns minuts a arribar (la memòria cau de GitHub).

## Fonts
- Resultats electorals històrics i fitxers de premsa del Ministeri de l'Interior.
- Enquestes: Viquipèdia (CC BY-SA).
- Indicadors: CIS, estudi 3584.

## Fer-lo servir tu mateix
`python3 arrenca.py` (usuari i contrasenya de premsa d'Interior) i, en una altra finestra, `python3 publica.py` si vols publicar el directe.
