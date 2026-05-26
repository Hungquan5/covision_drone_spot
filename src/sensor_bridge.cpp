#include <memory>
#include <string>

#include "rclcpp/rclcpp.hpp"

// ROS2 message types matching the drone's sensors
#include "sensor_msgs/msg/imu.hpp"
#include "sensor_msgs/msg/fluid_pressure.hpp"
#include "sensor_msgs/msg/magnetic_field.hpp"
#include "sensor_msgs/msg/image.hpp"
#include "sensor_msgs/msg/camera_info.hpp"
#include "nav_msgs/msg/odometry.hpp"
#include "geometry_msgs/msg/pose_stamped.hpp"

// ─────────────────────────────────────────────────────────────────
//  SensorBridge
//
//  Gazebo Fortress publishes sensor data on its own topic namespace.
//  ros_ign_bridge handles the transport-level conversion, but this
//  node re-stamps, validates, and re-publishes the data on clean
//  ROS2 topic names so the rest of your stack (EKF, planner, etc.)
//  has a single consistent interface.
//
//  Sensor → ROS2 topic mapping:
//    IMU          /imu/data           (sensor_msgs/Imu)
//    Barometer    /air_pressure       (sensor_msgs/FluidPressure)
//    Magnetometer /magnetic_field     (sensor_msgs/MagneticField)
//    Camera       /camera/image_raw   (sensor_msgs/Image)
//    Odometry     /odom               (nav_msgs/Odometry)   [from Gazebo ground truth]
// ─────────────────────────────────────────────────────────────────
class SensorBridge : public rclcpp::Node
{
public:
  SensorBridge()
  : Node("sensor_bridge")
  {
    // ── Parameters ─────────────────────────────────────────────
    this->declare_parameter<std::string>("frame_id_imu",    "base_link");
    this->declare_parameter<std::string>("frame_id_baro",   "base_link");
    this->declare_parameter<std::string>("frame_id_mag",    "base_link");
    this->declare_parameter<std::string>("frame_id_cam",    "camera_link");
    this->declare_parameter<std::string>("frame_id_odom",   "odom");

    // Raw topics coming from ros_ign_bridge (Gazebo side)
    this->declare_parameter<std::string>("raw_imu_topic",   "/X3/imu");
    this->declare_parameter<std::string>("raw_baro_topic",  "/X3/air_pressure");
    this->declare_parameter<std::string>("raw_mag_topic",   "/X3/magnetometer");
    this->declare_parameter<std::string>("raw_cam_topic",   "/X3/camera_front/image");
    this->declare_parameter<std::string>("raw_odom_topic",  "/X3/odometry");

    std::string raw_imu   = this->get_parameter("raw_imu_topic").as_string();
    std::string raw_baro  = this->get_parameter("raw_baro_topic").as_string();
    std::string raw_mag   = this->get_parameter("raw_mag_topic").as_string();
    std::string raw_cam   = this->get_parameter("raw_cam_topic").as_string();
    std::string raw_odom  = this->get_parameter("raw_odom_topic").as_string();

    frame_imu_  = this->get_parameter("frame_id_imu").as_string();
    frame_baro_ = this->get_parameter("frame_id_baro").as_string();
    frame_mag_  = this->get_parameter("frame_id_mag").as_string();
    frame_cam_  = this->get_parameter("frame_id_cam").as_string();
    frame_odom_ = this->get_parameter("frame_id_odom").as_string();

    // ── Publishers (clean ROS2 topics) ─────────────────────────
    imu_pub_   = this->create_publisher<sensor_msgs::msg::Imu>         ("/imu/data",          10);
    baro_pub_  = this->create_publisher<sensor_msgs::msg::FluidPressure>("/air_pressure",      10);
    mag_pub_   = this->create_publisher<sensor_msgs::msg::MagneticField>("/magnetic_field",    10);
    cam_pub_   = this->create_publisher<sensor_msgs::msg::Image>        ("/camera/image_raw",  10);
    odom_pub_  = this->create_publisher<nav_msgs::msg::Odometry>        ("/odom",              10);
    pose_pub_  = this->create_publisher<geometry_msgs::msg::PoseStamped>("/drone/pose",        10);

    // ── Subscribers (raw Gazebo topics) ────────────────────────
    imu_sub_ = this->create_subscription<sensor_msgs::msg::Imu>(
      raw_imu, 10,
      std::bind(&SensorBridge::imuCallback, this, std::placeholders::_1));

    baro_sub_ = this->create_subscription<sensor_msgs::msg::FluidPressure>(
      raw_baro, 10,
      std::bind(&SensorBridge::baroCallback, this, std::placeholders::_1));

    mag_sub_ = this->create_subscription<sensor_msgs::msg::MagneticField>(
      raw_mag, 10,
      std::bind(&SensorBridge::magCallback, this, std::placeholders::_1));

    cam_sub_ = this->create_subscription<sensor_msgs::msg::Image>(
      raw_cam, 10,
      std::bind(&SensorBridge::camCallback, this, std::placeholders::_1));

    odom_sub_ = this->create_subscription<nav_msgs::msg::Odometry>(
      raw_odom, 10,
      std::bind(&SensorBridge::odomCallback, this, std::placeholders::_1));

    RCLCPP_INFO(this->get_logger(), "SensorBridge started.");
    RCLCPP_INFO(this->get_logger(), "  IMU:         %s → /imu/data",       raw_imu.c_str());
    RCLCPP_INFO(this->get_logger(), "  Barometer:   %s → /air_pressure",   raw_baro.c_str());
    RCLCPP_INFO(this->get_logger(), "  Magnetometer:%s → /magnetic_field", raw_mag.c_str());
    RCLCPP_INFO(this->get_logger(), "  Camera:      %s → /camera/image_raw", raw_cam.c_str());
    RCLCPP_INFO(this->get_logger(), "  Odometry:    %s → /odom",           raw_odom.c_str());
  }

private:
  // ── IMU ───────────────────────────────────────────────────────
  // Re-stamps and sets the correct frame_id.
  // The X3 SDF disables orientation (enable_orientation=0),
  // so we only forward angular_velocity and linear_acceleration.
  void imuCallback(const sensor_msgs::msg::Imu::SharedPtr msg)
  {
    auto out = *msg;
    out.header.stamp    = this->now();
    out.header.frame_id = frame_imu_;

    // Mark orientation as invalid (covariance[0] = -1 per REP-145)
    out.orientation_covariance[0] = -1.0;

    imu_pub_->publish(out);

    RCLCPP_DEBUG(this->get_logger(),
      "IMU  ang_vel=[%.3f %.3f %.3f]  lin_acc=[%.3f %.3f %.3f]",
      out.angular_velocity.x, out.angular_velocity.y, out.angular_velocity.z,
      out.linear_acceleration.x, out.linear_acceleration.y, out.linear_acceleration.z);
  }

