# Jours 3 et 4 : simulation Gazebo et capteurs

## 1. Résultat obtenu

- Un robot différentiel simulé dans une salle de 8 m × 8 m.
- Capteurs : LiDAR 2D, caméra RGB-D, IMU, et odométrie calculée à partir des roues.
- Trois stations d'inspection : A (boîte rouge), B (verte), C (bleue).
- Tag Git `v0.2-gazebo`.

## 2. Les notions

| Terme | Explication simple |
|---|---|
| Gazebo | Simulateur : calcule la physique et les capteurs |
| SDF | Format de description du monde (sol, murs, objets) |
| URDF / Xacro | Description du robot |
| Plugin (system) | Module qui ajoute une fonction à Gazebo |
| `ros_gz_bridge` | Traducteur de messages entre Gazebo et ROS 2 |
| `collision` | Forme utilisée pour les contacts |
| `inertial` | Masse et inertie, nécessaires à la physique |
| `use_sim_time` | Le node utilise l'horloge de la simulation (`/clock`) |
| Odométrie | Déplacement estimé à partir des roues. Elle dérive |

## 3. Les fichiers

```
src/inspection_robot_description/
  urdf/robot.urdf.xacro    forme, masses et joints du robot
  urdf/gazebo.xacro        plugins et capteurs
  rviz/sim.rviz            affichage RViz de la simulation
src/inspection_robot_gazebo/
  worlds/industrial_world.sdf   salle, caisses, stations
  config/bridge.yaml            topics reliés à ROS 2
  config/stations.yaml          positions des stations
  launch/sim.launch.py          démarre toute la simulation
  package.xml, CMakeLists.txt
```

## 4. Le code expliqué

### 4.1 Le robot physique (`robot.urdf.xacro`)

