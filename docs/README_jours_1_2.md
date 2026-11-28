# README — Jours 1 et 2 : tout ce qu'il faut retenir

Projet : **Autonomous 3D Industrial Inspection Robot** (ROS 2 Jazzy, Gazebo Harmonic, Nav2).
Ce fichier rassemble :
- l'environnement et la routine de travail (jour 1) ;
- le modèle du robot en URDF/Xacro, TF2 et RViz (jour 2) ;
- ce qu'il faut garder de l'entraînement (tutoriel ROS 2, parties 1 à 8) ;
- les erreurs rencontrées, avec leur solution ;
- un auto-test pour vérifier la mémorisation.

À ranger dans `~/inspection_ws/docs/`.

---

## Sommaire

1. Environnement et routine de démarrage
2. Linux : les commandes à connaître
3. Les concepts ROS 2 expliqués simplement
4. La routine de travail (à ne jamais oublier)
5. Anatomie d'un package Python
6. Le code de l'entraînement, ligne par ligne
7. Les fichiers launch
8. Les commandes ROS 2 en ligne de commande
9. Erreurs rencontrées et solutions
10. URDF et Xacro : décrire un robot
11. Le package du projet (code complet)
12. TF2 : les repères du robot
13. RViz : réglages à retenir
14. Git : versionner le projet
15. Gérer le stockage
16. Conventions du projet et plan v1 / v2
17. État d'avancement
18. Auto-test
19. Glossaire

---

## 1. Environnement et routine de démarrage

### 1.1 Votre configuration

