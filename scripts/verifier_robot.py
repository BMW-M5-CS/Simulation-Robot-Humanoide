
import mujoco

MODEL_PATH = "models/robot/humanoid.xml"

try:
    model = mujoco.MjModel.from_xml_path(MODEL_PATH)

    print("Le modèle du robot est valide !")
    print("Corps physiques :", model.nbody)
    print("Articulations :", model.njnt)
    print("Formes physiques :", model.ngeom)
    print("Moteurs installés :", model.nu)

except Exception as erreur:
    print("Erreur lors du chargement :")
    print(erreur)
