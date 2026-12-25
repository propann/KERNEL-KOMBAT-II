#!/usr/bin/env python3
"""Root Café : un grand café d'un seul tenant, avec un seul sol.

Au nord, le bar et le coin détente ; au milieu et au sud, deux rangées de quatre tables de duel ;
une allée droite relie la porte de la ville (sud) à celle de l'arène (nord).
Régénère public/assets/maps/central_hall.tmj. Usage : python tools/build_root_cafe.py
"""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / 'public/assets/maps/central_hall.tmj'
SPRITES = ROOT / 'public/assets/sprites'
T, W, H = 32, 37, 26
AXE = W * T // 2          # milieu de l'allée et des deux portes
PORTE = (17, 18, 19)      # colonnes des portes
MUR = (294, 295)          # pierre du tileset central_building

objets = []


def ajoute(sorte, x, y, w=0, h=0, /, **props):
    kinds = {bool: 'bool', int: 'int', str: 'string'}
    objets.append({
        'id': len(objets) + 1, 'name': '', 'type': sorte, 'x': x, 'y': y, 'width': w, 'height': h,
        'rotation': 0, 'visible': True, **({'point': True} if not w else {}),
        'properties': [{'name': k, 'type': kinds[type(v)], 'value': v} for k, v in props.items()],
    })


def silhouette(sheet, tag):
    """Cadre de la partie dessinée : plus gros morceau, sans la tranche du voisin."""
    atlas = json.loads((SPRITES / sheet / f'{sheet}.json').read_text(encoding='utf-8'))
    f = atlas['frames'][atlas['tags'][tag]['from']]
    image = Image.open(SPRITES / sheet / atlas['image']).convert('RGBA')
    alpha = image.crop((f['x'], f['y'], f['x'] + f['w'], f['y'] + f['h'])).getchannel('A').point(lambda a: 255 if a > 40 else 0)
    pleines = [alpha.crop((x, 0, x + 1, f['h'])).getbbox() is not None for x in range(f['w'])]
    debut, meilleur = None, (0, 0)
    for x, plein in enumerate([*pleines, False]):
        if plein and debut is None:
            debut = x
        elif not plein and debut is not None:
            meilleur, debut = max(meilleur, (debut, x), key=lambda p: p[1] - p[0]), None
    x0, x1 = meilleur
    _, y0, _, y1 = alpha.crop((x0, 0, x1, f['h'])).getbbox()
    return f'{x0},{y0},{x1 - x0},{y1 - y0}'


def decor(sheet, tag, x, y, largeur, emprise=(0, 0), **props):
    ajoute('decor', x, y, sheet=sheet, tag=tag, renderWidth=largeur, renderCrop=silhouette(sheet, tag),
           solidWidth=emprise[0], solidDepth=emprise[1], **props)


def paire(sheet, tag, ecart, y, largeur, emprise=(0, 0), **props):
    """Même meuble des deux côtés de l'allée."""
    for x in (AXE - ecart, AXE + ecart):
        decor(sheet, tag, x, y, largeur, emprise, **props)


# --- entrées
ajoute('spawn', AXE, 336, spawnId='default')
ajoute('spawn', AXE, 744, spawnId='from_park')
ajoute('spawn', AXE, 112, spawnId='from_arena')
ajoute('door', PORTE[0] * T, (H - 1) * T, 96, T, doorId='central_south', targetRoom='monde', targetSpawn='from_central_hall')
ajoute('door', PORTE[0] * T, 0, 96, T, doorId='central_north', targetRoom='arena', targetSpawn='from_central')

# --- huit tables de duel, deux rangées de quatre
for i, (centre, haut) in enumerate((x, y) for y in (400, 608) for x in (160, 412, 772, 1024)):
    table = f'central_hall:{i + 1}'
    ajoute('table', centre - 80, haut, 160, 80, tableId=table, kind='free')
    ajoute('seat', centre - 80, haut + 96, tableId=table, side=1, facing='right')
    ajoute('seat', centre + 80, haut + 96, tableId=table, side=2, facing='left')
    ajoute('table_screen', centre - 60, haut - 59, 120, 36, tableId=table)
    decor('root_cafe', 'arcade_double', centre, haut + 80, 128, (128, 64))

# --- le bar, d'un seul bloc contre le mur nord
decor('root_cafe', 'vitrine', 108, 208, 68, (68, 46))
decor('root_cafe', 'comptoir', 208, 208, 132, (132, 50))
decor('root_cafe', 'machine_cafe', 305, 208, 62, (62, 40))
ajoute('food_shop', 224, 256, foodId='cafe-comptoir')
decor('salon_accessoires', 'distributeur', 416, 120, 60, (56, 38))
decor('salon_accessoires', 'poubelle', 470, 116, 26, (26, 24))

# --- le coin détente, autour du tapis
decor('mobilier_salon', 'tapis', 944, 262, 210, renderLayer='sol')
decor('root_cafe', 'canape', 944, 160, 124, (116, 44))
decor('mobilier_salon', 'table_basse', 944, 224, 70, (62, 34))
decor('cafe_mobilier_lateral', 'fauteuil_mur_gauche', 856, 232, 47, (39, 30))
decor('cafe_mobilier_lateral', 'fauteuil_mur_droit', 1032, 232, 47, (39, 30))
decor('salon_accessoires', 'meuble_jeux', 1104, 120, 72, (68, 34))
decor('salon_accessoires', 'vitrine_trophees', 768, 120, 84, (80, 36))

# --- murs et plantes, en symétrie de l'allée
paire('salon_architecture', 'lanterne_murale', 84, 62, 16)
paire('salon_architecture', 'lanterne_murale', 520, 62, 16)
paire('root_cafe', 'plante', 72, 124, 38, (30, 26))
paire('root_cafe', 'plante', 72, 790, 38, (30, 26))
decor('salon_accessoires', 'plante_tombante', 144, 74, 34)
decor('salon_accessoires', 'plante_tombante', 272, 74, 34)
decor('carte_monde', 'carte_monde', 944, 62, 100)

# --- habitants, à l'écart des sièges
ajoute('npc', 664, 216, npcId='tux', facing='down')
ajoute('npc', 520, 280, npcId='linus', facing='down')
ajoute('npc', 1104, 304, npcId='clippy', facing='down')


def main():
    carte = json.loads(MAP.read_text(encoding='utf-8'))
    # Intérieur du motif seulement : ses cases de bord portent le quadrillage de la planche.
    parquet = [(1 + y % 2) * 48 + 9 + x % 2 + 1 for y in range(H) for x in range(W)]
    murs = []
    for y in range(H):
        for x in range(W):
            mur = x in (0, W - 1) or y in (0, 1, H - 1)
            murs.append(MUR[x % 2] if mur and x not in PORTE else 0)
    calques = {'ground': parquet, 'architecture': murs, 'collision': [int(bool(g)) for g in murs]}
    carte.update(width=W, height=H, nextobjectid=len(objets) + 1)
    for calque in carte['layers']:
        if calque['type'] == 'tilelayer':
            calque.update(width=W, height=H, data=calques[calque['name']])
        else:
            calque['objects'] = objets
    for p in carte['properties']:
        if p['name'] == 'displayName':
            p['value'] = 'Root Café'
    MAP.write_text(json.dumps(carte, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    print(f'{len(objets)} objets, {W}x{H} tuiles')


if __name__ == '__main__':
    main()
