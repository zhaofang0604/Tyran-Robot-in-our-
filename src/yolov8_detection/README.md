# YOLOv8目标检测for RealSense D435i

本包实现了基于YOLOv8的目标检测功能，集成RealSense D435i深度相机，可在RViz中实时查看检测结果。

## 功能特性

- 实时目标检测：使用YOLOv8模型进行实时物体识别
- RealSense集成：订阅RealSense D435i相机的彩色图像流
- RViz可视化：在RViz中同时显示原始图像、检测结果和深度图像
- 灵活配置：支持多种YOLOv8模型和自定义参数
- ROS消息发布：发布标准的vision_msgs/Detection2DArray消息

## 依赖安装

### 1. 系统依赖

确保已安装ROS和RealSense相关包：

```bash
sudo apt-get install ros-<distro>-realsense2-camera
```

### 2. Python依赖

运行安装脚本：

```bash
cd /home/sparks/mybot_ws/src/yolov8_detection
chmod +x install_dependencies.sh
./install_dependencies.sh
```

或手动安装：

```bash
pip3 install ultralytics opencv-python numpy
```

### 3. 编译工作空间

```bash
cd /home/sparks/mybot_ws
catkin_make
source devel/setup.bash
```

## 使用说明

您可以通过订阅`/yolov8/detections`话题来获取JSON格式的检测结果，或者在RViz中可视化检测图像。

示例代码（Python）：

```python
import rospy
import json
from std_msgs.msg import String

def detection_callback(msg):
    data = json.loads(msg.data)
    for det in data['detections']:
        print(f"检测到: {det['class_name']}, 置信度: {det['confidence']:.2f}")
        print(f"位置: ({det['bbox']['x1']}, {det['bbox']['y1']}) - ({det['bbox']['x2']}, {det['bbox']['y2']})")

rospy.init_node('detection_listener')
rospy.Subscriber('/yolov8/detections', String, detection_callback)
rospy.spin()
```

## 使用方法

### 方法1: 完整启动（推荐）

同时启动RealSense相机和YOLOv8检测，并打开RViz：

```bash
roslaunch yolov8_detection realsense_yolov8.launch
```

可选参数：
- `model_path`: YOLOv8模型路径（默认: yolov8n.pt）
- `confidence_threshold`: 检测置信度阈值（默认: 0.5）
- `device`: 运算设备，cpu或cuda（默认: cpu）
- `color_width`: 相机分辨率宽度（默认: 640）
- `color_height`: 相机分辨率高度（默认: 480）

示例：
```bash
# 使用更大的模型和GPU加速
roslaunch yolov8_detection realsense_yolov8.launch model_path:=yolov8m.pt device:=cuda

# 使用更高分辨率
roslaunch yolov8_detection realsense_yolov8.launch color_width:=1280 color_height:=720
```

### 方法2: 单独启动检测节点

如果RealSense相机已经在运行：

```bash
roslaunch yolov8_detection yolov8_detection.launch
```

### 方法3: 集成到现有launch文件

在您的机器人启动文件中添加：

```xml
<!-- 启动YOLOv8检测 -->
<include file="$(find yolov8_detection)/launch/yolov8_detection.launch">
    <arg name="model_path" value="yolov8n.pt" />
    <arg name="confidence_threshold" value="0.5" />
    <arg name="device" value="cpu" />
</include>
```

## ROS话题

### 订阅的话题

- `/camera/color/image_raw` (sensor_msgs/Image): 来自RealSense的彩色图像

### 发布的话题

- `/yolov8/detections` (std_msgs/String): 检测到的目标信息(JSON格式)
- `/yolov8/detection_image` (sensor_msgs/Image): 标注了检测框的结果图像

#### 检测结果JSON格式

```json
{
  "header": {
    "stamp": "时间戳",
    "frame_id": "坐标系ID"
  },
  "detections": [
    {
      "class_id": 0,
      "class_name": "person",
      "confidence": 0.95,
      "bbox": {
        "x1": 100.0,
        "y1": 150.0,
        "x2": 300.0,
        "y2": 450.0,
        "center_x": 200.0,
        "center_y": 300.0,
        "width": 200.0,
        "height": 300.0
      }
    }
  ]
}
```

## 在RViz中查看结果

启动后，RViz会自动打开并显示三个图像窗口：

1. **Camera Image**: 原始相机图像
2. **YOLOv8 Detection**: 带有检测框和标签的结果图像
3. **Depth Image**: 深度图像

您也可以手动添加Image显示：
1. 点击"Add"按钮
2. 选择"Image"
3. 设置Topic为`/yolov8/detection_image`

## YOLOv8模型选择

支持以下预训练模型（按速度和精度排序）：

| 模型 | 大小 | 速度 | 精度 | 适用场景 |
|------|------|------|------|----------|
| yolov8n.pt | 最小 | 最快 | 中等 | 实时检测、嵌入式设备 |
| yolov8s.pt | 小 | 快 | 良好 | 平衡性能 |
| yolov8m.pt | 中 | 中等 | 高 | 高精度需求 |
| yolov8l.pt | 大 | 慢 | 很高 | 离线处理 |
| yolov8x.pt | 最大 | 最慢 | 最高 | 最高精度需求 |

首次使用时，模型会自动下载到`~/.config/Ultralytics/models/`目录。

## 自定义模型

如果您训练了自己的YOLOv8模型：

```bash
roslaunch yolov8_detection yolov8_detection.launch model_path:=/path/to/your/custom_model.pt
```

## 性能优化

### 使用GPU加速

1. 安装CUDA和cuDNN
2. 安装PyTorch GPU版本：
   ```bash
   pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```
3. 启动时指定device为cuda：
   ```bash
   roslaunch yolov8_detection realsense_yolov8.launch device:=cuda
   ```

### 降低图像分辨率

降低分辨率可以提高处理速度：

```bash
roslaunch yolov8_detection realsense_yolov8.launch color_width:=320 color_height:=240
```

## 故障排除

### 1. 找不到相机

```bash
# 检查相机连接
rs-enumerate-devices

# 检查ROS话题
rostopic list | grep camera
```

### 2. 模型加载失败

确保网络连接正常，首次运行时需要下载模型。或手动下载模型：

```bash
python3 -c "from ultralytics import YOLO; model = YOLO('yolov8n.pt')"
```

### 3. 检测速度慢

- 使用更小的模型（yolov8n.pt）
- 降低图像分辨率
- 使用GPU加速

## 参数配置

配置文件位于`config/yolov8_params.yaml`，可根据需要修改：

```yaml
model_path: "yolov8n.pt"
confidence_threshold: 0.5  # 置信度阈值，范围0-1
iou_threshold: 0.45        # NMS IoU阈值
device: "cpu"              # cpu或cuda
```

## 支持的目标类别

YOLOv8预训练模型可以检测80种COCO数据集类别，包括：

- 人、动物（猫、狗、鸟等）
- 交通工具（汽车、自行车、飞机等）
- 日常物品（椅子、瓶子、杯子等）
- 电子设备（手机、电脑、键盘等）

完整类别列表请参考COCO数据集文档。

## 许可证

MIT License

## 作者

sparks

## 相关链接

- [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics)
- [RealSense ROS](https://github.com/IntelRealSense/realsense-ros)
