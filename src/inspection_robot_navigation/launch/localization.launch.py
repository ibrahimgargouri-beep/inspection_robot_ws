import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    share = get_package_share_directory('inspection_robot_navigation')
    params = os.path.join(share, 'config', 'localization.yaml')
    map_file = os.path.join(share, 'maps', 'industrial_map.yaml')

    return LaunchDescription([
        Node(package='nav2_map_server', executable='map_server', name='map_server',
             parameters=[params, {'yaml_filename': map_file}], output='screen'),
        Node(package='nav2_amcl', executable='amcl', name='amcl',
             parameters=[params], output='screen'),
        Node(package='nav2_lifecycle_manager', executable='lifecycle_manager',
             name='lifecycle_manager_localization', output='screen',
             parameters=[{'use_sim_time': True, 'autostart': True,
                          'node_names': ['map_server', 'amcl']}]),
    ])
