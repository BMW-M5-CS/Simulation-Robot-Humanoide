# CONTEXTE DE REPRISE — SIMULATION DU ROBOT HUMANOÏDE

**Mise à jour : 30 novembre 2026**  
**Dépôt :** `BMW-M5-CS/Simulation-Robot-Humanoide`  
**Branche :** `main`  
**Commit de remise à plat :** `14846af04f852e8638d7ded3b4a5b49c6bdbb9b4` — « repise en mains du projet ».

Ce document décrit l'état après le nettoyage décidé par l'utilisateur. Il remplace les anciennes descriptions de locomotion qui ne correspondent plus à l'état actuel. Les informations sont distinguées selon leur origine : état du dépôt vérifié, fonctionnement confirmé par l'utilisateur, ou objectif futur.

## 1. État actuel — point de reprise

L'utilisateur confirme explicitement que **tout ce qu'il a conservé fonctionne localement comme avant les travaux de locomotion abandonnés**. Il précise également que les fichiers présents sur GitHub correspondent à ceux de son dossier local. Cette confirmation couvre les fichiers conservés et le fonctionnement antérieur ; elle ne signifie pas que la locomotion est développée ou validée.

Le point de reprise fonctionnel est le système de vision et de suivi du cube :
- le robot possède une caméra virtuelle dans la tête ;
- la caméra observe le cube de test rouge ;
- OpenCV détecte la zone rouge dans l'image ;
- le script de suivi calcule l'erreur horizontale du cube dans l'image ;
- le moteur du cou oriente la tête pour suivre le déplacement du cube.

**Ce suivi tête/cube est à préserver.** Ne pas le réécrire, le remplacer ou modifier son comportement sans raison technique démontrée et sans l'accord de l'utilisateur.

Les travaux de locomotion et de stabilité entrepris après ce jalon ont été abandonnés. Le projet doit reprendre la locomotion sur une base nouvelle, organisée et cohérente, sans réutiliser les anciens scripts, paramètres, résultats ou modèles abandonnés.

## 2. Dépôt et environnement local

- Dépôt privé : `BMW-M5-CS/Simulation-Robot-Humanoide`
- Branche principale : `main`
- Poste : Windows, Visual Studio Code, terminal PowerShell.
- Environnement Python : `.venv`.
- Chemin local : `C:\Users\edraw\OneDrive\Desktop\Projet\Robo Humanoïde\Simulation`.

Versions de bibliothèques rapportées antérieurement (à ne pas considérer comme nouvellement vérifiées) :
- Gymnasium 1.4.0
- MuJoCo 4.0.1
- NumPy 2.5.5
- OpenCV 5.1.0.95
- PyTorch 2.15.0+cpu
- Stable-Baselines3 2.9.2
- YOLO installé, version exacte inconnue ; poids `yolo26n.pt` présent.

La version exacte de Python n'est pas consignée. Ne pas l'inventer. YOLO n'est pas utilisé par le pipeline actuel de suivi du cube, qui repose sur OpenCV/HSV.

## 3. Modèle original à préserver

### `models/robot/humanoid.xml`

C'est le modèle de référence actuellement conservé pour l'affichage, la caméra, la vision et le suivi de tête. Il doit rester séparé de tout futur modèle mobile de locomotion.

