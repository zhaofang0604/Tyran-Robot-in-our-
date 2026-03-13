# YOLOv8目标检测快速开始指南

## 1. 安装依赖

```bash
# 进入包目录
cd /home/sparks/mybot_ws/src/yolov8_detection

# 运行安装脚本
./install_dependencies.sh
```

## 2. 编译工作空间

```bash
cd /home/sparks/mybot_ws
catkin_make
source devel/setup.bash
```

## 3. 启动系统

### 选项A: 完整启动（推荐）
同时启动RealSense相机、YOLOv8检测和RViz：

```bash
roslaunch yolov8_detection realsense_yolov8.launch
```

### 选项B: 单独启动YOLOv8检测
如果RealSense相机已经在运行：

```bash
roslaunch yolov8_detection yolov8_detection.launch
```

## 4. 在RViz中查看结果

启动后，RViz会显示三个图像窗口：
- **Camera Image**: 原始相机图像
- **YOLOv8 Detection**: 带检测框的结果图像 ⭐ 主要查看这个
- **Depth Image**: 深度图像

## 5. 查看检测数据

在新终端中运行示例监听器：

```bash
source /home/sparks/mybot_ws/devel/setup.bash
rosrun yolov8_detection detection_listener_example.py
```

或使用rostopic查看：

```bash
rostopic echo /yolov8/detections
```

## 6. 常用参数调整

### 使用更大的模型（更高精度）
```bash
roslaunch yolov8_detection realsense_yolov8.launch model_path:=yolov8m.pt
```

### 调整置信度阈值
```bash
roslaunch yolov8_detection realsense_yolov8.launch confidence_threshold:=0.7
```

### 使用GPU加速
```bash
roslaunch yolov8_detection realsense_yolov8.launch device:=cuda
```

### 组合参数
```bash
roslaunch yolov8_detection realsense_yolov8.launch \
    model_path:=yolov8m.pt \
    confidence_threshold:=0.6 \
    device:=cuda
```

## 7. 可用的YOLOv8模型

| 模型 | 速度 | 精度 | 适用场景 |
|------|------|------|----------|
| yolov8n.pt | ⚡⚡⚡ | ⭐⭐ | 实时检测（默认） |
| yolov8s.pt | ⚡⚡ | ⭐⭐⭐ | 平衡性能 |
| yolov8m.pt | ⚡ | ⭐⭐⭐⭐ | 高精度 |
| yolov8l.pt | 🐢 | ⭐⭐⭐⭐⭐ | 最高精度 |

## 8. 检测80种物体

YOLOv8可以检测以下类别的物体：

**人和动物**: person, cat, dog, horse, cow, sheep, bird, etc.

**交通工具**: car, bicycle, motorcycle, bus, truck, train, boat, airplane

**日常物品**: chair, table, bottle, cup, fork, knife, spoon, bowl

**电子设备**: laptop, mouse, keyboard, cell phone, tv, remote

等等... 共80种COCO数据集类别

## 9. 故障排除

### 相机未连接
```bash
# 检查相机
rs-enumerate-devices

# 重新插拔USB
```

### 模型下载失败
```bash
# 手动下载模型
python3 -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
```

### 检测太慢
- 使用yolov8n.pt（最快）
- 降低分辨率
- 使用GPU

## 10. 集成到您的机器人

在您现有的launch文件中添加：

```xml
<!-- YOLOv8目标检测 -->
<include file="$(find yolov8_detection)/launch/yolov8_detection.launch">
    <arg name="model_path" value="yolov8n.pt" />
    <arg name="confidence_threshold" value="0.5" />
</include>
```

## 需要帮助?

查看完整文档: [README.md](README.md)
