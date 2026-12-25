#!/usr/bin/env python3
"""Fabrique les 12 planches d'arène à taille constante.

Un combattant debout mesure ~150 px dans TOUTES ses poses : une attaque large déborde
dans la case au lieu de rapetisser le corps. Les poses viennent de poses_planche.py
(personnages entiers, sans grille). Pieds à FEET_Y, appui à CENTER_X, regard à droite.
Ces trois constantes sont reprises dans src/engine/fighterAtlas.ts.

    python tools/build_fighter_poses.py [combattant…]
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from poses_planche import ROOT, poses  # noqa: E402

FRAME_W, FRAME_H, CENTER_X, FEET_Y = 352, 192, 128, 184
# Planches dessinées à une autre taille : facteur qui ramène un corps debout à ~150 px.
ECHELLE = {"clippy_c": .85, "clippy_d": .85, "clippy_e": .48, "bs_crash": .82, "co_ko": .84}

# pose = "planche:numéro" ; suffixe c = corps seul (retire un débris du voisin) ; rNN = rotation (tombé).
POSES = {
    "tux_mage": dict(
        idle="tux_mage_a:6 tux_mage_a:7 tux_mage_a:28 tux_mage_a:29", jab="tux_mage_a:1 tux_mage_a:4 tux_mage_a:5",
        attack="tux_mage_e:9 tux_mage_e:10 tux_mage_e:11 tux_mage_e:15 tux_mage_e:16 tux_mage_e:17",
        shield="tux_mage_a:11 tux_mage_a:12 tux_mage_a:13 tux_mage_a:17", hit="tux_mage_b:2 tux_mage_b:3 tux_mage_a:32",
        ko="tux_mage_b:24 tux_mage_b:25 tux_mage_b:27", victory="tux_mage_e:25 tux_mage_e:26 tux_mage_e:27 tux_mage_e:28"),
    "linus_atlas": dict(
        idle="linus_a:29 linus_a:30 linus_a:24 linus_a:30", jab="linus_a:24 linus_a:28c linus_a:26",
        attack="linus_a:26 linus_a:27 linus_e:23 linus_e:24 linus_e:25", shield="linus_a:13 linus_a:14 linus_a:15 linus_a:14",
        hit="linus_ko:19 linus_ko:20", ko="linus_ko:23 linus_ko:24", victory="linus_a:4 linus_a:5 linus_a:3"),
    "stallman_atlas": dict(
        idle="stall_c:7 stall_d:28 stall_c:7 stall_c:25", jab="stall_c:4c stall_c:3", attack="stall_c:14c stall_c:15 stall_d:4 stall_c:22",
        shield="stall_d:10c stall_d:13 stall_d:16 stall_d:19", hit="stall_ko:13 stall_ko:19 stall_ko:2", ko="stall_ko:24 stall_ko:25 stall_ko:26",
        victory="stall_c:31 stall_c:32 stall_c:33"),
    "redhat_atlas": dict(
        idle="redhat_c:31c redhat_c:19c redhat_c:25c redhat_c:19c", jab="redhat_c:32c redhat_c:34c",
        attack="redhat_c:10 redhat_c:11 redhat_c:17 redhat_c:29", shield="redhat_b:9 redhat_b:11c redhat_b:12 redhat_b:16",
        hit="redhat_ko:19 redhat_ko:20 redhat_ko:16", ko="redhat_ko:23 redhat_ko:24", victory="redhat_c:20c redhat_d:34c"),
    "arch_atlas": dict(
        idle="arch_b:1 arch_c:13 arch_b:1 arch_c:31", jab="arch_b:28 arch_d:29c", attack="arch_d:28 arch_c:26 arch_c:29 arch_b:36",
        shield="arch_b:4 arch_b:8 arch_b:12 arch_b:16", hit="arch_b:30c arch_b:22c", ko="arch_d:22 arch_d:23",
        victory="arch_d:8 arch_d:11 arch_d:5"),
    "debian_atlas": dict(
        idle="deb_def:0 deb_def:1 deb_def:24 deb_def:30", jab="deb_combat:31 deb_combat:33 deb_combat:34",
        attack="deb_combat:22 deb_combat:23 deb_combat:4 deb_combat:10 deb_combat:28", shield="deb_def:6 deb_def:7 deb_def:8 deb_def:12",
        hit="deb_def:21 deb_def:26 deb_def:27", ko="deb_retro:23c deb_retro:24c", victory="deb_retro:33c deb_retro:34c deb_retro:31c"),
    "ballmer_atlas": dict(
        idle="bal_16:7 bal_16:34 bal_16:35 bal_16:34", jab="bal_e2:32 bal_e2:33 bal_vic:28", attack="bal_c5:8 bal_c5:9 bal_c5:10 bal_c5:23 bal_16:28",
        shield="bal_vic:31c bal_vic:32c bal_c5:7", hit="bal_c10:14 bal_c10:15 bal_c10:20", ko="bal_c10:24 bal_c10:25",
        victory="bal_vic:2c bal_vic:3c bal_vic:4c bal_c10:32"),
    "clippy_atlas": dict(
        idle="clippy_a:0 clippy_a:1 clippy_a:4 clippy_a:12", jab="clippy_a:32 clippy_a:34", attack="clippy_d:27 clippy_d:28 clippy_c:2 clippy_e:8",
        shield="clippy_d:32 clippy_d:33", hit="clippy_c:15 clippy_c:16 clippy_c:17", ko="clippy_c:23 clippy_c:24", victory="clippy_d:3 clippy_d:4"),
    "bsod_atlas": dict(
        idle="bs_n14:30 bs_def:30 bs_def:18 bs_def:19", jab="bs_def:34 bs_def:35", attack="bs_n14:28 bs_n14:29 bs_crash:23 bs_crash:24 bs_crash:25",
        shield="bs_def:4 bs_def:5 bs_def:7 bs_def:12", hit="bs_def:25 bs_def:26 bs_def:27", ko="bs_n14:22 bs_n14:23", victory="bs_n14:3 bs_n14:4 bs_n14:5"),
    "explorer_atlas": dict(
        idle="ex_f2:0 ex_f2:1 ex_f2:30 ex_f2:35", jab="ex_f2:32 ex_f2:33 ex_atk:31", attack="ex_atk:9 ex_atk:10 ex_atk:28 ex_vic:27 ex_atk:15",
        shield="ex_def:4 ex_def:5 ex_def:12 ex_def:13", hit="ex_def:21 ex_def:26 ex_def:27", ko="ex_cbt:24", victory="ex_vic:3c ex_vic:4c ex_vic:5c"),
    "cortana_atlas": dict(
        idle="co_atk:1 co_atk:13c co_atk:1 co_atk:31c", jab="co_atk:33 co_atk:23c", attack="co_atk:3 co_atk:9 co_atk:10 co_atk:27c co_atk:26c",
        shield="co_ia4:5 co_ia4:6 co_ia4:7 co_ia4:9", hit="co_ia4:25 co_ia4:26 co_ia4:27", ko="co_ko:23 co_ko:24", victory="co_ko:31c co_ko:33c co_atk:19"),
    "gates_atlas": dict(
        idle="ga_hov:0 ga_hov:1 ga_hov:2 ga_hov:3", jab="ga_hov:31 ga_hov:34", attack="ga_b7:7 ga_b7:8 ga_b7:9 ga_b7:11", shield="ga_hov:26c ga_hov:27c ga_hov:28c",
        hit="ga_b7:16 ga_b7:17 ga_b7:20 ga_b7:21", ko="ga_b7:23 ga_b7:24", victory="ga_b7:31c ga_b7:33c ga_b7:34c ga_b7:35c"),
}


def case(ref, tag):
    planche, reste = ref.split(":")
    rot = int(reste.split("r")[1]) if "r" in reste else 0
    seul = "c" in reste
    img, corps = poses(planche)[int(reste.split("r")[0].rstrip("c"))]
    if seul:
        img, corps = img.crop(corps), (0, 0, corps[2] - corps[0], corps[3] - corps[1])
    if rot:
        img = img.crop(corps).rotate(rot, Image.NEAREST, expand=True)
        img = img.crop(img.getbbox())
        corps = (0, 0, *img.size)
    k = ECHELLE.get(planche, 1)
    if k != 1:
        img = img.resize((round(img.width * k), round(img.height * k)), Image.LANCZOS)
        corps = tuple(round(v * k) for v in corps)
    alpha = np.array(img)[corps[1]:corps[3], corps[0]:corps[2], 3] > 70
    if tag == "ko":
        appui = alpha.shape[1] / 2
    else:  # milieu des pieds : stable même quand le bras ou un effet part loin devant
        xs = np.where(alpha[int(alpha.shape[0] * .9):].any(0))[0]
        appui = (xs.min() + xs.max()) / 2
        if tag in ("idle", "hit", "victory"):
            appui = (appui + np.where(alpha)[1].mean()) / 2
    x, y = round(CENTER_X - corps[0] - appui), FEET_Y - corps[3]
    if x < 0 or x + img.width > FRAME_W or y < 0 or y + img.height > FRAME_H:
        b = (max(0, -x), max(0, -y), min(img.width, FRAME_W - x), min(img.height, FRAME_H - y))
        # Seuls des effets peuvent être rognés, jamais le corps.
        if b[0] > corps[0] or b[1] > corps[1] or b[2] < corps[2] or b[3] < corps[3]:
            raise SystemExit(f"corps rogné : {ref} {img.size} en {x},{y}")
        img, x, y = img.crop(b), x + b[0], y + b[1]
    vue = Image.new("RGBA", (FRAME_W, FRAME_H))
    vue.paste(img, (x, y), img)
    return vue


def fabriquer(nom):
    rangees = {t: [case(r, t) for r in refs.split()] for t, refs in POSES[nom].items()}
    cols = max(map(len, rangees.values()))
    planche = Image.new("RGBA", (cols * FRAME_W, len(rangees) * FRAME_H))
    tags = {}
    for r, (tag, vues) in enumerate(rangees.items()):
        tags[tag] = {"from": r * cols, "to": r * cols + len(vues) - 1}
        for c, v in enumerate(vues):
            planche.paste(v, (c * FRAME_W, r * FRAME_H))
    dossier = ROOT / "public/assets/sprites" / nom
    planche.quantize(255, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(dossier / "sheet.png", optimize=True)
    # Toutes les cases, vides comprises : l'indice d'une image est toujours rangée × colonnes + colonne.
    frames = [{"i": i, "x": i % cols * FRAME_W, "y": i // cols * FRAME_H, "w": FRAME_W, "h": FRAME_H} for i in range(cols * len(rangees))]
    (dossier / f"{nom}.json").write_text(json.dumps(
        {"name": nom, "image": "sheet.png", "frameW": FRAME_W, "frameH": FRAME_H, "cols": cols, "rows": len(rangees),
         "frames": frames, "tags": tags}, indent=1) + "\n", encoding="utf-8", newline="\n")
    return f"{nom}: {cols}×{len(rangees)}, {(dossier / 'sheet.png').stat().st_size // 1024} Ko"


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        for ligne in ex.map(fabriquer, sys.argv[1:] or POSES):
            print(ligne)
