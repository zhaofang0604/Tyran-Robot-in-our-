#include <vector>
#include "robot_bringup/robot.h"
#include "robot_bringup/mbot_linux_serial.h"
using namespace std;

namespace robot
{
    // 里程计位姿协方差 - 增加不确定性以减少抖动
    boost::array<double, 36> odom_pose_covariance = {
        {1e-3, 0, 0, 0, 0, 0,      // x方向位置不确定性
        0, 1e-3, 0, 0, 0, 0,       // y方向位置不确定性
        0, 0, 1e6, 0, 0, 0,        // z方向(不使用)
        0, 0, 0, 1e6, 0, 0,        // roll(不使用)
        0, 0, 0, 0, 1e6, 0,        // pitch(不使用)
        0, 0, 0, 0, 0, 1e-1}};     // yaw角度不确定性
    // 里程计速度协方差
    boost::array<double, 36> odom_twist_covariance = {
        {1e-3, 0, 0, 0, 0, 0, 
        0, 1e-3, 0, 0, 0, 0, 
        0, 0, 1e6, 0, 0, 0, 
        0, 0, 0, 1e6, 0, 0, 
        0, 0, 0, 0, 1e6, 0, 
        0, 0, 0, 0, 0, 1e-1}};
    robot::robot():x_(0.0), y_(0.0), th_(0.0),vx_(0.0), vy_(0.0), vth_(0.0),sensFlag_(0),receFlag_(0) {}//构造函数
    robot::~robot(){}                                                                                   //析构函数
    /********************************************************
    函数功能：串口参数初始化、时间变量初始化、实例化发布对象
    入口参数：无
    出口参数：bool
    ********************************************************/
    bool robot::init()
    {
        // 串口初始化连接
        serialInit();
               
        ros::Time::init();
        current_time_ = ros::Time::now();
        last_time_ = ros::Time::now();
        
        // 定义发布里程计消息的名称
        pub_ = nh.advertise<nav_msgs::Odometry>("odom", 50);  
        // 定义发布 IMU 消息的名称
        imu_pub_ = nh.advertise<sensor_msgs::Imu>("imu/data", 50);
        
        return true;
    }

