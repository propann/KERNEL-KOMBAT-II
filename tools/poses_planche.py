#!/usr/bin/env python3
"""Retrouve les personnages entiers d'une planche, sans supposer de grille régulière.

Chaque grande forme d'un seul tenant est un corps ; les petites (éclairs, étoiles, objets)
sont rattachées au corps le plus proche. Ordre : rangée par rangée, de gauche à droite.

    python tools/poses_planche.py planche [planche…] --apercu dossier
"""
import argparse
import functools
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

from nettoie_violet import nettoie

ROOT = Path(__file__).resolve().parents[1]
SOURCES = [ROOT / "assets-src/sprites", ROOT / "public/assets/sprites"]


@functools.lru_cache(None)
def poses(nom):
    """Liste de (image RGBA de la planche où seul ce personnage est visible, boîte complète, boîte du corps)."""
    dossier = next(d / nom for d in SOURCES if (d / nom).is_dir())
    man = json.loads((dossier / f"{nom}.json").read_text(encoding="utf-8"))
    rgba = np.array(nettoie(Image.open(dossier / man["image"])))
    plein = (rgba[..., 3] > 70).astype(np.uint8)
    n, etiq, st, _ = cv2.connectedComponentsWithStats(plein, connectivity=8)
    st = st[:, :5]
    ref = np.median(np.sort(st[1:, 4])[-man["cols"] * man["rows"]:])
    corps = [i for i in range(1, n) if st[i, 4] > ref * 0.38 and st[i, 3] > 45]
    boites = {i: [st[i, 0], st[i, 1], st[i, 0] + st[i, 2], st[i, 1] + st[i, 3]] for i in corps}
    membres = {i: [i] for i in corps}
    for i in range(1, n):
        if i in boites or st[i, 4] < 12:
            continue
        x0, y0, x1, y1 = st[i, 0], st[i, 1], st[i, 0] + st[i, 2], st[i, 1] + st[i, 3]

        def ecart(b):
            dx, dy = max(b[0] - x1, x0 - b[2], 0), max(b[1] - y1, y0 - b[3], 0)
            return dx * dx + dy * dy * 4  # les effets partent surtout sur le côté
        proche = min(corps, key=lambda k: ecart(boites[k]))
        if ecart(boites[proche]) < 60 ** 2:
            membres[proche].append(i)
    # rangées : on regroupe par pied
    ordre, rangees = sorted(corps, key=lambda i: boites[i][3]), []
    for i in ordre:
        if rangees and boites[i][3] - boites[rangees[-1][-1]][3] < 45:
            rangees[-1].append(i)
        else:
            rangees.append([i])
    sortie = []
    for i in [i for r in rangees for i in sorted(r, key=lambda k: boites[k][0])]:
        masque = np.isin(etiq, membres[i])
        ys, xs = np.where(masque)
        x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        img = rgba[y0:y1, x0:x1].copy()
        img[~masque[y0:y1, x0:x1]] = 0
        b = boites[i]
        sortie.append((Image.fromarray(img), (int(b[0] - x0), int(b[1] - y0), int(b[2] - x0), int(b[3] - y0))))
    return sortie


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("planches", nargs="+")
    ap.add_argument("--apercu", required=True)
    a = ap.parse_args()
    for nom in a.planches:
        liste, c = poses(nom), 130
        cols = 9
        vue = Image.new("RGB", (c * cols, (c + 14) * -(-len(liste) // cols) + 16), "#7b8794")
        d = ImageDraw.Draw(vue)
        d.text((2, 2), f"{nom} ({len(liste)})", fill="#800000")
        for k, (img, b) in enumerate(liste):
            v = img.copy()
            v.thumbnail((c - 4, c - 4))
            x, y = k % cols * c, k // cols * (c + 14) + 16
            vue.paste(v, (x + 2, y + 12), v)
            d.text((x + 2, y), f"{k}  h{b[3] - b[1]} l{b[2] - b[0]}", fill="black")
        vue.save(Path(a.apercu) / f"{nom}.png")


if __name__ == "__main__":
    main()