Chaque pièce qui a une masse possède trois blocs : `visual` (ce qu'on voit), `collision` (ce qui touche) et `inertial` (comment elle résiste au mouvement). Des macros calculent l'inertie d'une boîte, d'un cylindre et d'une sphère.

Le robot a deux roues motrices et **deux roues folles** (avant et arrière).

### 4.2 La commande des roues (`gazebo.xacro`)

```xml
<plugin filename="gz-sim-diff-drive-system" name="gz::sim::systems::DiffDrive">
  <left_joint>left_wheel_joint</left_joint>
  <right_joint>right_wheel_joint</right_joint>
  <wheel_separation>${2*wheel_offset_y}</wheel_separation>
  <wheel_radius>${wheel_radius}</wheel_radius>
  ...
```

Le plugin reçoit `/cmd_vel` (vitesse `v` et rotation `ω`), fait tourner les roues et publie `/odom` et la transformation `odom → base_link`.

- `v_gauche = v − ω × L/2`
- `v_droite = v + ω × L/2`, avec `L = 0,30 m`

### 4.3 Les capteurs (`gazebo.xacro`)

```xml
<gazebo reference="laser_frame">
  <sensor name="lidar" type="gpu_lidar">
    <topic>scan</topic>
    <gz_frame_id>laser_frame</gz_frame_id>
    <update_rate>10</update_rate>
```

- `reference` : la pièce qui porte le capteur.
- `topic` : le nom du flux côté Gazebo.
- `gz_frame_id` : le repère écrit dans les messages, utilisé par TF.
- `update_rate` : nombre de mesures par seconde.

| Capteur | Type Gazebo | Réglages |
|---|---|---|
| LiDAR | `gpu_lidar` | 360 points, 10 Hz, 0,12 à 8 m |
| Caméra | `rgbd_camera` | 640 × 480, 15 Hz, champ 60° |
| IMU | `imu` | 100 Hz, avec bruit |

### 4.4 Le pont (`bridge.yaml`)

```yaml
- ros_topic_name: "scan"
  gz_topic_name: "scan"
  ros_type_name: "sensor_msgs/msg/LaserScan"
  gz_type_name: "gz.msgs.LaserScan"
  direction: GZ_TO_ROS
```

Un bloc par topic. `GZ_TO_ROS` : la donnée vient de la simulation. `ROS_TO_GZ` : la commande va vers la simulation (`cmd_vel`).

| Topic ROS 2 | Contenu |
|---|---|
| `/clock` | Temps simulé |
| `/cmd_vel` | Commande de vitesse |
| `/odom`, `/tf`, `/joint_states` | Position du robot et des roues |
| `/scan` | LiDAR |
| `/camera/image_raw` | Image couleur |
| `/camera/depth/image_raw` | Profondeur en mètres (`32FC1`) |
| `/camera/camera_info` | Paramètres de la caméra |
| `/imu` | Accélération et rotation |

### 4.5 Le launch file (`sim.launch.py`)

Il démarre quatre éléments :

1. Gazebo avec le monde (`-r` lance la simulation directement).
2. `robot_state_publisher` : publie la description et les TF du robot.
3. `create` : fait apparaître le robot dans le monde.
4. `parameter_bridge` : relie les topics.

## 5. Les stations (`stations.yaml`)

| Station | x (m) | y (m) | Orientation (rad) |
|---|---|---|---|
| A | 2,6 | −2,5 | 0 |
| B | −2,6 | 2,5 | 3,14159 |
| C | 0,0 | 2,6 | 1,5708 |

## 6. Commandes utiles

```bash
# Construire
cd ~/inspection_ws
colcon build --symlink-install
source install/setup.bash

# Simulation (terminal 1)
ros2 launch inspection_robot_gazebo sim.launch.py

# RViz (terminal 2)
source ~/inspection_ws/install/setup.bash
ros2 run rviz2 rviz2 -d ~/inspection_ws/src/inspection_robot_description/rviz/sim.rviz --ros-args -p use_sim_time:=true

# Pilotage (terminal 3)
source ~/inspection_ws/install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard

# Arrêter le robot
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{}"

# Diagnostic
ros2 topic list
ros2 topic hz /scan
gz topic -l
```

## 7. Problèmes rencontrés et solutions

| Problème | Cause | Solution |
|---|---|---|
| Gazebo plante (`Segmentation fault`) | Plantage dans le pilote NVIDIA sous WSL (cause précise non confirmée) | Contournement : `LIBGL_ALWAYS_SOFTWARE=1` devant le launch |
| `/scan` non publié | La simulation n'était pas lancée | Lancer le launch dans un autre terminal |
| RViz vide | Aucun affichage ajouté | Add : RobotModel, TF, LaserScan |
| Image de profondeur noire | Valeurs correctes, affichage mal réglé | Vérifier les valeurs, puis régler l'échelle dans RViz |
| Robot penché de 14° | Équilibre instable avec une seule roue folle | Ajout d'une roue folle à l'avant |
| `Repository not found` (GitHub) | Adresse ne correspondant à aucun dépôt accessible | Créer le dépôt ou corriger l'adresse |

**Leçon principale :** vérifier chaque capteur avec des mesures. L'inclinaison a été prouvée par l'IMU : `x = −2,44` avant la correction, `x ≈ 0,01` après.

## 8. Auto-test

1. À quoi sert `ros_gz_bridge` ?
2. Quelle différence entre `visual`, `collision` et `inertial` ?
3. Pourquoi faut-il `use_sim_time` ?
4. Comment un robot différentiel tourne-t-il ?
5. Que contient une image de profondeur ?
6. Pourquoi l'odométrie dérive-t-elle ?

**Réponses :** 1. Traduire les messages entre Gazebo et ROS 2. 2. Apparence, contacts, masse et inertie. 3. Pour que tous les nodes aient la même horloge. 4. Par la différence de vitesse entre ses roues. 5. La distance de chaque pixel, en mètres. 6. Les roues peuvent patiner et les petites erreurs s'accumulent.

## 9. Suite

Jour 5 : SLAM Toolbox, pour créer la carte et le repère `map`.
