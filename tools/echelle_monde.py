#!/usr/bin/env python3
"""Échelle unique du monde : un joueur debout mesure 70 px.

TAILLES donne la hauteur affichée (px) de chaque objet : même objet, même taille
dans toutes les salles. Le cadrage (renderCrop) est calculé sur la silhouette
principale, ce qui retire les morceaux d'objets voisins laissés par le découpage.
PLANS refait la décoration des salles dont les tailles ou les planches étaient fausses.
Les collisions, portes, tables et points d'apparition ne sont pas déplacés, sauf
l'écart des sièges du labo et de l'arène, aligné sur celui du Root Café (160 px).

    python tools/echelle_monde.py          # applique
    python tools/echelle_monde.py --check  # échoue si une carte n'est pas à jour
"""
import functools
import json
import sys
from collections import deque
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MAPS = ROOT / "public/assets/maps"
SPRITES = ROOT / "public/assets/sprites"

TAILLES = {
    "objets_arcade": dict(borne_alien=100, borne_fleches=100, borne_tetris=100, borne_coeur=100, borne_espace=100,
                          flipper_1=95, flipper_2=95, flipper_3=95, poste_tv=78, tabouret=42, cadre_etoile=42,
                          cadre_puce=42, tapis=120),
    "root_cafe": dict(canape=79, plante=50, arcade_double=92, comptoir=91, machine_cafe=54),
    "mobilier_salon": dict(table_basse=50, tapis=165, fontaine_eau=74),
    "machines_salon": dict(distributeur_1=88, machine_cafe_1=50),
    "salon_accessoires": dict(plante_pot=60, plante_caisse=52, vitrine_trophees=84, vitrine_peluches=84, socle_trophee=70,
                              pouf=36, meuble_jeux=62, distributeur=88, poubelle=38, panier_manettes=30, cordon_rouge=46,
                              extincteur=32, panneau_fleche=24),
    "salon_atelier": dict(etabli=70, baie_serveur=88, baie_reseau=88, etagere_composants=84, tiroirs=64, devidoir=52,
                          coffret_elec=48, tableau_outils=50, imprimante_3d=58, onduleur=44, oscilloscope=26,
                          poste_soudure=30, lampe_bureau=30),
    "salon_architecture": dict(lanterne_murale=40, applique_murale=14),
    "props_sanctuaire": dict(autel_penguin=150, livres=66, statue=130, brazero=92, cloche=110, banniere=100, cristal=112,
                             bonsai=70, banc=40, coffre=70, lutrin=48, encensoir=72, tapis=46, autel_rond=110,
                             p_3_5=104),
    "props_temple_bleu": dict(autel_bleu=150, livres_b=62, statue_b=130, bassin=92, cloche_b=110, banniere_b=100,
                              colonne_b=130, lanterne_b=72, jardiniere=52, banc_b=42, ecran=66, coffre_b=48, bougies=46,
                              tapis_b=90),
    "props_cathedrale": dict(orgue=190, autel_c=140, banniere_c=110, colonne_c=150, colonne_c2=150, chandelier=96, rosace=96,
                             banc_c=66, pupitre_c=74, chandelier2=60, biblio=96, tapis_c=90, lutrin_c=76, cloche_c=120),
    "props_arene_neon": dict(trone=100, podium=120, gradins=120, gradins2=120, gradins3=120, colonne_n=120, colonne_n2=120,
                             sono=70, enceintes=64, tapis_laurier=100, ecran_n=88, trone2=84, rampe=56, borne_n=88,
                             portail_neon=100, banc_n=36),
    "mechants_route": dict(cron_demon_3=130, boss_botnet_3=60, buffer_overflow_3=44, fork_bomb_1=40, rootkit_stealth_1=44),
    "props_parc17": dict(arbre_dense=130, arbre_rond=120, arbre_rose=120, arbre_vert=130, sapin=135, saule=130,
                         banc=38, bassin=66, fontaine=96, haie_1=50, haie_2=50, jardiniere_fleurs=48, lanterne=88,
                         panneau=52, poubelle=36, statue_lion=84, statue_sage=100, table_picnic=54, pilier_lierre=140),
}
SOL = {"tapis", "autel_rond", "tapis_c", "tapis_b", "tapis_laurier"}  # se traversent ; vraies vues de dessus
SOL_SAUF = {("props_sanctuaire", "tapis")}  # porte ce nom mais ce sont des cierges


