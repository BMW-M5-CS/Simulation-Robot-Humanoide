# CONTEXTE DE REPRISE — SIMULATION DU ROBOT HUMANOÏDE

**Mise à jour : 29 novembre 2026**  
**Dépôt :** `BMW-M5-CS/Simulation-Robot-Humanoide`  
**Branche :** `main`  
**Dernier commit connu avant l’ajout de cette documentation :** `610548768792c4dd99c772194a96e3ab54833266` — « Correction et preparation du modele de locomotion ».

Ce document est la mémoire technique du projet. Il doit être lu avant toute modification. Il distingue les faits confirmés, les résultats rapportés par l’utilisateur, les hypothèses et les objectifs futurs. Ne jamais présenter un objectif comme une fonctionnalité déjà validée.

---

## 1. But du projet

Construire progressivement un robot humanoïde virtuel dans MuJoCo, programmé en Python, capable à terme de :
1. percevoir son environnement avec une caméra placée dans sa tête ;
2. reconnaître/localiser un objet, actuellement un cube rouge de test ;
3. maintenir son équilibre ;
4. se déplacer en direction du cube ;
5. ajuster sa position ;
6. utiliser ses bras et mains pour saisir le cube ;
7. apprendre certaines tâches par essais/erreurs avec un algorithme de renforcement tel que PPO.

Le projet ne consiste pas à lancer immédiatement une IA d’apprentissage. Il faut d’abord une base mécanique correcte, des contacts physiques cohérents et un contrôleur classique fiable.

### Ordre de développement retenu
A. Modèle et simulation physique.  
B. Vision et suivi d’objet.  
C. Stabilité et équilibre debout.  
D. Premiers mouvements et locomotion.  
E. Approche du cube.  
F. Articulations d’épaules, poignets et doigts.  
G. Préhension.  
H. Environnement Gymnasium et PPO.  
I. Tableau de bord des résultats (réussites, distance, récompenses, épisodes, chutes).

---

## 2. Environnement de travail

### Poste et outils
- Windows, Visual Studio Code.
- Terminal PowerShell intégré à VS Code.
- Environnement virtuel Python : `.venv`.
- Simulateur physique : MuJoCo.
- Dépôt privé GitHub : `BMW-M5-CS/Simulation-Robot-Humanoide`.
- Branche principale : `main`.

Chemin local exact :
`C:\Users\edraw\OneDrive\Desktop\Projet\Robo Humanoïde\Simulation`

L’utilisateur travaille depuis la racine de ce dossier. Les commandes doivent être adaptées à PowerShell et à cet environnement.

### Bibliothèques et versions rapportées dans .venv
| Bibliothèque | Version rapportée | Rôle |
|---|---:|---|
| Gymnasium | 1.4.0 | Interface d’environnement RL |
| MuJoCo | 4.0.1 | Simulation physique |
| NumPy | 2.5.5 | Calcul numérique |
| OpenCV | 5.1.0.95 | Vision et traitement d’image |
| PyTorch | 2.15.0+cpu | Base de calcul IA |
| Stable-Baselines3 | 2.9.2 | PPO et autres algorithmes RL |
| YOLO | installé, version exacte inconnue | Détection d’objets possible |

Le fichier de poids `yolo26n.pt` (~5,5 Mo) est présent dans le dépôt. La version exacte de Python n’est pas consignée. Aucun fichier `requirements.txt` n’était confirmé au dernier audit. Ne pas inventer la version de Python ou prétendre que YOLO est déjà intégré au pipeline.

Un test d’import précédent a confirmé que Gymnasium, MuJoCo, PyTorch, OpenCV et Stable-Baselines3 étaient importables, et que PPO était opérationnel au niveau de l’installation. Cela ne signifie pas qu’un environnement RL robotique est déjà développé ou entraîné.

### Commandes usuelles
Depuis la racine, avec `.venv` activé :
```powershell
python scripts/verifier_robot.py
python scripts/afficher_robot.py
python scripts/vision_robot.py
python scripts/reconnaissance_objets.py
python scripts/suivi_objet.py
```
Chaque script ne charge pas nécessairement le même modèle. Vérifier les chemins et les dépendances avant toute modification.

---

## 3. GitHub et gestion des changements

Dépôt privé : https://github.com/BMW-M5-CS/Simulation-Robot-Humanoide  
Branche : `main`.

