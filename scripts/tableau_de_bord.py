"""
tableau_de_bord.py  -  Tableau de bord de l'apprentissage du robot (4 ecrans).

Le robot rejoue la meme tache ("tendre la main droite vers le cube") sur 3 cibles
identiques, avec 3 versions de son IA enregistrees pendant l'entrainement :
    AVANT (0 pas)  ->  PENDANT (100 000 pas)  ->  APRES (modele final)

Les 4 ecrans :
    1. Le robot dans son environnement virtuel (action choisie, distance au cube)
    2. Ce que le robot voit (camera robot_camera + detection du cube rouge)
    3. Les progres de l'IA pendant l'apprentissage (courbes lues dans episodes.csv)
    4. Comment l'IA apprend : observer -> decider -> agir -> recompense -> apprendre,
       avec les vraies valeurs du moment

Lancer depuis la racine du projet :
    .venv\\Scripts\\python.exe scripts\\tableau_de_bord.py
Options :
    --hd              dessine en 1920x1080 (plus net en plein ecran / videoprojecteur)
    --rapide          pas de ralenti (utile pour tester)
    --sans-fenetre    n'ouvre pas de fenetre, enregistre seulement la video
    --sans-video      n'enregistre pas la video
    --dossier CHEMIN  dossier d'entrainement a utiliser (par defaut : le plus recent)
Touches dans la fenetre :
    espace = pause / reprise      n = image suivante (quand c'est en pause)
    l = ralenti on/off            f = plein ecran on/off
    s = capture d'ecran (results/) q = quitter
La fenetre se redimensionne a la souris (l'affichage suit la taille de la fenetre).
La video est enregistree dans results/ avec la date et l'heure dans son nom.
"""
import argparse
import csv
import sys
import time
from datetime import datetime
from pathlib import Path

import cv2
import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

from stable_baselines3 import PPO                                       # noqa: E402

from environments.reach_cube_env import (DUREE_MAX, SEUIL_SUCCES, SOUS_PAS,  # noqa: E402
                                         ReachCubeEnv)

# ------------------------------------------------------------------ parametres
ECHELLE = 1.5 if "--hd" in sys.argv else 1.0      # 1.5 -> image de 1920 x 1080


def px(valeur):
    """Convertit une taille 'de base' (image 1280x720) en pixels reels."""
    return int(round(valeur * ECHELLE))


LARGEUR, HAUTEUR = 1280, 720
PW, PH = 640, 360                       # taille d'un ecran
FPS = 20
DUREE_ECRAN_PROGRES = FPS * 8
GRAINES_CIBLES = [11, 22, 33]           # memes cibles pour les 3 versions de l'IA
GRAINES_MESURE = list(range(1000, 1030))  # 30 cibles nouvelles pour mesurer les progres
ETAPES = [                              # (fichier, titre, couleur)
    ("modele_00000", "AVANT l'apprentissage", (255, 110, 90)),
    ("modele_100000", "PENDANT l'apprentissage", (255, 200, 80)),
    ("modele_final", "APRES l'apprentissage", (110, 230, 140)),
]
FOND = (16, 18, 26)
PANNEAU = (26, 30, 42)
TEXTE = (235, 238, 245)
GRIS = (150, 158, 175)
CYAN = (90, 200, 255)

# Detection du cube rouge : memes seuils que scripts/suivi_objet.py
ROUGE_BAS1, ROUGE_HAUT1 = np.array([0, 100, 80]), np.array([10, 255, 255])
ROUGE_BAS2, ROUGE_HAUT2 = np.array([170, 100, 80]), np.array([180, 255, 255])
NOYAU = np.ones((5, 5), np.uint8)
FOVY = 75
FOCALE_X = px(PH) / (2 * np.tan(np.radians(FOVY) / 2))
ZONE_MORTE = 3 * ECHELLE


def police(taille, gras=False):
    chemins = (["C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/segoeuib.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"] if gras else
               ["C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/segoeui.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"])
    for c in chemins:
        try:
            return ImageFont.truetype(c, px(taille))
        except OSError:
            continue
    return ImageFont.load_default()


F_TITRE, F_GRAS = police(20, True), police(16, True)
F_TEXTE, F_PETIT, F_GRAND = police(15), police(13), police(26, True)