| Élément | Valeur |
|---|---|
| Système | Windows avec Ubuntu 24.04 sous **WSL** |
| ROS 2 | **Jazzy Jalisco** (supporté jusqu'en 2029) |
| Simulateur | **Gazebo Harmonic** 8.15.0 (commande `gz sim`) |
| Visualisation | RViz2 |
| Éditeur | VS Code de Windows, connecté à Ubuntu par l'extension **WSL** |
| Carte graphique | NVIDIA RTX 4050 Laptop, accélération active (rendu `D3D12`) |

Règle importante : ne mélangez pas Gazebo moderne (`gz sim`) et Gazebo Classic (`gazebo`). Un code contenant `gazebo_ros` ne fonctionnera pas chez vous.

### 1.2 Routine de démarrage (chaque session)

1. Ouvrir Windows Terminal, onglet **Ubuntu-24.04**.
2. Taper :
   ```bash
   cd ~/inspection_ws
   code .
   ```
3. Vérifier en bas à gauche de VS Code : **WSL: Ubuntu-24.04**.
4. Ouvrir le terminal intégré : **Ctrl + `**.
5. Dans chaque terminal où l'on teste :
   ```bash
   source ~/inspection_ws/install/setup.bash
   ```

Raccourci : VS Code, **File → Open Recent**, choisir `inspection_ws [WSL: Ubuntu-24.04]`.

Remarque : après une mise à jour de VS Code, l'ouverture est plus lente (téléchargement du « VS Code Server » côté Ubuntu). C'est normal.

### 1.3 Vérifications du jour 1

```bash
gz sim --versions                       # attendu : 8.x (Harmonic)
glxinfo -B | grep "OpenGL renderer"     # attendu : D3D12 + nom de la carte
ros2 pkg prefix ros_gz_sim              # attendu : /opt/ros/jazzy
ros2 pkg prefix nav2_bringup
ros2 pkg prefix slam_toolbox
ros2 pkg prefix xacro
ros2 pkg prefix joint_state_publisher_gui
which check_urdf
```
- `llvmpipe` à la place de `D3D12` signifie rendu logiciel : Gazebo serait lent.
- Un `Package not found` se corrige avec `sudo apt install ros-jazzy-<nom-du-paquet>` (les tirets remplacent les underscores).

### 1.4 Règles d'or de l'environnement

- Garder tous les projets dans le dossier personnel Ubuntu (`~`), jamais dans `/mnt/c/...` (trop lent et problèmes de permissions).
- Coller les commandes **une par une**. Deux commandes collées sur la même ligne sont lues comme une seule (erreur vécue avec `git config`).
- Un nouveau terminal ne connaît pas ce qui a été chargé avec `source` dans un autre terminal.

---

## 2. Linux : les commandes à connaître

| Commande | Rôle | Exemple |
|---|---|---|
| `pwd` | Affiche le dossier courant | `pwd` |
| `ls` | Liste le contenu du dossier | `ls ~/inspection_ws` |
| `cd` | Change de dossier | `cd ~/inspection_ws/src` |
| `cd ..` | Remonte d'un niveau | |
| `cd ~` | Va dans le dossier personnel | |
| `mkdir` | Crée un dossier | `mkdir -p ~/inspection_ws/src` |
| `touch` | Crée un fichier vide | `touch launch/pubsub.launch.py` |
| `cat` | Affiche le contenu d'un fichier | `cat setup.cfg` |
| `grep` | Cherche un texte | `ros2 pkg list \| grep py_pkg` |
| `chmod +x` | Rend un fichier exécutable | `chmod +x subscriber.py` |
| `mv` / `cp` | Déplace / copie | `mv frames_*.pdf docs/` |
| `rm -rf` | **Supprime sans corbeille** | `rm -rf build install log` |
| `source` | Charge un environnement dans ce terminal | `source install/setup.bash` |
| `echo` | Affiche un texte | `echo $ROS_DISTRO` |
| `sudo` | Exécute en administrateur | `sudo apt install ...` |

### 2.1 Dossier personnel et racine

| | Racine `/` | Dossier personnel `~` |
|---|---|---|
| Chemin | `/` | `/home/ibrahim` |
| Contenu | Tout le système (`/opt`, `/etc`, `/usr`...) | Vos fichiers et vos projets |
| Modification | Administrateur seulement | Vous |

ROS 2 est installé dans `/opt/ros/jazzy`. Vos projets sont dans `~`. Un terminal s'ouvre toujours dans `~`.

### 2.2 Le fichier `.bashrc`

C'est un script exécuté à chaque ouverture de terminal. La ligne `source /opt/ros/jazzy/setup.bash` y est placée pour charger ROS 2 automatiquement. Ne jamais la supprimer.

### 2.3 Écrire un fichier depuis le terminal (heredoc)

```bash
cat > chemin/fichier.txt << 'EOF'
contenu ligne 1
contenu ligne 2
EOF
```
- `cat > fichier` écrit dans le fichier (et l'écrase s'il existe).
- Tout ce qui est entre `<< 'EOF'` et le `EOF` final est écrit tel quel.
- Avantage : aucun risque d'oublier d'enregistrer. Inconvénient : écrase l'ancien contenu, donc fermer d'abord l'onglet correspondant dans VS Code.

### 2.4 Le tube `|`

`ros2 pkg list | grep py_pkg` envoie le résultat de la première commande à la seconde. Ici, `grep` ne garde que les lignes contenant `py_pkg`.

---

## 3. Les concepts ROS 2 expliqués simplement

| Concept | Analogie | Définition courte |
|---|---|---|
| **Workspace** | Un classeur | Dossier contenant tous vos packages (`src`, `build`, `install`, `log`) |
| **Package** | Un chapitre du classeur | Unité de code avec un nom, des dépendances, des fichiers de configuration |
| **Node** | Un employé spécialisé | Programme qui fait une tâche (lire un capteur, piloter un moteur) |
| **Topic** | Un canal de messagerie | Nom où circulent des messages |
| **Message** | Une lettre | Donnée avec un type (`String`, `LaserScan`...) |
| **Publisher** | L'expéditeur | Node qui envoie sur un topic |
| **Subscriber** | Le destinataire | Node qui reçoit les messages d'un topic |
| **Callback** | Un réflexe | Fonction appelée automatiquement par ROS 2 |
| **Timer** | Un réveil | Appelle une fonction toutes les X secondes |
| **spin** | Rester à l'écoute | Boucle qui garde le node vivant et exécute les callbacks |
| **Exécutable** | Un bouton de lancement | Nom déclaré dans `setup.py` pour lancer un node |
| **Launch file** | Un chef d'orchestre | Fichier qui démarre plusieurs nodes d'un coup |

### 3.1 Schéma publisher / subscriber

```
 first_publisher  ----->  topic /message_center  ----->  my_subscriber
 (envoie "Hello N")       (type String)                  (affiche "Hello N")
```
- Le publisher et le subscriber ne se connaissent pas : seul le **topic** les relie.
- Il peut y avoir plusieurs publishers et plusieurs subscribers sur un même topic. Chaque subscriber reçoit les messages de **tous** les publishers.
- Un subscriber ne reçoit rien tant qu'aucun publisher n'envoie.

### 3.2 Règles de nommage

| Élément | Autorisé | Interdit |
|---|---|---|
| Node | lettres, chiffres, `_` ; ne commence pas par un chiffre | espace, `-`, `@`, `#`, `$`... |
| Topic | idem, plus `/` | idem, et pas de chiffre juste après `/` |

ROS 2 ajoute automatiquement `/` devant un topic : `message_center` devient `/message_center`.

### 3.3 Topic, service, action (à connaître pour Nav2)

| Mécanisme | Usage | Exemple |
|---|---|---|
| Topic | Flux continu à sens unique | `/scan`, `/odom` |
| Service | Question et réponse immédiate | Activer un module |
| Action | Tâche longue avec retour et annulation | Navigation vers un point (Nav2) |

---

## 4. La routine de travail (à ne jamais oublier)

```
Ctrl+S  ->  cd ~/<workspace>  ->  colcon build  ->  source install/setup.bash  ->  ros2 run / ros2 launch
```

| Étape | Pourquoi |
|---|---|
| **Ctrl+S** | `colcon build` copie ce qui est enregistré sur le disque. Un onglet avec un point blanc ● n'est pas enregistré |
| `cd ~/<workspace>` | `colcon build` doit être lancé **à la racine du workspace** |
| `colcon build` | Fabrique les exécutables dans `install/` |
| `source install/setup.bash` | Apprend au terminal où se trouvent vos packages |
| `ros2 run` / `ros2 launch` | Lance le node ou le launch file |

Astuces :
- `colcon build --symlink-install` : les modifications de fichiers existants sont prises en compte sans reconstruire. Un **nouveau** fichier demande toujours un build.
- Après le premier build, les terminaux déjà ouverts doivent refaire `source`.
- Activer **File → Auto Save** dans VS Code.
- Arrêter un node : **Ctrl + C** dans son terminal. Un message `KeyboardInterrupt` ou `process has died, exit code -2` est normal.

---

## 5. Anatomie d'un package Python (`ament_python`)

```
py_pkg/
├── launch/
│   └── pubsub.launch.py
├── py_pkg/                  <- le code Python
│   ├── __init__.py
│   ├── my_first_node.py
│   ├── first_publisher.py
│   └── subscriber.py
├── resource/
├── test/
├── package.xml
├── setup.cfg
└── setup.py
```

| Fichier | Rôle |
|---|---|
| `package.xml` | Nom, version, dépendances (`<depend>rclpy</depend>`, `<depend>example_interfaces</depend>`) |
| `setup.py` | Déclare les exécutables (`console_scripts`) et installe les dossiers (`data_files`) |
| `setup.cfg` | Indique où installer les exécutables. **Ne contient jamais de code Python** |
| `py_pkg/py_pkg/*.py` | Le code des nodes |
| `launch/` | Les fichiers launch |

### 5.1 `setup.cfg` (contenu exact)

```ini
[develop]
script_dir=$base/lib/py_pkg
[install]
install_scripts=$base/lib/py_pkg
```

### 5.2 `setup.py` complet (version qui fonctionne)

```python
import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'py_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='ibrahim',
    maintainer_email='ibrahim@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'my_node = py_pkg.my_first_node:main',
            'first_publisher = py_pkg.first_publisher:main',
            'subscriber_node = py_pkg.subscriber:main',
        ],
    },
)
```

### 5.3 Lire une ligne de `console_scripts`

```
'subscriber_node = py_pkg.subscriber:main'
        ^              ^        ^      ^
  nom de l'exécutable  |        |      fonction à lancer
                       |        fichier (sans .py)
                       dossier Python du package
```
- `ros2 run py_pkg subscriber_node` : on tape le nom du **package**, puis celui de l'**exécutable**. Jamais le nom du node.
- Chaque ligne doit contenir un `=` et se terminer par une virgule.
- Le fichier `setup.py` doit se terminer par la parenthèse `)` qui ferme `setup(`.

### 5.4 Rappel : trois noms à ne pas confondre

| Nom | Exemple | Où il sert |
|---|---|---|
| Package | `py_pkg` | `ros2 run py_pkg ...` |
| Exécutable | `first_publisher` | `ros2 run py_pkg first_publisher` |
| Node | `publisher_1` | `ros2 node list` |

### 5.5 Dépendances

Tout package importé dans le code (`example_interfaces`) doit apparaître dans `package.xml` : `<depend>example_interfaces</depend>`.

---

## 6. Le code de l'entraînement, ligne par ligne

### 6.1 Premier node (partie 2) : un message, puis arrêt

```python
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node


def main():
    rclpy.init()
    node = Node("New_Node")
    node.get_logger().info("I am learning ROS 2.")
    rclpy.shutdown()


if __name__ == "__main__":
    main()
```

| Ligne | Explication |
|---|---|
| `#!/usr/bin/env python3` | « Shebang » : demande au système d'exécuter le fichier avec Python 3. Toujours en première ligne |
| `import rclpy` | Bibliothèque Python de ROS 2 |
| `from rclpy.node import Node` | Importe la classe `Node` |
| `rclpy.init()` | Démarre ROS 2 (« allumer le moteur ») |
| `Node("New_Node")` | Crée le node nommé `New_Node` |
| `get_logger().info(...)` | Affiche un message dans le terminal |
| `rclpy.shutdown()` | Arrête ROS 2 (« éteindre le moteur ») |
| `if __name__ == "__main__"` | Permet de lancer le fichier directement |

Ce node s'arrête tout de suite. Pour le garder vivant, on utilise `spin`.

### 6.2 `spin` et `create_timer` (partie 4)

```python
def main():
    rclpy.init()
    node = Node("New_Node")

    def timer():
        node.get_logger().info("I am learning ROS 2.")

    node.create_timer(1.0, timer)
    rclpy.spin(node)
    rclpy.shutdown()
```

- `create_timer(1.0, timer)` **enregistre** la fonction `timer` pour qu'elle soit appelée toutes les 1,0 seconde. Il ne l'exécute pas lui-même.
- `rclpy.spin(node)` fait tourner la boucle qui exécute ces appels. **Sans `spin`, aucune répétition.**
- `spin` est **bloquant** : le code placé après lui n'est exécuté qu'à l'arrêt du node.

| Position de `spin()` | Résultat |
|---|---|
| Absent | Aucune répétition, le programme se termine |
| Après `create_timer`, avant `shutdown` | Un message par seconde (correct) |
| Juste après `Node(...)` | Rien (le code suivant n'est jamais atteint) |
| Avant la définition de `timer` | Un seul message, pas de timer |

Règle d'ordre : `init` → node → fonction → `create_timer` → `spin` → `shutdown`.

Pour un arrêt sans trace d'erreur :
```python
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        rclpy.shutdown()
```

### 6.3 Publisher sous forme de classe (parties 6 et 7)

```python
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from example_interfaces.msg import String


class Publisher(Node):
    def __init__(self):
        super().__init__("publisher_1")
        self.pub = self.create_publisher(String, "message_center", 10)
        self.timer = self.create_timer(1.0, self.publish_message)
        self.counter = 0

    def publish_message(self):
        msg = String()
        msg.data = f"Hello {self.counter}"
        self.pub.publish(msg)
        self.get_logger().info(f"Published: {msg.data}")
        self.counter += 1


def main():
    rclpy.init()
    node = Publisher()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == "__main__":
    main()
```

Notions de programmation orientée objet utilisées :

| Notion | Explication |
|---|---|
| `class Publisher(Node)` | **Héritage** : `Publisher` reprend tout ce que sait faire `Node`. `Node` est la classe parente, `Publisher` la classe enfant |
| `def __init__(self)` | **Constructeur** : appelé automatiquement à la création de l'objet (`Publisher()`) |
| `self` | L'objet lui-même. Sert à accéder à ses attributs (`self.pub`, `self.counter`) |
| `super().__init__("publisher_1")` | Appelle le constructeur de `Node` pour créer le node et lui donner son nom (entre guillemets) |
| `self.pub = ...` | Garde une **référence** au publisher. Sans référence, l'objet risque d'être supprimé |
| `def publish_message(self)` | Méthode appelée par le timer (c'est le **callback**) |

`create_publisher(String, "message_center", 10)` :

| Argument | Sens |
|---|---|
| `String` | Type du message |
| `"message_center"` | Nom du topic |
| `10` | Taille de la file (QoS) : nombre de messages gardés si l'envoi est retardé |

### 6.4 Les messages sont des classes

```bash
ros2 interface show example_interfaces/msg/String
```
Affiche `string data`. À la compilation, ROS 2 transforme ce fichier `.msg` en classe Python `String` dont `data` est un attribut de type texte. Donc `msg = String()` crée un objet, et `msg.data = "..."` remplit son champ.

### 6.5 Subscriber (partie 8)

```python
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from example_interfaces.msg import String


class Subscriber(Node):
    def __init__(self):
        super().__init__("my_subscriber")
        self.subscriber = self.create_subscription(
            String, "message_center", self.subscriber_callback, 10)

    def subscriber_callback(self, msg: String):
        self.get_logger().info(msg.data)


def main():
    rclpy.init()
    node = Subscriber()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == "__main__":
    main()
```

`create_subscription(String, "message_center", self.subscriber_callback, 10)` :

| # | Argument | Sens |
|---|---|---|
| 1 | `String` | Type du message (identique à celui du publisher) |
| 2 | `"message_center"` | Nom du topic (identique, caractère pour caractère) |
| 3 | `self.subscriber_callback` | Fonction appelée **à chaque message reçu** |
| 4 | `10` | Taille de la file (QoS) |

- Le callback reçoit le message en argument (`msg`). La donnée se lit avec `msg.data`.
- Le callback d'un timer est appelé à intervalle fixe. Celui d'un subscriber est appelé **à chaque message**.
- Si le nom du topic ou le type diffère entre publisher et subscriber, les deux nodes tournent mais rien n'est reçu.

### 6.6 Test publisher + subscriber

Terminal 1 :
```bash
ros2 run py_pkg subscriber_node
```
Terminal 2 :
```bash
source ~/ws/install/setup.bash
ros2 run py_pkg first_publisher
```
Le terminal 1 affiche `Hello N` chaque seconde. Vérification :
```bash
ros2 topic info /message_center
```
Attendu : `Publisher count: 1` et `Subscription count: 1`.

---

## 7. Les fichiers launch

Un launch file Python contient une fonction `generate_launch_description()` qui retourne une liste d'actions.

```python
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    publisher = Node(
        package="py_pkg",
        executable="first_publisher",
        name="publisher_1",
    )
    subscriber = Node(
        package="py_pkg",
        executable="subscriber_node",
        name="my_subscriber",
        output="screen",
    )
    return LaunchDescription([publisher, subscriber])
```

| Élément | Rôle |
|---|---|
| `Node(...)` | Lance un node (`package`, `executable`, `name`) |
| `output="screen"` | Affiche les logs dans le terminal |
| `parameters=[...]` | Passe des paramètres ou un fichier YAML |
| `arguments=[...]` | Passe des arguments en ligne de commande au programme |
| `IncludeLaunchDescription` | Inclut un autre launch file |
| `DeclareLaunchArgument` + `LaunchConfiguration` | Argument modifiable : `ros2 launch pkg fichier.py nom:=valeur` |

Lancer : `ros2 launch py_pkg pubsub.launch.py`. Arrêter : **Ctrl + C**.

Pour qu'un launch file soit trouvé, le package doit l'installer :
- package Python : ligne `data_files` dans `setup.py` (voir 5.2) ;
- package CMake : `install(DIRECTORY launch DESTINATION share/${PROJECT_NAME})` dans `CMakeLists.txt`.

Piège vécu : launch file construit avant d'être enregistré, donc vide dans `install/` : erreur `does not contain the required function 'generate_launch_description()'`.

---

## 8. Les commandes ROS 2 en ligne de commande

| Commande | Rôle |
|---|---|
| `ros2 run <package> <exécutable>` | Lance un node |
| `ros2 launch <package> <fichier>` | Lance un launch file |
| `ros2 node list` | Nodes actifs |
| `ros2 topic list` | Topics actifs (`/parameter_events` et `/rosout` sont normaux) |
| `ros2 topic echo /topic` | Affiche les messages d'un topic |
| `ros2 topic info /topic` | Type, nombre de publishers et de subscribers |
| `ros2 interface show <type>` | Structure d'un message |
| `ros2 pkg list` | Packages connus |
| `ros2 pkg executables <package>` | Exécutables d'un package |
| `ros2 pkg prefix <package>` | Où est installé un package |
| `ros2 run turtlesim turtlesim_node` | Nœud de démonstration (fenêtre graphique) |
| `ros2 daemon stop` puis `ros2 daemon start` | Vide le cache si un node actif n'apparaît pas |
| `ros2 run tf2_tools view_frames` | PDF de l'arbre des repères |
| `ros2 run tf2_ros tf2_echo <A> <B>` | Position de B dans A |

Lancer deux fois le même node donne un avertissement (noms identiques). Pour renommer au lancement :
```bash
ros2 run demo_nodes_cpp talker --ros-args -r __node:=my_node
```

---

## 9. Erreurs rencontrées et solutions

| Symptôme | Cause | Solution |
|---|---|---|
| `cd~/ws: No such file or directory` | Espace oublié | `cd ~/ws` |
| `No executable found` | Ligne manquante dans `setup.py`, ou build en erreur | Corriger `setup.py`, `colcon build`, `ros2 pkg executables <pkg>` |
| `returned non-zero exit status 1` pendant `colcon build` | `setup.py` ou `setup.cfg` invalide | `python3 setup.py --name` dans le dossier du package pour voir l'erreur |
| `entry_points` écrit dans `setup.cfg` | Mauvais fichier | `setup.cfg` ne contient que les 4 lignes du 5.1 ; `entry_points` va dans `setup.py` |
| Parenthèse `)` finale manquante dans `setup.py` | Fichier tronqué | Terminer par `)` |
| `Pair.__new__() missing 1 required positional argument: 'value'` | Cause typique : une ligne de `console_scripts` sans `=` | Vérifier chaque ligne, ou réécrire `setup.py` avec le modèle du 5.2 |
| `module has no attribute 'main'` | Fichier construit avant d'être enregistré, ou `main` mal indentée | **Ctrl+S**, vérifier que `def main():` est tout à gauche, rebuild |
| Point blanc ● sur un onglet | Modifications non enregistrées | **Ctrl+S**, ou Auto Save |
| `does not contain the required function ...` | Launch file vide dans `install/` | Enregistrer, rebuild |
| `file '...launch.py' was not found` | `data_files` ou `install(DIRECTORY ...)` manquant, ou build oublié | Corriger, rebuild |
| `Package '...' not found` | `source install/setup.bash` oublié | Le refaire dans ce terminal |
| `ros2 pkg list \| grep` ne montre rien | Workspace non chargé dans ce terminal | `source` |
| Aucune erreur mais rien ne change | `Ctrl+S`, build ou `source` oublié | Reprendre la routine du chapitre 4 |
| `lspci: command not found` | Outil non installé | Utiliser `glxinfo -B` à la place |
| `git config` affiche une longue aide | Deux commandes collées sur une ligne | Une commande par ligne |
| `Description Topic` vide dans RViz | Topic absent, ou durabilité `Volatile` | Vérifier `ros2 topic list`, mettre `Transient Local` |
| `view_frames` : « No tf data received » | `robot_state_publisher` ne tournait pas | Lancer le launch avant `view_frames` |
| Fenêtre « unsaved changes » en fermant RViz | Config modifiée | **Discard**, sauf si c'est la config à garder |
| `KeyboardInterrupt` après Ctrl + C | Arrêt normal du node | Rien à faire |

Méthode de diagnostic :
1. Lire le **dernier** message d'erreur, pas le premier.
2. Vérifier que les fichiers sont enregistrés.
3. Vérifier que le bon dossier est utilisé (`pwd`).
4. Relire la ligne exacte (virgule, `=`, guillemets).
5. Tester la partie la plus petite possible.

---

## 10. URDF et Xacro : décrire un robot

### 10.1 Qu'est-ce que l'URDF ?

L'**URDF** est un fichier XML qui décrit un robot comme un **arbre** :
- des **links** (les pièces : châssis, roues, capteurs) ;
- des **joints** (les liaisons entre deux pièces).

Analogie : un squelette. Les links sont les os, les joints sont les articulations. Il y a toujours **un seul link racine** (ici `base_link`).

### 10.2 Les balises de base

| Balise | Rôle |
|---|---|
| `<robot name="...">` | Racine du fichier |
| `<link name="...">` | Une pièce |
| `<visual>` | Ce qu'on **voit** (forme, couleur) |
| `<geometry>` | Forme : `box`, `cylinder`, `sphere` |
| `<material>` | Couleur (`rgba` : rouge, vert, bleu, opacité de 0 à 1) |
| `<joint name type>` | Liaison |
| `<parent link="...">` / `<child link="...">` | Quelle pièce est fixée à quelle pièce |
| `<origin xyz rpy>` | Position et orientation du fils par rapport au parent |
| `<axis xyz>` | Axe de rotation d'un joint mobile |

### 10.3 Types de joints

| Type | Mouvement | Usage |
|---|---|---|
| `fixed` | Aucun | Capteurs, châssis, support du bras |
| `continuous` | Rotation sans limite | Roues |
| `revolute` | Rotation avec limites | Articulations du bras (v2) |
| `prismatic` | Translation avec limites | Vérin, glissière |

### 10.4 Unités et axes

- Distances en **mètres**, angles en **radians** (π/2 = 90°).
- `xyz="x y z"` : position. `rpy="roll pitch yaw"` : rotation autour de x, y, z.
- Convention du robot (REP 103) : **x vers l'avant, y vers la gauche, z vers le haut**.
- Un joint place le repère du **fils** par rapport au repère du **parent**.

### 10.5 Trois sortes de description

| Balise | Utilité | Quand |
|---|---|---|
| `<visual>` | Affichage | Jour 2 (fait) |
| `<collision>` | Forme utilisée pour les collisions (souvent plus simple) | Jour 3 (Gazebo) |
| `<inertial>` | Masse et inertie (comportement physique) | Jour 3 (Gazebo) |

Sans `collision` et `inertial`, Gazebo ne peut pas simuler le robot.

### 10.6 Xacro : l'URDF avec des variables et des fonctions

Le Xacro est de l'URDF où l'on peut :

| Outil | Syntaxe | Exemple |
|---|---|---|
| Variable | `<xacro:property name="wheel_radius" value="0.05"/>` | Défini une fois |
| Utilisation | `${wheel_radius}` | Dans toute valeur |
| Calcul | `${chassis_height/2}`, `${-pi/2}` | Opérations simples |
| Macro | `<xacro:macro name="wheel" params="name y_pos reflect">` | Évite de dupliquer les deux roues |
| Appel de macro | `<xacro:wheel name="left" y_pos="0.15" reflect="1"/>` | |

Conversion Xacro → URDF : `xacro robot.urdf.xacro > /tmp/robot.urdf`.
Validation : `check_urdf /tmp/robot.urdf`. Résultat attendu : `robot name is: inspection_robot`, puis l'arbre à partir de `base_link`.

### 10.7 Le modèle complet, expliqué par blocs

Fichier : `src/inspection_robot_description/urdf/robot.urdf.xacro`

```xml
<?xml version="1.0"?>
<robot xmlns:xacro="http://www.ros.org/wiki/xacro" name="inspection_robot">

  <xacro:property name="pi" value="3.14159265359"/>
  <xacro:property name="chassis_length" value="0.4"/>
  <xacro:property name="chassis_width" value="0.25"/>
  <xacro:property name="chassis_height" value="0.1"/>
  <xacro:property name="wheel_radius" value="0.05"/>
  <xacro:property name="wheel_width" value="0.04"/>
  <xacro:property name="wheel_offset_y" value="0.15"/>

  <material name="blue"><color rgba="0.1 0.3 0.8 1"/></material>
  <material name="black"><color rgba="0.1 0.1 0.1 1"/></material>
  <material name="red"><color rgba="0.8 0.1 0.1 1"/></material>
  <material name="green"><color rgba="0.1 0.7 0.2 1"/></material>

  <!-- Chassis -->
  <link name="base_link">
    <visual>
      <origin xyz="0 0 ${chassis_height/2}"/>
      <geometry>
        <box size="${chassis_length} ${chassis_width} ${chassis_height}"/>
      </geometry>
      <material name="blue"/>
    </visual>
  </link>

  <!-- Wheel macro -->
  <xacro:macro name="wheel" params="name y_pos reflect">
    <link name="${name}_wheel">
      <visual>
        <geometry>
          <cylinder radius="${wheel_radius}" length="${wheel_width}"/>
        </geometry>
        <material name="black"/>
      </visual>
    </link>
    <joint name="${name}_wheel_joint" type="continuous">
      <parent link="base_link"/>
      <child link="${name}_wheel"/>
      <origin xyz="0 ${y_pos} 0" rpy="${-reflect*pi/2} 0 0"/>
      <axis xyz="0 0 ${reflect}"/>
    </joint>
  </xacro:macro>

  <xacro:wheel name="left" y_pos="${wheel_offset_y}" reflect="1"/>
  <xacro:wheel name="right" y_pos="${-wheel_offset_y}" reflect="-1"/>

  <!-- Caster -->
  <link name="caster_link">
    <visual>
      <geometry><sphere radius="${wheel_radius}"/></geometry>
      <material name="black"/>
    </visual>
  </link>
  <joint name="caster_joint" type="fixed">
    <parent link="base_link"/>
    <child link="caster_link"/>
    <origin xyz="-0.15 0 0"/>
  </joint>

  <!-- 2D LiDAR -->
  <link name="laser_frame">
    <visual>
      <geometry><cylinder radius="0.03" length="0.04"/></geometry>
      <material name="red"/>
    </visual>
  </link>
  <joint name="laser_joint" type="fixed">
    <parent link="base_link"/>
    <child link="laser_frame"/>
    <origin xyz="0.1 0 ${chassis_height + 0.02}"/>
  </joint>

  <!-- Camera -->
  <link name="camera_link">
    <visual>
      <geometry><box size="0.02 0.06 0.04"/></geometry>
      <material name="green"/>
    </visual>
  </link>
  <joint name="camera_joint" type="fixed">
    <parent link="base_link"/>
    <child link="camera_link"/>
    <origin xyz="0.2 0 0.05"/>
  </joint>

  <link name="camera_optical_frame"/>
  <joint name="camera_optical_joint" type="fixed">
    <parent link="camera_link"/>
    <child link="camera_optical_frame"/>
    <origin xyz="0 0 0" rpy="${-pi/2} 0 ${-pi/2}"/>
  </joint>

  <!-- IMU -->
  <link name="imu_link"/>
  <joint name="imu_joint" type="fixed">
    <parent link="base_link"/>
    <child link="imu_link"/>
    <origin xyz="0 0 0.05"/>
  </joint>

  <!-- Arm mount point (v2) -->
  <link name="arm_mount"/>
  <joint name="arm_mount_joint" type="fixed">
    <parent link="base_link"/>
    <child link="arm_mount"/>
    <origin xyz="-0.1 0 0.1"/>
  </joint>

</robot>
```

| Bloc | Explication simple |
|---|---|
| Propriétés | Dimensions en un seul endroit : changer `wheel_radius` met tout à jour |
| Matériaux | Palette de couleurs réutilisée par nom |
| `base_link` | Le châssis (boîte 0,4 × 0,25 × 0,1 m). `origin z = hauteur/2` pose la boîte au-dessus du repère |
| Macro `wheel` | Une roue : un link cylindre et un joint `continuous` vers `base_link` |
| Roue gauche / droite | Même macro, avec `y_pos` opposé (`+0,15` / `-0,15`) |
| `caster_link` | Roue folle arrière (sphère), joint fixe |
| `laser_frame` | LiDAR 2D posé au-dessus de l'avant du châssis (`z = 0,12`) |
| `camera_link` | Caméra à l'avant du châssis |
| `camera_optical_frame` | Repère optique (voir 10.9) |
| `imu_link` | Emplacement du futur IMU |
| `arm_mount` | Emplacement du futur bras (v2) |

### 10.8 Pourquoi `reflect` et `rpy` sur les roues ?

Un cylindre URDF a son axe selon **z**. Une roue de robot doit tourner autour de **y** (de gauche à droite). On fait donc pivoter le repère de la roue de ∓90° autour de x (`rpy="∓π/2 0 0"`). Le paramètre `reflect` (+1 pour la gauche, −1 pour la droite) inverse à la fois cette rotation et le sens de l'axe, pour que **les deux roues avancent quand la même vitesse positive leur est demandée**. Si une roue tourne à l'envers dans Gazebo, c'est ici qu'il faut regarder.

### 10.9 Pourquoi deux repères pour la caméra ?

| Repère | Convention | Usage |
|---|---|---|
| `camera_link` | Robot : x avant, y gauche, z haut | Position mécanique |
| `camera_optical_frame` | Optique : **z avant, x droite, y bas** | Traitement d'image, projection 3D |

La rotation `rpy="-π/2 0 -π/2"` passe de l'un à l'autre. Elle sera indispensable pour la projection pixel → point 3D (v2).

---

## 11. Le package du projet (code complet)

Workspace : `~/inspection_ws`. Package : `inspection_robot_description` (type `ament_cmake`).

### 11.1 Création

```bash
mkdir -p ~/inspection_ws/src
cd ~/inspection_ws/src
ros2 pkg create inspection_robot_description --build-type ament_cmake
cd inspection_robot_description
mkdir urdf launch rviz
```

### 11.2 `package.xml`

```xml
<?xml version="1.0"?>
<?xml-model href="http://download.ros.org/schema/package_format3.xsd" schematypens="http://www.w3.org/2001/XMLSchema"?>
<package format="3">
  <name>inspection_robot_description</name>
  <version>0.0.0</version>
  <description>URDF/Xacro description of the inspection robot</description>
  <maintainer email="ibrahim@todo.todo">ibrahim</maintainer>
  <license>Apache-2.0</license>

  <buildtool_depend>ament_cmake</buildtool_depend>

  <exec_depend>robot_state_publisher</exec_depend>
  <exec_depend>joint_state_publisher_gui</exec_depend>
  <exec_depend>rviz2</exec_depend>
  <exec_depend>xacro</exec_depend>

  <export>
    <build_type>ament_cmake</build_type>
  </export>
</package>
```
`exec_depend` : paquets nécessaires à l'exécution.

### 11.3 `CMakeLists.txt`

```cmake
cmake_minimum_required(VERSION 3.8)
project(inspection_robot_description)

find_package(ament_cmake REQUIRED)

install(DIRECTORY urdf launch rviz
  DESTINATION share/${PROJECT_NAME})

ament_package()
```
La ligne `install(DIRECTORY ...)` copie les dossiers dans `install/`, sinon `ros2 launch` ne les trouve pas (équivalent de `data_files` en Python).

### 11.4 `launch/display.launch.py`

```python
import os

import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('inspection_robot_description')
    xacro_file = os.path.join(pkg_share, 'urdf', 'robot.urdf.xacro')
    rviz_config = os.path.join(pkg_share, 'rviz', 'display.rviz')
    robot_description = xacro.process_file(xacro_file).toxml()

    return LaunchDescription([
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': robot_description}],
        ),
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', rviz_config],
            output='screen',
        ),
    ])
```

| Ligne | Rôle |
|---|---|
| `get_package_share_directory(...)` | Retrouve le dossier installé du package |
| `xacro.process_file(...).toxml()` | Convertit le Xacro en texte URDF |
| `robot_state_publisher` | Lit l'URDF et **publie les transformations TF** |
| `joint_state_publisher_gui` | Fenêtre avec des curseurs : donne la position des joints mobiles (roues) |
| `rviz2` avec `-d` | Ouvre RViz avec la configuration enregistrée |

### 11.5 Construire et lancer

```bash
cd ~/inspection_ws
colcon build --symlink-install
source install/setup.bash
ros2 launch inspection_robot_description display.launch.py
```

---

## 12. TF2 : les repères du robot

### 12.1 L'idée

Chaque link est un **repère** (frame). TF2 mémorise comment ces repères sont placés les uns par rapport aux autres, sous forme d'**arbre**. On peut alors demander : « où est le LiDAR dans le repère du châssis ? ».

### 12.2 Qui publie quoi ?

| Source | Topic | Contenu |
|---|---|---|
| `robot_state_publisher` | `/tf_static` | Joints **fixes** (capteurs, châssis), publiés une fois |
| `robot_state_publisher` + `joint_states` | `/tf` | Joints **mobiles** (roues), mis à jour en continu |
| `joint_state_publisher_gui` | `/joint_states` | Positions des joints mobiles |

### 12.3 L'arbre obtenu au jour 2

```
base_link
├── left_wheel
├── right_wheel
├── caster_link
├── laser_frame
├── imu_link
├── arm_mount
└── camera_link
    └── camera_optical_frame
```

### 12.4 L'arbre final du projet

```
map -> odom -> base_link -> (laser_frame, camera_link, imu_link, roues, arm_mount ...)
```

| Repère | Rôle |
|---|---|
| `map` | Repère global fixe de la carte (fourni par SLAM ou la localisation) |
| `odom` | Repère local continu issu de l'odométrie (peut dériver) |
| `base_link` | Le châssis du robot |

`map` et `odom` n'existent pas encore : ils arrivent avec Gazebo et SLAM. Une transformation absente ou incohérente fait échouer SLAM et Nav2.

### 12.5 Commandes de contrôle

```bash
ros2 run tf2_tools view_frames
explorer.exe .
```
Crée `frames_<date>.pdf` dans le dossier courant et l'ouvre dans l'Explorateur Windows. Lecture du PDF :
- un lien avec un taux de **10000** : transformation statique ;
- un lien avec un taux d'environ **10 Hz** : transformation dynamique (roues).

```bash
ros2 run tf2_ros tf2_echo base_link laser_frame
```
Attendu : translation proche de `[0.100, 0.000, 0.120]`, qui correspond au `origin` du `laser_joint`.

---

## 13. RViz : réglages à retenir

| Réglage | Valeur | Pourquoi |
|---|---|---|
| **Fixed Frame** | `base_link` (`map` plus tard) | Repère de référence de l'affichage. `map` n'existe pas encore : erreur « Frame [map] does not exist » |
| **RobotModel → Description Source** | `Topic` | Utilise le topic publié par `robot_state_publisher` |
| **Description Topic** | `/robot_description` | |
| **Durability Policy** | `Transient Local` | Le robot est publié **une seule fois** : RViz doit pouvoir recevoir un message publié avant son arrivée |
| **TF** | Cocher *Show Names* | Affiche les noms des repères |

- Enregistrer la configuration : **File → Save Config As**, dans `src/inspection_robot_description/rviz/display.rviz`, puis la charger avec `-d` dans le launch.
- À la fermeture de RViz, la fenêtre « unsaved changes » propose d'écraser `~/.rviz2/default.rviz`. Choisir **Discard**, sauf pour garder volontairement la configuration.
- Mode de secours (test uniquement) : `Description Source = File` avec un fichier URDF produit par `xacro`. Il contourne le topic, donc ne valide pas `robot_state_publisher`.

---

## 14. Git : versionner le projet

### 14.1 Principe

Git garde l'historique de votre projet. Un **commit** est une photo du projet à un instant. Un **tag** est un nom donné à une photo importante (un jalon).

### 14.2 Configuration (une fois)

Une commande par ligne :
```bash
git config --global user.name "Ibrahim GARGOURI"
```
```bash
git config --global user.email "ibrahim.gargouri@ept.ucar.tn"
```
Vérification : `git config --global --list | grep user`.

L'adresse e-mail apparaît dans chaque commit. Sur un dépôt GitHub public, on peut utiliser l'adresse « noreply » du compte GitHub.

### 14.3 Commandes à retenir

| Commande | Rôle |
|---|---|
| `git init` | Crée un dépôt dans le dossier courant |
| `git status` | État : fichiers modifiés, non suivis |
| `git add <chemins>` | Prépare des fichiers pour le prochain commit |
| `git commit -m "message"` | Enregistre un commit |
| `git tag v0.1-model` | Pose un tag sur le dernier commit |
| `git log --oneline --decorate` | Historique résumé, avec tags et branche |

### 14.4 `.gitignore`

```
build/
install/
log/
__pycache__/
*.pyc
.venv/
.vscode/
```
Ces dossiers sont générés automatiquement et ne doivent jamais être versionnés.

### 14.5 Messages de commit

Format : `type: description courte` (`feat:` nouvelle fonction, `docs:` documentation, `fix:` correction).

### 14.6 État actuel du dépôt

- Branche `master` (pour GitHub, renommer plus tard avec `git branch -M main`).
- Deux commits ; tag `v0.1-model` sur le premier (le modèle).
- Dossier `docs/` : PDF des frames, `rviz_robot_model.png`, `rviz_tf_axes.png`.

### 14.7 Jalons prévus

`v0.1-model` (fait) → `v0.2-slam` → `v1.0-demo`.
Une branche par ajout (`feature/slam`, `feature/vision`...).

---

## 15. Gérer le stockage (partie 5 du tutoriel)

| Commande | Rôle |
|---|---|
| `df -h` | Espace de chaque partition (la ligne `/` est celle d'Ubuntu) |
| `du -sh .` | Taille totale du dossier courant |
| `du -sh *` | Taille de chaque élément visible |
| `du -sh .[!.]*` | Taille des éléments cachés (évite la ligne `..`) |
| `rm -rf build install log` | Supprime les dossiers générés : à refaire avec `colcon build` |

Un workspace de test devenu inutile se supprime avec `rm -rf ~/ws`. Relire le chemin avant de valider : **aucune corbeille**. Si un `source` pointant vers ce workspace est resté dans `.bashrc`, retirer la ligne.

---

## 16. Conventions du projet et plan v1 / v2

### 16.1 Frames et topics figés

| Type | Noms |
|---|---|
| Frames | `map`, `odom`, `base_link`, `laser_frame`, `camera_link`, `camera_optical_frame`, `imu_link`, `arm_mount` |
| Topics | `/scan`, `/odom`, `/cmd_vel`, `/imu`, `/camera/image_raw`, `/camera/depth/image_raw`, `/camera/camera_info` |
| Packages | `inspection_robot_description`, puis `_gazebo`, `_bringup`, `_navigation`, `_vision`, plus tard `_perception3d`, `_manipulation`, `_mission` |

Règle : ne renommez jamais un frame ou un topic sans mettre à jour ce document et les fichiers de configuration.

### 16.2 Périmètre

| v1 (2 semaines) | v2 (ajouts) |
|---|---|
| Robot différentiel, URDF | Nuage de points 3D (PCL) |
| Monde Gazebo, 3 stations | Bras et MoveIt 2 |
| LiDAR, SLAM Toolbox, carte | Fusion EKF / IMU |
| Nav2 vers 3 stations | Gestionnaire de mission complet |
| Détection OpenCV simple | Détecteur YOLO |
| 10 essais, tableau de résultats | Tests `launch_testing` |

Pour que la v2 s'ajoute sans repartir de zéro :
1. mettre dès le jour 3 une caméra **RGB-D** et un **IMU** dans le modèle ;
2. garder un package par fonction ;
3. figer les noms (16.1) ;
4. utiliser des launch files avec arguments (par exemple `use_arm:=false`) ;
5. versionner chaque jalon.

### 16.3 Objectif de carrière

Après la v1 : mois 2, environnement RL (Gymnasium, Stable-Baselines3) sur le robot simulé ; mois 3, comparaison mesurée entre Nav2 et une politique apprise ; lecture sur les VLA en parallèle.

---

## 17. État d'avancement

| Jour | Contenu | État |
|---|---|---|
| 1 | Vérification de l'environnement, notion des launch files | Fait |
| 2 | URDF/Xacro, TF2, RViz, Git, tag `v0.1-model` | Fait |
| 3–4 | Gazebo : monde, commande différentielle, LiDAR, RGB-D, IMU, pont ROS-Gazebo | À faire |
| 5–6 | SLAM Toolbox, carte | À faire |
| 7–9 | Nav2 : localisation et 3 stations | À faire |
| 10–11 | Script d'enchaînement, 10 essais | À faire |
| 12–13 | Détection OpenCV | À faire |
| 14 | README en anglais, vidéo, tag `v1.0` | À faire |

---

## 18. Auto-test

Répondez sans relire, puis vérifiez.

1. **Que fait `colcon build` et où doit-on le lancer ?**
   Il fabrique les exécutables dans `install/`. À la racine du workspace.
2. **Pourquoi faut-il faire `source install/setup.bash` ?**
   Pour que le terminal connaisse les packages du workspace. À refaire dans chaque terminal.
3. **Que signifie un point blanc ● sur un onglet VS Code ?**
   Fichier non enregistré : `colcon build` ne le verra pas.
4. **Quelle est la différence entre le nom d'un package, d'un exécutable et d'un node ?**
   Package : `ros2 run <package>`. Exécutable : déclaré dans `setup.py`. Node : nom donné dans le code, visible avec `ros2 node list`.
5. **Que fait `rclpy.spin(node)` ?**
   Garde le node vivant et exécute les callbacks. Il est bloquant.
6. **Que fait `create_timer(1.0, f)` ?**
   Enregistre `f` pour qu'elle soit appelée toutes les secondes. `spin` permet l'exécution.
7. **Quels sont les 4 arguments de `create_subscription` ?**
   Type du message, nom du topic, callback, taille de file.
8. **Pourquoi un subscriber peut-il ne rien recevoir alors que tout tourne ?**
   Nom de topic différent ou type de message différent, ou aucun publisher actif.
9. **Quelle est la différence entre un link et un joint ?**
   Link : une pièce. Joint : la liaison entre deux pièces (parent et enfant).
10. **Quels types de joints utilise-t-on pour les capteurs et pour les roues ?**
    `fixed` pour les capteurs, `continuous` pour les roues.
11. **Quels axes définissent le robot (REP 103) ?**
    x avant, y gauche, z haut.
12. **À quoi sert Xacro ?**
    Variables, calculs et macros pour éviter les répétitions dans l'URDF.
13. **Quelles balises Gazebo exigera-t-il en plus de `<visual>` ?**
    `<collision>` et `<inertial>`.
14. **Qui publie les TF d'un URDF ?**
    `robot_state_publisher` (fixes sur `/tf_static`, mobiles via `/joint_states`).
15. **Pourquoi la caméra a-t-elle deux repères ?**
    `camera_link` suit la convention robot ; `camera_optical_frame` suit la convention optique (z avant, x droite, y bas), nécessaire à la projection 3D.
16. **Pourquoi la durabilité `Transient Local` dans RViz ?**
    La description du robot est publiée une seule fois ; RViz doit pouvoir la recevoir après coup.
17. **Que contient `setup.cfg` ?**
    Seulement `[develop]` et `[install]` avec les chemins des scripts. Jamais de code Python.
18. **Que fait un tag Git ?**
    Nomme un commit important (un jalon), par exemple `v0.1-model`.
19. **Pourquoi coller une commande à la fois ?**
    Deux commandes sur une ligne sont lues comme une seule et provoquent des erreurs.
20. **Quel est l'arbre TF final visé ?**
    `map → odom → base_link → capteurs`.

---

## 19. Glossaire

| Terme | Définition |
|---|---|
| **ament_python / ament_cmake** | Types de packages ROS 2 (Python / C++ ou ressources sans code) |
| **callback** | Fonction appelée automatiquement par ROS 2 |
| **colcon** | Outil de compilation des workspaces |
| **DDS** | Middleware qui transporte les messages entre nodes |
| **executor** | Mécanisme qui exécute les callbacks (démarré par `spin`) |
| **frame** | Repère de coordonnées lié à une pièce |
| **Gazebo** | Simulateur physique 3D |
| **heredoc** | Technique `cat > fichier << 'EOF'` pour écrire un fichier au terminal |
| **link / joint** | Pièce / liaison dans un URDF |
| **LiDAR** | Capteur laser de distance |
| **message** | Donnée typée échangée sur un topic |
| **Nav2** | Pile de navigation autonome de ROS 2 |
| **node** | Programme ROS 2 |
| **QoS** | Qualité de service (taille de file, fiabilité, durabilité) |
| **RGB-D** | Caméra donnant couleur et profondeur |
| **RViz2** | Outil de visualisation |
| **SLAM** | Cartographie et localisation simultanées |
| **TF2** | Bibliothèque de gestion des repères |
| **topic** | Canal nommé pour les messages |
| **URDF / Xacro** | Description XML d'un robot / version avec variables et macros |
| **WSL** | Linux dans Windows |
| **workspace** | Dossier regroupant les packages |
