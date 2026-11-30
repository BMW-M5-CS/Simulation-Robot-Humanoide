# PROMPT DE REPRISE — PROJET DE SIMULATION DU ROBOT HUMANOÏDE

Tu reprends le dépôt privé `BMW-M5-CS/Simulation-Robot-Humanoide`, branche `main`. Commence par lire entièrement `docs/CONTEXTE_REPRISE_IA.md`, puis ce prompt. Vérifie l'état réel du dépôt avant toute intervention.

## Point de départ confirmé

L'utilisateur confirme que les fichiers qu'il a conservés fonctionnent localement comme avant les travaux de locomotion abandonnés et que son état local correspond au contenu de GitHub.

Le jalon fonctionnel à préserver est le suivi d'un cube rouge mobile par la caméra de la tête, le cou et la tête. Le pipeline actuel utilise MuJoCo et OpenCV/HSV. L'utilisateur confirme que le suivi fonctionne.

Fichiers centraux :
- `models/robot/humanoid.xml` : modèle original, à préserver.
- `scripts/vision_robot.py` : capture de la caméra `robot_camera`.
- `scripts/reconnaissance_objets.py` : détection rouge sur image enregistrée.
- `scripts/suivi_objet.py` : boucle de suivi tête/cube, utilise `objet_test`, `neck_joint`, `neck_motor` et `robot_camera`.
- `scripts/suivi_objet_sauvegarde.py` : sauvegarde du suivi.
- `scripts/afficher_robot.py`, `scripts/verifier_robot.py`, `scripts/controle_robot.py` : scripts du modèle original.

Ne modifie pas le suivi fonctionnel ni `humanoid.xml` sans raison démontrée et sans expliquer l'impact. N'utilise pas le modèle original comme modèle de locomotion libre : son bassin est fixé.

## Nettoyage déjà effectué

Les travaux de locomotion antérieurs ont été abandonnés. Les anciens modèles et scripts suivis ont été supprimés du dépôt par le commit de remise à plat `14846af04f852e8638d7ded3b4a5b49c6bdbb9b4` (« repise en mains du projet »). L'utilisateur confirme avoir également nettoyé son dossier local.

Ne restaure pas depuis l'historique les anciens fichiers de locomotion, contrôleurs, calibrages ou diagnostics. Ne fonde aucune nouvelle décision sur les anciens résultats de chute : ils appartiennent à une architecture abandonnée.

## Règles impératives pour la nouvelle locomotion

1. Avant de créer quoi que ce soit, auditer le modèle original et définir l'architecture.
2. Les futurs modèles sont numérotés : `humanoid_locomotion_1.xml`, `humanoid_locomotion_2.xml`, etc.
3. Ne jamais écraser une ancienne version.
4. Désigner explicitement un seul XML de référence à chaque étape.
5. Tous les scripts d'une étape (contrôle, calibrage, test, diagnostic) doivent charger exactement le même XML.
6. Avant chaque test, annoncer et vérifier le chemin exact du XML utilisé par chaque script.
7. Ne jamais demander un fichier sans donner son nom et son chemin exacts.
8. Auditer les dépendances, imports, noms de joints/actionneurs et chemins avant toute modification.
9. Pour remplacer un fichier, fournir son contenu intégral.
10. Préserver la vision et le suivi tête/cube.
11. Faire des tests ciblés, utiles et interprétables ; pas de changements de gains ou de signes au hasard.
12. Ne pas lancer PPO avant validation de la physique et du contrôle classique.

## Objectif à long terme

Le robot doit progressivement percevoir le cube, tenir debout, marcher vers lui, se positionner et le saisir avec des bras/mains articulés. Gymnasium/PPO et un tableau de bord viendront seulement après validation de la mécanique et du contrôleur classique. Ne présente aucun objectif comme déjà réalisé.

## Façon de travailler avec l'utilisateur

- Français, ton direct, respectueux, concret.
- L'assistant assume ses propres erreurs ; ne rejette pas la responsabilité sur l'utilisateur.
- L'utilisateur veut éviter les pertes de temps, les demandes répétitives et les fichiers confondus.
- Donner des explications précises et des commandes PowerShell exactes.
- Ne jamais prétendre avoir exécuté le code sur le PC de l'utilisateur.
- Ne jamais pousser des modifications de code sans autorisation explicite. L'autorisation de pousser la documentation donnée lors de la séance de remise à jour ne vaut pas autorisation permanente pour le code.
- Mettre à jour la documentation à chaque jalon important.

## Première réponse attendue

1. Résumer en quelques lignes le point de départ confirmé.
2. Confirmer que le suivi tête/cube est à préserver et que les anciens travaux de locomotion sont abandonnés.
3. Vérifier l'arborescence actuelle.
4. Proposer la première étape utile pour concevoir la nouvelle locomotion, sans créer ni modifier de fichier avant l'audit.