  // ── Barometer ─────────────────────────────────────────────────
  // Converts Gazebo air pressure (Pa) and re-stamps.
  void baroCallback(const sensor_msgs::msg::FluidPressure::SharedPtr msg)
  {
    auto out = *msg;
    out.header.stamp    = this->now();
    out.header.frame_id = frame_baro_;

    baro_pub_->publish(out);

    RCLCPP_DEBUG(this->get_logger(),
      "BARO  pressure=%.2f Pa", out.fluid_pressure);
  }

  // ── Magnetometer ──────────────────────────────────────────────
  void magCallback(const sensor_msgs::msg::MagneticField::SharedPtr msg)
  {
    auto out = *msg;
    out.header.stamp    = this->now();
    out.header.frame_id = frame_mag_;

    mag_pub_->publish(out);

    RCLCPP_DEBUG(this->get_logger(),
      "MAG  [%.6f %.6f %.6f] T",
      out.magnetic_field.x, out.magnetic_field.y, out.magnetic_field.z);
  }

  // ── Camera ────────────────────────────────────────────────────
  // Passes through the raw image and corrects the frame_id.
  // Resolution from SDF: 320×240 RGB8, 20 Hz
  void camCallback(const sensor_msgs::msg::Image::SharedPtr msg)
  {
    auto out = *msg;
    out.header.stamp    = this->now();
    out.header.frame_id = frame_cam_;

    cam_pub_->publish(out);
  }

  // ── Odometry (ground truth from Gazebo) ───────────────────────
  // Also publishes a PoseStamped on /drone/pose for easy visualization.
  void odomCallback(const nav_msgs::msg::Odometry::SharedPtr msg)
  {
    auto out = *msg;
    out.header.stamp    = this->now();
    out.header.frame_id = frame_odom_;
    out.child_frame_id  = frame_imu_;

    odom_pub_->publish(out);

    // Derive a clean PoseStamped for rviz / planner
    geometry_msgs::msg::PoseStamped pose;
    pose.header = out.header;
    pose.pose   = out.pose.pose;
    pose_pub_->publish(pose);

    RCLCPP_DEBUG(this->get_logger(),
      "ODOM  pos=[%.2f %.2f %.2f]",
      out.pose.pose.position.x,
      out.pose.pose.position.y,
      out.pose.pose.position.z);
  }

  // ── Publishers ────────────────────────────────────────────────
  rclcpp::Publisher<sensor_msgs::msg::Imu>::SharedPtr          imu_pub_;
  rclcpp::Publisher<sensor_msgs::msg::FluidPressure>::SharedPtr baro_pub_;
  rclcpp::Publisher<sensor_msgs::msg::MagneticField>::SharedPtr mag_pub_;
  rclcpp::Publisher<sensor_msgs::msg::Image>::SharedPtr         cam_pub_;
  rclcpp::Publisher<nav_msgs::msg::Odometry>::SharedPtr         odom_pub_;
  rclcpp::Publisher<geometry_msgs::msg::PoseStamped>::SharedPtr pose_pub_;

  // ── Subscribers ───────────────────────────────────────────────
  rclcpp::Subscription<sensor_msgs::msg::Imu>::SharedPtr          imu_sub_;
  rclcpp::Subscription<sensor_msgs::msg::FluidPressure>::SharedPtr baro_sub_;
  rclcpp::Subscription<sensor_msgs::msg::MagneticField>::SharedPtr mag_sub_;
  rclcpp::Subscription<sensor_msgs::msg::Image>::SharedPtr         cam_sub_;
  rclcpp::Subscription<nav_msgs::msg::Odometry>::SharedPtr         odom_sub_;

  // ── Frame IDs ─────────────────────────────────────────────────
  std::string frame_imu_, frame_baro_, frame_mag_, frame_cam_, frame_odom_;
};

// ─────────────────────────────────────────────────────────────────
int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<SensorBridge>());
  rclcpp::shutdown();
  return 0;
}