Historique connu :
- `61c2f08` — Initialisation du projet robot humanoide.
- `84b8ed8` — Preparation du modele pour la locomotion.
- `6105487` — Correction et preparation du modele de locomotion.

Le commit complet connu est `610548768792c4dd99c772194a96e3ab54833266`. À cette date, la copie locale était synchronisée avec `origin/main` et `git status --short` était vide.

L’utilisateur avait demandé que l’assistant ne fasse pas de commit/push et qu’il les réalise lui-même. **Dans la présente séance, l’utilisateur a explicitement autorisé l’assistant à ajouter directement la documentation au dépôt GitHub.** Cette autorisation concerne cette mise à jour documentaire ; pour les modifications ultérieures de code, confirmer la préférence si le contexte n’est pas clair.

Avant une nouvelle séance, vérifier le commit et l’arborescence actuels. Ne pas supposer que les fichiers locaux sont poussés. Ne jamais écraser un fichier existant sans avoir récupéré son contenu et son SHA actuel.

---

## 4. Arborescence connue au dernier audit avant la documentation

```text
Simulation-Robot-Humanoide/
├── .gitignore
├── models/
│   └── robot/
│       ├── humanoid.xml
│       ├── humanoid_locomotion.xml
│       ├── humanoid_locomotion_avant_corrections.xml
│       └── humanoid_sauvegarde.xml
├── results/
│   ├── detection_20261127_074145.png
│   ├── test_camera_tete.png
│   ├── test_vue_generale.png
│   ├── vision_robot_20261127_011537.png
│   ├── vision_robot_20261127_073636.png
│   ├── vision_robot_20261129_141906.png
│   └── vision_robot_20261129_141917.png
├── scripts/
│   ├── afficher_robot.py
│   ├── controle_robot.py
│   ├── reconnaissance_objets.py
│   ├── suivi_objet.py
│   ├── suivi_objet_sauvegarde.py
│   ├── verifier_robot.py
│   ├── vision_robot.py
│   └── ia/
│       ├── inspecter_robot.py
│       ├── preparer_modele_locomotion.py
│       └── tester_stabilite.py
└── yolo26n.pt
```

Au dernier audit, `README.md` et `docs/` n’existaient pas. Le script `scripts/ia/controler_equilibre.py` a été créé localement après le commit `6105487` ; il n’était pas présent dans l’arborescence GitHub observée à ce moment-là. Il faut donc vérifier s’il a été ajouté depuis.

Le dossier `results/` contient des captures et résultats suivis dans Git. Réévaluer plus tard si toutes les images doivent rester versionnées.

---

## 5. Deux modèles XML : distinction à préserver

### 5.1 `models/robot/humanoid.xml` — modèle original
Rôle : modèle de base pour l’affichage, la caméra, la vision, la reconnaissance et le suivi de tête. Il est volontairement distinct du modèle mobile.

Caractéristiques connues :
- MuJoCo XML ; angles déclarés en degrés dans le XML (`compiler angle="degree"`).
- `timestep="0.01"`, gravité `0 0 -9.81`.
- Sol plan.
- Bassin initial à `(0, 0, 1.05)`, fixé au monde (pas de `freejoint`).
- Torse, cou, tête, bras et jambes.
- Joint du cou `neck_joint`, axe `0 0 1`, limites approximatives `-45 45`.
- Actionneur du cou `neck_motor`.
- Caméra `robot_camera` dans la tête.
- Géométrie cube `objet_test`, initialement à `(1, 0, 1.5)` dans le modèle original.
- Genoux et coudes articulés.
- Épaules, poignets et doigts pas encore constitués en chaîne complète d’articulations commandables.
- Semelles du modèle original décoratives/non actives pour le contact physique.

Le bassin étant fixé, ce modèle n’est pas celui à utiliser pour les essais de locomotion libre.

### 5.2 `models/robot/humanoid_locomotion.xml` — modèle dédié à la locomotion
Dérivé du modèle original pour les essais de physique libre, équilibre et locomotion.

