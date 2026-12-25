#!/usr/bin/env python3
"""Fabrique la salle « cabane » (la cabane de la plage) avec les dessins de la commande :
sols et murs de assets-src/monde/commande/sols-cabane.jpg, meubles de la planche « cabane ».

    python tools/build_cabane.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MAPS = ROOT / "public/assets/maps"
T, W, H = 32, 26, 18
X1, X2, HAUT, SOL, BAS = 3 * T, 23 * T, 2 * T, 5 * T, 16 * T  # murs gauche/droite, haut du mur, début et fin du plancher
PORTE = (12 * T, 14 * T)
MEUBLE = 150  # largeur affichée d'une case de la planche : la porte dessinée fait alors 108 px pour un joueur de 70
MEUBLES = [  # dessin, x, y du pied, (largeur, profondeur) au sol qui bloquent
    ("fenetre", 250, 142, None), ("tableau", 660, 128, None), ("fenetre", 560, 142, None), ("horloge", 470, 172, (40, 16)),
    ("poele", 160, 212, (72, 30)), ("buches", 160, 268, (72, 22)), ("bibliotheque", 340, 190, (92, 26)), ("lit", 655, 268, (116, 64)),
    ("lampe", 560, 212, (40, 18)), ("ordinateur", 165, 392, (108, 44)), ("tapis", 416, 372, None), ("table", 416, 340, (100, 40)),
    ("coffre", 676, 360, (70, 34)), ("chat", 262, 300, (56, 16)), ("tonneau", 128, 488, (52, 20)), ("seau", 196, 492, (36, 14)),
    ("caisse", 674, 484, (76, 30)), ("plante", 588, 488, (40, 14)),
]


def dessin():
    src = Image.open(ROOT / "assets-src/monde/commande/sols-cabane.jpg").convert("RGB")
    im = Image.new("RGB", (W * T, H * T), (24, 19, 17))
    def pave(boite, zone, z):
        m = src.crop(boite)
        m = m.resize((round(m.width * z), round(m.height * z)), Image.LANCZOS)
        x1, y1, x2, y2 = zone
        p = Image.new("RGB", (x2 - x1, y2 - y1))
        for i, x in enumerate(range(0, p.width, m.width)):  # une case sur deux en miroir : pas de couture
            for y in range(0, p.height, m.height):
                p.paste(m if i % 2 == 0 else m.transpose(Image.FLIP_LEFT_RIGHT), (x, y))
        im.paste(p, (x1, y1))
    pave((4, 6, 250, 200), (X1, SOL, X2, BAS), .5)
    pave((8, 1032, 250, 1220), (X1, HAUT, X2, SOL), 96 / 188)
    poteau = src.crop((1050, 852, 1070, 1018)).resize((16, 128), Image.LANCZOS)  # montant de rondin
    for x in (X1 - 16, X2):
        for y in range(HAUT - 8, BAS + 16, 128):
            im.paste(poteau.crop((0, 0, 16, min(128, BAS + 16 - y))), (x, y))
    pave((8, 1100, 250, 1130), (X1 - 16, BAS, X2 + 16, BAS + 16), .55)
    a = np.array(im).astype(float)
    ombre = np.ones(a.shape[:2])
    for k in range(26):  # ombre au pied du mur du fond et des côtés
        ombre[SOL + k, X1:X2] *= .62 + .38 * k / 26
        if k < 12:
            ombre[SOL:BAS, X1 + k] *= .78 + .22 * k / 12
            ombre[SOL:BAS, X2 - 1 - k] *= .78 + .22 * k / 12
    im = Image.fromarray((a * ombre[..., None]).astype(np.uint8))
    im.paste(src.crop((330, 1395, 440, 1420)).resize((PORTE[1] - PORTE[0], 32), Image.LANCZOS), (PORTE[0], BAS))  # seuil de pierre
    return im


def prop(**k):
    return [{"name": n, "type": "string" if isinstance(v, str) else "float", "value": v} for n, v in k.items()]


def main():
    libre = np.zeros((H, W), bool)
    libre[SOL // T:BAS // T, X1 // T:X2 // T] = True
    libre[BAS // T, PORTE[0] // T:PORTE[1] // T] = True
    objets = []
    def objet(type_, x, y, w=0, h=0, **k):
        objets.append({"id": len(objets) + 1, "type": type_, "x": x, "y": y, "width": w, "height": h, "rotation": 0, "visible": True,
                       **({"point": True} if type_ == "spawn" else {}), "properties": prop(**k)})
    milieu = sum(PORTE) / 2
    objet("spawn", milieu, BAS - 24, spawnId="default")
    objet("door", PORTE[0], BAS, PORTE[1] - PORTE[0], T, doorId="cabane_sud", targetRoom="monde", targetSpawn="from_cabane")
    for tag, x, y, sol in MEUBLES:
        plus = {} if sol else {"renderSortY": 1.0} if tag != "tapis" else {}
        objet("decor", x, y, sheet="cabane", tag=tag, renderWidth=MEUBLE, **plus)
        if sol:  # une case est fermée si le meuble en couvre une bonne part
            for r in range(H):
                for c in range(W):
                    lx = min(x + sol[0] / 2, (c + 1) * T) - max(x - sol[0] / 2, c * T)
                    ly = min(y, (r + 1) * T) - max(y - sol[1], r * T)
                    if lx > T / 3 and ly > 5:
                        libre[r, c] = False
    dessin().save(MAPS / "tilesets/cabane.webp", quality=90, method=6)
    (MAPS / "tilesets/cabane.tsj").write_text(json.dumps({
        "type": "tileset", "name": "cabane", "version": "1.10", "tilewidth": T, "tileheight": T, "columns": W, "tilecount": W * H,
        "image": "cabane.webp", "imagewidth": W * T, "imageheight": H * T, "margin": 0, "spacing": 0}) + "\n", encoding="utf-8", newline="\n")
    calque = lambda i, nom, data, vis: {"id": i, "type": "tilelayer", "name": nom, "width": W, "height": H, "visible": vis, "opacity": 1,
                                        "x": 0, "y": 0, "data": data}
    (MAPS / "cabane.tmj").write_text(json.dumps({
        "type": "map", "version": "1.10", "orientation": "orthogonal", "renderorder": "right-down", "width": W, "height": H,
        "tilewidth": T, "tileheight": T, "infinite": False, "nextobjectid": len(objets) + 1, "nextlayerid": 4,
        "properties": prop(roomId="cabane", displayName="La cabane de la plage", music="cafe", zone="building"),
        "tilesets": [{"firstgid": 1, "source": "tilesets/cabane.tsj"}],
        "layers": [calque(1, "ground", list(range(1, W * H + 1)), True), calque(2, "collision", (~libre).astype(int).ravel().tolist(), False),
                   {"id": 3, "type": "objectgroup", "name": "objects", "visible": True, "opacity": 1, "x": 0, "y": 0, "objects": objets}],
    }, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("cabane", W, "×", H, int(libre.sum()), "cases libres")


if __name__ == "__main__":
    main()
