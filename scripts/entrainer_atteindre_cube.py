"""
entrainer_atteindre_cube.py
Objectif : entrainer l'IA (algorithme PPO, Stable-Baselines3) a tendre la main droite
vers le cube, dans l'environnement environments/reach_cube_env.py.

Ce que le script enregistre (dans results/entrainement_AAAAMMJJ_HHMMSS/) :
  - modele_00000.zip, modele_25000.zip, ... : "photos" du cerveau de l'IA pendant
    l'apprentissage (debut, milieu, fin) -> servira a comparer et a rejouer
  - episodes.csv : une ligne par essai (recompense, reussite, distance finale,
    duree, saccades) -> servira aux courbes du tableau de bord

Lancer depuis la racine du projet :
    .venv\\Scripts\\python.exe scripts\\entrainer_atteindre_cube.py
Option : nombre total de pas, ex. 300000 (par defaut) :
    .venv\\Scripts\\python.exe scripts\\entrainer_atteindre_cube.py 50000
"""
import csv
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

from stable_baselines3 import PPO                                   # noqa: E402
from stable_baselines3.common.callbacks import BaseCallback          # noqa: E402

from environments.reach_cube_env import ReachCubeEnv                 # noqa: E402

TOTAL_PAS = int(sys.argv[1]) if len(sys.argv) > 1 else 300_000
INTERVALLE_CHECKPOINT = 25_000


class Suivi(BaseCallback):
    """Enregistre chaque essai dans episodes.csv et sauvegarde des checkpoints."""

    def __init__(self, dossier):
        super().__init__()
        self.dossier = dossier
        self.fichier = open(dossier / "episodes.csv", "w", newline="", encoding="utf-8")
        self.ecrivain = csv.writer(self.fichier)
        self.ecrivain.writerow(["episode", "pas_total", "recompense", "succes",
                                "distance_finale_m", "duree_decisions", "saccade_moyenne"])
        self.n_episode = 0
        self.recompense = 0.0
        self.saccades = []
        self.duree = 0
        self.prochain_cp = INTERVALLE_CHECKPOINT
        self.t0 = time.time()

    def _on_step(self):
        self.recompense += float(self.locals["rewards"][0])
        info = self.locals["infos"][0]
        self.saccades.append(info["saccade"])
        self.duree += 1
        if self.locals["dones"][0]:
            self.n_episode += 1
            self.ecrivain.writerow([self.n_episode, self.num_timesteps,
                                    round(self.recompense, 3), int(info["succes"]),
                                    round(info["distance"], 4), self.duree,
                                    round(float(np.mean(self.saccades)), 4)])
            if self.n_episode % 50 == 0:
                self.fichier.flush()
                print(f"  pas {self.num_timesteps:>7} | essai {self.n_episode:>5} | "
                      f"{time.time() - self.t0:5.0f} s", flush=True)
            self.recompense, self.saccades, self.duree = 0.0, [], 0
        if self.num_timesteps >= self.prochain_cp:
            self.model.save(self.dossier / f"modele_{self.prochain_cp:05d}")
            print(f"  >> checkpoint sauvegarde : modele_{self.prochain_cp:05d}.zip", flush=True)
            self.prochain_cp += INTERVALLE_CHECKPOINT
        return True

    def _on_training_end(self):
        self.fichier.close()


def main():
    dossier = RACINE / "results" / f"entrainement_{datetime.now():%Y%m%d_%H%M%S}"
    dossier.mkdir(parents=True, exist_ok=True)
    print(f"Dossier de resultats : {dossier}")
    print(f"Entrainement PPO : {TOTAL_PAS} pas (quelques minutes, selon le PC)\n")

    env = ReachCubeEnv(seed=0)
    modele = PPO("MlpPolicy", env, n_steps=1024, batch_size=128, learning_rate=3e-4,
                 gamma=0.98, seed=0, verbose=0, device="cpu")
    modele.save(dossier / "modele_00000")        # le robot avant tout apprentissage
    print("Checkpoint initial sauvegarde : modele_00000.zip (IA non entrainee)")
    modele.learn(TOTAL_PAS, callback=Suivi(dossier))
    modele.save(dossier / "modele_final")
    print("\nTermine. Modele final : modele_final.zip")


if __name__ == "__main__":
    main()