def paire(sheet, tag, cx, dx, y):
    return [(sheet, tag, cx - dx, y), (sheet, tag, cx + dx, y)]


def cathedrale(cx):
    c = "props_cathedrale"
    return ([(c, "orgue", cx, 206)] + paire(c, "colonne_c", cx, 410, 190) + paire(c, "colonne_c2", cx, 210, 190)
            + paire(c, "banniere_c", cx, 310, 170) + paire(c, "chandelier", cx, 120, 236)
            + [b for y in (330, 414, 498) for dx in (150, 290) for b in paire(c, "banc_c", cx, dx, y)]
            + paire(c, "colonne_c", cx, 410, 400) + paire(c, "colonne_c", cx, 410, 590)
            + paire(c, "chandelier2", cx, 90, 570))


BLEU, VERT, NEON = "props_temple_bleu", "props_sanctuaire", "props_arene_neon"
ACC, ATE, ARC, CAFE, ARCH = "salon_accessoires", "salon_atelier", "objets_arcade", "root_cafe", "salon_architecture"
PLANS = {
    "hall": [
        (ARC, "borne_alien", 256, 144), (ARC, "borne_tetris", 332, 144), (ARC, "borne_coeur", 408, 144),
        (ACC, "vitrine_trophees", 720, 140), (ACC, "vitrine_peluches", 940, 140), (ACC, "socle_trophee", 1016, 140),
        (ACC, "distributeur", 1092, 146), (ACC, "plante_pot", 72, 140), 
        *[(ARCH, "lanterne_murale", x, 66) for x in (112, 300, 500, 672, 832, 1080)],
        (ARC, "flipper_1", 80, 330), (ARC, "flipper_2", 156, 330), (ARC, "flipper_3", 232, 330),
        ("mobilier_salon", "tapis", 280, 640), (CAFE, "canape", 280, 540), ("mobilier_salon", "table_basse", 280, 606),
        (ACC, "pouf", 180, 620), (ACC, "pouf", 380, 620), (CAFE, "plante", 176, 530), (CAFE, "plante", 384, 530),
        (ACC, "meuble_jeux", 80, 470), (ARC, "poste_tv", 80, 640), (ACC, "poubelle", 500, 700),
        (ACC, "plante_pot", 72, 716), (ACC, "plante_pot", 1080, 716), (ACC, "plante_caisse", 1080, 360),
        (CAFE, "comptoir", 880, 590), (CAFE, "machine_cafe", 990, 590), ("machines_salon", "distributeur_1", 1080, 590),
        (ARC, "tabouret", 830, 640), (ARC, "tabouret", 880, 640), (ARC, "tabouret", 930, 640),
        (ACC, "cordon_rouge", 720, 360), (ACC, "cordon_rouge", 960, 360), (ACC, "panier_manettes", 156, 440),
    ],
    "linux_lab": [
        (ATE, "baie_serveur", 80, 130), (ATE, "baie_reseau", 158, 130), (ATE, "etagere_composants", 236, 130),
        (ATE, "tableau_outils", 340, 74), (ATE, "coffret_elec", 412, 74), (ATE, "coffret_elec", 580, 74),
        (ATE, "tiroirs", 660, 126), (ATE, "etabli", 760, 130), (ATE, "imprimante_3d", 862, 126),
        (ATE, "onduleur", 910, 126),
        (CAFE, "arcade_double", 288, 368), (CAFE, "arcade_double", 736, 368),
        (ATE, "etabli", 160, 560), (ATE, "devidoir", 260, 560), (ATE, "etagere_composants", 70, 560),
        ("mobilier_salon", "tapis", 512, 590), (CAFE, "canape", 512, 500), ("mobilier_salon", "table_basse", 512, 560),
        (ACC, "pouf", 420, 570), (ACC, "pouf", 604, 570),
        (ATE, "etabli", 780, 560), ("mobilier_salon", "fontaine_eau", 890, 560),
        (ACC, "plante_pot", 64, 300), (ACC, "plante_pot", 896, 300), (ACC, "poubelle", 680, 560),
    ],
    "temple_linux": [
        (VERT, "autel_penguin", 448, 190), *paire(VERT, "statue", 448, 190, 180), *paire(VERT, "brazero", 448, 110, 220),
        *paire(VERT, "banniere", 448, 290, 150), *paire(VERT, "p_3_5", 448, 380, 170), *paire(VERT, "tapis", 448, 110, 300),
        *paire(VERT, "cristal", 448, 260, 330), *paire(VERT, "p_3_5", 448, 380, 350), (VERT, "coffre", 190, 460),
        (VERT, "lutrin", 706, 460), *paire(VERT, "banc", 448, 130, 420), *paire(VERT, "p_3_5", 448, 380, 530),
        *paire(VERT, "encensoir", 448, 90, 530), *paire(VERT, "bonsai", 448, 300, 540), (VERT, "autel_rond", 448, 340),
    ],
    "temple_windows": [
        (BLEU, "autel_bleu", 448, 190), *paire(BLEU, "statue_b", 448, 190, 180), *paire(BLEU, "bassin", 448, 110, 220),
        *paire(BLEU, "banniere_b", 448, 290, 150), *paire(BLEU, "colonne_b", 448, 380, 170),
        *paire(BLEU, "bougies", 448, 110, 300), *paire(BLEU, "lanterne_b", 448, 260, 320),
        *paire(BLEU, "colonne_b", 448, 380, 350), (BLEU, "ecran", 190, 460), (BLEU, "coffre_b", 706, 460),
        *paire(BLEU, "banc_b", 448, 130, 420), *paire(BLEU, "colonne_b", 448, 380, 530),
        *paire(BLEU, "lanterne_b", 448, 90, 530), *paire(BLEU, "jardiniere", 448, 300, 540), (BLEU, "tapis_b", 448, 330),
    ],
    "cathedrale_linux": cathedrale(480),
    # Même mobilier d'église, accessoires bleus : la planche props_cathedrale_or est un jeu de tuiles.
    "cathedrale_windows": [
        (BLEU, "autel_bleu", 480, 200), *paire(BLEU, "statue_b", 480, 210, 190), *paire(BLEU, "colonne_b", 480, 410, 190),
        *paire(BLEU, "banniere_b", 480, 310, 170), *paire(BLEU, "bassin", 480, 120, 230),
        *[b for y in (330, 414, 498) for dx in (150, 290) for b in paire(BLEU, "banc_b", 480, dx, y)],
        *paire(BLEU, "colonne_b", 480, 410, 400), *paire(BLEU, "colonne_b", 480, 410, 590),
        *paire(BLEU, "lanterne_b", 480, 90, 570),
    ],
    "arena": [
        (NEON, "podium", 512, 150), *paire(NEON, "rampe", 512, 170, 80), *paire(NEON, "enceintes", 512, 170, 160),
        (NEON, "gradins", 330 - 180, 200), (NEON, "gradins3", 874, 200), (NEON, "gradins", 150, 350),
        (NEON, "gradins3", 874, 350), (NEON, "gradins", 150, 500), (NEON, "gradins3", 874, 500),
        *paire(NEON, "colonne_n", 512, 256, 210), *paire(NEON, "colonne_n", 512, 256, 420), (CAFE, "arcade_double", 512, 272),
        *paire(NEON, "sono", 512, 170, 300), (NEON, "tapis_laurier", 512, 430), *paire(NEON, "ecran_n", 512, 170, 540),
        *paire(NEON, "colonne_n2", 512, 80, 590),
    ],
    "sanctuaire": [
        ("props_cathedrale", "rosace", 384, 100), ("mechants_route", "cron_demon_3", 384, 210),
        (NEON, "portail_neon", 384, 300), *paire("props_cathedrale", "colonne_c", 384, 316, 170),
        *paire("props_cathedrale", "colonne_c", 384, 316, 460), *paire(VERT, "cristal", 384, 200, 190),
        *paire(VERT, "brazero", 384, 120, 250), *paire("props_cathedrale", "banniere_c", 384, 250, 330),
        *paire(VERT, "brazero", 384, 120, 430),
    ],
}
CAFE_A_REPRENDRE = {"distributeur", "distributeur_1", "baie_serveur", "baie_reseau", "flipper_1", "poste_tv"}
PARC_X = {37: 212, 41: 1025}  # arbres qui cachaient les deux ponts
SIEGES = {"linux_lab": {102: 208, 103: 368, 202: 656, 203: 816}, "arena": {4: 432, 5: 592}}
# Sols et murs du bâtiment central, repris du Root Café : (colonne, ligne) paires -> gid.
BOIS, PIERRE, ACIER = [[58, 59], [106, 107]], [[74, 75], [122, 123]], [[86, 87], [134, 135]]


