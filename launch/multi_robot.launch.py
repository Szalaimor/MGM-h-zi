from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction, LogInfo
from launch.launch_description_sources import PythonLaunchDescriptionSource, AnyLaunchDescriptionSource
from launch_ros.actions import Node as RosNode
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    gazebo_share = get_package_share_directory('gazebo_ros')
    wot_share = get_package_share_directory('wot')
    
    gzserver_launch = os.path.join(gazebo_share, 'launch', 'gzserver.launch.py')
    gzclient_launch = os.path.join(gazebo_share, 'launch', 'gzclient.launch.py')
    world_path = os.path.join(wot_share, 'worlds', 'world.world')
    robot_launch = os.path.join(wot_share, 'launch', 'robot.xml')
    rviz_config = os.path.join(wot_share, 'rviz', 'wot.rviz')

    actions = []
 
    actions.append(
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(gzserver_launch),
            launch_arguments=
            {
                'world': world_path,
                'verbose': 'true'
            }.items()
        )
    )   

    actions.append(
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(gzclient_launch)
        )       
    )



    #spawn több robotot rács elrendezésben

    dx = 1.5
    dy = 1.0
    robots_per_group = 10

    groups = [
        {"origin": (-3, -8.0), "cols": 5},  # 1. csoport
        {"origin": (-3, 7.0), "cols": 5},  # 2. csoport
    ]

    base_delay = 5.0
    step_delay = 1.0

    for g, grp in enumerate(groups):
        
        ox, oy = grp["origin"]
        cols = grp["cols"]


        for j in range(robots_per_group):
            idx = g * robots_per_group + j + 1  
            ns = f"tank{idx}"

            x = ox + (j % cols) * dx
            y = oy + (j // cols) * dy

            spawn = IncludeLaunchDescription(
                AnyLaunchDescriptionSource(robot_launch),
                launch_arguments={'namespace': ns, 'x_pose': str(x), 'y_pose': str(y)}.items())

            # Minden robothoz külön static TF map -> <ns>/odom
            tf = RosNode(
                    package='tf2_ros',
                    executable='static_transform_publisher',
                    name=f'map_to_{ns}_odom',
                    output='screen',
                    arguments=[
                        '0.0', '0.0', '0.0',
                        '0.0', '0.0', '0.0',
                        'map', f'{ns}/odom'
                    ]
                )
            shot = RosNode(
                    package='wot',
                    executable='shooting_node',
                    name=f'shooting_node_{ns}',
                    namespace=ns,
                    output='screen',
                    parameters=[
                        {'tank_count': 20},
                        {'shooting_range': 3.0},
                        {'hit_radius': 0.5},
                        ],
                )
            score = RosNode(
                    package='wot',
                    executable='score_node',
                    name=f'score_node_{ns}',
                    namespace=ns,
                    output='screen',
                )
            
            actions.append(LogInfo(msg=f"Spawning {ns} at ({x}, {y})")) 
            actions.append( TimerAction( period=base_delay + step_delay * (idx - 1), actions=[spawn, tf, shot] ) )
          


    actions.append(
        RosNode(
            package='wot',
            executable='wot_node',
            name='wot_node',
            output='screen',
            parameters=[{'map_frame': 'map'}]
        )
    )

    actions.append(
        RosNode(
            package = 'wot',
            executable = 'claim_tank_server',
            name = 'claim_tank_server',
            output = 'screen',)
    )

    actions.append(
                RosNode(
                    package='wot',
                    executable='score_node',
                    name=f'score_node_{ns}',
                    namespace=ns,
                    output='screen',
                )
    )

    return LaunchDescription(actions)
