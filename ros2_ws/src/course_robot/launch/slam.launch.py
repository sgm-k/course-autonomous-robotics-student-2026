"""Launch MVSim with SLAM Toolbox for course mapping exercises."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription,
                            RegisterEventHandler)
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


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
    """Create the simulator and asynchronous SLAM launch description."""
    course_share = get_package_share_directory('course_robot')
    slam_share = get_package_share_directory('slam_toolbox')

    course_launch = os.path.join(course_share, 'launch', 'course.launch.py')
    slam_launch = os.path.join(
        slam_share, 'launch', 'online_async_launch.py')
    slam_params = os.path.join(course_share, 'config', 'slam.yaml')

    headless = LaunchConfiguration('headless')
    use_rviz = LaunchConfiguration('use_rviz')
    world = LaunchConfiguration('world')

    return LaunchDescription([
        DeclareLaunchArgument(
            'world', default_value=os.path.join(
                course_share, 'worlds', 'course.world.xml'),
            description='Absolute path to an MVSim world XML file'),
        DeclareLaunchArgument(
            'headless', default_value='false',
            description='Disable the MVSim GUI'),
        DeclareLaunchArgument(
            'use_rviz', default_value='true',
            description='Start RViz2'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(course_launch),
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
                PythonLaunchDescriptionSource(slam_launch),
                launch_arguments={
                    'slam_params_file': slam_params,
                    # Follow the MVSim clock (/clock); see course.launch.py.
                    'use_sim_time': 'true',
                    'autostart': 'true',
                }.items(),
            ),
        ]),
    ])