@functools.lru_cache(None)
def planche(sheet):
    dossier = SPRITES / sheet
    man = json.loads((dossier / f"{sheet}.json").read_text(encoding="utf-8"))
    return man, Image.open(dossier / man["image"]).convert("RGBA").getchannel("A")


@functools.lru_cache(None)
def silhouette(sheet, tag):
    """Boîte de la plus grande forme d'un seul tenant : (x, y, l, h) dans la case."""
    man, alpha = planche(sheet)
    f = man["frames"][man["tags"][tag]["from"]]
    case = alpha.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"])).point(lambda v: 255 if v > 60 else 0)
    pas = 2
    l, h = f["w"] // pas, f["h"] // pas
    px = case.resize((l, h), Image.BOX).tobytes()
    vus, formes = bytearray(l * h), []
    for depart in range(l * h):
        if vus[depart] or px[depart] < 60:
            continue
        vus[depart] = 1
        file, boite, n = deque([depart]), [l, h, 0, 0], 0
        while file:
            i = file.popleft()
            x, y = i % l, i // l
            n += 1
            boite = [min(boite[0], x), min(boite[1], y), max(boite[2], x + 1), max(boite[3], y + 1)]
            for nx in range(max(0, x - 2), min(l, x + 3)):
                for ny in range(max(0, y - 2), min(h, y + 3)):
                    k = ny * l + nx
                    if not vus[k] and px[k] >= 60:
                        vus[k] = 1
                        file.append(k)
        formes.append((n, boite))
    x0, y0, x1, y1 = [v * pas for v in max(formes)[1]]
    bx0, by0, bx1, by1 = case.crop((x0, y0, x1, y1)).getbbox()
    return x0 + bx0, y0 + by0, bx1 - bx0, by1 - by0


