#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rospy
import cv2
import numpy as np
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge, CvBridgeError
import json

try:
    from ultralytics import YOLO
except ImportError:
    rospy.logerr("Ultralytics YOLOv8 not installed. Please install it using: pip install ultralytics")
    exit(1)


class YOLOv8Detector:
    """YOLOv8目标检测节点，订阅RealSense相机图像并发布检测结果"""
    
    def __init__(self):
        # 初始化ROS节点
        rospy.init_node('yolov8_detector', anonymous=True)
        
        # 参数配置
        self.model_path = rospy.get_param('~model_path', 'yolov8n.pt')  # 模型路径
        self.confidence_threshold = rospy.get_param('~confidence_threshold', 0.5)  # 置信度阈值
        self.iou_threshold = rospy.get_param('~iou_threshold', 0.45)  # NMS IoU阈值
        self.image_topic = rospy.get_param('~image_topic', '/camera/color/image_raw')  # 输入图像话题
        self.detection_topic = rospy.get_param('~detection_topic', '/yolov8/detections')  # 检测结果话题
        self.result_image_topic = rospy.get_param('~result_image_topic', '/yolov8/detection_image')  # 结果图像话题
        self.device = rospy.get_param('~device', 'cpu')  # 设备选择：'cpu' 或 'cuda'
        
        # 初始化CV Bridge
        self.bridge = CvBridge()
        
        # 加载YOLOv8模型
        rospy.loginfo(f"Loading YOLOv8 model from: {self.model_path}")
        try:
            self.model = YOLO(self.model_path)
            rospy.loginfo("YOLOv8 model loaded successfully!")
        except Exception as e:
            rospy.logerr(f"Failed to load YOLOv8 model: {e}")
            exit(1)
        
        # 发布器
        self.detection_pub = rospy.Publisher(self.detection_topic, String, queue_size=10)
        self.image_pub = rospy.Publisher(self.result_image_topic, Image, queue_size=10)
        
        # 订阅器
        self.image_sub = rospy.Subscriber(self.image_topic, Image, self.image_callback, queue_size=1)
        
        rospy.loginfo(f"YOLOv8 Detector initialized")
        rospy.loginfo(f"Subscribing to: {self.image_topic}")
        rospy.loginfo(f"Publishing detections to: {self.detection_topic}")
        rospy.loginfo(f"Publishing result images to: {self.result_image_topic}")
        
    def image_callback(self, msg):
        """图像回调函数"""
        try:
            # 转换ROS图像消息为OpenCV格式
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except CvBridgeError as e:
            rospy.logerr(f"CV Bridge Error: {e}")
            return
        
        # 执行YOLOv8检测
        results = self.model.predict(
            source=cv_image,
            conf=self.confidence_threshold,
            iou=self.iou_threshold,
            device=self.device,
            verbose=False
        )
        
        # 创建检测结果消息 (JSON格式)
        detections_list = []
        
        # 处理检测结果
        if len(results) > 0:
            result = results[0]
            boxes = result.boxes
            
            # 在图像上绘制检测框
            annotated_image = result.plot()
            
            # 处理每个检测框
            for box in boxes:
                # 获取边界框信息
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                confidence = float(box.conf[0].cpu().numpy())
                class_id = int(box.cls[0].cpu().numpy())
                class_name = self.model.names[class_id]
                
                # 创建检测字典
                detection = {
                    'class_id': class_id,
                    'class_name': class_name,
                    'confidence': confidence,
                    'bbox': {
                        'x1': float(x1),
                        'y1': float(y1),
                        'x2': float(x2),
                        'y2': float(y2),
                        'center_x': float((x1 + x2) / 2),
                        'center_y': float((y1 + y2) / 2),
                        'width': float(x2 - x1),
                        'height': float(y2 - y1)
                    }
                }
                
                detections_list.append(detection)
                
                # 打印检测信息
                rospy.loginfo(f"Detected: {class_name} (confidence: {confidence:.2f})")
            
            # 发布检测结果（JSON格式）
            detection_msg = String()
            detection_msg.data = json.dumps({
                'header': {
                    'stamp': str(msg.header.stamp),
                    'frame_id': msg.header.frame_id
                },
                'detections': detections_list
            })
            self.detection_pub.publish(detection_msg)
            
            # 发布带有检测框的图像
            try:
                result_msg = self.bridge.cv2_to_imgmsg(annotated_image, encoding='bgr8')
                result_msg.header = msg.header
                self.image_pub.publish(result_msg)
            except CvBridgeError as e:
                rospy.logerr(f"Failed to publish result image: {e}")
        else:
            # 即使没有检测到对象，也发布原始图像
            self.image_pub.publish(msg)
            
    def run(self):
        """运行节点"""
        rospy.loginfo("YOLOv8 Detector is running...")
        rospy.spin()


if __name__ == '__main__':
    try:
        detector = YOLOv8Detector()
        detector.run()
    except rospy.ROSInterruptException:
        rospy.loginfo("YOLOv8 Detector node terminated.")
