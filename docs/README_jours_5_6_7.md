# Jours 5, 6 et 7 : cartographie SLAM, localisation AMCL et navigation Nav2

Projet : **Autonomous 3D Industrial Inspection Robot** (ROS 2 Jazzy, Gazebo Harmonic, Nav2).
À ranger dans `~/inspection_ws/docs/`.

---

## 1. Résultats obtenus

- **Jour 5 (Cartographie) :** Carte 2D complète de l'entrepôt (`industrial_map.pgm` et `industrial_map.yaml`) générée avec `slam_toolbox`. Tag Git `v0.3-slam`.
- **Jour 6 (Localisation) :** Rechargement de la carte via `map_server` et localisation du robot avec `amcl` (écart mesuré de **1,7 cm** et **0,04°** par rapport à la vérité terrain Gazebo).
- **Jour 7 (Navigation autonome) :** Déploiement complet de **Nav2** (`nav2_bringup`) et validation des trajets autonomes vers les 3 stations d'inspection + retour au point de départ ($4/4$ réussites `SUCCEEDED`). Tag Git `v0.4-nav`.

---

## 2. Les notions

| Terme | Explication simple |
|---|---|
| **SLAM** | *Simultaneous Localization and Mapping* : construit la carte et situe le robot en même temps |
| **`map_server`** | Node qui charge une carte enregistrée (`.yaml` + `.pgm`) et la publie sur `/map` |
| **AMCL** | *Adaptive Monte Carlo Localization* : situe le robot sur une carte connue grâce à un nuage de particules comparant le LiDAR aux murs |
| **Lifecycle node** | Node ROS 2 piloté par états (`unconfigured`, `inactive`, `active [3]`) |
| **Costmap** | Carte de coût utilisée par Nav2 : distingue l'espace libre, les obstacles et la zone de sécurité autour des murs |
| **Inflation** | Marge de sécurité ajoutée autour des obstacles pour éviter que le robot ne les frôle |
| **Planner / Controller** | Le *planner* trace le chemin global (`/plan`) ; le *controller* calcule les vitesses (`/cmd_vel`) pour le suivre |
| **BT Navigator** | *Behavior Tree Navigator* : orchestre la mission et les manœuvres de secours (rotation, recul) |
| **Quaternion** | Représentation mathématique d'une rotation utilisée par ROS 2 : $(0, 0, \sin(\text{yaw}/2), \cos(\text{yaw}/2))$ |

**Règle fondamentale :** `slam_toolbox` et `amcl` ne doivent **jamais** tourner en même temps, car tous deux publient la transformation `map → odom`.

---

## 3. Les fichiers

```text
src/inspection_robot_description/
  rviz/slam.rviz                  affichage RViz pour SLAM et AMCL
  rviz/nav.rviz                   affichage RViz pour Nav2 (costmaps, chemin global)
src/inspection_robot_navigation/
  config/slam_params.yaml         paramètres de SLAM Toolbox (jour 5)
  config/localization.yaml        paramètres de map_server et AMCL (jour 6)
  config/nav2_params.yaml         paramètres complets de Nav2 adaptés au robot (jour 7)
  launch/slam.launch.py           démarre la cartographie
  launch/localization.launch.py   démarre map_server, AMCL et le lifecycle manager
  launch/navigation.launch.py     démarre toute la pile Nav2
  maps/industrial_map.yaml        métadonnées de la carte (résolution, origine)
  maps/industrial_map.pgm         image en niveaux de gris de la carte
  package.xml, CMakeLists.txt
docs/
  localization.png                capture RViz de la localisation AMCL
  nav_day7.md                     tableau des mesures de navigation du jour 7
  nav_path.png                    capture RViz du chemin global vert
  nav_station.png                 capture Gazebo du robot arrêté devant une station
```

---

## 4. Le code et les configurations expliqués

### 4.1 Chaîne de transformations TF complétée

Depuis le jour 5, l'arbre TF du projet est complet de bout en bout :

```text
map  ──(SLAM ou AMCL)──>  odom  ──(DiffDrive Gazebo)──>  base_link  ──(robot_state_publisher)──>  capteurs
```

- `odom → base_link` est continu mais dérive légèrement avec le patinage des roues.
- `map → odom` corrige cette dérive en recalant le robot sur les murs de la carte.

### 4.2 Localisation AMCL (`localization.yaml` et `localization.launch.py`)

```yaml
amcl:
  ros__parameters:
    use_sim_time: true
    global_frame_id: map
    odom_frame_id: odom
    base_frame_id: base_link
    scan_topic: scan
    laser_max_range: 8.0
    set_initial_pose: true
    initial_pose: {x: 0.0, y: 0.0, z: 0.0, yaw: 0.0}
```