def poser(o, valeurs):
    props = [p for p in o.get("properties", []) if p["name"] not in valeurs]
    for nom, v in valeurs.items():
        if v is not None:
            props.append({"name": nom, "type": "string" if isinstance(v, str) else "int", "value": v})
    o["properties"] = props


def cadrer(o, sheet, tag):
    x, y, l, h = silhouette(sheet, tag)
    au_sol = tag in SOL and (sheet, tag) not in SOL_SAUF
    poser(o, {"renderWidth": round(l * TAILLES[sheet][tag] / h), "renderCrop": f"{x},{y},{l},{h}",
              "renderLayer": "sol" if au_sol else "y-sort"})


def sols(carte, salle):
    """Hall et labo : sols et murs propres du bâtiment central, à la place des tuiles bordées de magenta."""
    l, h = carte["width"], carte["height"]
    collision = next(c for c in carte["layers"] if c["name"] == "collision")
    collision["data"] = [1 if v else 0 for v in collision["data"]]
    solide = collision["data"]
    sol = next(c for c in carte["layers"] if c["name"] == "ground")

    def matiere(x, y):
        if salle == "linux_lab":
            return ACIER
        return PIERRE if 17 <= x <= 19 or (x > 17 and 12 <= y <= 14) else BOIS
    sol["data"] = [matiere(i % l, i // l)[i // l % 2][i % l % 2] for i in range(l * h)]
    murs = next(c for c in carte["layers"] if c["name"] in ("walls", "architecture"))
    murs["name"] = "architecture"
    murs["data"] = [(294 + (i % l + i // l) % 2) if v else 0 for i, v in enumerate(solide)]
    carte["tilesets"] = [{"firstgid": 1, "source": "tilesets/central_building.tsj"}]


def appliquer(salle, carte):
    objets = next(c for c in carte["layers"] if c["type"] == "objectgroup")
    if salle in PLANS:
        gardes = [o for o in objets["objects"] if o["type"] != "decor"]
        ids = max(o["id"] for o in gardes) + 1
        modele = {"name": "", "rotation": 0, "visible": True}
        for i, (sheet, tag, x, y) in enumerate(PLANS[salle]):
            o = {**modele, "id": ids + i, "type": "decor", "x": x, "y": y, "width": 0, "height": 0, "point": True}
            poser(o, {"sheet": sheet, "tag": tag})
            cadrer(o, sheet, tag)
            gardes.append(o)
        for o in gardes:
            if o["id"] in SIEGES.get(salle, {}) and o["type"] == "seat":
                o["x"] = SIEGES[salle][o["id"]]
        objets["objects"] = gardes
        carte["nextobjectid"] = ids + len(PLANS[salle])
        if salle in ("hall", "linux_lab"):
            sols(carte, salle)
        return
    for o in objets["objects"]:
        p = {q["name"]: q["value"] for q in o.get("properties", [])}
        # Le Root Café est réglé à la main avec ses collisions (fit_root_cafe_furniture.py) :
        # seuls les objets qui juraient avec les autres salles y sont remis à l'échelle.
        if salle == "central_hall" and p.get("tag") not in CAFE_A_REPRENDRE:
            continue
        if salle == "park" and o["id"] in PARC_X:
            o["x"] = PARC_X[o["id"]]
        if o["type"] == "decor" and p.get("tag") in TAILLES.get(p.get("sheet"), {}):
            cadrer(o, p["sheet"], p["tag"])


def main():
    perimees = []
    for chemin in sorted(MAPS.glob("*.tmj")):
        avant = chemin.read_text(encoding="utf-8")
        carte = json.loads(avant)
        appliquer(chemin.stem, carte)
        if carte == json.loads(avant):
            continue
        perimees.append(chemin.stem)
        if "--check" not in sys.argv:
            aere = '\n  "' in avant  # on garde la mise en forme du fichier
            texte = json.dumps(carte, ensure_ascii=False, indent=2 if aere else None, separators=None if aere else (",", ":"))
            chemin.write_text(texte + ("\n" if avant.endswith("\n") else ""), encoding="utf-8", newline="\n")
    print("Cartes à mettre à jour :" if "--check" in sys.argv else "Cartes mises à jour :", ", ".join(perimees) or "aucune")
    return 1 if perimees and "--check" in sys.argv else 0


if __name__ == "__main__":
    raise SystemExit(main())
