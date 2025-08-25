import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    # הגדרת נתיבים
    pkg_name = 'cow_simulation'
    pkg_share = FindPackageShare(package=pkg_name).find(pkg_name)
    world_path = PathJoinSubstitution([pkg_share, 'worlds', 'barn.world'])
    
    # ארגומנטים לאופציות הפעלה
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock if true'
    )
    
    world_arg = DeclareLaunchArgument(
        'world',
        default_value=world_path,
        description='World file path'
    )
    
    # הפעלת Gazebo עם העולם
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare('gazebo_ros'),
                'launch',
                'gazebo.launch.py'
            ])
        ]),
        launch_arguments={
            'world': LaunchConfiguration('world'),
            'verbose': 'true',
            'pause': 'false'
        }.items()
    )
    
    return LaunchDescription([
        use_sim_time_arg,
        world_arg,
        gazebo
    ])