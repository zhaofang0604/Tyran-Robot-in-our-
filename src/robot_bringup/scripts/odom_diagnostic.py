#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rospy
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
import math
import time

class OdomDiagnostic:
    def __init__(self):
        rospy.init_node('odom_diagnostic', anonymous=True)
        
        self.odom_sub = rospy.Subscriber('/odom', Odometry, self.odom_callback)
        self.cmd_pub = rospy.Publisher('/cmd_vel', Twist, queue_size=10)
        
        self.last_angle = None
        self.angle_changes = []
        self.position_changes = []
        
        print("=" * 60)
        print("里程计诊断工具 - 角度数据分析")
        print("=" * 60)
        print("\n等待里程计数据...")
        
    def odom_callback(self, msg):
        """处理里程计数据"""
        # 获取当前位姿
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y
        
        # 从四元数获取yaw角度
        quaternion = msg.pose.pose.orientation
        siny_cosp = 2 * (quaternion.w * quaternion.z + quaternion.x * quaternion.y)
        cosy_cosp = 1 - 2 * (quaternion.y * quaternion.y + quaternion.z * quaternion.z)
        yaw = math.atan2(siny_cosp, cosy_cosp)
        
        # 获取角速度
        angular_z = msg.twist.twist.angular.z
        
        # 记录角度变化
        if self.last_angle is not None:
            angle_diff = yaw - self.last_angle
            # 处理角度跳变
            if angle_diff > math.pi:
                angle_diff -= 2 * math.pi
            elif angle_diff < -math.pi:
                angle_diff += 2 * math.pi
            
            self.angle_changes.append(angle_diff)
            if len(self.angle_changes) > 100:
                self.angle_changes.pop(0)
        
        self.last_angle = yaw
        
        # 打印当前状态
        print(f"\r位置: x={x:7.3f} y={y:7.3f} | "
              f"角度: {math.degrees(yaw):7.2f}° ({yaw:6.3f}rad) | "
              f"角速度: {angular_z:6.3f}rad/s", end='')
    
    def test_forward(self):
        """测试前进"""
        print("\n\n测试1: 前进运动")
        print("-" * 60)
        cmd = Twist()
        cmd.linear.x = 0.2
        
        for i in range(30):
            self.cmd_pub.publish(cmd)
            time.sleep(0.1)
        
        # 停止
        cmd.linear.x = 0.0
        self.cmd_pub.publish(cmd)
        time.sleep(1)
        
        print("\n前进测试完成")
    
    def test_rotation(self):
        """测试转向"""
        print("\n\n测试2: 原地转向")
        print("-" * 60)
        print("开始转向测试...")
        
        cmd = Twist()
        cmd.angular.z = 0.5
        
        start_angle = self.last_angle
        
        for i in range(50):
            self.cmd_pub.publish(cmd)
            time.sleep(0.1)
        
        # 停止
        cmd.angular.z = 0.0
        self.cmd_pub.publish(cmd)
        time.sleep(1)
        
        if start_angle is not None and self.last_angle is not None:
            total_rotation = self.last_angle - start_angle
            if total_rotation > math.pi:
                total_rotation -= 2 * math.pi
            elif total_rotation < -math.pi:
                total_rotation += 2 * math.pi
            
            print(f"\n转向测试完成")
            print(f"起始角度: {math.degrees(start_angle):.2f}°")
            print(f"结束角度: {math.degrees(self.last_angle):.2f}°")
            print(f"总转动: {math.degrees(total_rotation):.2f}°")
            
            if abs(total_rotation) < 0.1:
                print("⚠️  警告: 角度几乎没有变化!")
                print("    可能的问题:")
                print("    1. 硬件角度数据单位不正确")
                print("    2. 角度数据未正确更新")
                print("    3. 需要启用角速度累加")
            else:
                print("✓ 角度数据正常更新")
    
    def analyze_data(self):
        """分析收集的数据"""
        print("\n\n数据分析")
        print("=" * 60)
        
        if len(self.angle_changes) > 0:
            max_change = max(self.angle_changes)
            min_change = min(self.angle_changes)
            avg_change = sum(self.angle_changes) / len(self.angle_changes)
            
            print(f"角度变化统计 (采样数: {len(self.angle_changes)}):")
            print(f"  最大变化: {math.degrees(max_change):.4f}°")
            print(f"  最小变化: {math.degrees(min_change):.4f}°")
            print(f"  平均变化: {math.degrees(avg_change):.4f}°")
            
            # 判断是否有跳变
            large_jumps = [abs(c) for c in self.angle_changes if abs(c) > 0.1]
            if large_jumps:
                print(f"  检测到 {len(large_jumps)} 次大幅跳变")
                print("  ⚠️  可能存在角度数据抖动问题")
        else:
            print("没有收集到足够的数据")
    
    def run(self):
        """运行诊断测试"""
        try:
            # 等待里程计数据
            print("等待里程计数据...")
            timeout = time.time() + 5
            while self.last_angle is None and time.time() < timeout:
                time.sleep(0.1)
            
            if self.last_angle is None:
                print("\n❌ 错误: 未接收到里程计数据")
                print("请确保:")
                print("1. robot_bringup节点正在运行")
                print("2. /odom话题正在发布")
                return
            
            print("\n✓ 开始接收里程计数据")
            time.sleep(2)
            
            # 运行测试
            self.test_forward()
            time.sleep(2)
            self.test_rotation()
            time.sleep(2)
            
            # 分析数据
            self.analyze_data()
            
            print("\n\n诊断建议:")
            print("=" * 60)
            if self.last_angle is not None:
                print("如果角度数据没有正常更新:")
                print("1. 检查ODOM_DEBUG_GUIDE.md文档")
                print("2. 确认硬件角度数据单位")
                print("3. 考虑启用角速度累加模式")
                print("\n修复方法请参考: ~/mybot_ws/ODOM_DEBUG_GUIDE.md")
            
        except rospy.ROSInterruptException:
            pass
        except KeyboardInterrupt:
            print("\n\n测试被用户中断")
        finally:
            # 停止机器人
            cmd = Twist()
            self.cmd_pub.publish(cmd)

if __name__ == '__main__':
    try:
        diagnostic = OdomDiagnostic()
        diagnostic.run()
    except rospy.ROSInterruptException:
        pass
