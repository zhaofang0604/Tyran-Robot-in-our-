#include "robot_bringup/robot.h"

// 声明指针变量myrobot_ptr
robot::robot* myrobot_ptr = nullptr;

double RobotV_ = 0;
double RobotYawRate_ = 0;
double circle = 0.534;
double D = 0.44 ;//两轮间距m
double Left_vel=00.0;
double right_vel=00.0;
double Left_velset=00.0;
double right_velset=00.0;

// 速度控制消息的回调函数
void cmdCallback(const geometry_msgs::Twist& msg)
{
    RobotV_  = msg.linear.x * 1; //m/s
    RobotYawRate_ = msg.angular.z; //rad/s

    // 将转换好的小车速度分量为左右轮速度m/s
    Left_vel = RobotV_ - 0.5f * RobotYawRate_ * D;
    right_vel = RobotV_ + 0.5f * RobotYawRate_ * D;

    // m/s*60/周长=RPM
    Left_velset = (Left_vel * 60) / circle;
    right_velset = (right_vel * 60) / circle;   
}
    
int main(int argc, char** argv)
{
    //初始化ROS节点
    ros::init(argc, argv, "robot_bringup");

    ros::NodeHandle nh;
    
    //初始化robot
    robot::robot myrobot;
    myrobot_ptr = &myrobot;

    if(!myrobot.init())
            ROS_ERROR("myrobot initialized failed.");
        ROS_INFO("myrobot initialized successful.");
         
    //订阅cmd_vel
    ros::Subscriber sub = nh.subscribe("cmd_vel", 50, cmdCallback);

    //循环运行
    ros::Rate loop_rate(50);
    while (ros::ok()) 
    {
        ros::spinOnce();
        // 机器人控制
        myrobot.deal(Left_velset, right_velset);
        loop_rate.sleep();
    }

    return 0;
}
