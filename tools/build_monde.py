#!/usr/bin/env python3
"""Fabrique la salle « monde » : la carte du monde illustrée, où l'on marche pour de vrai.

Source : assets-src/monde/commande/carte-du-monde-hd.jpg, servie en 4608×3072 pour qu'un joueur
de 70 px passe juste sous les portes. Toutes les coordonnées ci-dessous sont dans un repère de
1536×1024 (un tiers de la taille servie).

  SOL        où l'on marche (polygones, et tracés = ligne + largeur)
  OBSTACLES  ce qui bloque à l'intérieur du sol
  OBJETS     planches posées sur la carte (arbres et panneaux devant/derrière le joueur, étiquettes)
  BATIMENTS  porte dessinée sur la façade -> salle, et point où l'on ressort

    python tools/build_monde.py [--apercu image.png]
"""
import json
import re
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
MAPS, SPRITES = ROOT / "public/assets/maps", ROOT / "public/assets/sprites"
Z, T = 3, 32
L, H_ = 1536, 1024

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
    (18, [(614, 605), (598, 611), (596, 630), (612, 650)]),  # terrasse du café
    (20, [(733, 866), (728, 880), (722, 890)]),  # cabane de la plage
]
OBSTACLES = [
    [(249, 300), (278, 300), (278, 354), (249, 354)],  # gargouille
    [(308, 336), (374, 330), (374, 352), (308, 352)],  # barrière
    [(611, 444), (630, 444), (630, 480), (611, 480)],
    [(762, 556), (775, 556), (775, 574), (762, 574)],  # poteau du carrefour
    [(690, 178), (719, 178), (719, 238), (690, 238)], [(817, 178), (846, 178), (846, 238), (817, 238)],
    [(835, 520), (850, 520), (850, 567), (835, 567)], [(866, 520), (873, 520), (873, 566), (866, 566)],
    [(870, 562), (888, 556), (909, 574), (897, 585)],
    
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
    [(600, 780), (686, 786), (686, 812), (600, 812)],
    [(712, 800), (774, 800), (774, 868), (746, 868), (712, 850)], [(762, 846), (786, 846), (786, 872), (762, 872)],
    [(331, 818), (391, 818), (391, 876), (331, 876)], [(192, 812), (254, 812), (254, 868), (226, 880), (192, 868)],
    [(291, 890), (312, 890), (312, 922), (291, 922)],
    [(302, 914), (333, 914), (333, 935), (302, 935)], [(392, 936), (500, 912), (502, 936), (440, 966), (392, 962)],
    [(272, 822), (287, 822), (287, 834), (272, 834)],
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
    "cabane": ((727, 856, 744, 868), (728, 884), "default"),
}
AUTRES_PORTES = [("monde_cafe", (607, 592, 622, 606), "central_hall", "from_park")]  # le petit café à la terrasse
# (planche, dessin, x, y du pied, largeur affichée dans le jeu, bloque le passage)
OBJETS = [
    ("monde_objets", "arbre_2", 400, 749, 215, True), ("monde_objets", "arbre_2", 365, 955, 235, True),
    ("monde_objets", "arbre_2", 708, 818, 235, True), ("monde_objets", "arbre_1", 661, 688, 190, True),
    ("monde_objets", "arbre_1", 880, 685, 190, True),
    ("enseignes_exterieur", "parc_daemons", 302, 922, 165, True), ("enseignes_exterieur", "route_01", 720, 932, 160, True),
    ("monde_objets", "poteau", 520, 763, 190, True), ("enseignes_exterieur", "route_02", 452, 664, 165, True),
    ("enseignes_exterieur", "tournoi", 869, 506, 150, True), ("enseignes_exterieur", "hall", 636, 512, 150, True),
    ("enseignes_exterieur", "labo", 893, 592, 150, True), ("enseignes_exterieur", "sanctuaire", 734, 402, 165, True),
] + [("monde_etiquettes", t, x, y, 330, False) for t, x, y in (
    ("cathedrale_noyau", 440, 175), ("sanctuaire", 985, 105), ("cathedrale_systeme", 1010, 215), ("temple_linux", 88, 420),
    ("temple_windows", 1440, 500), ("root_cafe", 768, 770), ("parc", 250, 1010), ("terres_libres", 95, 770),
    ("empire", 1420, 800), ("pont_compilation", 560, 330), ("pont_runtime", 1096, 592), ("route_01", 640, 1010),
    ("escalier", 890, 330))]
SORTIES = {  # porte existante de chaque salle qui s'ouvre désormais sur le monde
    "cathedrale_linux": "cathedrale_linux_south", "temple_linux": "temple_linux_south", "sanctuaire": "sanctuaire_south",
    "hall": "hall_east", "arena": "arena_south", "linux_lab": "lab_north", "central_hall": "central_south",
    "cathedrale_windows": "cathedrale_windows_south", "temple_windows": "temple_windows_south", "park": "park_west",
}
POTEAU = (752, 526, 786, 576)  # poteau du carrefour : on passe derrière


