
from pathlib import Path
import xml.etree.ElementTree as ET


# ============================================================
# PREPARATION DU MODELE HUMANOIDE POUR LA LOCOMOTION
# ============================================================

RACINE_PROJET = Path(__file__).resolve().parents[2]

FICHIER_SOURCE = (
    RACINE_PROJET / "models" / "robot" / "humanoid.xml"
)

FICHIER_DESTINATION = (
    RACINE_PROJET / "models" / "robot" / "humanoid_locomotion.xml"
)


def trouver_body(parent, nom):
    """Recherche un body MuJoCo par son nom."""
    for body in parent.iter("body"):
        if body.get("name") == nom:
            return body

    raise ValueError(f"Body introuvable : {nom}")


def ajouter_joint(body, nom, axe, limites):
    """Ajoute une articulation si elle n'existe pas déjà."""
    for joint in body.findall("joint"):
        if joint.get("name") == nom:
            print(f"Articulation deja presente : {nom}")
            return

    joint = ET.Element(
        "joint",
        {
            "name": nom,
            "type": "hinge",
            "axis": axe,
            "range": limites,
            "limited": "true",
            "damping": "2"
        }
    )

    # L'articulation doit preceder les geometries du body.
    body.insert(0, joint)
    print(f"Articulation ajoutee : {nom}")


def ajouter_actionneur(actuator, nom, joint, kp, kv,
                       ctrlrange, forcerange):
    """Ajoute un moteur de position."""
    for element in actuator:
        if element.get("name") == nom:
            print(f"Actionneur deja present : {nom}")
            return

    ET.SubElement(
        actuator,
        "position",
        {
            "name": nom,
            "joint": joint,
            "kp": str(kp),
            "kv": str(kv),
            "ctrlrange": ctrlrange,
            "forcerange": forcerange
        }
    )

    print(f"Actionneur ajoute : {nom}")


def main():

    print("\n=== PREPARATION DU MODELE DE LOCOMOTION ===\n")

    if not FICHIER_SOURCE.exists():
        raise FileNotFoundError(
            f"Modele source introuvable : {FICHIER_SOURCE}"
        )

    if FICHIER_DESTINATION.exists():
        raise FileExistsError(
            "Le fichier humanoid_locomotion.xml existe deja. "
            "Renomme-le ou sauvegarde-le avant de recommencer."
        )

    # Charger le modele original.
    arbre = ET.parse(FICHIER_SOURCE)
    racine = arbre.getroot()

    # --------------------------------------------------------
    # 1. Rendre le bassin libre de ses mouvements.
    # --------------------------------------------------------

    pelvis = trouver_body(racine, "pelvis")

    freejoint_existant = pelvis.find("freejoint")

    if freejoint_existant is None:
        freejoint = ET.Element(
            "freejoint",
            {"name": "pelvis_free"}
        )
        pelvis.insert(0, freejoint)
        print("Bassin : articulation libre ajoutee.")
    else:
        print("Bassin : articulation libre deja presente.")

    # --------------------------------------------------------
    # 2. Ajouter les articulations des hanches.
    # --------------------------------------------------------

    left_thigh = trouver_body(racine, "left_thigh")
    right_thigh = trouver_body(racine, "right_thigh")

    ajouter_joint(
        left_thigh,
        "left_hip_pitch",
        "0 1 0",
        "-45 45"
    )

    ajouter_joint(
        left_thigh,
        "left_hip_roll",
        "1 0 0",
        "-25 25"
    )

    ajouter_joint(
        right_thigh,
        "right_hip_pitch",
        "0 1 0",
        "-45 45"
    )

    ajouter_joint(
        right_thigh,
        "right_hip_roll",
        "1 0 0",
        "-25 25"
    )

    # --------------------------------------------------------
    # 3. Ajouter les articulations des chevilles.
    # --------------------------------------------------------

    left_foot = trouver_body(racine, "left_foot")
    right_foot = trouver_body(racine, "right_foot")

    ajouter_joint(
        left_foot,
        "left_ankle_pitch",
        "0 1 0",
        "-35 35"
    )

    ajouter_joint(
        left_foot,
        "left_ankle_roll",
        "1 0 0",
        "-20 20"
    )

    ajouter_joint(
        right_foot,
        "right_ankle_pitch",
        "0 1 0",
        "-35 35"
    )

    ajouter_joint(
        right_foot,
        "right_ankle_roll",
        "1 0 0",
        "-20 20"
    )

    # --------------------------------------------------------
    # 4. Ajouter les moteurs des nouvelles articulations.
    # --------------------------------------------------------

    actuator = racine.find("actuator")

    if actuator is None:
        actuator = ET.SubElement(racine, "actuator")

    moteurs = [
        (
            "left_hip_pitch_motor",
            "left_hip_pitch"
        ),
        (
            "left_hip_roll_motor",
            "left_hip_roll"
        ),
        (
            "right_hip_pitch_motor",
            "right_hip_pitch"
        ),
        (
            "right_hip_roll_motor",
            "right_hip_roll"
        ),
        (
            "left_ankle_pitch_motor",
            "left_ankle_pitch"
        ),
        (
            "left_ankle_roll_motor",
            "left_ankle_roll"
        ),
        (
            "right_ankle_pitch_motor",
            "right_ankle_pitch"
        ),
        (
            "right_ankle_roll_motor",
            "right_ankle_roll"
        )
    ]

    for nom_moteur, nom_joint in moteurs:
        ajouter_actionneur(
            actuator,
            nom_moteur,
            nom_joint,
            kp=35,
            kv=5,
            ctrlrange="-0.7 0.7",
            forcerange="-35 35"
        )

    # --------------------------------------------------------
    # 5. Enregistrer le nouveau modele.
    # --------------------------------------------------------

    ET.indent(arbre, space="    ")

    arbre.write(
        FICHIER_DESTINATION,
        encoding="utf-8",
        xml_declaration=True
    )

    print("\n============================================")
    print("MODELE DE LOCOMOTION CREE AVEC SUCCES")
    print("============================================")
    print(f"\nFichier : {FICHIER_DESTINATION}")

    print("\nModifications effectuees :")
    print("- Bassin mobile avec freejoint")
    print("- Deux articulations par hanche")
    print("- Deux articulations par cheville")
    print("- Huit nouveaux moteurs")
    print("- Ancien modele conserve intact")


if __name__ == "__main__":
    main()
