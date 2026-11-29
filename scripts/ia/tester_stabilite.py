
from pathlib import Path
import time
import mujoco
import mujoco.viewer


# ============================================================
# TEST PHYSIQUE DU ROBOT HUMANOIDE
# ============================================================

RACINE_PROJET = Path(__file__).resolve().parents[2]

MODELE = (
    RACINE_PROJET
    / "models"
    / "robot"
    / "humanoid_locomotion.xml"
)

DUREE_TEST = 8.0


def main():

    print("\n======================================")
    print("TEST DE STABILITE DU ROBOT HUMANOIDE")
    print("======================================\n")

    if not MODELE.exists():
        raise FileNotFoundError(
            f"Modele introuvable : {MODELE}"
        )

    # Charger le nouveau modele.
    model = mujoco.MjModel.from_xml_path(str(MODELE))
    data = mujoco.MjData(model)

    # Calculer l'etat initial.
    mujoco.mj_forward(model, data)

    print("Modele charge avec succes.")
    print(f"Duree du test : {DUREE_TEST} secondes")
    print("Aucune commande motrice ne sera appliquee.")
    print("Le robot sera soumis uniquement a la gravite.\n")

    print("Ouverture de la fenetre 3D...")

    with mujoco.viewer.launch_passive(model, data) as viewer:

        viewer.cam.lookat[:] = [0, 0, 0.9]
        viewer.cam.distance = 3.5
        viewer.cam.azimuth = 90
        viewer.cam.elevation = -10

        print("Simulation demarree.")
        print("Observe si le robot reste debout ou tombe.\n")

        while viewer.is_running() and data.time < DUREE_TEST:

            mujoco.mj_step(model, data)

            viewer.sync()

            time.sleep(model.opt.timestep)

    # Recuperer la position finale du bassin.
    position = data.qpos[:3]

    print("\n======================================")
    print("RESULTAT DU TEST")
    print("======================================")

    print(f"Temps simule : {data.time:.2f} secondes")
    print(f"Bassin X : {position[0]:.3f} m")
    print(f"Bassin Y : {position[1]:.3f} m")
    print(f"Bassin Z : {position[2]:.3f} m")

    if position[2] < 0.65:
        print("\nLe robot a perdu sa position debout.")
    else:
        print("\nLe bassin est encore en hauteur.")

    print("\nTest termine.")


if __name__ == "__main__":
    main()
