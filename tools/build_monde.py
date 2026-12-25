#!/usr/bin/env python3
"""Fabrique la salle « monde » : la carte du monde illustrée, où l'on marche pour de vrai.

Source : assets-src/monde/carte-du-monde.png (1536×1024, fond transparent), agrandie ×3 pour
qu'un joueur de 70 px passe juste sous les portes. Toutes les coordonnées ci-dessous sont
en pixels de la SOURCE : on les lit directement sur le dessin.

  SOL        où l'on marche (polygones, et tracés = ligne + largeur)
  OBSTACLES  ce qui bloque à l'intérieur du sol
  BATIMENTS  porte dessinée sur la façade -> salle, et point où l'on ressort

    python tools/build_monde.py [--apercu image.png]
"""
import json
import re
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MAPS, SPRITES = ROOT / "public/assets/maps", ROOT / "public/assets/sprites"
Z, T = 3, 32
MER = (40, 110, 170)

SOL = [
    # Île de la Cathédrale du Noyau et pont de la Compilation
    [(168, 294), (192, 296), (225, 303), (262, 303), (290, 312), (312, 323), (345, 316), (380, 303), (425, 326),
     (500, 363), (548, 386), (590, 418), (560, 418), (528, 402), (470, 374), (400, 340), (375, 345), (330, 353),
     (280, 354), (236, 346), (240, 332), (225, 317), (185, 313)],
    # Ville : pré du nord-ouest, chemin et escalier de la Syntaxe
    [(512, 407), (545, 398), (575, 402), (625, 412), (626, 470), (650, 505), (735, 545), (700, 545), (600, 500), (560, 478), (526, 476), (530, 440)],
    [(744, 240), (796, 240), (803, 366), (812, 370), (800, 395), (790, 420), (790, 500), (815, 548), (725, 548), (746, 500), (746, 420),
     (745, 395), (700, 400), (695, 378), (732, 366)],
    # Sanctuaire
    [(655, 200), (690, 188), (735, 200), (735, 172), (768, 152), (802, 172), (802, 200), (840, 185), (885, 200), (880, 212),
     (845, 236), (800, 246), (735, 246), (690, 240), (660, 215)],
    # Trottoirs du laboratoire et du stade
    [(815, 572), (850, 545), (872, 560), (868, 575), (905, 592), (938, 586), (975, 615), (960, 640), (900, 612)],
    [(890, 476), (915, 478), (960, 455), (975, 465), (905, 512), (880, 500)],
    # Rive sud, devant le bâtiment central
    [(600, 655), (640, 640), (672, 672), (690, 676), (752, 676), (784, 676), (850, 676), (885, 672), (930, 650), (936, 662), (905, 684),
     (860, 696), (680, 696), (640, 690), (606, 676)],
    # Cathédrale du Système
    [(1062, 398), (1100, 372), (1137, 352), (1128, 338), (1160, 322), (1178, 332), (1200, 320), (1224, 330), (1230, 344), (1252, 358),
     (1276, 356), (1240, 382), (1192, 364), (1180, 374), (1238, 404), (1200, 424), (1110, 432), (1072, 418)],
    # Empire propriétaire
    [(1028, 676), (1052, 668), (1075, 688), (1143, 654), (1195, 680), (1205, 664), (1225, 648), (1202, 625), (1232, 600), (1258, 612),
     (1276, 598), (1330, 626), (1306, 645), (1330, 652), (1365, 650), (1318, 676), (1290, 668), (1262, 672), (1246, 692),
     (1238, 706), (1292, 730), (1290, 742), (1235, 768), (1235, 782), (1300, 808), (1252, 832), (1238, 816), (1206, 798), (1162, 818),
     (1168, 838), (1118, 838), (1120, 818), (1076, 796), (1036, 812), (1015, 806), (1036, 775), (985, 745), (990, 712), (1036, 700)],
    # Temple Linux : dalles et prairie
    [(240, 556), (262, 545), (300, 558), (345, 540), (366, 520), (384, 504), (446, 486), (450, 506), (395, 520), (378, 545), (322, 580),
     (300, 600), (270, 592), (250, 575)],
    [(330, 592), (372, 612), (410, 625), (418, 660), (402, 690), (388, 686), (356, 672), (372, 648), (330, 620)],
    # Route 01, champ de bugs, plage du départ
    [(420, 728), (450, 712), (500, 700), (530, 716), (560, 735), (534, 778), (600, 786), (610, 812), (690, 815), (712, 860), (760, 872),
     (798, 862), (840, 890), (815, 936), (770, 958), (705, 958), (660, 955), (590, 938), (562, 905), (548, 882), (505, 868),
     (506, 838), (440, 806), (398, 786), (374, 752)],
    # Le parc des Daemons
    [(250, 800), (300, 800), (345, 815), (400, 822), (450, 846), (468, 884), (486, 912), (516, 928), (500, 948), (400, 962), (362, 950),
     (362, 928), (230, 926), (190, 896), (200, 884), (252, 872), (258, 835), (238, 818)],
    # Quai de l'Empire
    [(944, 835), (970, 812), (1005, 796), (1026, 812), (1008, 846), (986, 858)],
]
TRACES = [  # (largeur, points)
    (34, [(530, 402), (578, 425), (594, 444), (576, 468), (600, 494), (660, 522), (770, 568)]),
    (36, [(972, 457), (900, 498), (840, 530), (770, 568), (700, 605), (620, 645), (598, 660)]),
    (34, [(770, 568), (850, 585), (900, 610), (955, 636)]),
    (30, [(962, 460), (1010, 434), (1062, 408), (1090, 398)]),
    (28, [(945, 628), (988, 646), (1040, 678), (1075, 694)]),
    (28, [(604, 660), (560, 678), (500, 706), (455, 722)]),
    (22, [(436, 497), (470, 496), (500, 490), (530, 488), (566, 480)]),
    (24, [(305, 575), (355, 606), (402, 642), (374, 668), (410, 694), (440, 722)]),
    (20, [(290, 592), (236, 606), (234, 626), (282, 645)]),
    (28, [(445, 792), (400, 808), (355, 824)]),
    (28, [(550, 876), (512, 890), (470, 910)]),
    (22, [(830, 886), (865, 880), (890, 868), (920, 874), (934, 860), (965, 862), (985, 845)]),
    (24, [(604, 664), (636, 690), (672, 698), (720, 692), (850, 692), (925, 664)]),
    (26, [(1010, 802), (1060, 776), (1105, 750)]),
]
OBSTACLES = [
    [(249, 300), (278, 300), (278, 354), (249, 354)],  # gargouille
    [(308, 336), (374, 330), (374, 352), (308, 352)],  # barrière
    [(611, 444), (630, 444), (630, 480), (611, 480)],
    [(762, 556), (775, 556), (775, 574), (762, 574)],  # poteau du carrefour
    [(690, 178), (719, 178), (719, 238), (690, 238)], [(817, 178), (846, 178), (846, 238), (817, 238)],
    [(835, 520), (850, 520), (850, 567), (835, 567)], [(866, 520), (873, 520), (873, 566), (866, 566)],
    [(870, 562), (888, 556), (909, 574), (897, 585)],
    [(647, 657), (675, 657), (675, 687), (647, 687)], [(866, 652), (893, 652), (893, 682), (866, 682)],
    [(624, 660), (643, 660), (643, 676), (624, 676)],
    [(1105, 422), (1105, 398), (1160, 374), (1184, 394), (1122, 430)], [(1230, 340), (1244, 340), (1244, 369), (1230, 369)],
    [(1120, 326), (1138, 326), (1138, 358), (1120, 358)], [(1174, 336), (1192, 336), (1192, 384), (1174, 384)],
    [(1088, 692), (1133, 666), (1180, 692), (1136, 712)], [(1008, 738), (1056, 708), (1086, 735), (1056, 764)],
    [(1180, 735), (1210, 708), (1256, 738), (1216, 766)], [(1087, 786), (1133, 762), (1184, 786), (1137, 812)],
    [(1108, 733), (1118, 718), (1146, 718), (1158, 733), (1146, 750), (1118, 750)],
    [(1270, 662), (1280, 654), (1320, 676), (1366, 650), (1376, 660), (1320, 690)], [(1186, 608), (1230, 628), (1230, 646), (1186, 625)],
    [(1210, 620), (1228, 620), (1228, 652), (1210, 652)], [(1252, 638), (1268, 638), (1268, 674), (1252, 674)],
    [(1248, 700), (1278, 700), (1278, 724), (1248, 724)], [(1276, 725), (1294, 725), (1294, 772), (1276, 772)],
    [(1240, 760), (1252, 758), (1306, 790), (1300, 804), (1238, 774)], [(1198, 800), (1216, 800), (1216, 842), (1198, 842)],
    [(980, 786), (1030, 758), (1038, 768), (990, 796)], [(1022, 788), (1034, 788), (1034, 820), (1022, 820)],
    [(973, 755), (985, 755), (985, 795), (973, 795)], [(976, 712), (1030, 694), (1036, 704), (985, 730)],
    [(510, 732), (532, 732), (532, 762), (510, 762)], [(710, 900), (732, 900), (732, 932), (710, 932)],
    [(536, 738), (648, 738), (648, 776), (536, 776)], [(734, 900), (865, 900), (865, 938), (734, 938)],
    [(600, 780), (686, 786), (686, 812), (600, 812)], [(688, 765), (728, 765), (728, 818), (688, 818)],
    [(710, 800), (774, 800), (774, 866), (710, 866)], [(762, 846), (786, 846), (786, 872), (762, 872)],
    [(331, 818), (391, 818), (391, 876), (331, 876)], [(192, 812), (254, 812), (254, 868), (226, 880), (192, 868)],
    [(345, 898), (386, 898), (386, 956), (345, 956)], [(291, 890), (312, 890), (312, 922), (291, 922)],
    [(302, 914), (333, 914), (333, 935), (302, 935)], [(392, 936), (500, 912), (502, 936), (440, 966), (392, 962)],
    [(384, 700), (416, 700), (416, 750), (384, 750)], [(272, 822), (287, 822), (287, 834), (272, 834)],
]
# salle: (porte x1,y1,x2,y2 ; sortie x,y ; point d'arrivée déjà présent dans la salle)
BATIMENTS = {
    "cathedrale_linux": ((342, 300, 364, 313), (372, 320), "from_temple"),
    "temple_linux": ((240, 545, 256, 557), (276, 572), "from_park"),
    "sanctuaire": ((750, 160, 787, 172), (768, 224), "default"),
    "hall": ((646, 494, 674, 506), (668, 528), "default"),
    "arena": ((892, 474, 912, 486), (892, 502), "from_central"),
    "linux_lab": ((912, 582, 938, 592), (914, 610), "from_hall"),
    "central_hall": ((754, 664, 784, 677), (768, 690), "from_park"),
    "cathedrale_windows": ((1198, 318, 1224, 332), (1204, 352), "from_temple"),
    "temple_windows": ((1280, 598, 1312, 612), (1262, 636), "from_park"),
    "park": ((226, 866, 246, 880), (262, 894), "from_hall"),
}
SORTIES = {  # porte existante de chaque salle qui s'ouvre désormais sur le monde
    "cathedrale_linux": "cathedrale_linux_south", "temple_linux": "temple_linux_south", "sanctuaire": "sanctuaire_south",
    "hall": "hall_east", "arena": "arena_south", "linux_lab": "lab_north", "central_hall": "central_south",
    "cathedrale_windows": "cathedrale_windows_south", "temple_windows": "temple_windows_south", "park": "park_west",
}
EFFACER = [(1110, 925, 1325, 1006), (1345, 825, 1515, 1004), (1375, 48, 1515, 198)]  # titre et boussoles
PANNEAU = (726, 496, 811, 573)  # « Carrefour central » : on passe derrière


