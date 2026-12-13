"""
reach_cube_env.py  -  Environnement Gymnasium : "tendre la main droite vers le cube".

Modele de reference : models/robot/humanoid_locomotion_1.xml (bassin fixe, appui fixe).
Le robot commande son bras DROIT (3 articulations). Le bras gauche, le cou et les
jambes restent en position fixe. Le cube (geom "objet_test") sert de cible visuelle.

Boucle d'apprentissage :
    observation -> action -> recompense -> mise a jour du reseau (par Stable-Baselines3)

  Observation (12 nombres) :
      3  positions des articulations du bras droit (normalisees entre -1 et 1)
      3  vitesses de ces articulations (reduites)
      3  vecteur main -> cible (metres)
      3  position de la main par rapport a l'epaule (metres)
  Action (3 nombres entre -1 et 1) :
      variation de la consigne de chaque articulation (epaule lift, epaule swing, coude)
  Recompense (a chaque pas) :
      -distance(main, cible)                 : plus on est pres, mieux c'est
      -0.05 * changement d'action            : penalise les mouvements saccades
      +5 si la main atteint la cible (< 5 cm) : l'episode s'arrete (succes)
"""
from pathlib import Path

import gymnasium as gym
import mujoco
import numpy as np
from gymnasium import spaces

RACINE = Path(__file__).resolve().parent.parent
CHEMIN_MODELE = RACINE / "models" / "robot" / "humanoid_locomotion_1.xml"

ARTICULATIONS_BRAS = ["right_shoulder_lift", "right_shoulder_swing", "right_elbow"]
ACTIONNEURS_BRAS = [f"{j}_motor" if j != "right_elbow" else "right_elbow_motor"
                    for j in ARTICULATIONS_BRAS]
POSE_REPOS_DROIT = np.array([-1.0, 0.0, 0.3])    # bras droit le long du corps
POSE_REPOS_GAUCHE = {"left_shoulder_lift_motor": -1.2,
                     "left_shoulder_swing_motor": 0.0,
                     "left_elbow_motor": 0.0}
SEUIL_SUCCES = 0.05          # metres
# Les cibles doivent etre visibles par robot_camera (champ vertical +-37 deg, cou +-45 deg) :
ELEVATION_MIN_DEG = -30.0    # angle vers le bas, vu depuis la camera
AZIMUT_MAX_DEG = 40.0        # angle sur le cote, vu depuis la camera
PAS_ACTION = 0.10            # radians de variation de consigne par decision (action = +-1)
SOUS_PAS = 5                 # pas de simulation par decision (5 x 0.01 s = 0.05 s)
DUREE_MAX = 100              # decisions par episode (5 s)


