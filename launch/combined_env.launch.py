import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import ExecuteProcess, SetEnvironmentVariable, TimerAction
from launch_ros.actions import Node


def generate_launch_description():
    pkg = get_package_share_directory("covision_drone_spot_micro")
    spot_legacy = os.path.join(pkg, "spot_mini_mini", "mini_ros")

    world_file = os.path.join(pkg, "worlds", "empty.sdf")
    drone_model_file = os.path.join(pkg, "models", "X3", "model.sdf")
    spot_model_file = os.path.join(spot_legacy, "urdf", "spot.urdf")

    ign_resource_path = ":".join([
        os.path.join(pkg, "models"),
        os.path.join(pkg, "models", "X3"),
        os.path.join(pkg, "meshes"),
        spot_legacy,
        os.path.join(spot_legacy, "stl"),
        pkg,
    ])
    existing_res = os.environ.get("IGN_GAZEBO_RESOURCE_PATH", "")
    full_resource_path = f"{ign_resource_path}:{existing_res}" if existing_res else ign_resource_path

    ros_lib = "/opt/ros/humble/lib"
    existing_plugin = os.environ.get("IGN_GAZEBO_SYSTEM_PLUGIN_PATH", "")
    full_plugin_path = f"{ros_lib}:{existing_plugin}" if existing_plugin else ros_lib
    existing_ld = os.environ.get("LD_LIBRARY_PATH", "")
    full_ld_path = f"{ros_lib}:{existing_ld}" if existing_ld else ros_lib

    gz_env = {
        "IGN_GAZEBO_RESOURCE_PATH": full_resource_path,
        "GZ_SIM_RESOURCE_PATH": full_resource_path,
        "IGN_GAZEBO_SYSTEM_PLUGIN_PATH": full_plugin_path,
        "LD_LIBRARY_PATH": full_ld_path,
        "IGN_PARTITION": "covision_drone_spot_micro",
        "GZ_PARTITION": "covision_drone_spot_micro",
    }

    set_resource_path = SetEnvironmentVariable("IGN_GAZEBO_RESOURCE_PATH", full_resource_path)
    set_gz_resource_path = SetEnvironmentVariable("GZ_SIM_RESOURCE_PATH", full_resource_path)
    set_plugin_path = SetEnvironmentVariable("IGN_GAZEBO_SYSTEM_PLUGIN_PATH", full_plugin_path)
    set_gz_partition = SetEnvironmentVariable("GZ_PARTITION", "covision_drone_spot_micro")
    set_ign_partition = SetEnvironmentVariable("IGN_PARTITION", "covision_drone_spot_micro")

    gazebo_server = ExecuteProcess(
        cmd=["ign", "gazebo", "-r", "-s", world_file],
        additional_env=gz_env,
        output="screen",
    )
    gazebo_gui = ExecuteProcess(
        cmd=["ign", "gazebo", "-g"],
        output="screen",
        additional_env={
            "IGN_PARTITION": "covision_drone_spot_micro",
            "GZ_PARTITION": "covision_drone_spot_micro",
        },
    )

    spawn_drone = ExecuteProcess(
        cmd=[
            "python3", os.path.join(pkg, "scripts", "spawn_drone.py"),
            "-world", "empty",
            "-file", drone_model_file,
            "-name", "x3_drone",
            "-retries", "8",
        ],
        output="screen",
    )

    spawn_spot = ExecuteProcess(
        cmd=[
            "python3", os.path.join(pkg, "scripts", "spawn_spot.py"),
            "-world", "empty",
            "-file", spot_model_file,
            "-name", "spot_micro",
            "-retries", "8",
            "-x", "1.5",
            "-y", "0.0",
            "-z", "0.26",
        ],
        output="screen",
    )

    ros_gz_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        arguments=[
            "/clock@rosgraph_msgs/msg/Clock[ignition.msgs.Clock",
            "/X3/imu@sensor_msgs/msg/Imu[ignition.msgs.IMU",
            "/X3/air_pressure@sensor_msgs/msg/FluidPressure[ignition.msgs.FluidPressure",
            "/X3/magnetometer@sensor_msgs/msg/MagneticField[ignition.msgs.Magnetometer",
            "/X3/camera_front/image@sensor_msgs/msg/Image[ignition.msgs.Image",
            "/X3/odometry@nav_msgs/msg/Odometry[ignition.msgs.Odometry",
            "/gazebo/command/motor_speed@actuator_msgs/msg/Actuators]ignition.msgs.Actuators",
        ],
        output="screen",
    )

    drone_commander = Node(
        package="covision_drone_spot_micro",
        executable="drone_velocity_commander",
        parameters=[{
            "base_throttle": 1000.0,
            "max_throttle": 1100.0,
            "roll_gain": 50.0,
            "pitch_gain": 50.0,
            "yaw_gain": 30.0,
            "throttle_gain": 100.0,
            "cmd_timeout_sec": 1.0,
        }],
        output="screen",
    )

    sensor_bridge_node = Node(
        package="covision_drone_spot_micro",
        executable="sensor_bridge",
        parameters=[{
            "raw_imu_topic": "/X3/imu",
            "raw_baro_topic": "/X3/air_pressure",
            "raw_mag_topic": "/X3/magnetometer",
            "raw_cam_topic": "/X3/camera_front/image",
            "raw_odom_topic": "/X3/odometry",
        }],
        output="screen",
    )

    motor_bridge = ExecuteProcess(
        cmd=["python3", "/home/quannh49/workspace/motor_bridge.py"],
        output="screen",
    )

    auto_arm = ExecuteProcess(
        cmd=[
            "ros2", "topic", "pub", "--once",
            "/drone/arm",
            "std_msgs/msg/Float64MultiArray",
            "{data: [1.0]}",
        ],
        output="screen",
    )

    # auto_hover = ExecuteProcess(
    #     cmd=[
    #         "ros2", "topic", "pub",
    #         "/cmd_vel",
    #         "geometry_msgs/msg/Twist",
    #         "{linear: {z: 1.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}",
    #         "-r", "10",
    #     ],
    #     output="screen",
    # )

    coordinator = ExecuteProcess(
        cmd=["python3", os.path.join(pkg, "scripts", "covision_coordinator.py")],
        output="screen",
    )

    return LaunchDescription([
        set_resource_path,
        set_gz_resource_path,
        set_plugin_path,
        set_gz_partition,
        set_ign_partition,
        gazebo_server,
        TimerAction(period=0.8, actions=[gazebo_gui]),
        TimerAction(period=2.0, actions=[ros_gz_bridge]),
        TimerAction(period=2.0, actions=[drone_commander]),
        TimerAction(period=2.0, actions=[sensor_bridge_node]),
        TimerAction(period=2.0, actions=[motor_bridge]),
        TimerAction(period=2.0, actions=[coordinator]),
        TimerAction(period=3.5, actions=[auto_arm]),
        # TimerAction(period=4.0, actions=[auto_hover]),
        TimerAction(period=4.5, actions=[spawn_drone]),
        TimerAction(period=6.5, actions=[spawn_spot]),
    ])