def dessin():
    src = Image.open(ROOT / "assets-src/monde/carte-du-monde.png").convert("RGBA")
    fond = Image.new("RGBA", src.size, (*MER, 255))
    for b in EFFACER:
        src.paste((0, 0, 0, 0), b)
    fond.alpha_composite(src)
    a = np.array(fond.convert("RGB"))
    # Le bandeau « Bâtiment central » cachait la rive : il descend dans la mer, la rive est prolongée.
    x1, y1, x2, y2 = 675, 680, 863, 733
    bande = a[y1:y2, x1:x2].copy()
    img = Image.fromarray(bande)
    s1, s2, haut = 606, 646, 664
    def bord(x):
        c = a[haut:726, x].astype(int)
        brun = np.where((c[:, 0] > c[:, 1] + 8) & (c[:, 0] > c[:, 2]))[0]
        return haut + (brun[0] if len(brun) else 24)
    bords = np.array([bord(x) for x in range(s1, s2)])
    bords = np.round(np.polyval(np.polyfit(range(len(bords)), bords, 1), range(len(bords)))).astype(int)
    neuf = a.copy()
    b1, b2 = bord(x1 - 2), bord(x2 + 2)
    for x in range(x1, x2):
        t = (x - x1) / (x2 - x1)
        k = (x - x1) % (2 * (s2 - s1))
        k = k if k < s2 - s1 else 2 * (s2 - s1) - 1 - k
        cible = round(b1 + (b2 - b1) * t + 9 * np.sin(np.pi * t) + 2 * np.sin(x / 13) * np.sin(np.pi * t))
        for y in range(y1 + 1, y2 + 6):
            if y >= 728:  # mer du large, prise à droite
                neuf[y, x] = a[y, 885 + k]
                continue
            d = y - cible
            if d < -9:  # herbe : on rebondit dans la bande sûre au-dessus de la falaise
                d = -9 + abs((-9 - d) % 12 - 6) - 6
            neuf[y, x] = a[min(bords[k] + d, 727), s1 + k]
    # allée devant la porte
    neuf[y1 + 1:y1 + 14, 752:786] = a[668 + 6:668 + 8, 752:786].repeat(7, 0)[:13]
    a = neuf
    ruban = np.array(img)
    clair = (ruban.min(2) > 95) & (ruban[..., 0] > ruban[..., 2] + 12) & (ruban[..., 0] > ruban[..., 1].astype(int) + 4)
    m = np.zeros(ruban.shape[:2], np.uint8)
    cs, _ = cv2.findContours(cv2.dilate(clair.astype(np.uint8), np.ones((5, 5))), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(m, [max(cs, key=cv2.contourArea)], -1, 1, -1)
    a[y1 + 50:y2 + 50, x1:x2][m > 0] = ruban[m > 0]
    return a


def marche(h, w):
    fin = np.zeros((h * 4, w * 4), np.uint8)
    p = lambda pts: np.round(np.array(pts) * 4).astype(np.int32)
    for poly in SOL:
        cv2.fillPoly(fin, [p(poly)], 1)
    for larg, pts in TRACES:
        cv2.polylines(fin, [p(pts)], False, 1, larg * 4)
    for poly in OBSTACLES:
        cv2.fillPoly(fin, [p(poly)], 0)
    for (x1, y1, x2, y2), _, _ in BATIMENTS.values():
        fin[y1 * 4:(y2 + 4) * 4, x1 * 4:x2 * 4] = 1
    # une case est libre si la majorité de sa surface l'est
    return cv2.resize(fin.astype(np.float32), (w * Z // T, h * Z // T), interpolation=cv2.INTER_AREA) >= .5


def prop(**k):
    return [{"name": n, "type": "string" if isinstance(v, str) else "float", "value": v} for n, v in k.items()]


def main():
    a = dessin()
    h, w = a.shape[:2]
    grand = Image.fromarray(a).resize((w * Z, h * Z), Image.LANCZOS)
    libre = marche(h, w)
    H, W = libre.shape
    # tout ce qui n'est pas relié au carrefour est fermé
    n, etiq = cv2.connectedComponents(libre.astype(np.uint8), connectivity=4)
    c = lambda x, y: (int(y * Z // T), int(x * Z // T))
    ville = etiq[c(800, 566)]
    objets, ident = [], 0
    def objet(type_, x, y, w_=0, h_=0, **k):
        nonlocal ident
        ident += 1
        o = {"id": ident, "type": type_, "x": x, "y": y, "width": w_, "height": h_, "rotation": 0, "visible": True, "properties": prop(**k)}
        if type_ == "spawn":
            o["point"] = True
        objets.append(o)
    objet("spawn", 800 * Z, 580 * Z, spawnId="default")
    for salle, (porte, (sx, sy), arrivee) in BATIMENTS.items():
        for nom, (x, y) in ((f"sortie {salle}", (sx, sy)), (f"porte {salle}", ((porte[0] + porte[2]) / 2, porte[3] - 1))):
            if etiq[c(x, y)] != ville:
                print("NON RELIÉ :", nom)
        objet("door", porte[0] * Z, porte[1] * Z, (porte[2] - porte[0]) * Z, (porte[3] - porte[1]) * Z,
              doorId="monde_" + salle, targetRoom=salle, targetSpawn=arrivee)
        objet("spawn", sx * Z, sy * Z, spawnId="from_" + salle)
    x1, y1, x2, y2 = PANNEAU
    objet("decor", (x1 + x2) / 2 * Z, y2 * Z, sheet="monde_devant", tag="carrefour", renderWidth=(x2 - x1) * Z,
          renderCrop=f"0,0,{(x2 - x1) * Z},{(y2 - y1) * Z}")
    libre &= etiq == ville

    ts = MAPS / "tilesets"
    grand.save(ts / "monde.webp", quality=88, method=6)
    (ts / "monde.tsj").write_text(json.dumps({
        "type": "tileset", "name": "monde", "version": "1.10", "tilewidth": T, "tileheight": T, "columns": W, "tilecount": W * H,
        "image": "monde.webp", "imagewidth": W * T, "imageheight": H * T, "margin": 0, "spacing": 0}) + "\n", encoding="utf-8", newline="\n")
    calque = lambda i, nom, data, vis: {"id": i, "type": "tilelayer", "name": nom, "width": W, "height": H, "visible": vis, "opacity": 1, "x": 0, "y": 0, "data": data}
    (MAPS / "monde.tmj").write_text(json.dumps({
        "type": "map", "version": "1.10", "orientation": "orthogonal", "renderorder": "right-down", "width": W, "height": H,
        "tilewidth": T, "tileheight": T, "infinite": False, "nextobjectid": ident + 1, "nextlayerid": 4,
        "properties": prop(roomId="monde", displayName="Le monde de Kernel Kombat", music="bugs", zone="outdoor"),
        "tilesets": [{"firstgid": 1, "source": "tilesets/monde.tsj"}],
        "layers": [calque(1, "ground", list(range(1, W * H + 1)), True), calque(2, "collision", (~libre).astype(int).ravel().tolist(), False),
                   {"id": 3, "type": "objectgroup", "name": "objects", "visible": True, "opacity": 1, "x": 0, "y": 0, "objects": objets}],
    }, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    # Panneau découpé : redessiné par-dessus le joueur qui passe derrière.
    pan = np.array(grand.crop([v * Z for v in PANNEAU]).convert("RGBA"))
    m = np.zeros(pan.shape[:2], np.uint8)
    cv2.rectangle(m, (3, 6), ((x2 - x1) * Z - 5, 51 * Z), 1, -1)
    cv2.rectangle(m, (38 * Z + 1, 51 * Z), (44 * Z + 1, pan.shape[0] - 1), 1, -1)
    pan[m == 0] = 0
    d = SPRITES / "monde_devant"
    d.mkdir(exist_ok=True)
    Image.fromarray(pan).save(d / "sheet.png", optimize=True)
    fh, fw = pan.shape[:2]
    (d / "monde_devant.json").write_text(json.dumps({
        "name": "monde_devant", "image": "sheet.png", "frameW": fw, "frameH": fh, "cols": 1, "rows": 1,
        "frames": [{"i": 0, "x": 0, "y": 0, "w": fw, "h": fh}], "tags": {"carrefour": {"from": 0, "to": 0}}}, indent=1) + "\n", encoding="utf-8", newline="\n")

    (d / "monde_devant.emprise.json").write_text(json.dumps(
        {"items": {"carrefour": {"tuiles": [8, 1], "z": "y-sort"}}}, indent=1) + "\n", encoding="utf-8", newline="\n")

    for salle, porte in SORTIES.items():  # ne touche qu'aux deux valeurs de la porte, pas au reste du fichier
        f = MAPS / f"{salle}.tmj"
        brut = f.read_bytes().decode("utf-8")
        v = r'("value"\s*:\s*)"[^"]*"'
        motif = r'("value"\s*:\s*"' + porte + r'".*?"targetRoom".*?)' + v + r'(.*?"targetSpawn".*?)' + v
        neuf_, nb = re.subn(motif, rf'\1\2"monde"\3\4"from_{salle}"', brut, count=1, flags=re.S)
        assert nb == 1, (salle, porte)
        f.write_bytes(neuf_.encode("utf-8"))

    print(f"{W}×{H} cases, {int(libre.sum())} où l'on marche, {(ts / 'monde.webp').stat().st_size // 1024} Ko")
    if "--apercu" in sys.argv:
        v = np.array(grand)
        rouge = cv2.resize(libre.astype(np.uint8), (W * T, H * T), interpolation=cv2.INTER_NEAREST) > 0
        v[rouge] = (v[rouge] * .55 + np.array([255, 60, 60]) * .45).astype(np.uint8)
        for o in objets:
            if o["type"] == "door":
                cv2.rectangle(v, (int(o["x"]), int(o["y"])), (int(o["x"] + o["width"]), int(o["y"] + o["height"])), (255, 255, 0), 5)
            if o["type"] == "spawn":
                cv2.circle(v, (int(o["x"]), int(o["y"])), 9, (0, 255, 255), -1)
        Image.fromarray(v).save(sys.argv[sys.argv.index("--apercu") + 1])


if __name__ == "__main__":
    main()
