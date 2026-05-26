#include <chrono>
#include <memory>
#include <string>
#include <vector>
#include <cmath>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/float64_multi_array.hpp"
#include "geometry_msgs/msg/twist.hpp"
#include "geometry_msgs/msg/pose_stamped.hpp"

using namespace std::chrono_literals;

// ─────────────────────────────────────────────────────────────────
//  DroneVelocityCommander
//
//  Subscribes to /cmd_vel (Twist) and converts it into 4-rotor
//  velocity commands for the forward_velocity_controller.
//
//  Rotor layout (top-down view, X forward):
//
//          rotor_2 (CW, blue)    rotor_0 (CCW, blue)
//              (+x, +y)              (+x, -y)
//
//          rotor_1 (CCW, red)    rotor_3 (CW, red)
//              (-x, +y)              (-x, -y)
//
//  Sign convention:
//    CCW rotors (0, 1) → positive velocity = lift
//    CW  rotors (2, 3) → negative velocity = lift
// ─────────────────────────────────────────────────────────────────
class DroneVelocityCommander : public rclcpp::Node
{
public:
  DroneVelocityCommander()
  : Node("drone_velocity_commander"),
    base_throttle_(0.0),
    armed_(false)
  {
    // ── Parameters ─────────────────────────────────────────────
    this->declare_parameter<double>("base_throttle",    600.0);  // rad/s hover speed
    this->declare_parameter<double>("max_throttle",     900.0);  // rad/s hard ceiling
    this->declare_parameter<double>("roll_gain",         50.0);
    this->declare_parameter<double>("pitch_gain",        50.0);
    this->declare_parameter<double>("yaw_gain",          30.0);
    this->declare_parameter<double>("throttle_gain",    100.0);
    this->declare_parameter<double>("cmd_timeout_sec",    0.5);  // disarm if no cmd

    this->get_parameter("base_throttle",  base_throttle_);
    this->get_parameter("max_throttle",   max_throttle_);
    this->get_parameter("roll_gain",      roll_gain_);
    this->get_parameter("pitch_gain",     pitch_gain_);
    this->get_parameter("yaw_gain",       yaw_gain_);
    this->get_parameter("throttle_gain",  throttle_gain_);
    this->get_parameter("cmd_timeout_sec", cmd_timeout_sec_);

    // ── Publishers ──────────────────────────────────────────────
    rotor_cmd_pub_ = this->create_publisher<std_msgs::msg::Float64MultiArray>(
      "/forward_velocity_controller/commands", 10);

    // ── Subscribers ─────────────────────────────────────────────
    // Twist: linear.z = throttle | angular.x = roll | angular.y = pitch | angular.z = yaw
    cmd_vel_sub_ = this->create_subscription<geometry_msgs::msg::Twist>(
      "/cmd_vel", 10,
      std::bind(&DroneVelocityCommander::cmdVelCallback, this, std::placeholders::_1));

    // ── Arm / Disarm service (topic-based for simplicity) ───────
    arm_sub_ = this->create_subscription<std_msgs::msg::Float64MultiArray>(
      "/drone/arm", 1,
      [this](const std_msgs::msg::Float64MultiArray::SharedPtr msg) {
        if (!msg->data.empty() && msg->data[0] > 0.5) {
          armed_ = true;
          RCLCPP_INFO(this->get_logger(), "Drone ARMED");
        } else {
          armed_ = false;
          RCLCPP_INFO(this->get_logger(), "Drone DISARMED");
          publishZero();
        }
      });

    // ── Watchdog timer — stops rotors if cmd_vel goes silent ────
    watchdog_timer_ = this->create_wall_timer(
      100ms,
      std::bind(&DroneVelocityCommander::watchdogCallback, this));

    last_cmd_time_ = this->now();

    RCLCPP_INFO(this->get_logger(),
      "DroneVelocityCommander ready. Publish to /drone/arm [1.0] to arm.");
  }

private:
  // ── cmd_vel → rotor mixing ────────────────────────────────────
  void cmdVelCallback(const geometry_msgs::msg::Twist::SharedPtr msg)
  {
    last_cmd_time_ = this->now();

    if (!armed_) {
      RCLCPP_WARN_THROTTLE(this->get_logger(), *this->get_clock(), 2000,
        "Received cmd_vel but drone is NOT armed. Ignoring.");
      return;
    }

    const double throttle = base_throttle_ + msg->linear.z  * throttle_gain_;
    const double roll     = msg->angular.x * roll_gain_;
    const double pitch    = msg->angular.y * pitch_gain_;
    const double yaw      = msg->angular.z * yaw_gain_;

    // Quadrotor mixing matrix (X-frame):
    //   rotor_0 (+x, -y) CCW  → front-right
    //   rotor_1 (-x, +y) CCW  → rear-left
    //   rotor_2 (+x, +y) CW   → front-left
    //   rotor_3 (-x, -y) CW   → rear-right
    double w0 =  throttle - roll - pitch + yaw;  // front-right CCW
    double w1 =  throttle + roll + pitch + yaw;  // rear-left  CCW
    double w2 = -(throttle + roll - pitch - yaw); // front-left CW (negated)
    double w3 = -(throttle - roll + pitch - yaw); // rear-right CW (negated)

    // Clamp to safe range
    w0 = clamp(w0, -max_throttle_, max_throttle_);
    w1 = clamp(w1, -max_throttle_, max_throttle_);
    w2 = clamp(w2, -max_throttle_, max_throttle_);
    w3 = clamp(w3, -max_throttle_, max_throttle_);

    publishCommands(w0, w1, w2, w3);

    RCLCPP_DEBUG(this->get_logger(),
      "CMD → w0=%.1f  w1=%.1f  w2=%.1f  w3=%.1f", w0, w1, w2, w3);
  }

  // ── Watchdog: disarm if no cmd_vel received within timeout ────
  void watchdogCallback()
  {
    if (!armed_) return;

    auto elapsed = (this->now() - last_cmd_time_).seconds();
    if (elapsed > cmd_timeout_sec_) {
      RCLCPP_WARN_THROTTLE(this->get_logger(), *this->get_clock(), 2000,
        "cmd_vel timeout (%.2fs). Stopping rotors.", elapsed);
      publishZero();
    }
  }

  // ── Helpers ───────────────────────────────────────────────────
  void publishCommands(double w0, double w1, double w2, double w3)
  {
    std_msgs::msg::Float64MultiArray cmd;
    cmd.data = {w0, w1, w2, w3};
    rotor_cmd_pub_->publish(cmd);
  }

  void publishZero()
  {
    publishCommands(0.0, 0.0, 0.0, 0.0);
  }

  static double clamp(double v, double lo, double hi)
  {
    return std::max(lo, std::min(v, hi));
  }

  // ── Members ───────────────────────────────────────────────────
  rclcpp::Publisher<std_msgs::msg::Float64MultiArray>::SharedPtr rotor_cmd_pub_;
  rclcpp::Subscription<geometry_msgs::msg::Twist>::SharedPtr     cmd_vel_sub_;
  rclcpp::Subscription<std_msgs::msg::Float64MultiArray>::SharedPtr arm_sub_;
  rclcpp::TimerBase::SharedPtr watchdog_timer_;

  double base_throttle_;
  double max_throttle_;
  double roll_gain_;
  double pitch_gain_;
  double yaw_gain_;
  double throttle_gain_;
  double cmd_timeout_sec_;

  bool armed_;
  rclcpp::Time last_cmd_time_;
};

// ─────────────────────────────────────────────────────────────────
int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<DroneVelocityCommander>());
  rclcpp::shutdown();
  return 0;
}