Éléments importants relevés dans les scripts :
- caméra : `robot_camera` ;
- géométrie du cube : `objet_test` ;
- articulation du cou : `neck_joint` ;
- moteur du cou : `neck_motor` ;
- bassin fixé dans le modèle de vision (ce modèle n'est pas un modèle de locomotion libre).

Ne pas modifier ce XML pour résoudre un problème futur propre à la locomotion. Toute évolution locomotrice doit être construite dans un fichier XML distinct, créé explicitement à cet effet.

## 4. Scripts conservés et responsabilités

Les fichiers suivants sont présents sur la branche `main` au commit de reprise et l'utilisateur confirme que les fichiers conservés fonctionnent localement :

| Fichier | Responsabilité |
|---|---|
| `scripts/afficher_robot.py` | Afficher le modèle original dans MuJoCo |
| `scripts/verifier_robot.py` | Vérifier le chargement et la structure du modèle original |
| `scripts/vision_robot.py` | Capturer une image depuis `robot_camera` |
| `scripts/reconnaissance_objets.py` | Détecter les zones rouges dans une capture avec OpenCV/HSV |
| `scripts/suivi_objet.py` | Déplacer le cube de test et faire suivre son mouvement par le cou/la tête |
| `scripts/suivi_objet_sauvegarde.py` | Copie de sauvegarde du script de suivi |
| `scripts/controle_robot.py` | Démonstration de commande du modèle original |

### Détails du suivi

Le script `suivi_objet.py` charge `models/robot/humanoid.xml`. Il recherche les objets MuJoCo nommés `objet_test`, `neck_joint` et `neck_motor`, puis utilise la caméra `robot_camera`.

Le cube est déplacé selon une sinusoïde sur l'axe Y (amplitude 0,45 ; vitesse 4,8 dans la version inspectée). L'image est convertie en HSV ; deux plages de rouge sont détectées. Le centre horizontal de la zone détectée sert à calculer une correction d'angle du cou, bornée par les limites du joint et du moteur.

Cette description est tirée du code récupéré sur GitHub. L'utilisateur confirme que le comportement conservé fonctionne localement.

### Distinction importante entre scripts

`vision_robot.py` capture une image.  
`reconnaissance_objets.py` traite une image déjà enregistrée.  
`suivi_objet.py` réalise la boucle de suivi avec le cube mobile et le cou.  
Ne pas confondre ces rôles ni supposer qu'ils utilisent tous le même déroulement d'exécution.

## 5. Nettoyage de la locomotion : ce qui a été retiré

L'utilisateur a décidé d'abandonner les travaux de locomotion effectués après la réussite du suivi tête/cube.

Le commit de remise à plat a notamment supprimé de Git :
- `models/robot/humanoid_locomotion.xml`
- `models/robot/humanoid_locomotion_avant_corrections.xml`
- `models/robot/humanoid_sauvegarde.xml`
- `scripts/ia/inspecter_robot.py`
- `scripts/ia/preparer_modele_locomotion.py`
- `scripts/ia/tester_stabilite.py`

Les fichiers locaux créés mais jamais suivis par Git, notamment certains contrôleurs ou modèles de test, ne sont pas prouvés supprimés par leur absence sur GitHub. Toutefois, l'utilisateur indique que son nettoyage local correspond à l'état qu'il souhaite conserver. Ne pas restaurer ces anciens fichiers depuis l'historique Git.

Le dossier de résultats de diagnostic de stabilité et les fichiers de diagnostic associés font partie des travaux abandonnés. Ne pas les utiliser comme base de la nouvelle locomotion.

**Ne pas reprendre les anciens diagnostics, gains, signes de commande, contrôleurs PD, calibrages ou modèles de locomotion.** Les conclusions tirées de ces essais ne doivent pas être présentées comme validées pour une nouvelle architecture.

## 6. Règles obligatoires pour reconstruire la locomotion

La locomotion sera reconstruite ultérieurement, depuis une base propre, après audit du modèle original et définition explicite de l'architecture.

### Nommage des modèles
Chaque nouveau modèle locomotion reçoit un numéro croissant :
- `humanoid_locomotion_1.xml`
- `humanoid_locomotion_2.xml`
- `humanoid_locomotion_3.xml`
- etc.

Ne jamais écraser une version antérieure. Le numéro le plus élevé désigne la version créée le plus récemment, pas automatiquement la version la plus fiable ou validée.

### Référence XML unique
À chaque étape de développement, désigner explicitement **un seul XML de référence**. Tous les scripts de contrôle, calibrage, simulation et diagnostic de cette étape doivent charger exactement ce même fichier. Aucun script ne doit pointer silencieusement vers une autre version.

Avant chaque test :
1. annoncer le nom complet du XML chargé ;
2. vérifier le chemin réellement utilisé par chaque script impliqué ;
3. vérifier les noms des joints et actionneurs présents dans ce XML ;
4. vérifier que les résultats correspondent bien à cette version.

### Génération et modifications
- Ne pas créer plusieurs modèles concurrents sans nécessité.
- Ne jamais écraser ni supprimer un modèle existant sans accord.
- Auditer les dépendances avant de modifier un script ou un XML.
- Fournir le contenu complet des fichiers Python/XML à remplacer.
- Préserver strictement `humanoid.xml` et le suivi tête/cube.
- Faire des tests ciblés qui répondent à une question technique claire ; éviter les essais répétitifs sans hypothèse vérifiable.

## 7. Objectif global à long terme

À terme, le robot devra pouvoir :
1. percevoir et localiser le cube ;
2. maintenir son équilibre ;
3. marcher et se déplacer vers le cube ;
4. ajuster sa position ;
5. utiliser des bras et des mains articulés pour saisir le cube ;
6. apprendre certaines tâches via Gymnasium et PPO ;
7. afficher les résultats dans un tableau de bord.

Ces éléments sont des objectifs, pas des fonctionnalités actuellement validées. **Ne pas commencer PPO** avant que le modèle physique, l'équilibre et le contrôle classique soient fiables.

## 8. Méthode de collaboration

- Répondre en français, de manière directe, claire et précise.
- Reconnaître les erreurs de l'assistant sans transférer la responsabilité à l'utilisateur.
- Ne pas demander à l'utilisateur de répéter des informations déjà disponibles.
- Avant de demander un fichier, donner son chemin et son nom exacts.
- Ne jamais demander un fichier « au hasard » parmi plusieurs variantes.
- Avant toute modification, lire les fichiers impliqués et vérifier leurs dépendances, chemins, imports et interfaces.
- Lorsqu'un fichier doit être remplacé, fournir son contenu intégral.
- Expliquer précisément les actions à effectuer et ce qu'elles vérifient.
- Ne pas multiplier les tests ou changements de paramètres sans justification.
- Ne jamais prétendre avoir exécuté un script sur le PC de l'utilisateur.
- Préserver le travail fonctionnel ; toute modification du système de suivi nécessite une justification et l'accord de l'utilisateur.
- L'utilisateur réalise habituellement lui-même les commits et push. Ne pas pousser de modifications de code sans autorisation explicite. L'autorisation donnée pour cette séance concerne la documentation uniquement.

## 9. Première procédure pour une nouvelle séance

1. Vérifier la branche `main`, le dernier commit et l'arborescence réelle.
2. Confirmer que le dépôt local est synchronisé si une intervention locale devient nécessaire.
3. Lire ce contexte et le prompt de reprise.
4. Prendre le suivi tête/cube comme point de départ fonctionnel confirmé par l'utilisateur.
5. Ne pas lancer ou restaurer l'ancienne locomotion.
6. Avant de concevoir la nouvelle locomotion, auditer `humanoid.xml` et définir une architecture claire qui n'altère pas le système de vision.
7. Présenter une seule proposition cohérente avant de créer les premiers fichiers.

## 10. État récapitulatif

### Fonctionnel et conservé
- Modèle original `models/robot/humanoid.xml`.
- Affichage et vérification du modèle original.
- Capture caméra `robot_camera`.
- Détection rouge OpenCV/HSV.
- Suivi du cube mobile par la caméra, le cou et la tête, confirmé par l'utilisateur.
- Fichiers locaux conservés identiques à ceux de GitHub selon l'utilisateur.

### Abandonné
- Anciens modèles XML de locomotion et leurs variantes.
- Anciens scripts de préparation, calibrage, contrôle d'équilibre et diagnostics.
- Anciens résultats de tests de stabilité.
- Conclusions et paramètres issus de ces essais abandonnés.

### À développer, sans prétendre que c'est déjà fait
- Nouvelle architecture de locomotion.
- Équilibre debout.
- Marche.
- Approche du cube.
- Bras/mains articulés et préhension.
- Environnement Gymnasium, apprentissage PPO et tableau de bord.

**Point de départ officiel : préserver le suivi du cube par la caméra, le cou et la tête ; reconstruire ensuite la locomotion proprement, avec un modèle de référence unique et des versions numérotées.**
