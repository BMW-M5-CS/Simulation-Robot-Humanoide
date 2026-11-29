
import mujoco
import mujoco.viewer
import cv2
import numpy as np
import time

# =====================================================
# 1. CHARGEMENT DU ROBOT
# =====================================================

model = mujoco.MjModel.from_xml_path(
    "models/robot/humanoid.xml"
)

data = mujoco.MjData(model)

# Identifier le cube
cube_id = mujoco.mj_name2id(
    model,
    mujoco.mjtObj.mjOBJ_GEOM,
    "objet_test"
)

# Identifier le cou
joint_id = mujoco.mj_name2id(
    model,
    mujoco.mjtObj.mjOBJ_JOINT,
    "neck_joint"
)

# Identifier le moteur
motor_id = mujoco.mj_name2id(
    model,
    mujoco.mjtObj.mjOBJ_ACTUATOR,
    "neck_motor"
)

if min(cube_id, joint_id, motor_id) < 0:
    raise ValueError(
        "Cube, articulation ou moteur introuvable."
    )

# Adresse de la position articulaire
qpos_id = model.jnt_qposadr[joint_id]

# Adresse de la vitesse articulaire
dof_id = model.jnt_dofadr[joint_id]

# Vitesse maximale de rotation de la tête
vitesse_tete_max = 0.0

# Force maximale observée sur le moteur du cou
force_moteur_max = 0.0

# Vitesse maximale physique du cube
vitesse_cube_max = 0.0

# Vitesse maximale apparente du cube dans l'image
vitesse_image_max = 0.0

# Limites physiques et limites du moteur
joint_min, joint_max = model.jnt_range[joint_id]

ctrl_min, ctrl_max = model.actuator_ctrlrange[motor_id]

angle_min = max(joint_min, ctrl_min)
angle_max = min(joint_max, ctrl_max)

# Remise du cou à sa position initiale
data.qpos[qpos_id] = 0.0
data.ctrl[motor_id] = 0.0

mujoco.mj_forward(model, data)

# =====================================================
# 2. DEPLACEMENT DU CUBE
# =====================================================

position_initiale = model.geom_pos[cube_id].copy()

amplitude = 0.45
vitesse_cube = 4.8

# =====================================================
# 3. CAMERA
# =====================================================

largeur = 640
hauteur = 480

fovy = 75

# Distance focale horizontale en pixels
focale_x = hauteur / (
    2 * np.tan(np.radians(fovy) / 2)
)

centre_x = largeur / 2

renderer = mujoco.Renderer(
    model,
    height=hauteur,
    width=largeur
)

# =====================================================
# 4. REGLAGES DU SUIVI
# =====================================================

zone_morte = 3

# Paramètres du suivi adaptatif
lissage_min = 0.35
lissage_max = 0.85

vitesse_reference = 300.0

# Mémorisation de la position précédente du cube
position_precedente = None
temps_precedent = None

# Vitesse mesurée du cube dans l'image
vitesse_image = 0.0

angle_cible = 0.0

erreur = 0

# =====================================================
# 5. DETECTION DU ROUGE
# =====================================================

rouge_bas1 = np.array([0, 100, 80])
rouge_haut1 = np.array([10, 255, 255])

rouge_bas2 = np.array([170, 100, 80])
rouge_haut2 = np.array([180, 255, 255])

noyau = np.ones((5, 5), np.uint8)

# =====================================================
# 6. DEMARRAGE
# =====================================================

print("======================================")
print(" ROBOT HUMANOIDE - SUIVI VISUEL")
print("======================================")
print("Camera active.")
print("Recherche et suivi continu du cube.")
print("Appuyez sur Q pour quitter.")

