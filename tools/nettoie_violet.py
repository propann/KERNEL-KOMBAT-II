#!/usr/bin/env python3
"""Retire le liseré magenta laissé par un mauvais détourage.

Un pixel de contour vaut « dessin + un peu du fond magenta ». On enlève la part de magenta
(rouge et bleu en trop par rapport au vert), uniquement sur une bande de quelques pixels au
bord de la transparence : le violet à l'intérieur du dessin (cape de Tux…) ne bouge pas.

    python tools/nettoie_violet.py planche.png [planche.png…]      (réécrit les fichiers)
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image


def nettoie(img, bande=4):
    a = np.array(img.convert("RGBA"))
    rgb, al = a[..., :3].astype(np.int32), a[..., 3]
    vide = (al < 40).astype(np.uint8)
    if not vide.any():
        return img
    # Mini-trous percés par l'ancien détourage dans une zone violette (cape) : rebouchés.
    violet = np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1] > 40
    n, etiq, st, _ = cv2.connectedComponentsWithStats(vide, connectivity=4)
    trous = np.zeros_like(vide)
    for i in np.where(st[1:, 4] < 40)[0] + 1:
        x, y, w, h = st[i, :4]
        z = np.s_[max(0, y - 2):y + h + 2, max(0, x - 2):x + w + 2]
        m = etiq[z] == i
        tour = (cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~m
        if tour.any() and violet[z][tour].mean() > .7 and rgb[z][tour].max(1).mean() < 200:
            trous[z] |= m.astype(np.uint8)
    if trous.any():
        rgb = cv2.inpaint(rgb.astype(np.uint8), trous, 3, cv2.INPAINT_TELEA).astype(np.int32)
        al = np.where(trous > 0, 255, al)
        vide[trous > 0] = 0
    # Fond magenta oublié entre un bras et le corps.
    pur = (np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1] > 165) & (np.abs(rgb[..., 0] - rgb[..., 2]) < 70)
    al = np.where(pur, 0, al)
    vide |= pur.astype(np.uint8)
    dist = cv2.distanceTransform(1 - vide, cv2.DIST_L2, 5)
    exces = np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1]
    teinte = (exces > 12) & (np.abs(rgb[..., 0] - rgb[..., 2]) < 120)
    # 2 px : toujours nettoyés. Au-delà : seulement s'ils prolongent la frange depuis le bord.
    frange = teinte & (dist <= 2.2)
    for _ in range(bande - 2):
        frange |= teinte & (exces > 45) & (dist <= bande) & (cv2.dilate(frange.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)
    e = np.where(frange, np.clip(exces, 0, None), 0)
    rgb[..., 0] -= e
    rgb[..., 2] -= e
    a[..., :3] = np.clip(rgb, 0, 255)
    # Magenta presque pur : c'était du fond, il devient transparent.
    a[..., 3] = np.where(frange & (exces > 150) & (dist <= 2.2), 0, al)
    a[a[..., 3] < 12] = 0
    return Image.fromarray(a)


if __name__ == "__main__":
    for p in map(Path, sys.argv[1:]):
        nettoie(Image.open(p)).save(p, optimize=True)
        print(p)