    /********************************************************
    函数功能：根据机器人线速度和角度计算机器人里程计
    入口参数：无
    出口参数：无
    ********************************************************/
    void robot::calcOdom()
    {
        ros::Time curr_time;
        curr_time = ros::Time::now();
        
        double dt = (curr_time - last_time_).toSec(); //间隔时间
        
        // 防止时间间隔异常(首次运行或时间跳变)
        if(dt > 1.0 || dt <= 0.0) {
            ROS_WARN("Abnormal time interval: %f, skipping odometry update", dt);
            last_time_ = curr_time;
            return;
        }
        
        // 使用当前姿态角 th_（来自下位机/IMU），
        // 仅用线速度积分平面位置，不再用角速度积分角度。
        double delta_x = (vx_ * cos(th_)) * dt;       // th_ 弧度制
        double delta_y = (vx_ * sin(th_)) * dt;

        // 位置累加
        x_ += delta_x;
        y_ += delta_y;
        
        // 将角度限制在 -π 到 +π 范围内
        while(th_ > M_PI) th_ -= 2 * M_PI;
        while(th_ < -M_PI) th_ += 2 * M_PI;
        
        last_time_ = curr_time;  

        //打印位姿调试信息(调试时启用)
        //ROS_INFO("Odom - x:%.3f, y:%.3f, th:%.3f, dt:%.3f", x_, y_, th_, dt);
    }
    /********************************************************
    函数功能：发布机器人里程计和TF
    入口参数：无
    出口参数：无
    ********************************************************/
    void robot::pubOdomAndTf()
    {
        current_time_ = ros::Time::now();
        
        // 发布TF - 使用统一的时间戳
        geometry_msgs::TransformStamped odom_trans;
        odom_trans.header.stamp = current_time_;
        odom_trans.header.frame_id = "odom";
        odom_trans.child_frame_id  = "base_footprint";

        geometry_msgs::Quaternion odom_quat;
        odom_quat = tf::createQuaternionMsgFromYaw(th_);
        odom_trans.transform.translation.x = x_;
        odom_trans.transform.translation.y = y_;
        odom_trans.transform.translation.z = 0.0;
        odom_trans.transform.rotation = odom_quat;
        
        odom_broadcaster_.sendTransform(odom_trans);

        // 发布里程计消息
        nav_msgs::Odometry msgl;
        msgl.header.stamp = current_time_;
        msgl.header.frame_id = "odom";

        msgl.pose.pose.position.x = x_;
        msgl.pose.pose.position.y = y_;
        msgl.pose.pose.position.z = 0.0;
        msgl.pose.pose.orientation = odom_quat;
        msgl.pose.covariance = odom_pose_covariance;

        msgl.child_frame_id = "base_footprint";
        msgl.twist.twist.linear.x = vx_;
        msgl.twist.twist.linear.y = vy_;
        msgl.twist.twist.angular.z = vth_;
        msgl.twist.covariance = odom_twist_covariance;
    
        pub_.publish(msgl);

        // 发布 IMU 消息（仅使用 yaw 角和角速度）
        sensor_msgs::Imu imu_msg;
        imu_msg.header.stamp = current_time_;
        imu_msg.header.frame_id = "base_footprint";

        // 姿态（只考虑绕 z 轴的 yaw）
        imu_msg.orientation = odom_quat;
        // 角速度（只考虑 z 轴）
        imu_msg.angular_velocity.x = 0.0;
        imu_msg.angular_velocity.y = 0.0;
        imu_msg.angular_velocity.z = vth_;
        // 线加速度未知，置 0
        imu_msg.linear_acceleration.x = 0.0;
        imu_msg.linear_acceleration.y = 0.0;
        imu_msg.linear_acceleration.z = 0.0;

        imu_pub_.publish(imu_msg);
    }
    /********************************************************
    函数功能：自定义deal，实现整合，并且发布TF变换和Odom
    入口参数：机器人线速度和角速度，调用上面三个函数
    出口参数：bool
    ********************************************************/
    bool robot::deal(double Left_vel, double right_vel)
    {
        // 向STM32发送对机器人的预期控制速度，以及预留信号控制位
        writeSpeed(Left_vel, right_vel, sensFlag_);
        
        // 从STM32读取机器人实际左右轮速(RPM)、角度，以及预留信号控制位
        if(!readSpeed(left_velnow, right_velnow, th_, receFlag_)) {
            // 读取失败，跳过本次更新
            return false;
        }
        
        // 角度单位自适应：若超过±pi，按度制转换为弧度
        if (th_ > M_PI || th_ < -M_PI) {
            th_ = th_ * (M_PI / 180.0);
        }

        // 连续化角度（避免跨越±pi导致跳变）
        static double th_last = 0.0;
        double diff = th_ - th_last;
        if (diff > M_PI) th_ -= 2.0 * M_PI;
        else if (diff < -M_PI) th_ += 2.0 * M_PI;
        th_last = th_;
        
        // 将STM32返回的轮速(RPM)转换为线速度(m/s)
        // RPM * 周长 / 60 = m/s
        double left_vel_ms = (left_velnow * circle) / 60.0;
        double right_vel_ms = (right_velnow * circle) / 60.0;
        
        // 根据左右轮实际速度计算机器人线速度和角速度
        // 差速驱动运动学模型
        const double wheel_base = 0.44;  // 两轮间距(m)
        vx_ = (left_vel_ms + right_vel_ms) / 2.0;  // 线速度
        vth_ = (right_vel_ms - left_vel_ms) / wheel_base;  // 角速度
        
        // 里程计计算（使用反馈速度和 IMU/下位机角度）
        calcOdom();
        // 发布TF变换和Odom
        pubOdomAndTf();
            
        return true;
    }
}
