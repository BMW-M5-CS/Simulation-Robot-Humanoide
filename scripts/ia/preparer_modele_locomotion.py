
from pathlib import Path
import shutil
import xml.etree.ElementTree as ET


# ============================================================
# CONSTRUCTION DU MODELE HUMANOIDE POUR LA LOCOMOTION
# Version amelioree : contacts, masses et physique
# ============================================================

RACINE_PROJET = Path(__file__).resolve().parents[2]

FICHIER_SOURCE = RACINE_PROJET / "models" / "robot" / "humanoid.xml"

FICHIER_DESTINATION = (
    RACINE_PROJET / "models" / "robot" / "humanoid_locomotion.xml"
)

FICHIER_SAUVEGARDE = (
    RACINE_PROJET / "models" / "robot"
    / "humanoid_locomotion_avant_corrections.xml"
)


def trouver_body(parent, nom):
    for body in parent.iter("body"):
        if body.get("name") == nom:
            return body
    raise ValueError(f"Body introuvable : {nom}")


def trouver_geom(parent, nom):
    for geom in parent.iter("geom"):
        if geom.get("name") == nom:
            return geom
    raise ValueError(f"Geometrie introuvable : {nom}")


def ajouter_joint(body, nom, axe, limites):
    for joint in body.findall("joint"):
        if joint.get("name") == nom:
            return

    joint = ET.Element(
        "joint",
        {
            "name": nom,
            "type": "hinge",
            "axis": axe,
            "range": limites,
            "limited": "true",
            "damping": "2",
        },
    )

    body.insert(0, joint)
    print(f"Articulation ajoutee : {nom}")


def ajouter_actionneur(actuator, nom, joint):
    for element in actuator:
        if element.get("name") == nom:
            return

    ET.SubElement(
        actuator,
        "position",
        {
            "name": nom,
            "joint": joint,
            "kp": "35",
            "kv": "5",
            "ctrlrange": "-0.7 0.7",
            "forcerange": "-35 35",
        },
    )

    print(f"Actionneur ajoute : {nom}")


def rendre_visuel_seulement(geom):
    """Supprime la masse et les collisions d'une decoration."""
    geom.set("mass", "0")
    geom.set("contype", "0")
    geom.set("conaffinity", "0")


