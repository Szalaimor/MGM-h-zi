from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    robot_name = LaunchConfiguration('robot_name')
    rviz_config = LaunchConfiguration('rviz_config')
    custom_name = LaunchConfiguration('custom_name')

    pkg_share = get_package_share_directory('wot')
    default_rviz = os.path.join(pkg_share, 'rviz', 'wot_tank_general.rviz')

    return LaunchDescription([
        DeclareLaunchArgument(
            'robot_name',
            default_value='tank1'
        ),
        DeclareLaunchArgument(
            'rviz_config',
            default_value=default_rviz,
            ),
        DeclareLaunchArgument(
            'custom_name',
            default_value='tank1',
            ),

        # RViz node
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz_client',
            arguments=['-d', rviz_config],
            remappings=[
                ('/odom', ['/', robot_name, '/odom']),
                ('/scan', ['/', robot_name, '/scan']),
                ('/robot_description', ['/', robot_name, '/robot_description'])
            ],
            output='screen'
            ),
        Node(
            package='wot',
            executable='name_space_node',
            name='name_space_node',
            namespace=robot_name,
            parameters=[{
                'custom_name': custom_name
            }],
            output='screen'
        ),
        Node(
            package='wot',
            executable='tank_teleop',
            name='tank_teleop_node',
            namespace=robot_name,
            remappings=[
                ('/cmd_vel', ['/', robot_name, '/cmd_vel']),
                ('/fire', ['/', robot_name, '/fire'])
            ],
            output='screen'
        )
    ])
