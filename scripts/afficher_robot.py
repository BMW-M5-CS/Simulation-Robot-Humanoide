
import mujoco
import mujoco.viewer
import time

# Charger le modèle du robot
model = mujoco.MjModel.from_xml_path(
    "models/robot/humanoid.xml"
)

# Initialiser son état physique
data = mujoco.MjData(model)

print("Affichage du robot humanoïde...")
print("Ferme la fenêtre 3D pour arrêter.")

with mujoco.viewer.launch_passive(model, data) as viewer:

    # Positionner la caméra pour voir le robot entier
    viewer.cam.lookat[:] = [0, 0, 0.9]
    viewer.cam.distance = 3.5
    viewer.cam.azimuth = 90
    viewer.cam.elevation = -10

    while viewer.is_running():

        # Synchroniser l'affichage sans faire tomber le robot
        viewer.sync()
        time.sleep(0.02)

print("Affichage terminé.")
