import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    # הגדרת נתיבים
    pkg_name = 'cow_simulation'
    pkg_share = FindPackageShare(package=pkg_name).find(pkg_name)
    world_path = os.path.join(pkg_share, 'worlds', 'barn.world')
    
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
    
    # הפעלת Gazebo Harmonic (gz sim)
    gz_sim = ExecuteProcess(
        cmd=['gz', 'sim', LaunchConfiguration('world'), '-v', '4'],
        output='screen'
    )
    
    # Bridge בין ROS 2 ל-Gazebo
    ros_gz_bridge = ExecuteProcess(
        cmd=['ros2', 'run', 'ros_gz_bridge', 'parameter_bridge',
             '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
             '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
             '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',
             '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'],
        output='screen'
    )
    
    return LaunchDescription([
        use_sim_time_arg,
        world_arg,
        gz_sim,
        ros_gz_bridge
    ])