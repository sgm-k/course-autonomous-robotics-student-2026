"""Launch MVSim with the complete Nav2 navigation stack."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription,
                            RegisterEventHandler)
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PythonExpression


def after_clock(actions):
    """
    Start the given actions after MVSim publishes its first /clock message.

    Nodes with use_sim_time read time 0 until /clock arrives. Nav2 started
    before that can give up at once, because its waits are counted from time 0.
    """
    wait = ExecuteProcess(
        cmd=['ros2', 'topic', 'echo', '--once', '--qos-reliability', 'best_effort',
             '/clock', 'rosgraph_msgs/msg/Clock'],
        output='log')
    return [wait, RegisterEventHandler(OnProcessExit(target_action=wait, on_exit=actions))]


def generate_launch_description():
    """Create the simulator and Nav2 bringup launch description."""
    course_share = get_package_share_directory('course_robot')
    nav2_share = get_package_share_directory('nav2_bringup')

    map_file = LaunchConfiguration('map')
    headless = LaunchConfiguration('headless')
    use_rviz = LaunchConfiguration('use_rviz')
    world = LaunchConfiguration('world')
    params_file = os.path.join(course_share, 'config', 'nav2_params.yaml')

    return LaunchDescription([
        DeclareLaunchArgument(
            'box', default_value='false',
            description='true: use course_box.world.xml (one extra box that is not in the map)'),
        DeclareLaunchArgument(
            'world', default_value=PythonExpression([
                "'", os.path.join(course_share, 'worlds', 'course_box.world.xml'), "' if '",
                LaunchConfiguration('box'), "' == 'true' else '",
                os.path.join(course_share, 'worlds', 'course.world.xml'), "'"]),
            description='Absolute path to an MVSim world XML file'),
        DeclareLaunchArgument(
            'map', description='Absolute path to the map YAML file'),
        DeclareLaunchArgument(
            'headless', default_value='false',
            description='Disable the MVSim GUI'),
        DeclareLaunchArgument(
            'use_rviz', default_value='true',
            description='Start RViz2'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(course_share, 'launch', 'course.launch.py')),
            launch_arguments={
                'headless': headless,
                'use_rviz': use_rviz,
                'world': world,
                'do_fake_localization': 'false',
                'publish_odom_tf': 'true',
                'use_sim_time': 'true',
            }.items(),
        ),
        *after_clock([
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(nav2_share, 'launch', 'bringup_launch.py')),
                launch_arguments={
                    'slam': 'False',
                    'map': map_file,
                    'params_file': params_file,
                    # Follow the MVSim clock (/clock); see course.launch.py.
                    'use_sim_time': 'true',
                    'autostart': 'true',
                    'use_composition': 'False',
                }.items(),
            ),
        ]),
    ])
