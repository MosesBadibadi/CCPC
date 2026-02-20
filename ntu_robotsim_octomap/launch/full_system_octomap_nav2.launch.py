from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time')
    params_file = LaunchConfiguration('params_file')

    # Package share directories
    pkg_ntu = get_package_share_directory('ntu_robotsim_octomap')
    pkg_odom_tf = get_package_share_directory('odom_to_tf_ros2')
    pkg_nav2 = get_package_share_directory('nav2_bringup')

    # Default params file (configured for OctoMap projected map)
    default_params = os.path.join(
        pkg_ntu, 'config', 'nav2_octomap_params.yaml'
    )

    # Include: Gazebo maze
    maze_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ntu, 'launch', 'maze.launch.py')
        )
    )

    # Include: spawn robot + sensors
    robot_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ntu, 'launch', 'single_robot_sim.launch.py')
        )
    )

    # Include: odom -> TF publisher
    odom_to_tf_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_odom_tf, 'launch', 'odom_to_tf.launch.py')
        )
    )

    # Include: OctoMap with ground filtering
    octomap_filtered_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ntu, 'launch', 'octomap_filtered.launch.py')
        )
    )

    # Static TF: map -> odom
    map_to_odom_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='map_to_odom_static_tf',
        arguments=['0', '0', '0', '0', '0', '0', 'map', 'odom'],
        output='screen'
    )

    # Include: Nav2 bringup
    nav2_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_nav2, 'launch', 'navigation_launch.py')
        ),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'params_file': params_file
        }.items()
    )

    # RViz
    rviz_config_path = os.path.join(pkg_ntu, 'rviz', 'nav2_octomap.rviz')
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        parameters=[{'use_sim_time': use_sim_time}],
        arguments=['-d', rviz_config_path]
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='True',
            description='Use simulation clock'
        ),
        DeclareLaunchArgument(
            'params_file',
            default_value=default_params,
            description='Path to Nav2 params'
        ),

        maze_launch,
        robot_launch,
        odom_to_tf_launch,
        octomap_filtered_launch,
        map_to_odom_tf,
        nav2_launch,
        rviz_node
    ])
