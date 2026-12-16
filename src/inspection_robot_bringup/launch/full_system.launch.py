import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    use_rviz = LaunchConfiguration('use_rviz')
    run_mission = LaunchConfiguration('run_mission')

    gazebo_pkg = get_package_share_directory('inspection_robot_gazebo')
    nav_pkg = get_package_share_directory('inspection_robot_navigation')
    desc_pkg = get_package_share_directory('inspection_robot_description')

    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(gazebo_pkg, 'launch', 'sim.launch.py'))
    )

    nav_launch = TimerAction(
        period=5.0,
        actions=[
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(nav_pkg, 'launch', 'navigation.launch.py')
                )
            )
        ],
    )

    rviz_node = TimerAction(
        period=7.0,
        actions=[
            Node(
                package='rviz2',
                executable='rviz2',
                arguments=['-d', os.path.join(desc_pkg, 'rviz', 'nav.rviz')],
                parameters=[{'use_sim_time': True}],
                condition=IfCondition(use_rviz),
                output='screen',
            )
        ],
    )

    vision_node = TimerAction(
        period=9.0,
        actions=[
            Node(
                package='inspection_robot_vision',
                executable='station_detector',
                name='station_detector',
                parameters=[{'use_sim_time': True}],
                output='screen',
            )
        ],
    )

    mission_node = TimerAction(
        period=12.0,
        actions=[
            Node(
                package='inspection_robot_mission',
                executable='mission_manager',
                name='inspection_mission_manager',
                parameters=[{'use_sim_time': True}],
                condition=IfCondition(run_mission),
                output='screen',
            )
        ],
    )

    return LaunchDescription([
        DeclareLaunchArgument('use_rviz', default_value='true'),
        DeclareLaunchArgument('run_mission', default_value='true'),
        gazebo_launch,
        nav_launch,
        rviz_node,
        vision_node,
        mission_node,
    ])