- `set_initial_pose: true` évite d'avoir à placer manuellement le robot dans RViz à chaque démarrage lorsqu'il part de l'origine `(0, 0)`.
- `lifecycle_manager_localization` passe automatiquement `map_server` et `amcl` à l'état `active [3]`.

### 4.3 Paramètres Nav2 adaptés au robot (`nav2_params.yaml`)

À partir du fichier officiel de `nav2_bringup`, quatre paramètres clés ont été adaptés à notre robot :

| Paramètre | Valeur | Rôle |
|---|---|---|
| `robot_base_frame` / `base_frame_id` | `base_link` | Repère principal du châssis (remplace `base_footprint`) |
| `robot_radius` | `0.26` m | Rayon réel d'encombrement du robot |
| `inflation_radius` | `0.45` m | Marge de sécurité autour des murs et des caisses |
| `laser_max_range` | `8.0` m | Portée maximale cohérente avec le LiDAR simulé |

### 4.4 Lancement de la navigation (`navigation.launch.py`)

```python
IncludeLaunchDescription(
    PythonLaunchDescriptionSource(
        os.path.join(bringup, 'launch', 'bringup_launch.py')),
    launch_arguments={
        'map': os.path.join(share, 'maps', 'industrial_map.yaml'),
        'params_file': os.path.join(share, 'config', 'nav2_params.yaml'),
        'use_sim_time': 'true',
        'autostart': 'true',
    }.items(),
)
```

`bringup_launch.py` démarre en une seule commande : `map_server`, `amcl`, `planner_server`, `controller_server`, `behavior_server`, `bt_navigator` et leurs gestionnaires de cycle de vie.

---

## 5. Validation expérimentale et mesures

### 5.1 Précision de la localisation (Jour 6)

Comparaison entre la vérité terrain dans Gazebo (`gz model -m inspection_robot -p`) et l'estimation TF (`tf2_echo map base_link`) après déplacement :

| Grandeur | Gazebo (Réel) | `tf2_echo` (Estimé) | Écart | Critère |
|---|---|---|---|---|
| **x** | $1,5175\text{ m}$ | $1,514\text{ m}$ | $0,35\text{ cm}$ | — |
| **y** | $-1,2327\text{ m}$ | $-1,216\text{ m}$ | $1,70\text{ cm}$ | — |
| **Distance** | — | — | **$1,7\text{ cm}$** | $< 15\text{ cm}$ |
| **Lacet (yaw)** | $-94,02^\circ$ | $-94,07^\circ$ | **$0,04^\circ$** | $< 5^\circ$ |

### 5.2 Navigation vers les trois stations (Jour 7)

Tolérances par défaut de Nav2 : **25 cm** en position et **0,25 rad** ($\approx 14,3^\circ$) en orientation.

| Station | Consigne $(x, y, \text{yaw})$ | Quaternion $(z, w)$ | Statut | Durée (s) | Erreur position | Erreur lacet | Observations |
|---|---|---|---|---|---|---|---|
| **A** | $(2,6\ ;\ -2,5\ ;\ 0^\circ)$ | $(0\ ;\ 1)$ | `SUCCEEDED` | $12,2\text{ s}$ | $7,8\text{ cm}$ | $-7,7^\circ$ | Trajectoire fluide, légère rotation sur place à l'arrivée |
| **B** | $(-2,6\ ;\ 2,5\ ;\ 180^\circ)$ | $(1\ ;\ 0)$ | `SUCCEEDED` | $24,2\text{ s}$ | $12,8\text{ cm}$ | $-6,8^\circ$ | Traversée longue avec contournement propre et demi-tour final |
| **C** | $(0,0\ ;\ 2,6\ ;\ 90^\circ)$ | $(0,7071\ ;\ 0,7071)$ | `SUCCEEDED` | $17,7\text{ s}$ | $18,9\text{ cm}$ | $-3,6^\circ$ | Approche directe avec ajustement final à $90^\circ$ |
| **Return** | $(0,0\ ;\ 0,0\ ;\ 0^\circ)$ | $(0\ ;\ 1)$ | `SUCCEEDED` | $20,9\text{ s}$ | $6,4\text{ cm}$ | $-7,4^\circ$ | Retour fluide vers l'origine, arrêt précis |

- **Taux de réussite :** $4 / 4$ ($100\%$).

---

## 6. Commandes utiles

