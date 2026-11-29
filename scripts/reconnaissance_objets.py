
import cv2
import numpy as np
from pathlib import Path
from datetime import datetime

# Rechercher la derniere image capturee par le robot
dossier = Path("results")
images = list(dossier.glob("vision_robot_*.png"))

if not images:
    raise FileNotFoundError(
        "Aucune image de la camera du robot trouvee."
    )

image_path = max(images, key=lambda f: f.stat().st_mtime)

print("Image utilisee :", image_path.name)

# Charger l'image
image = cv2.imread(str(image_path))

if image is None:
    raise RuntimeError("Impossible de lire l'image.")

# Convertir l'image en espace de couleurs HSV
hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

# Detecter les deux nuances du rouge
rouge_bas1 = np.array([0, 100, 80])
rouge_haut1 = np.array([10, 255, 255])

rouge_bas2 = np.array([170, 100, 80])
rouge_haut2 = np.array([180, 255, 255])

masque1 = cv2.inRange(hsv, rouge_bas1, rouge_haut1)
masque2 = cv2.inRange(hsv, rouge_bas2, rouge_haut2)

masque = cv2.bitwise_or(masque1, masque2)

# Chercher les contours des zones rouges
contours, _ = cv2.findContours(
    masque,
    cv2.RETR_EXTERNAL,
    cv2.CHAIN_APPROX_SIMPLE
)

nombre = 0

for contour in contours:
    aire = cv2.contourArea(contour)

    if aire > 100:
        x, y, largeur, hauteur = cv2.boundingRect(contour)

        cv2.rectangle(
            image,
            (x, y),
            (x + largeur, y + hauteur),
            (0, 255, 0),
            2
        )

        cv2.putText(
            image,
            "Objet rouge",
            (x, y - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        nombre += 1

print("Nombre d'objets rouges detectes :", nombre)

# Enregistrer le resultat sans ecraser les anciennes images
horodatage = datetime.now().strftime("%Y%m%d_%H%M%S")
sortie = dossier / f"detection_{horodatage}.png"

cv2.imwrite(str(sortie), image)

print("Resultat enregistre :", sortie)
