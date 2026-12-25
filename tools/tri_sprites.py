#!/usr/bin/env python3
"""Mesure la propreté du détourage de toutes les planches (lecture seule).

violet = part des pixels du CONTOUR qui sont magenta/violets ; fond = image sans transparence.
    python tools/tri_sprites.py sortie.json dossier [dossier…]
"""
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image


def mesure(p):
    try:
        brut = Path(p).read_bytes()
        im = Image.open(p).convert("RGBA")
        a = np.array(im)
        al = a[..., 3]
        r, g, b = (a[..., i].astype(int) for i in range(3))
        violet = (np.minimum(r, b) - g > 40) & (np.abs(r - b) < 110)
        plein = (al > 40).astype(np.uint8)
        transp = float(1 - plein.mean())
        bord = (plein > 0) & (cv2.erode(plein, np.ones((5, 5), np.uint8), borderValue=1) == 0)
        n = int(bord.sum())
        coins = np.concatenate([violet[:8, :8].ravel(), violet[:8, -8:].ravel(), violet[-8:, :8].ravel(), violet[-8:, -8:].ravel()])
        flou = float(((al > 10) & (al < 245)).sum() / max(1, n))
        g16 = np.array(Image.fromarray(np.where(al[..., None] > 40, a[..., :3], 128).astype(np.uint8)).convert("L").resize((17, 16), Image.BOX), int)
        h = "".join("1" if x else "0" for x in (g16[:, 1:] > g16[:, :-1]).ravel())
        return dict(p=str(p).replace("\\", "/"), md5=hashlib.md5(brut).hexdigest(), l=im.width, h=im.height, transp=round(transp, 3),
                    violet=round(float((violet & bord).sum() / max(1, n)), 3), interieur=round(float((violet & (plein > 0) & ~bord).sum() / max(1, plein.sum())), 3),
                    fond_violet=bool(coins.mean() > .5 and (al[:8, :8] > 40).any()), flou=round(flou, 2), dh=h)
    except Exception as e:  # image illisible : on la signale, on continue
        return dict(p=str(p), erreur=str(e))


if __name__ == "__main__":
    F = sorted({f for d in sys.argv[2:] for f in Path(d).rglob("*") if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")})
    with ProcessPoolExecutor(8) as ex:
        R = list(ex.map(mesure, F, chunksize=8))
    json.dump(R, open(sys.argv[1], "w", encoding="utf-8"))
    print(len(R), "images,", sum("erreur" in r for r in R), "illisibles")
