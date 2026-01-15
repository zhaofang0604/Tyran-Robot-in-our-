# Tyran 移动机器人使用说明

> 实验室 Tyran 移动机器人 ROS 功能包集合，包含 SLAM 建图、自主导航、目标检测等功能

[![ROS Version](https://img.shields.io/badge/ROS-Noetic-blue.svg)](http://wiki.ros.org/noetic)
[![Platform](https://img.shields.io/badge/Platform-Ubuntu%2020.04-orange.svg)](https://ubuntu.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## 📋 目录

- [项目简介](#项目简介)
- [已实现功能](#已实现功能)
- [环境要求](#环境要求)
- [快速开始](#快速开始)
- [功能模块详解](#功能模块详解)
  - [1. SLAM 建图](#1-slam-建图)
  - [2. 机器人导航](#2-机器人导航)
  - [3. YOLOv8 目标检测](#3-yolov8-目标检测)
  - [4. 语义相机](#4-语义相机)
- [GUI 操作界面](#gui-操作界面)
- [常见问题及解决方案](#常见问题及解决方案)
- [参数配置说明](#参数配置说明)
- [项目结构](#项目结构)
- [贡献指南](#贡献指南)

---

## 项目简介

本项目是基于 ROS Noetic 的移动机器人完整解决方案，集成了 SLAM 建图、自主导航、视觉识别等功能。适用于室内环境的移动机器人研究和应用开发。

**主要特性：**
- 🗺️ 支持 Gmapping 和 Cartographer 两种 SLAM 算法
- 🧭 基于 move_base 的自主导航系统
- 👁️ YOLOv8 实时目标检测
- 🎮 图形化操作界面（GUI）
- 🔧 易于配置和扩展

---

## 已实现功能

| 功能模块 | 说明 | 状态 |
|---------|------|------|
| **Gmapping 建图** | 基于激光雷达的 2D SLAM | ✅ 完成 |
| **Cartographer 建图** | 高精度 2D SLAM（适合长走廊） | ✅ 完成 |
| **机器人导航** | 基于 AMCL 定位和 move_base 导航 | ✅ 完成 |
| **YOLOv8 目标检测** | 基于 RealSense D435 的实时检测 | ✅ 完成 |
| **语义相机** | 基于 DeepLab 和 ORB-SLAM2 | ⚠️ 性能受限 |
| **GUI 控制界面** | 一键启动各功能模块 | ✅ 完成 |

---

## 环境要求

### 硬件要求
- 机器人平台：Tyran 移动底盘
- 激光雷达：RPLidar A1/A2/A3
- 深度相机：Intel RealSense D435
- 计算平台：机载电脑（推荐 Intel i5 及以上）

### 软件环境
- 操作系统：Ubuntu 20.04 LTS
- ROS 版本：ROS Noetic
- Python 版本：Python 3.8+
- 依赖包：
  - `ros-noetic-gmapping`
  - `ros-noetic-cartographer-ros`
  - `ros-noetic-navigation`
  - `ros-noetic-amcl`
  - `ros-noetic-move-base`
  - `ultralytics` (YOLOv8)

---

## 快速开始

### 1. 克隆仓库

```bash
cd ~
git clone https://github.com/zhaofang0604/Tyran-Robot-in-our-lab.git mybot_ws
cd mybot_ws
```

### 2. 安装依赖

```bash
# 安装 ROS 依赖
sudo apt update
sudo apt install -y ros-noetic-gmapping \
                    ros-noetic-cartographer-ros \
                    ros-noetic-navigation \
                    ros-noetic-amcl \
                    ros-noetic-move-base \
                    ros-noetic-teleop-twist-keyboard

# 安装 YOLOv8 依赖
cd src/yolov8_detection
chmod +x install_dependencies.sh
./install_dependencies.sh
```

### 3. 编译工作空间

```bash
cd ~/mybot_ws
catkin_make
source devel/setup.bash
```

### 4. 启动 GUI 控制界面（推荐）

```bash
# 双击桌面上的"机器人控制中心"图标
# 或在终端运行：
cd ~/mybot_ws
./start_gui.sh
```

---

## 功能模块详解

## 1. SLAM 建图

### 1.1 Gmapping 算法建图

Gmapping 是基于粒子滤波的 SLAM 算法，适用于中小规模环境建图。

#### 启动步骤

**步骤 1：启动机器人使能**
```bash
cd ~/mybot_ws
source ./devel/setup.bash
roslaunch robot_bringup robot_bringup.launch
```

**步骤 2：开启 Gmapping 建图**
```bash
# 新开终端
cd ~/mybot_ws
source ./devel/setup.bash
roslaunch my_slam_gmapping gmapping_slam.launch
```

**步骤 3：开启键盘控制节点**
```bash
# 新开终端
rosrun teleop_twist_keyboard teleop_twist_keyboard.py
```

使用键盘控制机器人移动进行建图：
- `i` - 前进
- `,` - 后退
- `j` - 左转
- `l` - 右转
- `k` - 停止

**步骤 4：保存地图**
```bash
# 建图完成后，新开终端
cd ~/mybot_ws
source ./devel/setup.bash
roslaunch my_slam_gmapping save_map.launch
```

> 💡 **提示**：地图的名字和保存位置可在 `save_map.launch` 文件中修改。

#### Gmapping 配置文件

地图保存配置：`src/my_slam_gmapping/launch/save_map.launch`
```xml
<launch>
  <arg name="map_name" default="my_map"/>
  <node name="map_saver" pkg="map_server" type="map_saver" 
        args="-f $(find my_slam_gmapping)/maps/$(arg map_name)"/>
</launch>
```

---

### 1.2 Cartographer 算法建图

Cartographer 是 Google 开发的高精度 SLAM 算法，适用于大规模环境和长走廊场景。

#### 启动步骤

**步骤 1：启动机器人使能**
```bash
cd ~/mybot_ws
source ./devel/setup.bash
roslaunch robot_bringup robot_bringup.launch
```

**步骤 2：开启 Cartographer 建图**
```bash
# 新开终端
cd ~/mybot_ws
source ~/.bashrc
roslaunch my_slam_gmapping cartographer_slam.launch
```

> ⚠️ **注意**：如果启动失败，按 `Ctrl+C` 关闭后重新启动即可。

**步骤 3：开启键盘控制节点**
```bash
# 新开终端
rosrun teleop_twist_keyboard teleop_twist_keyboard.py
```

**步骤 4：保存地图**
```bash
# 建图完成后
cd ~/mybot_ws/src/my_slam_gmapping/scripts/
./finish_slam_and_save_map.sh
```

#### 算法对比

<table>
<tr>
<td><b>Gmapping 建图效果</b></td>
<td><b>Cartographer 建图效果</b></td>
</tr>
<tr>
<td>

- 建图速度快
- 计算资源占用少
- 长距离存在里程计累积误差
- 适合中小型环境

</td>
<td>

- 地图更加干净
- 无明显图像偏移
- 闭环检测能力强
- **适合长走廊环境**

</td>
</tr>
</table>

> 🏆 **推荐**：在长距离、大规模环境下建图时，推荐使用 **Cartographer** 算法。

---

## 2. 机器人导航

基于 AMCL（自适应蒙特卡洛定位）和 move_base 的自主导航系统。

### 启动步骤

**步骤 1：启动机器人使能**
```bash
cd ~/mybot_ws
source ./devel/setup.bash
roslaunch robot_bringup robot_bringup.launch
```

**步骤 2：启动导航功能**
```bash
# 新开终端
cd ~/mybot_ws
source ./devel/setup.bash
roslaunch mbot_navigation navigation_mymap.launch
```

**步骤 3：在 RViz 中设置初始位姿和目标点**
1. 点击 RViz 上方的 `2D Pose Estimate` 按钮
2. 在地图上点击并拖动，设置机器人的初始位置和朝向
3. 点击 `2D Nav Goal` 按钮
4. 在地图上点击目标位置，机器人将自动规划路径并导航

### 使用自定义地图

```bash
roslaunch mbot_navigation navigation_mymap.launch map_file:=/path/to/your/map.yaml
```

示例：
```bash
roslaunch mbot_navigation navigation_mymap.launch \
    map_file:=$(rospack find my_slam_gmapping)/maps/my_custom_map.yaml
```

### 导航参数配置

#### 全局路径规划算法

支持 **Dijkstra** 和 **A*** 两种算法，默认使用 Dijkstra。

修改配置文件切换算法：
```yaml
# 文件位置：~/mybot_ws/src/mbot_navigation/param/base_local_planner_params.yaml

# 使用 A* 算法
base_global_planner: "global_planner/GlobalPlanner"
GlobalPlanner:
  use_dijkstra: false  # false 使用 A*，true 使用 Dijkstra
```

#### 局部路径规划算法

使用 **DWA (Dynamic Window Approach)** 算法。

配置文件：`src/mbot_navigation/param/base_local_planner_params.yaml`

#### 障碍物膨胀半径设置

根据实际环境调整安全距离：

```yaml
# 文件位置：~/mybot_ws/src/mbot_navigation/param/costmap_common_params.yaml

inflation_layer:
  inflation_radius: 0.1  # 膨胀半径（米）
  cost_scaling_factor: 10.0
```

**建议设置：**
- 实验室拥挤环境：`0.1` 米
- 宽阔环境：`0.3` - `0.5` 米

---

## 3. YOLOv8 目标检测

基于 Intel RealSense D435 深度相机的实时目标检测系统。

### 启动步骤

**步骤 1：启动 RealSense D435 深度相机**
```bash
cd ~/mybot_ws
source ./devel/setup.bash
roslaunch realsense2_camera rs_rgbd.launch
```

**步骤 2：启动 YOLOv8 检测节点**
```bash
# 新开终端
cd ~/mybot_ws
source ./devel/setup.bash
roslaunch yolov8_detection yolov8_detection.launch
```

**步骤 3：可视化检测结果**
```bash
# 新开终端
rviz
```

在 RViz 中添加 Image 显示，选择话题：
- `/yolov8/detection_image` - 检测结果图像
- `/camera/color/image_raw` - 原始 RGB 图像

### YOLOv8 配置

配置文件位置：`src/yolov8_detection/config/yolov8_params.yaml`

```yaml
# YOLOv8 检测参数
model_path: "yolov8n.pt"  # 模型文件路径
confidence_threshold: 0.5  # 置信度阈值
iou_threshold: 0.45       # NMS IOU 阈值
image_topic: "/camera/color/image_raw"
camera_info_topic: "/camera/color/camera_info"
```

### 检测结果话题

| 话题名称 | 类型 | 说明 |
|---------|------|------|
| `/yolov8/detections` | `Detection2DArray` | 检测结果数组 |
| `/yolov8/detection_image` | `Image` | 标注后的图像 |

---

## 4. 语义相机

基于 DeepLab 和 ORB-SLAM2 的语义建图系统。

> ⚠️ **性能警告**：由于机载电脑处理器性能限制，该功能运行时会出现明显卡顿，不建议在实际应用中使用。

### 启动步骤

**步骤 1：启动 RealSense D435 深度相机**
```bash
cd ~/realsense_ws/
source ./devel/setup.bash
roslaunch realsense2_camera rs_rgbd.launch
```

**步骤 2：启动 ORB-SLAM2 和语义相机节点**
```bash
# 新开终端
cd /home/sparks/ORBSLAM2_Semantic_Mapping-master
source ~/anaconda3/etc/profile.d/conda.sh
conda activate deeplab-pytorch

export LD_PRELOAD=/usr/local/lib/libopencv_core.so.3.4:/usr/local/lib/libopencv_imgproc.so.3.4:/usr/local/lib/libopencv_highgui.so.3.4
export LD_LIBRARY_PATH=/usr/local/lib:$PWD/lib:$PWD/Thirdparty/DBoW2/lib:$PWD/Thirdparty/g2o/lib:$LD_LIBRARY_PATH

source ./Examples/ROS/ORB_SLAM2/build/devel/setup.bash
./Examples/ROS/ORB_SLAM2/RGBD Vocabulary/ORBvoc.txt config/Intel_D435i.yaml null
```

---

## GUI 操作界面

为了方便使用，本项目提供了图形化操作界面。

### 启动 GUI

```bash
# 方式 1：双击桌面上的"机器人控制中心"图标

# 方式 2：在终端运行
cd ~/mybot_ws
./start_gui.sh

# 方式 3：直接运行 Python 脚本
python3 robot_control_gui.py
```

### GUI 功能说明

| 按钮 | 功能 | 说明 |
|-----|------|------|
| **机器人使能** | 启动底盘驱动 | ⚠️ 必须先启动，其他功能才能正常使用 |
| **切换端口** | 修复 USB 端口问题 | 解决 ttyUSB0/ttyUSB1 切换问题 |
| **Gmapping 建图** | 启动 Gmapping SLAM | 需要先启动机器人使能 |
| **Cartographer 建图** | 启动 Cartographer SLAM | 需要先启动机器人使能 |
| **机器人导航** | 启动导航功能 | 需要先启动机器人使能 |
| **键盘控制** | 启动键盘遥控 | 用于手动控制机器人 |
| **语义相机** | 启动语义建图 | 独立功能，不需要机器人使能 |
| **YOLOv8 识别** | 启动目标检测 | 独立功能，不需要机器人使能 |
| **停止所有进程** | 关闭所有 ROS 节点 | 一键清理所有运行的功能 |

### 使用注意事项

1. **启动顺序**：
   - 建图/导航功能：先启动"机器人使能"，再启动相应功能
   - 视觉功能（YOLOv8、语义相机）：可直接启动，无需机器人使能

2. **USB 端口问题**：
   - 如果启动机器人使能失败，点击"切换端口"按钮即可自动修复

3. **结束工作**：
   - 完成后点击"停止所有进程"，自动清理所有 ROS 节点

---

## 常见问题及解决方案

### 问题 1：机器人使能失败 - USB 端口错误

**错误现象：**
```
[ERROR] Failed to open serial port /dev/ttyUSB1
```

**原因分析：**
每次开机后 USB 接口名称可能变化（`/dev/ttyUSB0` 或 `/dev/ttyUSB1`）。

**解决方法 1（GUI）：**
点击 GUI 界面的"切换端口"按钮，等待编译完成后重新启动。

**解决方法 2（手动）：**
```bash
# 1. 查看当前可用的 USB 端口
ls /dev/ttyUSB*

# 2. 编辑串口配置文件
cd ~/mybot_ws/src/robot_bringup/src
nano mbot_linux_serial.cpp

# 3. 修改第 39 行，将 /dev/ttyUSB1 改为 /dev/ttyUSB0，或反之
# 修改前：serial_port_ = "/dev/ttyUSB1";
# 修改后：serial_port_ = "/dev/ttyUSB0";

# 4. 重新编译
cd ~/mybot_ws
catkin_make
source devel/setup.bash

# 5. 重新启动机器人使能
roslaunch robot_bringup robot_bringup.launch
```

---

### 问题 2：Cartographer 启动失败

**错误现象：**
Cartographer 节点启动后立即崩溃或初始化失败。

**解决方法：**
```bash
# 按 Ctrl+C 关闭节点
# 然后重新启动
roslaunch my_slam_gmapping cartographer_slam.launch
```

> 💡 这是 Cartographer 初始化问题，重启即可解决。

---

### 问题 3：Gmapping 建图时机器人模型闪现回原点

**错误现象：**
- 实体机器人正常移动
- RViz 中机器人模型不断闪回原点
- 建出的地图呈旋转放射状

**原因分析：**
TF 坐标系不一致导致。Gmapping 期望的 TF 链为：
```
map → odom → base_link → laser_link
```
但实际 TF 链为：
```
map → odom → base_footprint → base_link → laser_link
```

**解决方法：**
```bash
# 编辑 Gmapping launch 文件
nano ~/mybot_ws/src/my_slam_gmapping/launch/gmapping_slam.launch

# 找到 base_frame 参数，修改为：
<param name="base_frame" value="base_footprint"/>
# 原来是：<param name="base_frame" value="base_link"/>

# 保存后重新启动 Gmapping
roslaunch my_slam_gmapping gmapping_slam.launch
```

---

### 问题 4：导航时机器人不动或路径规划失败

**可能原因及解决方法：**

1. **未正确设置初始位姿**
   ```
   在 RViz 中点击 "2D Pose Estimate"，重新设置机器人初始位置
   ```

2. **代价地图膨胀半径过大**
   ```bash
   # 编辑代价地图配置
   nano ~/mybot_ws/src/mbot_navigation/param/costmap_common_params.yaml
   
   # 减小膨胀半径
   inflation_radius: 0.1  # 从 0.3 减小到 0.1
   ```

3. **目标点在障碍物内**
   ```
   重新选择一个远离障碍物的目标点
   ```

---

### 问题 5：YOLOv8 检测节点启动失败

**错误现象：**
```
ModuleNotFoundError: No module named 'ultralytics'
```

**解决方法：**
```bash
# 重新安装 YOLOv8 依赖
cd ~/mybot_ws/src/yolov8_detection
./install_dependencies.sh

# 或手动安装
pip3 install ultralytics opencv-python
```

---

## 参数配置说明

### 导航参数配置文件

| 文件 | 说明 |
|------|------|
| `base_local_planner_params.yaml` | DWA 局部规划器参数 |
| `costmap_common_params.yaml` | 代价地图公共参数 |
| `global_costmap_params.yaml` | 全局代价地图参数 |
| `local_costmap_params.yaml` | 局部代价地图参数 |

### 关键参数说明

#### 1. DWA 局部规划器参数

文件：`src/mbot_navigation/param/base_local_planner_params.yaml`

```yaml
DWAPlannerROS:
  # 机器人速度限制
  max_vel_x: 0.5              # 最大线速度 (m/s)
  min_vel_x: 0.0              # 最小线速度
  max_vel_theta: 1.0          # 最大角速度 (rad/s)
  min_vel_theta: 0.4          # 最小角速度
  
  # 加速度限制
  acc_lim_x: 2.5              # 线加速度 (m/s²)
  acc_lim_theta: 3.2          # 角加速度 (rad/s²)
  
  # 轨迹评分权重
  path_distance_bias: 32.0    # 路径距离权重
  goal_distance_bias: 24.0    # 目标距离权重
  occdist_scale: 0.01         # 障碍物距离权重
```

#### 2. 代价地图参数

文件：`src/mbot_navigation/param/costmap_common_params.yaml`

```yaml
# 障碍物层
obstacle_layer:
  enabled: true
  obstacle_range: 2.5         # 障碍物检测范围 (m)
  raytrace_range: 3.0         # 自由空间清除范围 (m)

# 膨胀层
inflation_layer:
  enabled: true
  inflation_radius: 0.1       # 膨胀半径 (m)
  cost_scaling_factor: 10.0   # 代价衰减因子
```

---

## 项目结构

```
mybot_ws/
├── src/
│   ├── mbot_navigation/              # 导航功能包
│   │   ├── launch/
│   │   │   ├── navigation_mymap.launch    # 导航启动文件
│   │   │   ├── amcl.launch               # AMCL 定位
│   │   │   └── move_base.launch          # move_base 配置
│   │   ├── param/
│   │   │   ├── base_local_planner_params.yaml
│   │   │   ├── costmap_common_params.yaml
│   │   │   ├── global_costmap_params.yaml
│   │   │   └── local_costmap_params.yaml
│   │   └── rviz/
│   │       └── navigation.rviz
│   │
│   ├── my_slam_gmapping/             # SLAM 建图功能包
│   │   ├── launch/
│   │   │   ├── gmapping_slam.launch       # Gmapping 建图
│   │   │   ├── cartographer_slam.launch   # Cartographer 建图
│   │   │   └── save_map.launch            # 地图保存
│   │   ├── config/
│   │   │   ├── cartographer_2d.lua        # Cartographer 配置
│   │   │   ├── gmapping.rviz
│   │   │   └── cartographer.rviz
│   │   ├── maps/                          # 保存的地图
│   │   └── scripts/
│   │       └── finish_slam_and_save_map.sh
│   │
│   ├── robot_bringup/                # 机器人驱动功能包
│   │   ├── launch/
│   │   │   └── robot_bringup.launch
│   │   ├── src/
│   │   │   ├── mbot_linux_serial.cpp      # 串口通信
│   │   │   └── robot_bringup.cpp          # 主节点
│   │   └── include/
│   │
│   ├── robot_model/                  # 机器人模型
│   │   ├── urdf/                          # URDF 模型文件
│   │   ├── meshes/                        # 3D 模型文件
│   │   └── xacro/                         # Xacro 宏定义
│   │
│   ├── rplidar_ros/                  # 激光雷达驱动
│   │   ├── launch/
│   │   └── src/
│   │
│   ├── yolov8_detection/             # YOLOv8 目标检测
│   │   ├── launch/
│   │   │   └── yolov8_detection.launch
│   │   ├── scripts/
│   │   │   └── yolov8_detector.py
│   │   ├── config/
│   │   │   └── yolov8_params.yaml
│   │   └── install_dependencies.sh
│   │
│   └── realsense-ros/                # RealSense 相机驱动（子模块）
│
├── robot_control_gui.py              # GUI 控制界面
├── start_gui.sh                      # GUI 启动脚本
├── README.md                         # 本文件
└── GIT_UPLOAD_GUIDE.md              # Git 使用指南
```

---

## 贡献指南

欢迎贡献代码和提出改进建议！

### 如何贡献

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 提交 Pull Request

### 代码规范

- 遵循 ROS 命名规范
- 添加必要的注释
- 更新相关文档

---

## 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

---

## 致谢

- ROS 社区
- Gmapping 和 Cartographer 开发团队
- Ultralytics YOLOv8 团队
- Intel RealSense 团队

---

## 联系方式

- 项目地址：https://github.com/zhaofang0604/Tyran-Robot-in-our-lab
- 问题反馈：请在 GitHub Issues 中提交

---

## 更新日志

### 2025-12-19
- ✅ 完成 Gmapping 和 Cartographer 建图功能
- ✅ 完成机器人导航功能
- ✅ 集成 YOLOv8 目标检测
- ⚠️ 添加语义相机功能（性能受限）

### 2025-12-25
- ✨ 新增 GUI 操作界面
- 🔧 集成 USB 端口自动切换功能
- 📝 完善使用文档

---

**祝使用愉快！如有问题，请查看常见问题部分或提交 Issue。** 🚀