def dessin():
    """La carte à sa taille de jeu, avec les deux enseignes que le dessin avait en charabia."""
    im = Image.open(ROOT / "assets-src/monde/commande/carte-du-monde-hd.jpg").convert("RGB").resize((L * Z, H_ * Z), Image.LANCZOS)
    def enseigne(coins, texte, fond, encre):  # coins : haut-gauche, haut-droite, bas-droite, bas-gauche
        w, h = 800, 160
        pan = Image.new("RGB", (w, h), fond)
        d = ImageDraw.Draw(pan)
        d.text((w / 2, h / 2), texte, fill=encre, font=ImageFont.truetype("arialbd.ttf", 118), anchor="mm")
        m = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32(coins) * Z)
        t = (im.width, im.height)
        a = cv2.warpPerspective(np.array(pan), m, t, flags=cv2.INTER_AREA)
        masque = cv2.warpPerspective(np.full((h, w), 255, np.uint8), m, t, flags=cv2.INTER_AREA)
        im.paste(Image.fromarray(a), (0, 0), Image.fromarray(masque))
    enseigne([(614.5, 564.5), (653, 546.5), (653.5, 554.5), (615, 573)], "ROOT CAFÉ", (112, 66, 36), (250, 238, 214))
    enseigne([(856.5, 476.5), (871.5, 476.5), (871.5, 485), (856.5, 485)], "TOURNOI", (214, 214, 224), (60, 60, 78))
    return im


def etiquettes(im):
    """Vignette de la carte pour le menu, avec les noms des lieux."""
    p = im.resize((L, H_), Image.LANCZOS).convert("RGBA")
    pl = Image.open(SPRITES / "monde_etiquettes/sheet.png")
    tags = json.loads((SPRITES / "monde_etiquettes/monde_etiquettes.json").read_text(encoding="utf-8"))["tags"]
    for sheet, tag, x, y, _, _ in OBJETS:
        if sheet == "monde_etiquettes":
            i = tags[tag]["from"]
            e = pl.crop((i % 4 * 384, i // 4 * 160, i % 4 * 384 + 384, i // 4 * 160 + 160)).resize((168, 70), Image.LANCZOS)
            p.alpha_composite(e, (max(0, min(L - 168, x - 84)), y - 70))
    p.convert("RGB").save(MAPS / "tilesets/monde-carte.webp", quality=84, method=6)


def marche(h, w):
    fin = np.zeros((h * 4, w * 4), np.uint8)
    p = lambda pts: np.round(np.array(pts) * 4).astype(np.int32)
    for poly in SOL:
        cv2.fillPoly(fin, [p(poly)], 1)
    for larg, pts in TRACES:
        cv2.polylines(fin, [p(pts)], False, 1, larg * 4)
    for poly in OBSTACLES:
        cv2.fillPoly(fin, [p(poly)], 0)
    for *_, x, y, _, bloque in OBJETS:
        if bloque:
            fin[(y - 7) * 4:(y + 1) * 4, (x - 6) * 4:(x + 6) * 4] = 0
    for x1, y1, x2, y2 in [b[0] for b in BATIMENTS.values()] + [p_[1] for p_ in AUTRES_PORTES]:
        fin[y1 * 4:(y2 + 4) * 4, x1 * 4:x2 * 4] = 1
    # une case est libre si la majorité de sa surface l'est
    return cv2.resize(fin.astype(np.float32), (w * Z // T, h * Z // T), interpolation=cv2.INTER_AREA) >= .5


def prop(**k):
    return [{"name": n, "type": "string" if isinstance(v, str) else "float", "value": v} for n, v in k.items()]


def main():
    grand = dessin()
    h, w = H_, L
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
    for ident_, (px1, py1, px2, py2), salle, arrivee in AUTRES_PORTES:
        if etiq[c((px1 + px2) / 2, py2 - 1)] != ville:
            print("NON RELIÉ :", ident_)
        objet("door", px1 * Z, py1 * Z, (px2 - px1) * Z, (py2 - py1) * Z, doorId=ident_, targetRoom=salle, targetSpawn=arrivee)
    for sheet, tag, x, y, large, _ in OBJETS:
        objet("decor", x * Z, y * Z, sheet=sheet, tag=tag, renderWidth=large)
    x1, y1, x2, y2 = POTEAU
    objet("decor", (x1 + x2) / 2 * Z, y2 * Z, sheet="monde_devant", tag="poteau", renderWidth=(x2 - x1) * Z)
    libre &= etiq == ville

    ts = MAPS / "tilesets"
    grand.save(ts / "monde.webp", quality=84, method=6)
    etiquettes(grand)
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

    # Poteau détouré : redessiné par-dessus le joueur qui passe derrière.
    pan = np.array(grand.crop([v * Z for v in POTEAU]))
    m = np.full(pan.shape[:2], cv2.GC_BGD, np.uint8)
    ph, pw = m.shape
    cx = pw // 2 + 2
    m[8:ph - 12, 6:pw - 6] = cv2.GC_PR_BGD
    m[10:55, cx - 26:cx + 26] = cv2.GC_PR_FGD
    m[50:ph - 16, cx - 9:cx + 9] = cv2.GC_FGD
    cv2.grabCut(pan, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    vu = np.isin(m, (cv2.GC_FGD, cv2.GC_PR_FGD))
    vu[60:, :cx - 14] = vu[60:, cx + 14:] = False
    pan = np.dstack([pan, np.where(vu, 255, 0).astype(np.uint8)])
    pan[~vu] = 0
    d = SPRITES / "monde_devant"
    d.mkdir(exist_ok=True)
    Image.fromarray(pan).save(d / "sheet.png", optimize=True)
    fh, fw = pan.shape[:2]
    (d / "monde_devant.json").write_text(json.dumps({
        "name": "monde_devant", "image": "sheet.png", "frameW": fw, "frameH": fh, "cols": 1, "rows": 1,
        "frames": [{"i": 0, "x": 0, "y": 0, "w": fw, "h": fh}], "tags": {"poteau": {"from": 0, "to": 0}}}, indent=1) + "\n", encoding="utf-8", newline="\n")

    (d / "monde_devant.emprise.json").write_text(json.dumps(
        {"items": {"poteau": {"tuiles": [3, 1], "z": "y-sort"}}}, indent=1) + "\n", encoding="utf-8", newline="\n")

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
