#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
YOLOv8检测结果监听示例
订阅YOLOv8检测话题并打印检测结果
"""

import rospy
import json
from std_msgs.msg import String


def detection_callback(msg):
    """处理检测结果的回调函数"""
    try:
        # 解析JSON数据
        data = json.loads(msg.data)
        
        # 获取检测数量
        num_detections = len(data['detections'])
        
        if num_detections > 0:
            rospy.loginfo(f"检测到 {num_detections} 个目标:")
            
            # 遍历每个检测结果
            for i, det in enumerate(data['detections'], 1):
                class_name = det['class_name']
                confidence = det['confidence']
                bbox = det['bbox']
                
                rospy.loginfo(f"  [{i}] {class_name}")
                rospy.loginfo(f"      置信度: {confidence:.2f}")
                rospy.loginfo(f"      位置: ({bbox['x1']:.0f}, {bbox['y1']:.0f}) -> ({bbox['x2']:.0f}, {bbox['y2']:.0f})")
                rospy.loginfo(f"      中心: ({bbox['center_x']:.0f}, {bbox['center_y']:.0f})")
                rospy.loginfo(f"      尺寸: {bbox['width']:.0f} x {bbox['height']:.0f}")
        else:
            rospy.loginfo("当前帧未检测到目标")
            
    except json.JSONDecodeError as e:
        rospy.logerr(f"JSON解析错误: {e}")
    except Exception as e:
        rospy.logerr(f"处理检测结果时出错: {e}")


def main():
    # 初始化ROS节点
    rospy.init_node('detection_listener', anonymous=True)
    
    rospy.loginfo("YOLOv8检测结果监听器已启动")
    rospy.loginfo("订阅话题: /yolov8/detections")
    
    # 订阅检测结果话题
    rospy.Subscriber('/yolov8/detections', String, detection_callback)
    
    # 保持节点运行
    rospy.spin()


if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        rospy.loginfo("检测监听器节点已停止")
