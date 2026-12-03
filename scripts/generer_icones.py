#!/usr/bin/env python3
"""Génère icônes (classiques, rondes, adaptatives) et splash Android pour toutes les densités.

Usage (depuis la racine du projet) :  python3 scripts/generer_icones.py
Entrées : ressources/icon-512.png, ressources/ic_launcher_foreground.png (432x432, transparent),
          ressources/ic_launcher_background.png (432x432). Nécessite Pillow (pip install pillow).
Remplacez ces fichiers puis relancez le script pour changer d'icône.
"""
import os
from PIL import Image, ImageDraw

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(RACINE, 'ressources')
RES = os.path.join(RACINE, 'android', 'app', 'src', 'main', 'res')
FOND = (7, 6, 13)  # #07060d

DENSITES = {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}
SPLASH_PORT = {'mdpi': (320, 480), 'hdpi': (480, 800), 'xhdpi': (720, 1280),
               'xxhdpi': (960, 1600), 'xxxhdpi': (1280, 1920)}

icone = Image.open(os.path.join(SRC, 'icon-512.png')).convert('RGBA')
avant = Image.open(os.path.join(SRC, 'ic_launcher_foreground.png')).convert('RGBA')
arriere = Image.open(os.path.join(SRC, 'ic_launcher_background.png')).convert('RGBA')
compose = arriere.resize(avant.size, Image.LANCZOS)
compose.alpha_composite(avant)


def masque(taille, rond):
    m = Image.new('L', (taille * 4, taille * 4), 0)
    d = ImageDraw.Draw(m)
    if rond:
        d.ellipse((0, 0, taille * 4 - 1, taille * 4 - 1), fill=255)
    else:
        d.rounded_rectangle((0, 0, taille * 4 - 1, taille * 4 - 1), radius=int(taille * 4 * 0.18), fill=255)
    return m.resize((taille, taille), Image.LANCZOS)


def sauver(img, chemin):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    img.save(chemin, optimize=True)
    return chemin


n = 0
for nom, f in DENSITES.items():
    d = os.path.join(RES, 'mipmap-' + nom)
    t = int(48 * f)        # icône classique 48 dp
    ta = int(108 * f)      # couches adaptatives 108 dp
    classique = icone.resize((t, t), Image.LANCZOS)
    c = Image.new('RGBA', (t, t), (0, 0, 0, 0)); c.paste(classique, (0, 0), masque(t, False))
    sauver(c, os.path.join(d, 'ic_launcher.png'))
    # ronde : la composition adaptative, recadrée sur les 72 dp centraux (zone visible), masque cercle
    marge = int(compose.size[0] * 18 / 108)
    centre = compose.crop((marge, marge, compose.size[0] - marge, compose.size[1] - marge)).resize((t, t), Image.LANCZOS)
    r = Image.new('RGBA', (t, t), (0, 0, 0, 0)); r.paste(centre, (0, 0), masque(t, True))
    sauver(r, os.path.join(d, 'ic_launcher_round.png'))
    sauver(avant.resize((ta, ta), Image.LANCZOS), os.path.join(d, 'ic_launcher_foreground.png'))
    sauver(arriere.convert('RGB').resize((ta, ta), Image.LANCZOS), os.path.join(d, 'ic_launcher_background.png'))
    n += 4


def splash(l, h):
    img = Image.new('RGBA', (l, h), FOND + (255,))
    cote = int(min(l, h) * 0.42)
    ic = icone.resize((cote, cote), Image.LANCZOS)
    img.paste(ic, ((l - cote) // 2, (h - cote) // 2), masque(cote, False))
    return img.convert('RGB')


for nom, (l, h) in SPLASH_PORT.items():
    sauver(splash(l, h), os.path.join(RES, 'drawable-port-' + nom, 'splash.png'))
    sauver(splash(h, l), os.path.join(RES, 'drawable-land-' + nom, 'splash.png'))
    n += 2
sauver(splash(480, 320), os.path.join(RES, 'drawable', 'splash.png')); n += 1

# Les vecteurs par défaut de Capacitor sont remplacés par les PNG ci-dessus
for vieux in ('drawable-v24/ic_launcher_foreground.xml', 'drawable/ic_launcher_background.xml'):
    p = os.path.join(RES, vieux)
    if os.path.exists(p):
        os.remove(p)
print(f'{n} images générées dans {RES}')

# Icône adaptative (Android 8+) : couches PNG ci-dessus, quel que soit le modèle Capacitor
XML = ('<?xml version="1.0" encoding="utf-8"?>\n'
       '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
       '    <background android:drawable="@mipmap/ic_launcher_background"/>\n'
       '    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n'
       '</adaptive-icon>\n')
d = os.path.join(RES, 'mipmap-anydpi-v26')
os.makedirs(d, exist_ok=True)
for nom in ('ic_launcher.xml', 'ic_launcher_round.xml'):
    open(os.path.join(d, nom), 'w').write(XML)
print('Icône adaptative écrite')