Modifications connues :
- ajout du `freejoint` `pelvis_free` ;
- huit articulations : `left_hip_pitch`, `right_hip_pitch`, `left_hip_roll`, `right_hip_roll`, `left_ankle_pitch`, `right_ankle_pitch`, `left_ankle_roll`, `right_ankle_roll` ;
- huit moteurs associés ; 13 actionneurs au total (5 originaux + 8 nouveaux) ;
- 14 articulations au total, 19 DoF (6 du freejoint + 13 articulations à un DoF) ;
- `timestep="0.005"`, intégrateur `implicitfast`, solveur Newton, 100 itérations, tolérance `1e-8` ;
- semelles avec collisions activées, friction `1.2 0.02 0.002`, masse nulle ;
- pieds repositionnés à `0.08 0 -0.533` ;
- masse du bras supérieur droit harmonisée à 1,5 kg ;
- géométries décoratives du visage/doigts rendues visuelles seulement ;
- cube déplacé au sol à `(1.5, 0, 0.15)`.

Validation structurelle antérieure rapportée :
```text
MODELE VALIDE
Corps : 15
Articulations : 14
Actionneurs : 13
DoF : 19
Contacts initiaux : 0
```
Zéro contact au premier instant ne prouve pas un défaut : les semelles sont placées près du plan du sol. Examiner la simulation dynamique et les contacts sur plusieurs pas.

### 5.3 Sauvegardes
- `humanoid_sauvegarde.xml` : copie du modèle original.
- `humanoid_locomotion_avant_corrections.xml` : sauvegarde du modèle locomotion avant les corrections du commit `6105487`.

Ne pas supprimer ces fichiers sans justification.

### 5.4 Générateur de modèle
`scripts/ia/preparer_modele_locomotion.py` construit le modèle locomotion à partir du modèle original : freejoint, joints de hanches/chevilles, moteurs, paramètres physiques, semelles, masses et cube.

**Précaution :** ce script refuse de s’exécuter si le fichier locomotion et sa sauvegarde existent déjà. Ne pas le relancer comme une commande de routine. Examiner le code, le modèle existant et les sauvegardes avant toute tentative.

---

## 6. Scripts et responsabilités

### `scripts/verifier_robot.py`
Charge le modèle original et vérifie qu’il est parseable par MuJoCo. Affiche des comptes structurels. Ne valide ni l’équilibre ni la locomotion.

### `scripts/afficher_robot.py`
Ouvre le viewer MuJoCo avec le modèle original pour contrôler l’apparence.

### `scripts/controle_robot.py`
Contrôleur de démonstration du modèle original. Utilise directement `data.ctrl[0]` à `data.ctrl[4]`. Cet ordre est lié au modèle original. **Ne pas réutiliser ces indices fixes dans le modèle locomotion**, dont l’ordre des 13 actionneurs diffère. Utiliser les noms d’actionneurs et `mj_name2id`.

### `scripts/vision_robot.py`
Charge `humanoid.xml`, utilise la caméra `robot_camera`, rend une image de 640 × 480 et enregistre une capture horodatée dans `results/vision_robot_*.png`.

### `scripts/reconnaissance_objets.py`
Recherche la dernière image `results/vision_robot_*.png`, convertit en HSV, détecte les deux plages de rouge, extrait les contours d’aire supérieure à environ 100 pixels, encadre les zones détectées et sauvegarde une image de détection. Cette méthode repose sur la couleur rouge ; elle n’utilise pas YOLO actuellement.

### `scripts/suivi_objet.py`
Fonctionnalité confirmée par l’utilisateur comme fonctionnelle : le robot suit le cube rouge en orientant la tête.

Dépendances importantes :
- `models/robot/humanoid.xml` ;
- géométrie `objet_test` ;
- joint `neck_joint` ;
- moteur `neck_motor` ;
- caméra `robot_camera` ;
- MuJoCo, NumPy et OpenCV.

Le cube se déplace sur l’axe Y selon une sinusoïde, avec amplitude 0,45 et vitesse 4,8. Le script détecte le rouge via HSV, calcule l’erreur du centre de l’objet dans l’image et commande le cou dans les limites définies.

**Ne pas modifier le suivi tête/cube sans nécessité démontrée.** L’utilisateur a déjà consacré du temps à le rendre fonctionnel.

### `scripts/suivi_objet_sauvegarde.py`
Copie de sauvegarde présente dans le dépôt. Son blob était identique à `suivi_objet.py` lors du dernier audit.

