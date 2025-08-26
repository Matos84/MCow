import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    # הגדרת נתיבים
    pkg_name = 'cow_simulation'
    pkg_share = FindPackageShare(package=pkg_name).find(pkg_name)
    urdf_path = os.path.join(pkg_share, 'urdf', 'cow.urdf')
    
    # ארגומנטים
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock if true'
    )
    
    robot_name_arg = DeclareLaunchArgument(
        'robot_name',
        default_value='cow',
        description='Name of the robot'
    )
    
    spawn_x_arg = DeclareLaunchArgument(
        'spawn_x',
        default_value='0.0',
        description='Initial x position'
    )
    
    spawn_y_arg = DeclareLaunchArgument(
        'spawn_y',
        default_value='0.0',
        description='Initial y position'
    )
    
    spawn_z_arg = DeclareLaunchArgument(
        'spawn_z',
        default_value='1.0',
        description='Initial z position'
    )
    
    # הפעלת העולם
    world_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                pkg_share,
                'launch',
                'cow_world.launch.py'
            ])
        ])
    )
    
    # קריאת URDF
    with open(urdf_path, 'r') as infp:
        robot_desc = infp.read()
    
    # Robot State Publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        parameters=[{
            'use_sim_time': LaunchConfiguration('use_sim_time'),
            'robot_description': robot_desc
        }],
        output='screen'
    )
    
    # Joint State Publisher
    joint_state_publisher = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        parameters=[{
            'use_sim_time': LaunchConfiguration('use_sim_time')
        }]
    )
    
    # Spawn Robot ב-Gazebo Harmonic
    spawn_entity = ExecuteProcess(
        cmd=['ros2', 'run', 'ros_gz_sim', 'create',
             '-topic', '/robot_description',
             '-name', LaunchConfiguration('robot_name'),
             '-x', LaunchConfiguration('spawn_x'),
             '-y', LaunchConfiguration('spawn_y'),
             '-z', LaunchConfiguration('spawn_z')],
        output='screen'
    )
    
    # Cow Controller
    cow_controller = Node(
        package='cow_simulation',
        executable='cow_controller',
        name='cow_controller',
        parameters=[{
            'use_sim_time': LaunchConfiguration('use_sim_time'),
            'robot_name': LaunchConfiguration('robot_name')
        }],
        output='screen'
    )
    
    return LaunchDescription([
        use_sim_time_arg,
        robot_name_arg,
        spawn_x_arg,
        spawn_y_arg,
        spawn_z_arg,
        world_launch,
        robot_state_publisher,
        joint_state_publisher,
        spawn_entity,
        cow_controller
    ])