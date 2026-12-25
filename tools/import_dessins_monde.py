#!/usr/bin/env python3
"""Importe les dessins de la commande docs/DESSINS-RESTANTS-MONDE.md (reçus le 25/12/2026).

Sources : assets-src/monde/commande/. Chaque planche est découpée case par case ; l'objet est
recalé en bas au centre de sa case (le jeu pose le bas de la case au sol), sans changer les
proportions entre objets d'une même planche.

    python tools/import_dessins_monde.py [--recevoir DOSSIER]

--recevoir copie d'abord les images du dossier donné sous leur nom de commande.
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC, PUB = ROOT / "assets-src/monde/commande", ROOT / "public/assets"
G1, G2 = "Gemini_Generated_Image_5819cf9155caf8f1", "Gemini_Generated_Image_b81bb47b6c5b329c"
RECUS = {
    "carte-du-monde-hd.jpg": G1 + ".jpeg", "monde-etiquettes.png": G1 + ".png", "monde-objets-devant.png": G1 + " (1).png",
    "arene-cathedrale-noyau.jpg": G2 + ".jpeg", "arene-sanctuaire.jpg": G2 + " (1).jpeg", "arene-stade.jpg": G2 + " (2).jpeg",
    "arene-champ-de-bugs.jpg": G2 + " (3).jpeg", "interieur-cabane.png": G2 + ".png", "sols-cabane.jpg": G2 + " (4).jpeg",
    "enseignes-exterieur.png": G2 + " (1).png", "portraits-barista.png": G2 + " (2).png", "mer-animee.jpg": G2 + " (5).jpeg",
    "pictos-economie.png": G2 + " (3).png",
}
# planche -> (source, colonnes, lignes, largeur et hauteur de case, noms dans l'ordre de lecture)
PLANCHES = {
    "monde_etiquettes": ("monde-etiquettes.png", 4, 4, 384, 160, """cathedrale_noyau cathedrale_systeme sanctuaire temple_linux
        temple_windows root_cafe hall labo tournoi parc terres_libres empire pont_compilation pont_runtime route_01 escalier"""),
    "monde_objets": ("monde-objets-devant.png", 6, 4, 256, 256, """arbre_1 arbre_2 arbre_3 sapin cypres buisson
        lampadaire lampe_bleue feu poteau cloture borne gargouille menhir cristal pilier_bleu pilier_dore statue
        fontaine haie haie_coin banc table_cafe tour_serveur"""),
    "enseignes_exterieur": ("enseignes-exterieur.png", 6, 4, 256, 256, """boutique root_cafe hall labo tournoi parc_daemons
        route_01 route_02 parc parvis mine sanctuaire"""),
    "cabane": ("interieur-cabane.png", 6, 4, 256, 256, """lit table poele bibliotheque coffre tapis
        ordinateur lampe caisse horloge fenetre porte tonneau seau buches plante tableau chat"""),
}
# recadrage 2:1 de chaque arène (gauche, haut, droite en fraction de la largeur ; la hauteur suit)
ARENES = {"arene-cathedrale-noyau.jpg": ("cathedrale_noyau", 0, 0, 1), "arene-sanctuaire.jpg": ("sanctuaire", .1, .08, .9),
          "arene-stade.jpg": ("stade", 0, 0, 1), "arene-champ-de-bugs.jpg": ("champ_de_bugs", 0, 0, 1)}


def cases(nom, cols, rows):
    """Cases sans les traits de grille que le dessin a parfois gardés entre elles."""
    a = np.array(Image.open(SRC / nom).convert("RGBA"))
    h, w = a.shape[:2]
    for r in range(rows):
        for c in range(cols):
            k = a[round(r * h / rows):round((r + 1) * h / rows), round(c * w / cols):round((c + 1) * w / cols)].copy()
            for bord in (k[:5], k[-5:], k[:, :5], k[:, -5:]):
                bord[...] = 0
            k[k[..., 3] < 10] = 0
            yield k


def planche(nom, source, cols, rows, fw, fh, noms):
    noms = noms.split()
    lignes = -(-len(noms) // cols)
    out = Image.new("RGBA", (cols * fw, lignes * fh))
    tags = {}
    for i, (tag, k) in enumerate(zip(noms, cases(source, cols, rows))):
        ys, xs = np.where(k[..., 3] > 60)
        im = Image.fromarray(k[:ys.max() + 1])
        z = fw / k.shape[1]
        im = im.resize((fw, max(1, round(im.height * z))), Image.LANCZOS)
        dx = round(fw / 2 - (xs.min() + xs.max() + 1) / 2 * z)
        case = Image.new("RGBA", (fw, fh))
        case.paste(im, (dx, fh - im.height))
        out.paste(case, (i % cols * fw, i // cols * fh))
        tags[tag] = {"from": i, "to": i}
    d = PUB / "sprites" / nom
    d.mkdir(exist_ok=True)
    out.save(d / "sheet.png", optimize=True)
    ecrit = lambda f, o: f.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    ecrit(d / f"{nom}.json", {"name": nom, "image": "sheet.png", "frameW": fw, "frameH": fh, "cols": cols, "rows": lignes,
          "frames": [{"i": i, "x": i % cols * fw, "y": i // cols * fh, "w": fw, "h": fh} for i in range(len(noms))], "tags": tags})
    ecrit(d / f"{nom}.emprise.json", {"items": {t: {"tuiles": [fw // 64, 1], "z": "sol" if t == "tapis" else "y-sort"} for t in tags}})
    print(nom, out.size, (d / "sheet.png").stat().st_size // 1024, "Ko")


def bande(source, cible, n, taille):
    """Portraits et pictos : simple rangée de n cases carrées, servie à l'interface."""
    im = Image.open(SRC / source).convert("RGBA").resize((n * taille, taille), Image.LANCZOS)
    im.save(PUB / "ui" / cible, optimize=True)


def main():
    if "--recevoir" in sys.argv:
        dossier = Path(sys.argv[sys.argv.index("--recevoir") + 1])
        SRC.mkdir(parents=True, exist_ok=True)
        for nom, f in RECUS.items():
            shutil.copyfile(dossier / f, SRC / nom)
    for nom, args in PLANCHES.items():
        planche(nom, *args)
    for f, (nom, g, h, d) in ARENES.items():
        im = Image.open(SRC / f).convert("RGB")
        L, H = im.size
        l = (d - g) * L
        im.crop((round(g * L), round(h * H), round(d * L), round(h * H + l / 2))).resize((1920, 960), Image.LANCZOS).save(
            PUB / f"stages/stage_{nom}.jpg", quality=88, optimize=True)
    (PUB / "ui").mkdir(exist_ok=True)
    bande("portraits-barista.png", "barista.png", 4, 256)
    bande("pictos-economie.png", "economie.png", 4, 64)


if __name__ == "__main__":
    main()