### `scripts/ia/inspecter_robot.py`
Inspecte corps, articulations, actionneurs, limites et adresses qpos/qvel. Utiliser cet outil avant de coder un contrôleur ; l’adapter au modèle locomotion si nécessaire.

### `scripts/ia/tester_stabilite.py`
Charge le modèle locomotion et désactive les actionneurs avec `mjDSBL_ACTUATION`. C’est un test passif sous gravité, pas un test d’équilibre actif.

Résultat passif rapporté :
```text
Durée : 8.0 secondes
Hauteur initiale bassin : 1.050 m
Contacts initiaux : 0
Bassin final : 0.079, 0.030, 0.276
Pied gauche : 0.036, 0.085, 0.072
Pied droit : 0.024, -0.113, 0.083
Contacts finaux : 8
Conclusion : robot tombé.
```
Un autre test s’était arrêté vers 3,77 s avec bassin à 0,356 m et 8 contacts ; l’arrêt pouvait être lié à la fermeture du viewer car le script vérifie `viewer.is_running()`.

---

## 7. Contrôleur d’équilibre actif — état immédiat

### Fichier local
L’utilisateur a créé `scripts/ia/controler_equilibre.py` après le dernier commit GitHub connu. Vérifier son existence et son contenu exact avant de l’utiliser ou le modifier. Ne pas supposer qu’il est déjà poussé.

### Première erreur et correction
Premier lancement :
`ValueError: too many values to unpack (expected 2)`
La fonction `calculer_inclinaison()` renvoyait quatre valeurs, alors que l’appelant n’en récupérait que deux. Une version corrigée a ensuite été fournie et lancée.

### Principe du contrôleur actuel
Première version d’un contrôleur PD :
- mesure Pitch/Roll du torse ;
- utilise les vitesses angulaires ;
- calcule des corrections ;
- commande les huit moteurs de hanches et chevilles ;
- maintient les genoux à une consigne neutre ;
- limite les commandes par les plages des actionneurs ;
- arrête le test si l’inclinaison ou la hauteur du bassin dépasse un seuil de sécurité.

Noms des huit moteurs utilisés :
- `left_hip_pitch_motor`
- `right_hip_pitch_motor`
- `left_hip_roll_motor`
- `right_hip_roll_motor`
- `left_ankle_pitch_motor`
- `right_ankle_pitch_motor`
- `left_ankle_roll_motor`
- `right_ankle_roll_motor`

Les identifiants doivent être résolus par noms, pas par indices arbitraires.

Paramètres initiaux connus dans la version fournie :
```python
GAIN_PITCH = 0.35
GAIN_ROLL = 0.35
AMORTISSEMENT_PITCH = 0.08
AMORTISSEMENT_ROLL = 0.08
SIGNE_PITCH = -1.0
SIGNE_ROLL = -1.0
PART_HANCHE = 0.50
PART_CHEVILLE = 0.50
ANGLE_SECURITE = np.radians(40)
HAUTEUR_MINIMALE = 0.45
```

### Résultats des deux essais actifs rapportés
Essai 1 :
```text
Temps 0.72 s | Pitch -0.00° | Roll 0.00° | Bassin 1.050 m
Temps 1.23 s | Pitch 7.61° | Roll 0.00° | Bassin 1.028 m
Temps 1.73 s | Pitch 13.53° | Roll 0.00° | Bassin 0.958 m
Temps 2.24 s | Pitch 2.60° | Roll 0.00° | Bassin 0.809 m
ARRÊT DE SÉCURITÉ : inclinaison trop importante.
```

Essai 2 :
```text
Temps 1.00 s | Pitch -0.00° | Roll 0.00° | Bassin 1.050 m
Temps 1.50 s | Pitch 7.24° | Roll 0.00° | Bassin 1.030 m
Temps 2.01 s | Pitch 13.43° | Roll 0.00° | Bassin 0.964 m
Temps 2.51 s | Pitch 4.71° | Roll 0.00° | Bassin 0.830 m
ARRÊT DE SÉCURITÉ : inclinaison trop importante.
```

L’utilisateur a observé visuellement que le robot tombe **vers l’arrière**. L’équilibre actif n’est donc pas validé.