try:

    with mujoco.viewer.launch_passive(
        model, data
    ) as viewer:

        viewer.cam.lookat[:] = [0, 0, 0.9]
        viewer.cam.distance = 3.5
        viewer.cam.azimuth = 90
        viewer.cam.elevation = -10

        while viewer.is_running():

            # -----------------------------------------
            # A. DEPLACEMENT DU CUBE
            # -----------------------------------------

            temps = data.time

            model.geom_pos[cube_id, 1] = (
                position_initiale[1]
                + amplitude * np.sin(
                    vitesse_cube * temps
                )
            )

            # Calcul de la vitesse physique du cube en m/s
            vitesse_cube_ms = abs(
                amplitude
                * vitesse_cube
                * np.cos(vitesse_cube * temps)
            )

            # Mémoriser la vitesse maximale du cube
            vitesse_cube_max = max(
                vitesse_cube_max,
                vitesse_cube_ms
            )

            # Actualiser les positions
            mujoco.mj_forward(model, data)

            # -----------------------------------------
            # B. IMAGE DE LA CAMERA DU ROBOT
            # -----------------------------------------

            renderer.update_scene(
                data,
                camera="robot_camera"
            )

            image = renderer.render()

            # -----------------------------------------
            # C. DETECTION DU CUBE ROUGE
            # -----------------------------------------

            hsv = cv2.cvtColor(
                image,
                cv2.COLOR_RGB2HSV
            )

            masque1 = cv2.inRange(
                hsv,
                rouge_bas1,
                rouge_haut1
            )

            masque2 = cv2.inRange(
                hsv,
                rouge_bas2,
                rouge_haut2
            )

            masque = cv2.bitwise_or(
                masque1,
                masque2
            )

            masque = cv2.morphologyEx(
                masque,
                cv2.MORPH_OPEN,
                noyau
            )

            masque = cv2.morphologyEx(
                masque,
                cv2.MORPH_CLOSE,
                noyau
            )

            contours, _ = cv2.findContours(
                masque,
                cv2.RETR_EXTERNAL,
                cv2.CHAIN_APPROX_SIMPLE
            )

            objet_detecte = False

            # -----------------------------------------
            # D. CALCUL DE L'ORIENTATION
            # -----------------------------------------

            if contours:

                contour = max(
                    contours,
                    key=cv2.contourArea
                )

                aire = cv2.contourArea(contour)

                if aire > 100:

                    x, y, w, h = cv2.boundingRect(
                        contour
                    )

                    cx = x + w / 2
                    cy = y + h / 2

                    # Calcul de la vitesse du cube dans l'image
                    temps_actuel = data.time

                    if position_precedente is not None and temps_precedent is not None:

                        dt = temps_actuel - temps_precedent

                        if dt > 0:

                            vitesse_image = abs(
                                cx - position_precedente
                            ) / dt

                            vitesse_image_max = max(
                                vitesse_image_max,
                                vitesse_image
                            )

                    # Mémoriser la position et le temps actuels
                    position_precedente = cx
                    temps_precedent = temps_actuel

                    # Position actuelle du cou
                    angle_actuel = data.qpos[qpos_id]

                    # Erreur horizontale de l'image
                    erreur = cx - centre_x

                    if abs(erreur) > zone_morte:

                        # Convertir l'erreur en angle réel
                        erreur_angulaire = np.arctan2(
                            erreur,
                            focale_x
                        )

                        # Calculer la nouvelle orientation
                        # sans accumuler les anciennes corrections
                        nouvel_angle = (
                            angle_actuel - erreur_angulaire
                        )

                        nouvel_angle = np.clip(
                            nouvel_angle,
                            angle_min,
                            angle_max
                        )

                        # Transmettre directement la nouvelle position cible
                        # Le moteur gère lui-même la dynamique de rotation
                        angle_cible = nouvel_angle

                    else:

                        # Le cube est au centre :
                        # conserver l'orientation actuelle
                        angle_cible = angle_actuel

                    objet_detecte = True

                    # Dessiner la detection
                    cv2.rectangle(
                        image,
                        (x, y),
                        (x + w, y + h),
                        (0, 255, 0),
                        2
                    )

                    cv2.circle(
                        image,
                        (int(cx), int(cy)),
                        5,
                        (255, 255, 0),
                        -1
                    )

            # -----------------------------------------
            # E. SI LE CUBE EST MOMENTANEMENT PERDU
            # -----------------------------------------

            if not objet_detecte:

                # Ne pas faire tourner la tête au hasard.
                # Conserver la dernière commande.
                erreur = 0

            # -----------------------------------------
            # F. COMMANDER LE MOTEUR
            # -----------------------------------------

            data.ctrl[motor_id] = np.clip(
                angle_cible,
                angle_min,
                angle_max
            )

            # Executer la simulation
            mujoco.mj_step(model, data)

            # -----------------------------------------
            # G. AFFICHAGE
            # -----------------------------------------

            angle_reel = data.qpos[qpos_id]

            # Vitesse réelle de rotation de la tête en degrés/seconde
            vitesse_tete = np.degrees(data.qvel[dof_id])

            # Force actuellement exercée par le moteur du cou
            force_moteur = data.actuator_force[motor_id]

            # Mémoriser la force maximale observée
            force_moteur_max = max(
                force_moteur_max,
                abs(force_moteur)
            )

            # Mémoriser la vitesse maximale atteinte
            vitesse_tete_max = max(
                vitesse_tete_max,
                abs(vitesse_tete)
            )

            # Écart entre la position demandée et la position réelle
            ecart_angle = np.degrees(
                angle_cible - angle_reel
            )

            if objet_detecte:

                statut = "CUBE DETECTE - SUIVI ACTIF"

            else:

                statut = "RECHERCHE DU CUBE"

            cv2.putText(
                image,
                statut,
                (15, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

            cv2.putText(
                image,
                f"Erreur : {erreur:.1f} pixels",
                (15, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 255),
                2
            )

            cv2.putText(
                image,
                f"Angle tete : {np.degrees(angle_reel):.1f} deg",
                (15, 90),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 255),
                2
            )

            cv2.putText(
                image,
                f"Vitesse tete : {vitesse_tete:.1f} deg/s",
                (15, 120),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 255),
                2
            )

            cv2.putText(
                image,
                f"Vitesse max : {vitesse_tete_max:.1f} deg/s",
                (15, 150),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 255),
                2
            )

            cv2.putText(
                image,
                f"Ecart commande : {ecart_angle:.1f} deg",
                (15, 180),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 255),
                2
            )

            # Vitesse physique actuelle du cube
            cv2.putText(
                image,
                f"Vitesse cube : {vitesse_cube_ms:.2f} m/s",
                (15, 210),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 255),
                2
            )

            # Vitesse apparente du cube dans l'image
            cv2.putText(
                image,
                f"Vitesse image : {vitesse_image:.1f} px/s",
                (15, 240),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 255),
                2
            )

            # Vitesse maximale physique du cube
            cv2.putText(
                image,
                f"Vitesse max cube : {vitesse_cube_max:.2f} m/s",
                (15, 270),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 255),
                2
            )

            cv2.putText(
                image,
                f"Force moteur : {force_moteur:.2f} N",
                (15, 300),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 255),
                2
            )

            cv2.putText(
                image,
                f"Force max : {force_moteur_max:.2f} N",
                (15, 330),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 255),
                2
            )

            cv2.line(
                image,
                (int(centre_x), 0),
                (int(centre_x), hauteur),
                (255, 255, 0),
                1
            )

            image_bgr = cv2.cvtColor(
                image,
                cv2.COLOR_RGB2BGR
            )

            cv2.imshow(
                "Camera du robot - Suivi automatique",
                image_bgr
            )


            viewer.sync()

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

            time.sleep(model.opt.timestep)

finally:

    renderer.close()
    cv2.destroyAllWindows()

print("Suivi visuel termine.")