```bash
# 1. Simulation Gazebo (terminal 1)
source ~/inspection_ws/install/setup.bash
ros2 launch inspection_robot_gazebo sim.launch.py

# 2. Navigation complète Nav2 (terminal 2)
source ~/inspection_ws/install/setup.bash
ros2 launch inspection_robot_navigation navigation.launch.py

# 3. RViz2 configuré pour Nav2 (terminal 3)
source ~/inspection_ws/install/setup.bash
ros2 run rviz2 rviz2 -d ~/inspection_ws/src/inspection_robot_description/rviz/nav.rviz --ros-args -p use_sim_time:=true

# 4. Vérifier que Nav2 et AMCL sont actifs (terminal 4)
ros2 lifecycle get /amcl
ros2 lifecycle get /bt_navigator
ros2 node list | grep -E "slam|amcl|planner|controller|bt_navigator"

# 5. Envoyer un but (exemple : Station A) et mesurer le temps
time ros2 action send_goal /navigate_to_pose nav2_msgs/action/NavigateToPose "{pose: {header: {frame_id: map}, pose: {position: {x: 2.6, y: -2.5, z: 0.0}, orientation: {x: 0.0, y: 0.0, z: 0.0, w: 1.0}}}}"

# 6. Lire la position réelle dans Gazebo
gz model -m inspection_robot -p

# 7. Arrêter proprement Gazebo en fin de session
pkill -f gz
```

---

## 7. Problèmes rencontrés et solutions

| Problème | Cause | Solution |
|---|---|---|
| Fichier URDF écrasé après le jour 5 (`d930883`) | Remplacement complet de `robot.urdf.xacro` faisant perdre `gazebo.xacro` et la roue folle avant | Sauvegarde `.tgz`, mise de côté des fichiers non suivis, puis `git revert d930883` |
| Fichier parasite `*:Zone.Identifier` dans Git | Métadonnées créées automatiquement par Windows lors du glisser-déposer vers WSL | Suppression via `git rm` et ajout de `*Zone.Identifier` dans `.gitignore` |
| SLAM actif au lieu d'AMCL lors du test | Lancement de `slam.launch.py` au lieu de `localization.launch.py` | Vérifier avec `ros2 node list` qu'un seul des deux tourne |
| `Waiting for transform map -> base_link` au démarrage | Normal pendant les 2 premières secondes avant la première publication de carte/AMCL | Attendre l'initialisation complète avant de lancer `tf2_echo` |
| Avertissements `gz_frame_id not defined in SDF` | Balise personnalisée copiée par Gazebo Harmonic | Inoffensif : à ignorer |
| Erreur de position jusqu'à 18,9 cm à la station C | Tolérance par défaut de Nav2 fixée à 25 cm (`xy_goal_tolerance: 0.25`) | Comportement normal ; sera resserré à 8 cm au jour 8 |

**Leçon principale :** ne jamais écraser un fichier central (`robot.urdf.xacro`) sans branche dédiée, et toujours vérifier quel nœud publie `map → odom` avant de mesurer la précision.

---

## 8. Auto-test

1. Pourquoi est-il interdit de lancer `slam_toolbox` et `amcl` en même temps ?
2. Quelle est la différence entre la transformation `odom → base_link` et `map → odom` ?
3. Que signifie l'état `active [3]` retourné par `ros2 lifecycle get /amcl` ?
4. À quoi sert le paramètre `inflation_radius` dans `nav2_params.yaml` ?
5. Quel quaternion correspond à une orientation de $180^\circ$ ($\pi$ rad) autour de l'axe $z$ ?
6. Pourquoi le robot s'arrête-t-il parfois à 15 ou 18 cm du point cible au jour 7 ?

**Réponses :**
1. Parce que les deux publient la transformation `map → odom`, ce qui crée un conflit dans l'arbre TF.
2. `odom → base_link` vient des roues (continu mais dérive) ; `map → odom` recale le robot sur la carte fixe grâce au LiDAR.
3. Le node a terminé sa configuration et son activation : il est prêt à recevoir des données et à fonctionner.
4. Il crée une zone de sécurité autour des obstacles dans les *costmaps* pour que le robot ne les heurte pas.
5. $(x=0,\ y=0,\ z=1,\ w=0)$, car $\sin(\pi/2) = 1$ et $\cos(\pi/2) = 0$.
6. Parce que la tolérance d'arrivée par défaut de Nav2 (`xy_goal_tolerance`) est de $0,25\text{ m}$ ($25\text{ cm}$).

---

## 9. Suite

Jour 8 : resserrer les tolérances d'arrivée de Nav2 ($8\text{ cm}$ et $4,5^\circ$) et tester la robustesse face à un obstacle imprévu et à une destination inaccessible.