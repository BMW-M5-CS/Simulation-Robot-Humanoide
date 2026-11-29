
import mujoco
from pathlib import Path
from PIL import Image
from datetime import datetime
import numpy as np

# Charger le modele du robot
model = mujoco.MjModel.from_xml_path(
    "models/robot/humanoid.xml"
)

data = mujoco.MjData(model)

# Actualiser la position des objets
mujoco.mj_forward(model, data)

# Creer le moteur de rendu
renderer = mujoco.Renderer(
    model,
    height=480,
    width=640
)

print("Camera du robot activee...")

# Capturer depuis la camera de la tete
renderer.update_scene(data, camera="robot_camera")
image = renderer.render()

# Verifier la qualite de l'image
print("Dimensions :", image.shape)
print("Maximum :", image.max())
print("Moyenne :", image.mean())

# Creer le dossier des resultats
dossier = Path("results")
dossier.mkdir(exist_ok=True)

# Creer un nom unique pour chaque capture
horodatage = datetime.now().strftime("%Y%m%d_%H%M%S")
chemin = dossier / f"vision_robot_{horodatage}.png"

# Enregistrer l'image
Image.fromarray(image).save(chemin)

renderer.close()

print("Capture enregistree :", chemin.resolve())