class ReachCubeEnv(gym.Env):
    metadata = {"render_modes": []}

    def __init__(self, seed=None):
        super().__init__()
        self.model = mujoco.MjModel.from_xml_path(str(CHEMIN_MODELE))
        self.data = mujoco.MjData(self.model)
        m = self.model

        self.id_j = [mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, n) for n in ARTICULATIONS_BRAS]
        self.id_a = [mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_ACTUATOR, n) for n in ACTIONNEURS_BRAS]
        self.id_cube = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, "objet_test")
        self.id_main = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, "right_palm")
        self.id_epaule = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "right_upper_arm")
        manquants = [n for n, i in zip(ARTICULATIONS_BRAS + ACTIONNEURS_BRAS,
                                       self.id_j + self.id_a) if i < 0]
        if manquants or self.id_cube < 0 or self.id_main < 0 or self.id_epaule < 0:
            raise RuntimeError(f"Elements introuvables dans le modele : {manquants}")

        self.adr_q = [m.jnt_qposadr[j] for j in self.id_j]
        self.adr_v = [m.jnt_dofadr[j] for j in self.id_j]
        self.plage = m.actuator_ctrlrange[self.id_a].copy()     # (3, 2)
        self.jrange = m.jnt_range[self.id_j].copy()

        # le cube sert de cible visuelle : petit (8 cm) et sans collision
        m.geom_size[self.id_cube] = [0.04, 0.04, 0.04]
        m.geom_contype[self.id_cube] = 0
        m.geom_conaffinity[self.id_cube] = 0

        self.action_space = spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self.observation_space = spaces.Box(-np.inf, np.inf, shape=(12,), dtype=np.float32)

        self.rng = np.random.default_rng(seed)
        self.cibles = self._calculer_cibles_atteignables()
        self.consigne = POSE_REPOS_DROIT.copy()
        self.action_prec = np.zeros(3)
        self.t = 0
        self.cible = self.cibles[0].copy()

    # ---- outils ---------------------------------------------------------
    def _main(self):
        return self.data.geom_xpos[self.id_main].copy()

    def _epaule(self):
        return self.data.xpos[self.id_epaule].copy()

    def _appliquer_repos_fixe(self):
        for nom, val in POSE_REPOS_GAUCHE.items():
            self.data.ctrl[mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_ACTUATOR, nom)] = val

    def _calculer_cibles_atteignables(self):
        """Cibles = positions que la main peut vraiment atteindre (cinematique directe),
        devant le robot et sans collision du bras avec le corps."""
        d = mujoco.MjData(self.model)
        mujoco.mj_forward(self.model, d)
        id_cam = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_CAMERA, "robot_camera")
        pos_cam = d.cam_xpos[id_cam].copy()
        cibles = []
        for _ in range(15000):
            d.qpos[:] = 0
            for a, (lo, hi) in zip(self.adr_q, self.jrange):
                d.qpos[a] = self.rng.uniform(lo, hi)
            mujoco.mj_forward(self.model, d)
            p = d.geom_xpos[self.id_main]
            if p[0] < 0.25 or p[1] > -0.05 or p[2] < 1.0 or p[2] > 1.75:   # devant, cote droit, hauteur raisonnable
                continue
            if d.ncon > 8:       # 8 contacts permanents existent deja dans le modele
                continue
            v = p - pos_cam      # la cible doit etre dans le champ de vision de la camera
            elevation = np.degrees(np.arctan2(v[2], np.hypot(v[0], v[1])))
            azimut = np.degrees(np.arctan2(v[1], v[0]))
            if elevation < ELEVATION_MIN_DEG or abs(azimut) > AZIMUT_MAX_DEG:
                continue
            cibles.append(p.copy())
        if len(cibles) < 50:
            raise RuntimeError("Trop peu de cibles atteignables trouvees")
        return np.array(cibles)

    def _observation(self):
        q = np.array([self.data.qpos[a] for a in self.adr_q])
        qn = 2 * (q - self.jrange[:, 0]) / (self.jrange[:, 1] - self.jrange[:, 0]) - 1
        qd = np.array([self.data.qvel[a] for a in self.adr_v]) * 0.1
        main = self._main()
        return np.concatenate([qn, qd, self.cible - main, main - self._epaule()]).astype(np.float32)

    # ---- API Gymnasium --------------------------------------------------
    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        if seed is not None:
            self.rng = np.random.default_rng(seed)
        mujoco.mj_resetData(self.model, self.data)
        self.consigne = POSE_REPOS_DROIT.copy()
        self._appliquer_repos_fixe()
        for i, a in enumerate(self.id_a):
            self.data.ctrl[a] = self.consigne[i]
        for _ in range(60):
            mujoco.mj_step(self.model, self.data)
        # nouvelle cible, loin de la main au repos
        for _ in range(100):
            self.cible = self.cibles[self.rng.integers(len(self.cibles))].copy()
            if np.linalg.norm(self.cible - self._main()) > 0.25:
                break
        self.model.geom_pos[self.id_cube] = self.cible       # le cube va a la cible
        mujoco.mj_forward(self.model, self.data)
        self.action_prec = np.zeros(3)
        self.t = 0
        self.dist_prec = float(np.linalg.norm(self.cible - self._main()))
        return self._observation(), {"distance": self.dist_prec}

    def step(self, action):
        action = np.clip(np.asarray(action, dtype=np.float64), -1, 1)
        self.consigne = np.clip(self.consigne + PAS_ACTION * action,
                                self.plage[:, 0], self.plage[:, 1])
        for i, a in enumerate(self.id_a):
            self.data.ctrl[a] = self.consigne[i]
        for _ in range(SOUS_PAS):
            mujoco.mj_step(self.model, self.data)
        self.t += 1

        dist = float(np.linalg.norm(self.cible - self._main()))
        a_change = float(np.linalg.norm(action - self.action_prec))
        succes = dist < SEUIL_SUCCES
        recompense = -dist - 0.05 * a_change + (5.0 if succes else 0.0)
        self.action_prec = action
        terminated = succes
        truncated = self.t >= DUREE_MAX
        info = {"distance": dist, "succes": succes, "saccade": a_change}
        return self._observation(), float(recompense), terminated, truncated, info