### Procédure de diagnostic obligatoire
Ne pas inverser un signe ou changer les gains au hasard. Avant modification :
1. Lire le contrôleur local exact.
2. Relire `humanoid_locomotion.xml` et les définitions des joints/actionneurs.
3. Vérifier la convention des axes et le calcul d’orientation du torse dans MuJoCo.
4. Relier le signe de Pitch et les vitesses angulaires aux axes réels des hanches et chevilles.
5. Vérifier si les consignes de position sont absolues ou des offsets par rapport aux positions initiales.
6. Examiner la répartition des corrections entre hanches et chevilles, les limites et les consignes de genoux.
7. Examiner contacts des pieds, glissement, centre de masse, hauteur et orientation du bassin.
8. Tester un axe à la fois avec de faibles commandes, logs, limites et arrêt de sécurité.
9. Changer un seul facteur à la fois et faire valider les résultats locaux par l’utilisateur.

La chute arrière est un indice, pas une preuve que `SIGNE_PITCH` doit être inversé.

---

## 8. Architecture logicielle visée

Architecture modulaire cible (ne pas créer tous les fichiers futurs sans besoin) :

```text
Simulation-Robot-Humanoide/
├── models/robot/
│   ├── humanoid.xml                  # vision et suivi de tête
│   ├── humanoid_locomotion.xml       # équilibre et locomotion
│   └── sauvegardes XML
├── scripts/
│   ├── vision_robot.py
│   ├── reconnaissance_objets.py
│   ├── suivi_objet.py
│   ├── controle_robot.py
│   └── ia/
│       ├── inspecter_robot.py
│       ├── preparer_modele_locomotion.py
│       ├── tester_stabilite.py
│       ├── controler_equilibre.py
│       ├── environnement_locomotion.py  # futur
│       ├── entrainer_ppo.py              # futur
│       └── evaluer_ppo.py                # futur
├── results/
├── docs/
│   ├── CONTEXTE_REPRISE_IA.md
│   └── PROMPT_REPRISE_IA.md
├── README.md
└── yolo26n.pt
```

Le modèle original reste la base de vision/suivi ; le modèle locomotion porte les modifications physiques mobiles. La couche Gymnasium doit définir les observations, actions et récompenses. PPO doit rester une étape ultérieure.

---

## 9. Points mécaniques et limites connues

- Le bassin locomotion a six DoF via `pelvis_free`.
- Les hanches et chevilles sont articulées.
- Les épaules, poignets et doigts ne constituent pas encore une main articulée complète et commandable.
- Les géométries des doigts sont en partie visuelles.
- Ne pas écrire de commandes pour des articulations inexistantes.
- Les semelles de collision sont activées dans le modèle locomotion.
- Le robot tombe lors du test passif.
- Le premier contrôleur actif échoue également, avec chute arrière observée.
- Il faut valider la stabilité avant de tenter la marche.

---

## 10. Vision et suivi du cube

Éléments confirmés :
- caméra virtuelle `robot_camera` dans la tête ;
- cube de test `objet_test` ;
- rendu 640 × 480 ;
- OpenCV HSV pour la couleur rouge ;
- mouvement sinusoïdal du cube sur Y dans le script de suivi ;
- amplitude 0,45, vitesse 4,8 ;
- commande du cou via `neck_joint` et `neck_motor`.

YOLO est installé et `yolo26n.pt` est présent, mais le système actuel de suivi utilise OpenCV et la couleur rouge. Ne pas prétendre que YOLO fait déjà partie de ce pipeline.

---

## 11. Critères de validation futurs

### Équilibre
Avant la marche :
- tenir debout pendant une durée définie ;
- Pitch/Roll bornés et contrôlés ;
- bassin sans effondrement ;
- contacts pieds-sol cohérents ;
- pas de glissement ou d’oscillations divergentes ;
- comportement reproductible sur plusieurs essais.

Un lancement sans exception Python ne valide pas l’équilibre.

### Locomotion
- transfert de poids contrôlé ;
- lever/reposer un pied ;
- plusieurs pas ;
- maintien de l’équilibre en mouvement ;
- mesures de distance, vitesse et chutes.

### Approche et préhension
- localisation du cube ;
- déplacement jusqu’à une distance cible ;
- positionnement du bras ;
- création des articulations nécessaires ;
- pince/main simple ;
- validation des contacts et de la saisie.

### PPO et tableau de bord
Ne démarrer PPO que si modèle physique, contrôleur classique, environnement Gymnasium, observations, actions bornées et récompenses sont définis. Tableau de bord souhaité : épisodes, récompense moyenne, taux de réussite, distance au cube, chutes, durée d’équilibre et progression.

