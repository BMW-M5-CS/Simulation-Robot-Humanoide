# Simulation d’un robot humanoïde

> Simulation d’un robot humanoïde sous MuJoCo et Python : vision par caméra, suivi d’objet, préparation de la locomotion, équilibre, puis apprentissage par renforcement et préhension.

## Documentation de reprise

Ce dépôt contient désormais un dossier de transmission destiné à permettre à une autre IA ou à un développeur de reprendre le travail sans recommencer le projet :

- **[Contexte technique complet](docs/CONTEXTE_REPRISE_IA.md)** : objectif, environnement, architecture, modèles XML, scripts, décisions, résultats, état réel et prochaines étapes.
- **[Prompt de reprise à copier dans une nouvelle IA](docs/PROMPT_REPRISE_IA.md)** : consignes opérationnelles et techniques détaillées.
- **[Description GitHub proposée](docs/DESCRIPTION_GITHUB.txt)** : texte court à utiliser dans le champ Description du dépôt.
- **[Documentation Word](docs/Documentation_complete_projet_robot_humanoide.docx)** : document de référence mis en page (à ajouter séparément si le dépôt doit aussi contenir la version binaire Word).

## Objectif général

Développer progressivement un robot humanoïde simulé capable de percevoir son environnement, maintenir son équilibre, marcher vers un objet, ajuster sa position et, à terme, saisir cet objet. MuJoCo assure la simulation physique ; Python pilote les scripts, la vision et les contrôleurs. Gymnasium et Stable-Baselines3/PPO sont prévus pour une phase ultérieure d’apprentissage.

## Progression visée

1. Modèle physique cohérent et vérifié.
2. Vision par caméra et suivi d’un cube.
3. Équilibre debout et contrôle classique.
4. Premiers pas et locomotion.
5. Approche et positionnement devant le cube.
6. Développement des articulations de bras, poignets et doigts.
7. Préhension.
8. Environnement Gymnasium et apprentissage PPO.
9. Tableau de bord des résultats d’apprentissage.

## État au 29 novembre 2026

- Le modèle original `models/robot/humanoid.xml` sert à la vision et au suivi de tête.
- Le modèle distinct `models/robot/humanoid_locomotion.xml` a été préparé pour l’équilibre et la locomotion.
- Le suivi de la tête sur le cube mobile fonctionne selon les essais rapportés par l’utilisateur.
- Le modèle locomotion se charge et a été validé structurellement.
- Le test passif montre que le robot tombe sans commande active.
- Le premier contrôleur PD actif (`scripts/ia/controler_equilibre.py`, créé localement après le dernier commit GitHub connu) s’exécute, mais le robot tombe actuellement vers l’arrière. L’équilibre n’est donc **pas validé**.
- PPO n’a pas commencé et ne doit pas être lancé avant la validation de la mécanique et du contrôleur de base.

## Règles essentielles

- Lire le dossier `docs/` avant de poursuivre le projet.
- Auditer les fichiers liés, leurs dépendances, les interfaces XML, les noms des joints/actionneurs et les interactions avant toute modification.
- Fournir à l’utilisateur le fichier complet à remplacer, pas des fragments.
- Préserver le suivi tête/cube qui fonctionne.
- Garder les corrections propres à la locomotion dans le modèle locomotion, sauf preuve contraire.
- Ne pas commander des articulations absentes du modèle.
- Ne pas réutiliser les indices fixes de `data.ctrl` du modèle original dans le modèle locomotion.
- Ne pas confondre test passif et équilibre actif.
- Ne pas lancer PPO avant validation physique.
- L’utilisateur préfère des étapes concrètes, généralement au moins trois actions utiles à la fois, expliquées clairement.
- Être transparent : ne jamais prétendre avoir exécuté le projet sur son ordinateur.
- L’utilisateur avait historiquement géré lui-même les commits et push ; il a maintenant explicitement autorisé l’assistant à effectuer cette mise à jour documentaire dans le dépôt.

## Environnement local

Chemin Windows utilisé :
`C:\Users\edraw\OneDrive\Desktop\Projet\Robo Humanoïde\Simulation`

Travail dans VS Code, terminal PowerShell intégré et environnement virtuel `.venv`.

Pour l’historique détaillé et les consignes complètes, lire [docs/CONTEXTE_REPRISE_IA.md](docs/CONTEXTE_REPRISE_IA.md) avant toute intervention.
