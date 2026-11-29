
import mujoco

# Charger le modèle du robot
chemin_xml = "models/robot/humanoid.xml"
model = mujoco.MjModel.from_xml_path(chemin_xml)

print("\n========== INFORMATIONS GENERALES ==========")
print("Nombre de corps :", model.nbody)
print("Nombre de joints :", model.njnt)
print("Nombre de moteurs :", model.nu)
print("Nombre de positions articulaires :", model.nq)
print("Nombre de vitesses articulaires :", model.nv)

print("\n========== ARTICULATIONS ==========")

for i in range(model.njnt):
    nom = mujoco.mj_id2name(
        model, mujoco.mjtObj.mjOBJ_JOINT, i
    )
    corps_id = model.jnt_bodyid[i]
    corps = mujoco.mj_id2name(
        model, mujoco.mjtObj.mjOBJ_BODY, corps_id
    )

    print(
        f"Joint {i} : {nom} | "
        f"Corps : {corps} | "
        f"Type : {model.jnt_type[i]} | "
        f"Position : {model.jnt_qposadr[i]} | "
        f"Vitesse : {model.jnt_dofadr[i]}"
    )

print("\n========== MOTEURS / ACTIONNEURS ==========")

for i in range(model.nu):
    nom = mujoco.mj_id2name(
        model, mujoco.mjtObj.mjOBJ_ACTUATOR, i
    )

    joint_id = model.actuator_trnid[i, 0]

    if joint_id >= 0:
        joint = mujoco.mj_id2name(
            model, mujoco.mjtObj.mjOBJ_JOINT, joint_id
        )
    else:
        joint = "Non associe directement"

    print(
        f"Moteur {i} : {nom} | "
        f"Joint commande : {joint} | "
        f"Limites de commande : {model.actuator_ctrlrange[i]}"
    )

print("\n========== CORPS DU ROBOT ==========")

for i in range(model.nbody):
    nom = mujoco.mj_id2name(
        model, mujoco.mjtObj.mjOBJ_BODY, i
    )
    print(f"Corps {i} : {nom}")

print("\n========== DIAGNOSTIC TERMINE ==========")
