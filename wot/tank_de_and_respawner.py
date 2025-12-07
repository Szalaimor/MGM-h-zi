import os
import subprocess
from ament_index_python.packages import get_package_share_directory

TURTLEBOT3_MODEL = os.environ.get('TURTLEBOT3_MODEL', 'burger')

def get_spawn_pose_from_ns(ns: str):
    
    idx = int (ns.replace('tank', '')) 
    
    dx = 1.5
    dy = 1.0
    robots_per_group = 10

    groups = [
        {"origin": (-3, -8.0), "cols": 5},  # 1. csoport
        {"origin": (-3, 7.0), "cols": 5},  # 2. csoport
    ]

    group_index = (idx - 1) // robots_per_group
    j = (idx - 1) % robots_per_group

    grp = groups[group_index]
    ox, oy = grp["origin"]
    cols = grp["cols"]

    x = ox + (j % cols) * dx
    y = oy + (j // cols) * dy
    z = 0.0
    return x, y, z

def get_sdf_path_for_ns(ns: str) -> str:
    
    model_folder = "turtlebot3_" + TURTLEBOT3_MODEL
    turtle_share = get_package_share_directory('turtlebot3_gazebo')

    base = os.path.join(turtle_share, 'models', model_folder, 'tmp')
    sdf_path = f"{base}_{ns}.sdf"

    if not os.path.exists(sdf_path):
        raise FileNotFoundError(f"SDF fájl nem található az adott namespacehez {ns}: {sdf_path}")
    
    return sdf_path

def get_gazebo_entity_name(ns: str) -> str:
    return f'{TURTLEBOT3_MODEL}_{ns}'

def despawn_tank(ns: str):
    
    entity_name = get_gazebo_entity_name(ns)
    cmd = ['ros2', 'service', 'call', 
           '/delete_entity', 
           'gazebo_msgs/srv/DeleteEntity', 
           f'{{name: "{entity_name}"}}']
    subprocess.run(cmd)

def respawn_tank(ns: str):
    
    x, y, z = get_spawn_pose_from_ns(ns)
    sdf_path = get_sdf_path_for_ns(ns)
    entity_name = get_gazebo_entity_name(ns)

    cmd = ['ros2', 'run', 'gazebo_ros', 'spawn_entity.py',
            '-file', sdf_path,
            '-entity', entity_name,
            '-robot_namespace', ns,
            '-x', str(x),
            '-y', str(y),
            '-z', str(z),
    ]
    subprocess.run(cmd)