class Dessin:
    """Comme ImageDraw, mais on donne les coordonnees de l'image 1280x720 :
    elles sont converties automatiquement si on dessine en HD."""

    def __init__(self, image):
        self.d = ImageDraw.Draw(image)

    @staticmethod
    def _p(xy):
        if isinstance(xy[0], (tuple, list)):
            return [(a * ECHELLE, b * ECHELLE) for a, b in xy]
        return [v * ECHELLE for v in xy]

    def text(self, xy, texte, font=None, fill=None):
        self.d.text((xy[0] * ECHELLE, xy[1] * ECHELLE), texte, font=font, fill=fill)

    def line(self, xy, fill=None, width=1):
        self.d.line(self._p(xy), fill=fill, width=max(1, px(width)))

    def rectangle(self, xy, fill=None, outline=None, width=1):
        self.d.rectangle(self._p(xy), fill=fill, outline=outline, width=max(1, px(width)))

    def rounded_rectangle(self, xy, radius=0, fill=None, outline=None, width=1):
        self.d.rounded_rectangle(self._p(xy), radius=radius * ECHELLE, fill=fill,
                                 outline=outline, width=max(1, px(width)))

    def ellipse(self, xy, fill=None, outline=None):
        self.d.ellipse(self._p(xy), fill=fill, outline=outline)

    def textlength(self, texte, font=None):
        return self.d.textlength(texte, font=font) / ECHELLE


def nouvelle(largeur, hauteur, couleur):
    return Image.new("RGB", (px(largeur), px(hauteur)), couleur)


def coller(toile, image, position):
    toile.paste(image, (px(position[0]), px(position[1])))


# ------------------------------------------------------------------ utilitaires
def lire_journal(dossier):
    """Lit episodes.csv -> (pas, reussite lissee en %, distance lissee en cm, nb essais)."""
    pas, succes, dist = [], [], []
    with open(dossier / "episodes.csv", encoding="utf-8") as f:
        for ligne in csv.DictReader(f):
            pas.append(int(ligne["pas_total"]))
            succes.append(int(ligne["succes"]))
            dist.append(float(ligne["distance_finale_m"]) * 100)
    fen = 200
    noyau = np.ones(fen) / fen
    s = np.convolve(succes, noyau, mode="valid") * 100
    d = np.convolve(dist, noyau, mode="valid")
    return np.array(pas[fen - 1:]), s, d, len(pas)


