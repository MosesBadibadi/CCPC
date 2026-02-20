from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():

    octomap_server_node = Node(
        package='octomap_server2',
        executable='octomap_server',
        name='octomap_server',
        output='screen',
        parameters=[{
            'resolution': 0.05,
            'frame_id': 'map',
            'base_frame_id': 'base_link',

            # Ground filtering parameters (Core Task 1)
            'filter_ground': True,
            'ground_filter_distance': 0.04,
            'ground_filter_angle': 0.15,
            'ground_filter_plane_distance': 0.07,

            'pointcloud_min_z': 0.0,
            'pointcloud_max_z': 2.0,

            # Ensure map is large enough to include the robot start
            'min_x_size': 10.0,
            'min_y_size': 10.0,
            'sensor_model/max_range': 10.0,
            'incremental_2D_projection': True
        }],
        remappings=[
            ('cloud_in', '/rgbd_camera/points'),
            ('projected_map', '/map')
        ]
    )

    return LaunchDescription([
        octomap_server_node
    ])
