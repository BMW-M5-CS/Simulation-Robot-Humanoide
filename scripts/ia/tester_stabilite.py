
from pathlib import Path
import time
import mujoco
import mujoco.viewer


RACINE_PROJET = Path(__file__).resolve().parents[2]

MODELE = (
    RACINE_PROJET
    / "models"
    / "robot"
    / "humanoid_locomotion.xml"
)

DUREE_TEST = 8.0


def obtenir_position_corps(model, data, nom):
    body_id = mujoco.mj_name2id(
        model,
        mujoco.mjtObj.mjOBJ_BODY,
        nom
    )

    if body_id == -1:
        raise ValueError(f"Corps introuvable : {nom}")

    return data.xpos[body_id].copy()


def main():

    print("\n======================================")
    print("TEST PASSIF DE STABILITE")
    print("======================================\n")

    if not MODELE.exists():
        raise FileNotFoundError(
            f"Modele introuvable : {MODELE}"
        )

    model = mujoco.MjModel.from_xml_path(str(MODELE))

    # Desactiver reellement tous les moteurs.
    model.opt.disableflags |= (
        mujoco.mjtDisableBit.mjDSBL_ACTUATION
    )

    data = mujoco.MjData(model)

    mujoco.mj_forward(model, data)

    print("Modele charge.")
    print("Actionneurs desactives.")
    print("Seule la gravite agit sur le robot.")
    print(f"Duree : {DUREE_TEST} secondes\n")

    position_initiale = obtenir_position_corps(
        model, data, "pelvis"
    )

    print(
        "Hauteur initiale du bassin : "
        f"{position_initiale[2]:.3f} m"
    )

    print(
        "Contacts initiaux avec le sol : "
        f"{data.ncon}"
    )

    print("\nOuverture de la simulation 3D...")

    with mujoco.viewer.launch_passive(model, data) as viewer:

        viewer.cam.lookat[:] = [0, 0, 0.9]
        viewer.cam.distance = 3.5
        viewer.cam.azimuth = 90
        viewer.cam.elevation = -10

        while viewer.is_running() and data.time < DUREE_TEST:

            mujoco.mj_step(model, data)
            viewer.sync()

            time.sleep(model.opt.timestep)

    position_finale = obtenir_position_corps(
        model, data, "pelvis"
    )

    pied_gauche = obtenir_position_corps(
        model, data, "left_foot"
    )

    pied_droit = obtenir_position_corps(
        model, data, "right_foot"
    )

    print("\n======================================")
    print("RESULTAT DU TEST PASSIF")
    print("======================================")

    print(f"Temps simule : {data.time:.2f} s")

    print(
        f"Bassin initial : "
        f"{position_initiale[0]:.3f}, "
        f"{position_initiale[1]:.3f}, "
        f"{position_initiale[2]:.3f}"
    )

    print(
        f"Bassin final : "
        f"{position_finale[0]:.3f}, "
        f"{position_finale[1]:.3f}, "
        f"{position_finale[2]:.3f}"
    )

    print(
        f"Pied gauche : "
        f"{pied_gauche[0]:.3f}, "
        f"{pied_gauche[1]:.3f}, "
        f"{pied_gauche[2]:.3f}"
    )

    print(
        f"Pied droit : "
        f"{pied_droit[0]:.3f}, "
        f"{pied_droit[1]:.3f}, "
        f"{pied_droit[2]:.3f}"
    )

    print(f"Contacts finaux : {data.ncon}")

    if position_finale[2] < 0.65:
        print("\nConclusion : le robot est tombe.")
    else:
        print("\nConclusion : le bassin est reste en hauteur.")

    print("\nTest termine.")


if __name__ == "__main__":
    main()