def detecter_cube(image_rgb):
    """Meme principe que suivi_objet.py : masque HSV rouge, plus grand contour."""
    hsv = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2HSV)
    masque = cv2.bitwise_or(cv2.inRange(hsv, ROUGE_BAS1, ROUGE_HAUT1),
                            cv2.inRange(hsv, ROUGE_BAS2, ROUGE_HAUT2))
    masque = cv2.morphologyEx(masque, cv2.MORPH_OPEN, NOYAU)
    masque = cv2.morphologyEx(masque, cv2.MORPH_CLOSE, NOYAU)
    contours, _ = cv2.findContours(masque, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    c = max(contours, key=cv2.contourArea)
    if cv2.contourArea(c) <= 100 * ECHELLE ** 2:
        return None
    x, y, w, h = cv2.boundingRect(c)
    return x, y, w, h


def mesurer_etape(env, modele, hasard, graines):
    """Mesure une version de l'IA sur des cibles nouvelles (sans affichage)."""
    R = {"succes": [], "dec": [], "dist": [], "sacc": [], "ratio": [], "mauvais": []}
    for g in graines:
        obs, _ = env.reset(seed=g)
        p_prec = env._main()
        d0 = float(np.linalg.norm(env.cible - p_prec))
        d_prec, chemin, mal, n, sac, fini = d0, 0.0, 0, 0, [], False
        while not fini:
            action, _ = modele.predict(obs, deterministic=not hasard)
            obs, _, te, tr, info = env.step(action)
            n += 1
            fini = te or tr
            p = env._main()
            chemin += float(np.linalg.norm(p - p_prec))
            p_prec = p
            if info["distance"] > d_prec + 1e-4:
                mal += 1
            d_prec = info["distance"]
            sac.append(info["saccade"])
        R["succes"].append(100.0 * info["succes"])
        R["dec"].append(n * SOUS_PAS * env.model.opt.timestep)     # secondes
        R["dist"].append(info["distance"] * 100)
        R["sacc"].append(float(np.mean(sac)))
        R["ratio"].append(chemin / d0)
        R["mauvais"].append(100.0 * mal / n)
    return {k: float(np.mean(v)) for k, v in R.items()}


# (cle, libelle, format, plus_grand_est_mieux, phrase d'amelioration)
CRITERES = [
    ("succes", "Cibles atteintes", "{:.0f} %", True,
     "Il atteint la cible plus souvent : {a} -> {b} des essais."),
    ("dec", "Temps moyen d'un essai", "{:.1f} s", False,
     "Il y arrive plus vite : {a} -> {b} par essai."),
    ("dist", "Distance finale main-cube", "{:.0f} cm", False,
     "Sa main s'arrête plus près du cube : {a} -> {b}."),
    ("ratio", "Trajet de la main (1 x = ligne droite)", "{:.1f} x", False,
     "Sa main fait moins de détours : {a} -> {b} (1 x = ligne droite)."),
    ("mauvais", "Décisions qui éloignent la main", "{:.0f} %", False,
     "Il se trompe moins souvent de direction : {a} -> {b} des décisions."),
    ("sacc", "Mouvements brusques (0 = très doux)", "{:.2f}", False,
     "Ses mouvements sont plus doux : {a} -> {b}."),
]


def ecran_progres(prec, cur, titre_prec, titre_cur, couleur, n_cibles):
    toile = nouvelle(LARGEUR, HAUTEUR, FOND)
    d = Dessin(toile)
    if prec is None:
        d.text((40, 24), "Point de départ : l'IA ne sait encore rien", font=F_GRAND, fill=couleur)
        d.text((40, 64), titre_cur, font=F_TITRE, fill=GRIS)
    else:
        d.text((40, 24), "Ce que l'IA a amélioré", font=F_GRAND, fill=TEXTE)
        d.text((40, 64), f"{titre_prec}   ->   {titre_cur}", font=F_TITRE, fill=couleur)
    x_crit, x_av, x_ap, x_ev = 40, 640, 820, 1000
    d.text((x_crit, 108), "Ce qu'on mesure", font=F_GRAS, fill=GRIS)
    if prec is not None:
        d.text((x_av, 108), "Avant", font=F_GRAS, fill=GRIS)
        d.text((x_ev, 108), "Évolution", font=F_GRAS, fill=GRIS)
    d.text((x_ap, 108), "Maintenant" if prec is not None else "Mesure", font=F_GRAS, fill=GRIS)
    y = 136
    ameliores, degrades = [], []
    for cle, nom, fmt, plus_mieux, phrase in CRITERES:
        d.rounded_rectangle((30, y, LARGEUR - 30, y + 58), radius=8, fill=PANNEAU)
        d.text((x_crit, y + 16), nom, font=F_TITRE, fill=TEXTE)
        d.text((x_ap, y + 14), fmt.format(cur[cle]), font=F_GRAND, fill=TEXTE)
        if prec is not None:
            d.text((x_av, y + 14), fmt.format(prec[cle]), font=F_GRAND, fill=GRIS)
            delta = cur[cle] - prec[cle]
            rel = abs(delta) / max(abs(prec[cle]), 1e-6)
            if rel < 0.05:
                verdict, coul = "pareil", GRIS
            elif (delta > 0) == plus_mieux:
                verdict, coul = "mieux", (110, 230, 140)
                ameliores.append((rel, phrase.format(a=fmt.format(prec[cle]), b=fmt.format(cur[cle]))))
            else:
                verdict, coul = "moins bien", (255, 110, 90)
                degrades.append(f"{nom.lower()} ({fmt.format(prec[cle])} -> {fmt.format(cur[cle])})")
            d.text((x_ev, y + 16), verdict, font=F_TITRE, fill=coul)
        y += 66
    y += 6
    if prec is None:
        d.text((40, y), "Elle agit presque au hasard : elle n'atteint (presque) jamais le cube.",
               font=F_TITRE, fill=TEXTE)
    else:
        d.text((40, y), "En résumé :", font=F_GRAS, fill=couleur)
        y += 28
        ameliores.sort(reverse=True)
        for _, phrase in ameliores[:3]:
            d.text((60, y), "• " + phrase.replace("->", "→"), font=F_TITRE, fill=TEXTE)
            y += 26
        if not ameliores:
            d.text((60, y), "• Aucune amélioration nette mesurée sur cette étape.", font=F_TITRE, fill=TEXTE)
            y += 26
        if degrades:
            d.text((60, y), "• À noter, pas d'amélioration sur : " + degrades[0].replace("->", "→"),
                   font=F_PETIT, fill=(255, 170, 130))
    d.text((40, HAUTEUR - 30), f"Mesuré sur {n_cibles} cibles nouvelles, identiques pour chaque version "
           "(pas seulement les 3 cibles montrées). Un essai = 5 s maximum.", font=F_PETIT, fill=GRIS)
    return toile


def texte_enroule(draw, texte, police_, x, y, largeur_max, couleur, interligne=3):
    mots, ligne, y0 = texte.split(), "", y
    for mot in mots:
        essai = (ligne + " " + mot).strip()
        if draw.textlength(essai, font=police_) > largeur_max and ligne:
            draw.text((x, y0), ligne, font=police_, fill=couleur)
            y0 += police_.size / ECHELLE + interligne
            ligne = mot
        else:
            ligne = essai
    if ligne:
        draw.text((x, y0), ligne, font=police_, fill=couleur)
        y0 += police_.size / ECHELLE + interligne
    return y0


def deg(rad):
    return float(np.degrees(rad))


# ------------------------------------------------------------------ ecran 3 : courbes
def fabriquer_courbes(journal, pas_etape):
    pas, succes, dist, n_essais = journal
    img = nouvelle(PW, PH, PANNEAU)
    d = Dessin(img)
    d.text((14, 8), "3. Les progrès de l'IA pendant l'apprentissage", font=F_TITRE, fill=CYAN)
    xmax = max(pas.max(), 1)
    zones = [((62, 44, 620, 168), succes, 100.0, "Réussite (%)", (110, 230, 140)),
             ((62, 212, 620, 318), dist, 30.0, "Distance finale (cm)", (255, 170, 80))]
    for (x0, y0, x1, y1), serie, ymax, nom, couleur in zones:
        d.rectangle((x0, y0, x1, y1), outline=(70, 78, 98))
        d.text((x0, y0 - 18), nom, font=F_GRAS, fill=couleur)
        for frac in (0, 0.5, 1):
            yy = y1 - frac * (y1 - y0)
            d.line((x0, yy, x1, yy), fill=(46, 52, 70))
            d.text((x0 - 38, yy - 8), f"{ymax * frac:.0f}", font=F_PETIT, fill=GRIS)
        pts = [(x0 + (p / xmax) * (x1 - x0), y1 - min(v, ymax) / ymax * (y1 - y0))
               for p, v in zip(pas[::15], serie[::15])]
        d.line(pts, fill=couleur, width=3)
        # repere de l'etape en cours
        xe = x0 + min(pas_etape / xmax, 1.0) * (x1 - x0)
        d.line((xe, y0, xe, y1), fill=(255, 255, 255), width=2)
        idx = int(np.searchsorted(pas, pas_etape))
        idx = min(max(idx, 0), len(serie) - 1) if pas_etape > 0 else 0
        ye = y1 - min(serie[idx], ymax) / ymax * (y1 - y0)
        d.ellipse((xe - 6, ye - 6, xe + 6, ye + 6), fill=(255, 255, 255))
        d.text((min(xe + 8, x1 - 70), y0 + 4), f"{serie[idx]:.0f}" if ymax == 100.0
               else f"{serie[idx]:.1f}", font=F_GRAS, fill=TEXTE)
    for k in range(4):
        xx = 62 + k / 3 * (620 - 62)
        d.text((xx - 18, 321), f"{int(xmax * k / 3 / 1000)}k", font=F_PETIT, fill=GRIS)
    d.text((250, 338), "pas d'entraînement (nombre de décisions apprises)", font=F_PETIT, fill=GRIS)
    d.text((14, 338), f"{n_essais} essais", font=F_PETIT, fill=GRIS)
    return img


# ------------------------------------------------------------------ ecran 4 : explication
def fabriquer_explication(etape_titre, pas_etape, v, phase):
    img = nouvelle(PW, PH, PANNEAU)
    d = Dessin(img)
    d.text((14, 8), "4. Comment l'IA apprend (valeurs réelles)", font=F_TITRE, fill=CYAN)
    lignes = [
        ("1  OBSERVER",
         f"angles (normalisés) {v['obs'][0]:+.2f} {v['obs'][1]:+.2f} {v['obs'][2]:+.2f} | "
         f"cube à  dx={v['obs'][6] * 100:+.0f}  dy={v['obs'][7] * 100:+.0f}  "
         f"dz={v['obs'][8] * 100:+.0f} cm"),
        ("2  DÉCIDER",
         ("réseau non entraîné (il tâtonne) : " if pas_etape == 0 else "réseau de neurones : ")
         + f"action = [{v['action'][0]:+.2f}  {v['action'][1]:+.2f}  {v['action'][2]:+.2f}]"
         " (entre -1 et 1)"),
        ("3  AGIR",
         f"consignes moteurs : épaule haut/bas {deg(v['consigne'][0]):+.0f}°, "
         f"épaule avant/arrière {deg(v['consigne'][1]):+.0f}°, coude {deg(v['consigne'][2]):+.0f}°"),
        ("4  RÉCOMPENSE",
         f"r = -distance ({-v['distance']:+.3f}) - 0,05 × saccade ({-0.05 * v['saccade']:+.3f})"
         f"{' + 5 (réussi !)' if v['succes'] else ''} = {v['recompense']:+.3f}   "
         f"| total de l'essai : {v['total']:+.1f}"),
        ("5  APPRENDRE",
         "Pendant l'entraînement, toutes les 1 024 décisions, le réseau est corrigé "
         "(algorithme PPO) pour répéter les actions qui rapportent plus de récompense. "
         f"Ici le réseau est figé à {pas_etape:,} pas d'entraînement.".replace(",", " ")),
    ]
    y = 44
    for i, (titre, contenu) in enumerate(lignes):
        actif = (i == phase)
        hauteur = 60 if i < 4 else 76
        d.rounded_rectangle((10, y, PW - 10, y + hauteur - 6), radius=8,
                            fill=(44, 52, 76) if actif else (32, 37, 52),
                            outline=CYAN if actif else (50, 58, 80))
        d.text((20, y + 4), titre, font=F_GRAS, fill=CYAN if actif else TEXTE)
        texte_enroule(d, contenu, F_PETIT, 20, y + 25, PW - 40, TEXTE if actif else GRIS)
        y += hauteur
    return img


# ------------------------------------------------------------------ assemblage
def pil_depuis_rgb(tableau):
    return Image.fromarray(np.ascontiguousarray(tableau))


def composer(vue3d, vue_cam, courbes, explication, titre, couleur, v, texte_etat):
    toile = nouvelle(LARGEUR, HAUTEUR, FOND)
    # ecran 1
    a = pil_depuis_rgb(vue3d)
    da = Dessin(a)
    da.rectangle((0, 0, PW, 40), fill=(10, 12, 18))
    da.text((12, 8), "1. Le robot choisit ses actions", font=F_TITRE, fill=CYAN)
    da.rectangle((0, PH - 98, PW, PH), fill=(10, 12, 18))
    da.text((12, PH - 94), titre, font=F_GRAND, fill=couleur)
    da.text((12, PH - 60), f"Décision {v['t']:>3}  |  distance main-cube : "
            f"{v['distance'] * 100:5.1f} cm  |  trajet de la main : {v['chemin'] * 100:4.0f} cm"
            f"  |  {texte_etat}", font=F_PETIT, fill=TEXTE)
    da.text((12, PH - 36), v["legende"], font=F_GRAS, fill=v["legende_couleur"])
    # ecran 2
    b = pil_depuis_rgb(vue_cam)
    db = Dessin(b)
    db.rectangle((0, 0, PW, 40), fill=(10, 12, 18))
    db.text((12, 8), "2. Ce que le robot voit (robot_camera)", font=F_TITRE, fill=CYAN)
    db.rectangle((0, PH - 30, PW, PH), fill=(10, 12, 18))
    db.text((12, PH - 25), v["texte_vision"], font=F_TEXTE, fill=TEXTE)
    coller(toile, a, (0, 0))
    coller(toile, b, (PW, 0))
    coller(toile, courbes, (0, PH))
    coller(toile, explication, (PW, PH))
    return toile


class Banc:
    """Tout le materiel : environnement, rendus, neck, journal."""

    def __init__(self, dossier):
        self.dossier = dossier
        self.env = ReachCubeEnv(seed=0)
        m = self.env.model
        m.vis.global_.offwidth = max(int(m.vis.global_.offwidth), px(PW))     # taille de rendu
        m.vis.global_.offheight = max(int(m.vis.global_.offheight), px(PH))
        self.rend = mujoco.Renderer(m, px(PH), px(PW), max_geom=3000)
        self.cam_libre = mujoco.MjvCamera()
        self.cam_libre.type = mujoco.mjtCamera.mjCAMERA_FREE
        self.cam_libre.lookat[:] = [0.25, -0.3, 1.4]
        self.cam_libre.distance = 1.9
        self.cam_libre.azimuth = 150
        self.cam_libre.elevation = -10
        self.id_moteur_cou = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_ACTUATOR, "neck_motor")
        id_j = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, "neck_joint")
        if self.id_moteur_cou < 0 or id_j < 0:
            raise RuntimeError("neck_joint / neck_motor introuvables")
        self.adr_cou = m.jnt_qposadr[id_j]
        lo = max(m.jnt_range[id_j][0], m.actuator_ctrlrange[self.id_moteur_cou][0])
        hi = min(m.jnt_range[id_j][1], m.actuator_ctrlrange[self.id_moteur_cou][1])
        self.cou_min, self.cou_max = lo, hi
        self.journal = lire_journal(dossier)
        self.cache_courbes = {}
        self.cache_explication = {}

    def vue(self, trace=None, couleur_trace=(255, 255, 255)):
        e = self.env
        self.rend.update_scene(e.data, camera=self.cam_libre)
        if trace is not None and len(trace) > 1:      # trace en 3D du chemin de la main
            sc = self.rend.scene
            rgba = np.array([couleur_trace[0] / 255, couleur_trace[1] / 255,
                             couleur_trace[2] / 255, 0.9], dtype=np.float32)
            for a, b in zip(trace[:-1], trace[1:]):
                if sc.ngeom >= sc.maxgeom:
                    break
                g = sc.geoms[sc.ngeom]
                mujoco.mjv_initGeom(g, mujoco.mjtGeom.mjGEOM_CAPSULE, np.zeros(3), np.zeros(3),
                                    np.zeros(9), rgba)
                mujoco.mjv_connector(g, mujoco.mjtGeom.mjGEOM_CAPSULE, 0.006, a, b)
                sc.ngeom += 1
        vue3d = self.rend.render().copy()
        self.rend.update_scene(e.data, camera="robot_camera")
        cam = self.rend.render().copy()
        boite = detecter_cube(cam)
        if boite is None:
            texte = "Cube non détecté (hors du champ de vision)"
        else:
            x, y, w, h = boite
            cv2.rectangle(cam, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.circle(cam, (x + w // 2, y + h // 2), 4, (0, 255, 0), -1)
            texte = f"Cube rouge détecté à x={x + w // 2} px  -> la tête se tourne vers lui"
            erreur = (x + w / 2) - px(PW) / 2
            if abs(erreur) > ZONE_MORTE:     # meme logique de suivi que suivi_objet.py
                angle = float(e.data.qpos[self.adr_cou])
                cible_cou = angle - float(np.arctan2(erreur, FOCALE_X))
                e.data.ctrl[self.id_moteur_cou] = np.clip(cible_cou, self.cou_min, self.cou_max)
        return vue3d, cam, texte


def jouer_episode(banc, modele, graine, titre, couleur, pas_etape, sortie):
    hasard = (pas_etape == 0)      # IA non entrainee : elle tatonne (actions aleatoires du reseau)
    """Joue un essai. 'sortie(toile)' est appele pour chaque image. Renvoie le resultat."""
    env = banc.env
    obs, _ = env.reset(seed=graine)
    banc.env.data.ctrl[banc.id_moteur_cou] = 0.0
    total, v = 0.0, {}
    if pas_etape not in banc.cache_courbes:
        banc.cache_courbes[pas_etape] = fabriquer_courbes(banc.journal, pas_etape)
    courbes = banc.cache_courbes[pas_etape]
    terminee, t = False, 0
    info = {"distance": float(np.linalg.norm(env.cible - env._main())), "succes": False,
            "saccade": 0.0}
    action, recompense = np.zeros(3), 0.0
    trace = [env._main()]
    chemin, dist_prec = 0.0, info["distance"]
    legende, coul_leg = "La main attend sa première décision", GRIS
    while True:
        vue3d, cam, texte_vision = banc.vue(trace, couleur)
        v = {"t": t, "obs": obs, "action": action, "consigne": env.consigne,
             "distance": info["distance"], "saccade": info["saccade"],
             "succes": info["succes"], "recompense": recompense, "total": total,
             "texte_vision": texte_vision, "chemin": chemin, "legende": legende,
             "legende_couleur": coul_leg}
        phase = (t // 3) % 5
        expl = fabriquer_explication(titre, pas_etape, v, phase)
        etat = "RÉUSSI !" if info["succes"] else ("temps écoulé" if terminee else "en cours")
        toile = composer(vue3d, cam, courbes, expl, f"{titre}  ({pas_etape:,} pas)".replace(",", " "),
                         couleur, v, etat)
        if not sortie(toile):
            return None
        if terminee:
            break
        action, _ = modele.predict(obs, deterministic=not hasard)
        obs, recompense, te, tr, info = env.step(action)
        total += recompense
        t += 1
        terminee = te or tr
        pos = env._main()
        chemin += float(np.linalg.norm(pos - trace[-1]))
        trace.append(pos)
        gain = (dist_prec - info["distance"]) * 100        # cm gagnes (+) ou perdus (-)
        dist_prec = info["distance"]
        if info["succes"]:
            legende, coul_leg = "Cible atteinte : la main touche le cube !", (110, 230, 140)
        elif gain > 0.15:
            legende, coul_leg = f"La main se RAPPROCHE du cube (-{gain:.1f} cm)", (110, 230, 140)
        elif gain < -0.15:
            legende, coul_leg = f"La main s'ÉLOIGNE du cube (+{-gain:.1f} cm)", (255, 110, 90)
        else:
            legende, coul_leg = "La main ne bouge presque pas", GRIS
    for _ in range(int(FPS * 0.8)):      # pause sur le resultat final
        if not sortie(toile):
            return None
    return {"succes": bool(info["succes"]), "decisions": t,
            "distance_cm": info["distance"] * 100}


def ecran_bilan(resultats):
    toile = nouvelle(LARGEUR, HAUTEUR, FOND)
    d = Dessin(toile)
    d.text((40, 30), "Bilan : mêmes 3 cibles, trois versions de l'IA", font=F_GRAND, fill=TEXTE)
    y = 110
    for (nom, titre, couleur), res in zip(ETAPES, resultats):
        d.rounded_rectangle((40, y, LARGEUR - 40, y + 150), radius=12, fill=PANNEAU,
                            outline=couleur, width=2)
        d.text((60, y + 14), titre, font=F_GRAND, fill=couleur)
        reussis = sum(r["succes"] for r in res)
        moy_dec = np.mean([r["decisions"] for r in res])
        moy_dist = np.mean([r["distance_cm"] for r in res])
        d.text((60, y + 62), f"Cibles atteintes : {reussis} sur {len(res)}", font=F_TITRE, fill=TEXTE)
        d.text((60, y + 92), f"Durée moyenne d'un essai : {moy_dec:.0f} décisions (max {DUREE_MAX})   "
               f"|   distance finale moyenne : {moy_dist:.1f} cm", font=F_TITRE, fill=TEXTE)
        y += 170
    d.text((40, HAUTEUR - 40), "Résultats mesurés sur 3 cibles seulement : illustration, "
           "pas une statistique.  Réussi = paume à moins de 5 cm du centre du cube.",
           font=F_PETIT, fill=GRIS)
    return toile


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dossier", type=str, default=None)
    p.add_argument("--hd", action="store_true")
    p.add_argument("--rapide", action="store_true")
    p.add_argument("--sans-fenetre", action="store_true")
    p.add_argument("--sans-video", action="store_true")
    args = p.parse_args()

    if args.dossier:
        dossier = Path(args.dossier)
    else:
        candidats = sorted((RACINE / "results").glob("entrainement_*/modele_final.zip"))
        if not candidats:
            sys.exit("Aucun entraînement terminé trouvé dans results/. Lance d'abord "
                     "scripts/entrainer_atteindre_cube.py")
        dossier = candidats[-1].parent
    for nom, _, _ in ETAPES:
        if not (dossier / f"{nom}.zip").exists():
            sys.exit(f"Fichier manquant : {dossier / (nom + '.zip')}")
    print(f"Entraînement utilisé : {dossier}")

    banc = Banc(dossier)
    horodatage = datetime.now().strftime("%Y%m%d_%H%M%S")
    video = None
    if not args.sans_video:
        chemin_video = RACINE / "results" / f"tableau_de_bord_{horodatage}.mp4"
        video = cv2.VideoWriter(str(chemin_video), cv2.VideoWriter_fourcc(*"mp4v"), FPS,
                                (px(LARGEUR), px(HAUTEUR)))
        if not video.isOpened():
            print("Attention : impossible de créer la vidéo, on continue sans.")
            video = None
        else:
            print(f"Vidéo enregistrée dans : {chemin_video}")
    dernier = {"t": time.time()}
    etat = {"pause": False, "ralenti": False, "plein": False}
    NOM_FENETRE = "Tableau de bord - apprentissage du robot"
    if not args.sans_fenetre:
        cv2.namedWindow(NOM_FENETRE, cv2.WINDOW_NORMAL | cv2.WINDOW_KEEPRATIO)
        cv2.resizeWindow(NOM_FENETRE, 1280, 720)
        print("Touches : espace = pause | n = image suivante | l = ralenti | "
              "f = plein ecran | s = capture | q = quitter")

    def sortie(toile_pil):
        bgr = cv2.cvtColor(np.array(toile_pil), cv2.COLOR_RGB2BGR)
        if video is not None:
            video.write(bgr)
        if not args.sans_fenetre:
            affiche = bgr
            try:                    # adapte l'image a la taille reelle de la fenetre (rendu lisse)
                _, _, fw, fh = cv2.getWindowImageRect(NOM_FENETRE)
                if fw > 50 and fh > 50:
                    ech = min(fw / bgr.shape[1], fh / bgr.shape[0])
                    if abs(ech - 1.0) > 0.02:
                        affiche = cv2.resize(bgr, None, fx=ech, fy=ech,
                                             interpolation=cv2.INTER_CUBIC if ech > 1 else cv2.INTER_AREA)
            except cv2.error:
                pass
            cv2.imshow(NOM_FENETRE, affiche)
            une_image = False
            while True:
                touche = cv2.waitKey(30 if etat["pause"] else 1) & 0xFF
                if cv2.getWindowProperty(NOM_FENETRE, cv2.WND_PROP_VISIBLE) < 1:
                    return False                      # fenetre fermee avec la croix
                if touche == ord("q"):
                    return False
                if touche == ord("s"):
                    nom = RACINE / "results" / f"capture_bord_{datetime.now():%Y%m%d_%H%M%S}.png"
                    cv2.imwrite(str(nom), bgr)
                    print(f"Capture enregistrée : {nom}")
                elif touche == ord(" "):
                    etat["pause"] = not etat["pause"]
                elif touche == ord("n"):
                    une_image = True
                elif touche == ord("l"):
                    etat["ralenti"] = not etat["ralenti"]
                elif touche == ord("f"):
                    etat["plein"] = not etat["plein"]
                    cv2.setWindowProperty(NOM_FENETRE, cv2.WND_PROP_FULLSCREEN,
                                          cv2.WINDOW_FULLSCREEN if etat["plein"] else cv2.WINDOW_NORMAL)
                if not etat["pause"] or une_image:
                    break
        if not args.rapide:
            reste = (2.0 if etat["ralenti"] else 1.0) / FPS - (time.time() - dernier["t"])
            if reste > 0:
                time.sleep(reste)
        dernier["t"] = time.time()
        return True

    print(f"Mesure de chaque version de l'IA sur {len(GRAINES_MESURE)} cibles nouvelles "
          "(quelques secondes)...")
    stats = []
    for nom, titre, _ in ETAPES:
        m_ = PPO.load(str(dossier / nom), device="cpu")
        pas_ = int(nom.split("_")[1]) if nom[-5:].isdigit() else -1
        stats.append(mesurer_etape(banc.env, m_, pas_ == 0, GRAINES_MESURE))
        print(f"  {titre:<26}", {k: round(v, 2) for k, v in stats[-1].items()})

    resultats = []
    arret = False
    for i, (nom, titre, couleur) in enumerate(ETAPES):
        ecran = ecran_progres(stats[i - 1] if i > 0 else None, stats[i],
                              ETAPES[i - 1][1] if i > 0 else None, titre, couleur,
                              len(GRAINES_MESURE))
        for _ in range(DUREE_ECRAN_PROGRES):
            if not sortie(ecran):
                arret = True
                break
        if arret:
            break
        modele = PPO.load(str(dossier / nom), device="cpu")
        pas_etape = int(nom.split("_")[1]) if nom[-5:].isdigit() else None
        if pas_etape is None:                       # modele_final : dernier pas du journal
            pas_etape = int(banc.journal[0][-1])
        res = []
        for g in GRAINES_CIBLES:
            r = jouer_episode(banc, modele, g, titre, couleur, pas_etape, sortie)
            if r is None:
                arret = True
                break
            res.append(r)
        if arret:
            break
        resultats.append(res)
        print(f"{titre}: {sum(r['succes'] for r in res)}/{len(res)} cibles atteintes, "
              f"durées {[r['decisions'] for r in res]}")
    if not arret:
        bilan = ecran_bilan(resultats)
        for _ in range(FPS * 6):
            if not sortie(bilan):
                break
    if video is not None:
        video.release()
    if not args.sans_fenetre:
        cv2.destroyAllWindows()
    print("Terminé.")


if __name__ == "__main__":
    main()