---

## 12. Consignes de collaboration de l’utilisateur

### Langue et explications
- Répondre en français.
- Langage simple, direct, précis et concret.
- Éviter les digressions et les répétitions qui font perdre du temps.
- Expliquer ce que chaque action fait et pourquoi.
- L’utilisateur préfère généralement au moins trois actions utiles à la fois lorsque cela est pertinent ; ne pas inventer des étapes inutiles.

### Code et audit
- Pour chaque fichier modifié, fournir le fichier complet, prêt à remplacer le contenu existant.
- Ne pas demander d’insérer des fragments dans un fichier.
- Avant toute modification, analyser les fichiers impliqués de près ou de loin : imports, dépendances, chemins, interfaces, XML, noms de corps/joints/actionneurs, indices et interactions.
- Inclure le modèle original `humanoid.xml` dans l’audit du modèle, et expliquer si la correction doit rester dans `humanoid_locomotion.xml`.
- Ne jamais prétendre avoir exécuté le projet sur le PC de l’utilisateur.

### Préserver le travail existant
- Le suivi tête/cube fonctionne : ne pas le modifier sans nécessité démontrée.
- Ne pas fusionner les deux modèles XML.
- Ne pas appliquer une correction locomotion au modèle original sans preuve.
- Ne pas réutiliser les indices `data.ctrl[0..4]` du modèle original dans le modèle locomotion.
- Ne pas relancer aveuglément le générateur XML.
- Ne pas lancer PPO avant validation mécanique et contrôle classique.

### Documents
Style Word souhaité : professionnel, sobre, compact, sans couleurs criardes, sans grands espaces blancs et sans sauts de page inutiles.

### Git
L’utilisateur avait demandé de garder le contrôle des commits/push. Pour la mise à jour documentaire de cette séance, il a explicitement autorisé l’écriture directe dans le dépôt. Ne pas étendre automatiquement cette autorisation à toutes les futures opérations de code sans vérifier.

---

## 13. Procédure de reprise pour une autre IA

1. Lire entièrement ce document.
2. Lire `docs/PROMPT_REPRISE_IA.md`.
3. Vérifier la branche `main`, le dernier commit et l’arborescence GitHub.
4. Demander si le dépôt local est synchronisé et s’il existe des modifications non poussées.
5. Vérifier le contenu local exact de `scripts/ia/controler_equilibre.py`.
6. Auditer le modèle locomotion, le modèle original et tous les scripts associés.
7. Résumer l’état connu en distinguant fait, observation et hypothèse.
8. Continuer par le diagnostic de la chute arrière.
9. Préserver le suivi tête/cube.
10. Actualiser cette documentation après chaque jalon significatif : date, fichiers modifiés, commandes, résultats, erreurs, validation.

Commandes locales utiles :
```powershell
git status --short
git log -1 --oneline
git branch --show-current
```

---

## 14. État récapitulatif

### Fait ou vérifié
- Dépôt GitHub privé créé.
- Modèle humanoïde original présent.
- Caméra virtuelle de tête présente.
- Capture caméra fonctionnelle.
- Détection rouge OpenCV.
- Suivi tête/cube rapporté fonctionnel.
- Modèle locomotion dérivé et préparé.
- Freejoint bassin et huit joints de hanches/chevilles ajoutés.
- Semelles de contact activées pour la locomotion.
- Modèle locomotion chargé et validé structurellement lors d’un test antérieur.
- Bibliothèques principales installées dans `.venv`.
- Commit `6105487` poussé sur `main`.

### En cours
- Contrôleur PD local `scripts/ia/controler_equilibre.py`.
- Erreur de déballage de valeurs corrigée.
- Deux exécutions corrigées rapportées.
- Robot tombe vers l’arrière.
- Calibration des axes, signes, consignes et stratégie de commande à faire.

### Pas encore validé / à faire
- Équilibre actif.
- Marche autonome.
- Approche du cube.
- Environnement Gymnasium dédié à la locomotion.
- Entraînement PPO.
- Tableau de bord RL.
- Bras, poignets et doigts entièrement articulés.
- Préhension effective.

**Priorité immédiate : diagnostiquer proprement la chute arrière sans casser le suivi visuel déjà fonctionnel.**