def main():

    print("\n============================================")
    print("PREPARATION DU MODELE HUMANOIDE AMELIORE")
    print("============================================\n")

    if not FICHIER_SOURCE.exists():
        raise FileNotFoundError(FICHIER_SOURCE)

    if FICHIER_DESTINATION.exists():
        if FICHIER_SAUVEGARDE.exists():
            raise FileExistsError(
                "La sauvegarde existe deja. "
                "Conserve-la et renomme-la avant de continuer."
            )

        shutil.copy2(FICHIER_DESTINATION, FICHIER_SAUVEGARDE)
        print("Ancien modele locomotion sauvegarde.")

    arbre = ET.parse(FICHIER_SOURCE)
    racine = arbre.getroot()

    # --------------------------------------------------------
    # 1. Reglages physiques generaux
    # --------------------------------------------------------

    option = racine.find("option")

    option.set("timestep", "0.005")
    option.set("gravity", "0 0 -9.81")
    option.set("integrator", "implicitfast")
    option.set("solver", "Newton")
    option.set("iterations", "100")
    option.set("tolerance", "1e-8")

    print("Parametres physiques ameliores.")

    # --------------------------------------------------------
    # 2. Bassin libre
    # --------------------------------------------------------

    pelvis = trouver_body(racine, "pelvis")

    if pelvis.find("freejoint") is None:
        pelvis.insert(
            0,
            ET.Element("freejoint", {"name": "pelvis_free"})
        )

    print("Bassin mobile configure.")

    # --------------------------------------------------------
    # 3. Articulations des hanches
    # --------------------------------------------------------

    for cote in ("left", "right"):
        thigh = trouver_body(racine, f"{cote}_thigh")

        ajouter_joint(
            thigh,
            f"{cote}_hip_pitch",
            "0 1 0",
            "-45 45",
        )

        ajouter_joint(
            thigh,
            f"{cote}_hip_roll",
            "1 0 0",
            "-25 25",
        )

    # --------------------------------------------------------
    # 4. Articulations des chevilles
    # --------------------------------------------------------

    for cote in ("left", "right"):
        foot = trouver_body(racine, f"{cote}_foot")

        ajouter_joint(
            foot,
            f"{cote}_ankle_pitch",
            "0 1 0",
            "-35 35",
        )

        ajouter_joint(
            foot,
            f"{cote}_ankle_roll",
            "1 0 0",
            "-20 20",
        )

        # Relever le pied de 12 mm pour que la semelle
        # arrive exactement au niveau du sol initialement.
        foot.set("pos", "0.08 0 -0.533")

    # --------------------------------------------------------
    # 5. Corriger les semelles
    # --------------------------------------------------------

    for cote in ("left", "right"):
        sole = trouver_geom(racine, f"{cote}_foot_sole")

        sole.set("mass", "0")
        sole.set("contype", "1")
        sole.set("conaffinity", "1")
        sole.set("friction", "1.2 0.02 0.002")

    print("Semelles : contacts physiques actives.")

    # --------------------------------------------------------
    # 6. Harmoniser les masses des bras
    # --------------------------------------------------------

    right_arm = trouver_geom(racine, "right_upper_arm_geom")
    right_arm.set("mass", "1.5")

    print("Masse des bras harmonisee.")

    # --------------------------------------------------------
    # 7. Elements decoratifs sans masse
    # --------------------------------------------------------

    decorations = [
        "face_plate",
        "left_eye",
        "right_eye",
        "nose",
        "mouth",
        "left_ear",
        "right_ear",
    ]

    for cote in ("left", "right"):
        decorations.extend([
            f"{cote}_index",
            f"{cote}_index_joint",
            f"{cote}_middle",
            f"{cote}_middle_joint",
            f"{cote}_ring",
            f"{cote}_ring_joint",
            f"{cote}_little",
            f"{cote}_little_joint",
            f"{cote}_thumb",
            f"{cote}_thumb_joint_1",
            f"{cote}_thumb_joint_2",
        ])

    for nom in decorations:
        rendre_visuel_seulement(trouver_geom(racine, nom))

    print("Decorations rendues visuelles uniquement.")

    # --------------------------------------------------------
    # 8. Position du cube pour les futurs essais
    # --------------------------------------------------------

    cube = trouver_geom(racine, "objet_test")
    cube.set("pos", "1.5 0 0.15")

    print("Cube replace au niveau du sol.")

    # --------------------------------------------------------
    # 9. Ajouter les moteurs des nouvelles articulations
    # --------------------------------------------------------

    actuator = racine.find("actuator")

    if actuator is None:
        actuator = ET.SubElement(racine, "actuator")

    for cote in ("left", "right"):
        for articulation in ("hip_pitch", "hip_roll",
                             "ankle_pitch", "ankle_roll"):

            joint = f"{cote}_{articulation}"
            moteur = f"{joint}_motor"

            ajouter_actionneur(actuator, moteur, joint)

    # --------------------------------------------------------
    # 10. Enregistrer le nouveau modele
    # --------------------------------------------------------

    ET.indent(arbre, space="    ")

    arbre.write(
        FICHIER_DESTINATION,
        encoding="utf-8",
        xml_declaration=True,
    )

    print("\n============================================")
    print("MODELE AMELIORE CREE AVEC SUCCES")
    print("============================================")

    print(f"\nFichier : {FICHIER_DESTINATION}")
    print(f"Sauvegarde : {FICHIER_SAUVEGARDE}")

    print("\nCorrections appliquees :")
    print("- Bassin libre")
    print("- Hanches et chevilles articulees")
    print("- Semelles avec contacts physiques")
    print("- Position initiale des pieds corrigee")
    print("- Masses des bras harmonisees")
    print("- Decorations sans masse ni collision")
    print("- Cube pose au sol")
    print("- Reglages physiques ameliores")


if __name__ == "__main__":
    main()
