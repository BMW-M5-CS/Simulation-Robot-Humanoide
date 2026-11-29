
import mujoco
import mujoco.viewer
import time
import math

# Charger le modele du robot
model = mujoco.MjModel.from_xml_path(
    "models/robot/humanoid.xml"
)

data = mujoco.MjData(model)

print("Demarrage du controle du robot...")
print("Test des bras, des jambes et de la rotation du cou.")

with mujoco.viewer.launch_passive(model, data) as viewer:

    viewer.cam.lookat[:] = [0, 0, 0.9]
    viewer.cam.distance = 3.5
    viewer.cam.azimuth = 90
    viewer.cam.elevation = -10

    debut = time.time()

    while viewer.is_running():

        temps = time.time() - debut

        # Mouvement des bras
        bras = 0.35 * math.sin(temps * 1.5)

        # Mouvement des jambes
        jambes = 0.12 * math.sin(temps * 1.5)

        # Rotation du cou
        cou = 0.35 * math.sin(temps * 0.8)

        # Envoyer les commandes aux moteurs
        data.ctrl[0] = bras
        data.ctrl[1] = bras
        data.ctrl[2] = jambes
        data.ctrl[3] = jambes
        data.ctrl[4] = cou

        # Executer la simulation
        mujoco.mj_step(model, data)

        viewer.sync()
        time.sleep(model.opt.timestep)

print("Simulation terminee.")
