"""
verifier_locomotion_1.py
Objectif : verifier que models/robot/humanoid_locomotion_1.xml (bras articules)
est correct. Ne modifie aucun fichier.
Lancer depuis la racine du projet :
    .venv\\Scripts\\python.exe scripts\\verifier_locomotion_1.py
"""
import sys
from pathlib import Path

import mujoco
import numpy as np

RACINE = Path(__file__).resolve().parent.parent
CHEMIN = RACINE / "models" / "robot" / "humanoid_locomotion_1.xml"

ok_global = True


def test(nom, condition, detail=""):
    global ok_global
    etat = "OK  " if condition else "ECHEC"
    if not condition:
        ok_global = False
    print(f"[{etat}] {nom} {detail}")


if not CHEMIN.exists():
    sys.exit(f"Fichier introuvable : {CHEMIN}")

try:
    model = mujoco.MjModel.from_xml_path(str(CHEMIN))
except Exception as e:
    sys.exit(f"Erreur MuJoCo en chargeant le XML : {e}")
data = mujoco.MjData(model)

print(f"MuJoCo {mujoco.__version__} | corps={model.nbody} articulations={model.njnt} "
      f"actionneurs={model.nu} masse={model.body_subtreemass[1]:.2f} kg\n")

# 1) Noms indispensables (suivi du cube + bras)
noms_joints = ["neck_joint", "left_knee", "right_knee"]
noms_act = ["neck_motor", "left_knee_motor", "right_knee_motor"]
for cote in ("left", "right"):
    for art in ("shoulder_lift", "shoulder_swing", "elbow"):
        noms_joints.append(f"{cote}_{art}")
        noms_act.append(f"{cote}_{art}_motor")
manquants = []
for n in noms_joints:
    if mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, n) < 0:
        manquants.append(n)
for n in noms_act:
    if mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, n) < 0:
        manquants.append(n)
for typ, n in ((mujoco.mjtObj.mjOBJ_CAMERA, "robot_camera"),
               (mujoco.mjtObj.mjOBJ_GEOM, "objet_test")):
    if mujoco.mj_name2id(model, typ, n) < 0:
        manquants.append(n)
test("Noms attendus presents", not manquants, f"manquants={manquants}")

# 2) Symetrie gauche/droite : meme commande -> mouvement en miroir
def main_pos(cote):
    return data.geom_xpos[mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, f"{cote}_palm")].copy()

for art in ("shoulder_lift", "shoulder_swing", "elbow"):
    data.qpos[:] = 0
    for cote in ("left", "right"):
        jid = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, f"{cote}_{art}")
        data.qpos[model.jnt_qposadr[jid]] = 0.8
    mujoco.mj_forward(model, data)
    g, d = main_pos("left"), main_pos("right")
    test(f"Symetrie {art}", np.allclose(g * [1, -1, 1], d, atol=1e-6),
         f"main G={np.round(g, 3)} D={np.round(d, 3)}")

# 3) Tenue 3 s sans commande (bras en T) : pas de NaN, affaissement raisonnable
mujoco.mj_resetData(model, data)
for _ in range(int(3 / model.opt.timestep)):
    mujoco.mj_step(model, data)
jid = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, "left_shoulder_lift")
aff = np.degrees(data.qpos[model.jnt_qposadr[jid]])
test("Pas de valeur NaN apres 3 s", not np.isnan(data.qpos).any())
test("Affaissement epaule < 10 degres (bras en T, sans commande)", abs(aff) < 10,
     f"mesure={aff:.1f} deg")

# 4) Suivi d'une consigne 'main devant'
consigne = {"shoulder_lift": -0.3, "shoulder_swing": 1.2, "elbow": 1.2}
mujoco.mj_resetData(model, data)
for cote in ("left", "right"):
    for art, val in consigne.items():
        data.ctrl[mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, f"{cote}_{art}_motor")] = val
for _ in range(int(3 / model.opt.timestep)):
    mujoco.mj_step(model, data)
erreur_max = 0.0
for cote in ("left", "right"):
    for art, val in consigne.items():
        jid = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, f"{cote}_{art}")
        erreur_max = max(erreur_max, abs(data.qpos[model.jnt_qposadr[jid]] - val))
test("Suivi de consigne : erreur max < 0.15 rad", erreur_max < 0.15, f"erreur max={erreur_max:.3f} rad")

# 5) Autocollisions des bras sur 2000 postures au hasard (dans les limites)
rng = np.random.default_rng(0)
joints_bras = [j for j in range(model.njnt)
               if any(k in model.joint(j).name for k in ("shoulder", "elbow"))]
paires = {}
for _ in range(2000):
    data.qpos[:] = 0
    for j in joints_bras:
        lo, hi = model.jnt_range[j]
        data.qpos[model.jnt_qposadr[j]] = rng.uniform(lo, hi)
    mujoco.mj_forward(model, data)
    for c in data.contact[:data.ncon]:
        if c.dist > 0:
            continue
        noms = []
        for g in (c.geom1, c.geom2):
            n = model.geom(g).name or "[" + model.body(model.geom_bodyid[g]).name + "]"
            noms.append(n)
        if "ground" in noms:
            continue
        paires[tuple(sorted(noms))] = paires.get(tuple(sorted(noms)), 0) + 1
print(f"\nContacts observes sur 2000 postures : {len(paires)} paires differentes. Les 6 plus frequentes :")
for p, n in sorted(paires.items(), key=lambda x: -x[1])[:6]:
    print(f"   {p[0]} <-> {p[1]} : {n} postures")
test("Plus de contact permanent bras<->torse", ("left_upper_arm_geom", "torso_geom") not in
     [tuple(sorted(p)) for p in paires] and ("right_upper_arm_geom", "torso_geom") not in
     [tuple(sorted(p)) for p in paires])

print("\nRESULTAT GLOBAL :", "TOUT EST OK" if ok_global else "AU MOINS UN ECHEC")