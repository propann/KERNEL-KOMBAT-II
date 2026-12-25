#!/usr/bin/env python3
"""Base de l'entraînement de l'atelier : public/assets/training/commandes.json

Sources :
- tldr-pages en français (https://github.com/tldr-pages/tldr, CC BY 4.0) : un exemple = une commande + sa définition ;
- tools/training_windows_cisco.tsv, écrit pour le jeu.
Le catalogue de combat est ajouté par le client, il n'est pas recopié ici.

Usage : python tools/build_training_commands.py CHEMIN_DU_CLONE_TLDR
"""
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'public/assets/training/commandes.json'
SYSTEMES = {'common': 'linux', 'linux': 'linux', 'windows': 'windows', 'dos': 'windows', 'osx': 'macos'}
LONGUEUR_MAX = 80
# L'atelier enseigne l'administration et la défense (docs/ATELIER-COMMANDES.md) : pas d'outils d'attaque.
OFFENSIFS = re.compile(r'^(aircrack|aireplay|airodump|airmon|airdecap|airbase|besside|wifite|john|hashcat|hydra|medusa|ncrack|'
                       r'crackmapexec|netexec|nxc|impacket|sqlmap|msf|metasploit|bettercap|ettercap|responder|reaver|evil|'
                       r'crunch|cewl|gobuster|ffuf|wfuzz|dirb|kerbrute|secretsdump|smbserver|bully|mdk|arpspoof|hping)')
# Exemples faux dans la source, relevés à la relecture.
FAUX = {"perl -p -i -e 's/recherche/remplacement' fichier"}
# Définitions qui renvoient à une autre ligne de la page : incompréhensibles seules.
RENVOI = re.compile(r"ci-dessus|ci-dessous|précédent(e)? (commande|exemple)|comme avant|affiche les nombre", re.I)
# « Affiche l'aide. » n'apprend rien : la même fiche reviendrait des centaines de fois.
BANAL = re.compile(r"^affiche (l['’]aide|la version|la documentation)\b", re.I)
EXEMPLE = re.compile(r'^- (.+?)\s*:\s*\n\n`(.+)`$', re.M)


def ascii_seul(texte):
    """« répertoire » devient « repertoire » : on s'entraîne sur la commande, pas sur les accents."""
    return ''.join(c for c in unicodedata.normalize('NFD', texte) if not unicodedata.combining(c))


def remplir(jeton):
    """Valeur d'exemple d'un champ {{...}} : première option proposée, sans « chemin/vers/ »."""
    texte = jeton.group(1)
    if texte.startswith('[') and texte.endswith(']') and '|' in texte:
        return texte[1:-1].split('|')[0]
    if '|' in texte and ' ' not in texte:
        texte = texte.split('|')[0]
    texte = re.sub(r'\s*\.\.\.$', '', texte)
    texte = re.sub(r'(?:chemin|path)[/\\](?:vers|to)[/\\](?:le[/\\]|la[/\\]|un[/\\])?', '', texte)
    return re.sub(r"[’']", '_', texte)


def commande(brut):
    texte = ascii_seul(re.sub(r'\{\{(.*?)\}\}(?!\})', remplir, brut))
    texte = re.sub(r'\s+', ' ', texte).strip()
    if not 2 <= len(texte) <= LONGUEUR_MAX or re.search(r'[^\x20-\x7e]|\{\{|\}\}|<[A-Z]\w+( \w+)?>|\.\.\.', texte):
        return None  # touche de clavier, champ imbriqué, exemple trop long
    return texte


def definition(brut):
    texte = re.sub(r'\s+', ' ', brut.replace('`', '')).strip()
    texte = texte.replace('contiens the ', 'contient le ').replace(' the ', ' le ')
    return texte[0].upper() + texte[1:] + ('' if texte[-1] in '.!?' else '.')


def bash_valide(textes):
    """Syntaxe seulement (bash -n) : rien n'est exécuté."""
    return [subprocess.run(['bash', '-n', '-c', t], capture_output=True).returncode == 0 for t in textes]


def main():
    clone = Path(sys.argv[1])
    cartes, vues, rejets = [], set(), {'format': 0, 'syntaxe': 0, 'alias': 0, 'offensif': 0}

    def ajoute(systeme, nom, cmd, texte):
        if (systeme, cmd) not in vues:
            vues.add((systeme, cmd))
            cartes.append([systeme, nom, cmd, texte])

    for ligne in (ROOT / 'tools/training_windows_cisco.tsv').read_text(encoding='utf-8').splitlines():
        systeme, cmd, texte = ligne.split('\t')
        ajoute(systeme, cmd.split()[0].lower(), cmd, texte)
    for dossier, systeme in SYSTEMES.items():
        for page in sorted((clone / 'pages.fr' / dossier).glob('*.md')):
            contenu = page.read_text(encoding='utf-8')
            nom = contenu.split('\n', 1)[0].lstrip('# ').strip()
            if OFFENSIFS.match(nom):
                rejets['offensif'] += 1
                continue
            trouves = []
            for texte, brut in EXEMPLE.findall(contenu):
                if brut.startswith('tldr ') and nom != 'tldr':
                    rejets['alias'] += 1
                    continue
                cmd = commande(brut)
                if cmd and cmd not in FAUX and not RENVOI.search(texte) and not BANAL.match(texte):
                    trouves.append((cmd, definition(texte)))
                else:
                    rejets['format'] += 1
            valides = bash_valide([c for c, _ in trouves]) if systeme != 'windows' else [True] * len(trouves)
            for (cmd, texte), ok in zip(trouves, valides):
                if ok:
                    ajoute(systeme, nom, cmd, texte)
                else:
                    rejets['syntaxe'] += 1
    version = subprocess.run(['git', '-C', clone, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    lignes = ',\n'.join(json.dumps(c, ensure_ascii=False, separators=(',', ':')) for c in cartes)
    entete = json.dumps({'source': 'tldr-pages', 'licence': 'CC BY 4.0', 'version': version}, ensure_ascii=False)[:-1]
    OUT.write_text(f'{entete}, "cartes": [\n{lignes}\n]}}\n', encoding='utf-8')
    json.loads(OUT.read_text(encoding='utf-8'))
    print(len(cartes), 'commandes', {s: sum(c[0] == s for c in cartes) for s in ('linux', 'windows', 'macos', 'cisco')}, 'écartées', rejets)


if __name__ == '__main__':
    main()
