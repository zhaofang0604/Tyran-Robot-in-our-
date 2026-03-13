#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
里程计测试脚本 - 验证修复后的里程计是否正常工作
"""

import rospy
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
import math
import time

class OdomTester:
    def __init__(self):
        rospy.init_node('odom_tester', anonymous=True)
        
        # 订阅里程计
        self.odom_sub = rospy.Subscriber('/odom', Odometry, self.odom_callback)
        # 发布速度命令
        self.cmd_pub = rospy.Publisher('/cmd_vel', Twist, queue_size=10)
        
        # 数据记录
        self.last_odom = None
        self.test_results = {
            'forward': {'position_change': 0, 'angular_change': 0},
            'backward': {'position_change': 0, 'angular_change': 0},
            'rotate_left': {'position_change': 0, 'angular_change': 0},
            'rotate_right': {'position_change': 0, 'angular_change': 0},
        }
        
        print("=" * 70)
        print("里程计测试工具 - 验证修复效果")
        print("=" * 70)
        print("\n此工具将测试以下运动:")
        print("  1. 前进 - 验证位置变化，角度应基本不变")
        print("  2. 后退 - 验证位置变化，角度应基本不变")
        print("  3. 左转 - 验证角度变化，位置变化应较小")
        print("  4. 右转 - 验证角度变化，位置变化应较小")
        print("\n等待5秒后开始测试...")
        time.sleep(5)
        
    def odom_callback(self, msg):
        """处理里程计数据"""
        self.last_odom = msg
        
    def get_yaw(self, quaternion):
        """从四元数获取yaw角"""
        siny_cosp = 2 * (quaternion.w * quaternion.z + quaternion.x * quaternion.y)
        cosy_cosp = 1 - 2 * (quaternion.y * quaternion.y + quaternion.z * quaternion.z)
        return math.atan2(siny_cosp, cosy_cosp)
    
    def get_position_distance(self, odom1, odom2):
        """计算两个里程计位置之间的距离"""
        dx = odom2.pose.pose.position.x - odom1.pose.pose.position.x
        dy = odom2.pose.pose.position.y - odom1.pose.pose.position.y
        return math.sqrt(dx*dx + dy*dy)
    
    def get_angle_difference(self, odom1, odom2):
        """计算两个里程计角度之间的差异"""
        yaw1 = self.get_yaw(odom1.pose.pose.orientation)
        yaw2 = self.get_yaw(odom2.pose.pose.orientation)
        diff = yaw2 - yaw1
        # 标准化到 -π 到 +π
        while diff > math.pi:
            diff -= 2 * math.pi
        while diff < -math.pi:
            diff += 2 * math.pi
        return abs(diff)
    
    def send_velocity(self, linear, angular, duration):
        """发送速度命令"""
        twist = Twist()
        twist.linear.x = linear
        twist.angular.z = angular
        
        rate = rospy.Rate(10)
        start_time = rospy.Time.now()
        
        while (rospy.Time.now() - start_time).to_sec() < duration:
            self.cmd_pub.publish(twist)
            rate.sleep()
        
        # 停止
        twist.linear.x = 0
        twist.angular.z = 0
        self.cmd_pub.publish(twist)
        
    def test_forward(self):
        """测试前进"""
        print("\n[测试 1/4] 前进测试...")
        print("  机器人将以0.2m/s前进2秒")
        
        # 等待获取初始里程计
        while self.last_odom is None and not rospy.is_shutdown():
            rospy.sleep(0.1)
        
        start_odom = self.last_odom
        
        # 前进
        self.send_velocity(0.2, 0.0, 2.0)
        rospy.sleep(1.0)  # 等待稳定
        
        end_odom = self.last_odom
        
        # 计算结果
        pos_change = self.get_position_distance(start_odom, end_odom)
        ang_change = self.get_angle_difference(start_odom, end_odom)
        
        self.test_results['forward']['position_change'] = pos_change
        self.test_results['forward']['angular_change'] = ang_change
        
        print(f"  ✓ 位置变化: {pos_change:.3f}m (期望: ~0.4m)")
        print(f"  ✓ 角度变化: {math.degrees(ang_change):.1f}° (期望: ~0°)")
        
        # 判断
        if 0.2 < pos_change < 0.6 and ang_change < math.radians(10):
            print("  ✅ 前进测试通过")
            return True
        else:
            print("  ❌ 前进测试失败 - 检查里程计数据")
            return False
    
    def test_backward(self):
        """测试后退"""
        print("\n[测试 2/4] 后退测试...")
        print("  机器人将以-0.2m/s后退2秒")
        
        start_odom = self.last_odom
        
        # 后退
        self.send_velocity(-0.2, 0.0, 2.0)
        rospy.sleep(1.0)
        
        end_odom = self.last_odom
        
        pos_change = self.get_position_distance(start_odom, end_odom)
        ang_change = self.get_angle_difference(start_odom, end_odom)
        
        self.test_results['backward']['position_change'] = pos_change
        self.test_results['backward']['angular_change'] = ang_change
        
        print(f"  ✓ 位置变化: {pos_change:.3f}m (期望: ~0.4m)")
        print(f"  ✓ 角度变化: {math.degrees(ang_change):.1f}° (期望: ~0°)")
        
        if 0.2 < pos_change < 0.6 and ang_change < math.radians(10):
            print("  ✅ 后退测试通过")
            return True
        else:
            print("  ❌ 后退测试失败")
            return False
    
    def test_rotate_left(self):
        """测试左转"""
        print("\n[测试 3/4] 左转测试...")
        print("  机器人将以0.5rad/s左转2秒")
        
        start_odom = self.last_odom
        
        # 左转
        self.send_velocity(0.0, 0.5, 2.0)
        rospy.sleep(1.0)
        
        end_odom = self.last_odom
        
        pos_change = self.get_position_distance(start_odom, end_odom)
        ang_change = self.get_angle_difference(start_odom, end_odom)
        
        self.test_results['rotate_left']['position_change'] = pos_change
        self.test_results['rotate_left']['angular_change'] = ang_change
        
        print(f"  ✓ 位置变化: {pos_change:.3f}m (期望: <0.1m)")
        print(f"  ✓ 角度变化: {math.degrees(ang_change):.1f}° (期望: ~57°)")
        
        if pos_change < 0.2 and math.radians(30) < ang_change < math.radians(90):
            print("  ✅ 左转测试通过")
            return True
        else:
            print("  ❌ 左转测试失败 - 角度变化可能不正确")
            return False
    
    def test_rotate_right(self):
        """测试右转"""
        print("\n[测试 4/4] 右转测试...")
        print("  机器人将以-0.5rad/s右转2秒")
        
        start_odom = self.last_odom
        
        # 右转
        self.send_velocity(0.0, -0.5, 2.0)
        rospy.sleep(1.0)
        
        end_odom = self.last_odom
        
        pos_change = self.get_position_distance(start_odom, end_odom)
        ang_change = self.get_angle_difference(start_odom, end_odom)
        
        self.test_results['rotate_right']['position_change'] = pos_change
        self.test_results['rotate_right']['angular_change'] = ang_change
        
        print(f"  ✓ 位置变化: {pos_change:.3f}m (期望: <0.1m)")
        print(f"  ✓ 角度变化: {math.degrees(ang_change):.1f}° (期望: ~57°)")
        
        if pos_change < 0.2 and math.radians(30) < ang_change < math.radians(90):
            print("  ✅ 右转测试通过")
            return True
        else:
            print("  ❌ 右转测试失败")
            return False
    
    def run_all_tests(self):
        """运行所有测试"""
        results = []
        
        results.append(self.test_forward())
        rospy.sleep(2.0)
        
        results.append(self.test_backward())
        rospy.sleep(2.0)
        
        results.append(self.test_rotate_left())
        rospy.sleep(2.0)
        
        results.append(self.test_rotate_right())
        
        # 总结
        print("\n" + "=" * 70)
        print("测试总结")
        print("=" * 70)
        
        passed = sum(results)
        total = len(results)
        
        print(f"\n通过: {passed}/{total} 项测试")
        
        if passed == total:
            print("\n✅ 所有测试通过！里程计工作正常。")
            print("   - 机器人可以正确前进、后退")
            print("   - 机器人可以正确左转、右转")
            print("   - 可以开始gmapping建图")
        else:
            print("\n⚠️  部分测试未通过，请检查:")
            if not results[0] or not results[1]:
                print("   - 线速度反馈可能有问题")
            if not results[2] or not results[3]:
                print("   - 角速度反馈可能有问题")
                print("   - 检查两轮间距参数(wheel_base=0.44m)")
        
        print("\n提示: 在RVIZ中观察机器人模型是否跟随这些运动正确移动")
        print("=" * 70)

if __name__ == '__main__':
    try:
        tester = OdomTester()
        tester.run_all_tests()
    except rospy.ROSInterruptException:
        pass
