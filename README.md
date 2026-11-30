# Simulation d’un robot humanoïde

Projet de robot humanoïde simulé avec Python et MuJoCo. Le point de départ fonctionnel est la vision par caméra et le suivi d'un cube rouge par le cou et la tête.

## État actuel

L'utilisateur confirme que les fichiers conservés fonctionnent localement comme avant les travaux de locomotion abandonnés et que le contenu local correspond à GitHub.

Le système de suivi fonctionnel repose sur :
- `models/robot/humanoid.xml` ;
- la caméra MuJoCo `robot_camera` ;
- le cube de test `objet_test` ;
- l'articulation `neck_joint` et le moteur `neck_motor` ;
- OpenCV/HSV pour détecter le cube rouge ;
- `scripts/suivi_objet.py` pour commander le suivi de la tête.

**Ce système doit être préservé.** Le modèle original ne doit pas être modifié pour résoudre un problème propre à la future locomotion.

## Documentation

- [Contexte technique de reprise](docs/CONTEXTE_REPRISE_IA.md) : état réel, fichiers conservés, nettoyage et règles d'architecture.
- [Prompt de reprise](docs/PROMPT_REPRISE_IA.md) : consignes opérationnelles à lire avant toute nouvelle séance.
- [Description GitHub proposée](docs/DESCRIPTION_GITHUB.txt).

## État de la locomotion

Les anciens travaux de locomotion, leurs modèles XML, contrôleurs et diagnostics ont été abandonnés et retirés lors du commit de remise à plat du 30 novembre 2026. Ils ne doivent pas être restaurés ni utilisés comme base.

La locomotion sera reconstruite ultérieurement sur une base propre :
- modèles numérotés `humanoid_locomotion_1.xml`, `humanoid_locomotion_2.xml`, etc. ;
- un seul modèle XML de référence par étape ;
- tous les scripts de contrôle, calibrage et diagnostic utilisant exactement ce même modèle ;
- vérification explicite des chemins avant chaque test.

## Objectif à long terme

Construire progressivement un robot capable de percevoir le cube, maintenir son équilibre, marcher vers lui, se positionner et le saisir. Les bras/mains articulés, Gymnasium, PPO et le tableau de bord sont des étapes futures, non des fonctionnalités actuellement validées.

Ne pas lancer PPO avant validation du modèle physique et du contrôle classique.

## Environnement

- Windows, VS Code et PowerShell.
- Environnement Python virtuel : `.venv`.
- Racine locale : `C:\Users\edraw\OneDrive\Desktop\Projet\Robo Humanoïde\Simulation`.

Pour reprendre le projet, lire les deux documents de reprise avant toute modification.
