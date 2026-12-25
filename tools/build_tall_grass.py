#!/usr/bin/env python3
"""Hautes herbes : dessine la planche des touffes et pose les zones sur les quatre routes.

Chaque zone est un objet Tiled `tall_grass` (rectangle aligné sur les tuiles, propriétés `grassId` et `creatures`).
Usage : python tools/build_tall_grass.py
"""
import json
import random
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
MAPS = ROOT / 'public/assets/maps'
SHEET = ROOT / 'public/assets/sprites/hautes_herbes'
W, H, VARIANTES = 32, 28, 4  # variantes 0-1 : rangs pairs ; 2-3 : rangs impairs, en quinconce
VERTS = ['#1f5f33', '#2b7a3c', '#3b9446', '#5cb552', '#9adb68']

# (colonne, ligne, largeur, hauteur) en tuiles ; les chemins restent libres : l'herbe est toujours un choix.
ZONES = {
    'route_nord': (['rootkit-stealth', 'fork-bomb', 'botnet'], [(2, 2, 8, 4), (3, 6, 3, 5), (9, 18, 8, 5), (12, 23, 5, 3)]),
    'route_est': (['fork-bomb', 'spyware', 'botnet'], [(24, 2, 9, 4), (28, 6, 3, 5), (2, 17, 9, 4), (9, 21, 7, 4)]),
    'route_sud': (['buffer-overflow', 'rootkit-stealth', 'fork-bomb'], [(2, 2, 6, 5), (8, 2, 6, 3), (30, 17, 8, 4), (34, 21, 4, 5)]),
    'route_ouest': (['spyware', 'cron-demon', 'buffer-overflow'], [(23, 2, 7, 5), (30, 2, 7, 4), (3, 17, 6, 5), (10, 20, 7, 5)]),
}


def planche():
    SHEET.mkdir(parents=True, exist_ok=True)
    rnd = random.Random(133)
    image = Image.new('RGBA', (W * VARIANTES, H))
    d = ImageDraw.Draw(image)
    for v in range(VARIANTES):
        for cx in ((8 + rnd.randint(-2, 1), 24 + rnd.randint(-1, 2)) if v < 2 else (3, 16 + rnd.randint(-1, 1), 29)):  # deux touffes par case, en éventail
            base, x0 = H - 1, v * W + cx
            d.ellipse([x0 - 6, base - 3, x0 + 6, base], fill=VERTS[0])
            for couche, brins in enumerate(((-7, 0, 7), (-5, -2, 4, 6), (-3, 2))):  # du fond sombre vers l'avant clair
                for pente in brins:
                    haut = rnd.randint(19, 24) - couche * 4 - abs(pente) // 2
                    pied = x0 + pente // 2
                    bout = max(v * W, min(v * W + W - 1, x0 + pente))
                    d.line([(pied, base - 1), (bout, base - haut)], fill=VERTS[couche], width=3)
                    d.line([(pied, base - 1), (bout, base - haut)], fill=VERTS[couche + 1])
                    d.point((bout, base - haut), fill=VERTS[couche + 2])
    image.save(SHEET / 'sheet.png')
    manifeste = {
        'name': 'hautes_herbes', 'image': 'sheet.png', 'frameW': W, 'frameH': H, 'cols': VARIANTES, 'rows': 1,
        'frames': [{'i': i, 'x': i * W, 'y': 0, 'w': W, 'h': H} for i in range(VARIANTES)],
        'tags': {'touffe': {'from': 0, 'to': VARIANTES - 1}},
    }
    (SHEET / 'hautes_herbes.json').write_text(json.dumps(manifeste, indent=2) + '\n', encoding='utf-8')


def cartes():
    for salle, (creatures, zones) in ZONES.items():
        fichier = MAPS / f'{salle}.tmj'
        carte = json.loads(fichier.read_text(encoding='utf-8'))
        objets = next(c for c in carte['layers'] if c['name'] == 'objects')['objects']
        objets[:] = [o for o in objets if o['type'] != 'tall_grass']
        suivant = max(o['id'] for o in objets) + 1
        for i, (x, y, w, h) in enumerate(zones):
            objets.append({
                'id': suivant + i, 'name': '', 'type': 'tall_grass', 'x': x * 32, 'y': y * 32, 'width': w * 32, 'height': h * 32,
                'rotation': 0, 'visible': True, 'properties': [
                    {'name': 'grassId', 'type': 'string', 'value': f"{salle.replace('_', '-')}-herbes-{i + 1}"},
                    {'name': 'creatures', 'type': 'string', 'value': ','.join(creatures)},
                ],
            })
        carte['nextobjectid'] = suivant + len(zones)
        fichier.write_text(json.dumps(carte, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    planche()
    cartes()
