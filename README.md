# 移动机器人工作空间 - SLAM与导航系统

## 概述

这是一个基于ROS1 Noetic的移动机器人工作空间,包含完整的SLAM建图和自主导航功能。

## 新增功能包

### 1. my_slam_gmapping - SLAM建图包

支持两种SLAM算法的机器人建图功能包:
- ✅ **Gmapping**: 基于粒子滤波的2D SLAM算法
- ✅ **Cartographer**: Google开源的高精度SLAM算法(可选)

**主要功能:**
- 灵活的算法切换(通过launch参数)
- 实时地图构建与可视化
- 地图保存功能
- 完整的参数配置

**位置:** `src/my_slam_gmapping/`

### 2. mbot_navigation - 导航包

完整的自主导航解决方案:
- ✅ **AMCL定位**: 自适应蒙特卡洛定位
- ✅ **move_base**: 路径规划与运动控制
- ✅ **DWA规划器**: 动态窗口局部规划器
- ✅ **代价地图**: 全局和局部代价地图配置

**主要功能:**
- 地图加载与管理
- 自主路径规划
- 动态避障
- 目标点导航

**位置:** `src/mbot_navigation/`

## 快速开始

### 1️⃣ 编译工作空间

```bash
cd ~/mybot_ws
catkin_make
source devel/setup.bash
```

### 2️⃣ 使用快速启动脚本

```bash
cd ~/mybot_ws
./start_slam_nav.sh
```

脚本提供以下功能:
1. Gmapping建图
2. Cartographer建图
3. 保存地图
4. 启动导航系统
5. 启动导航系统(不启动rviz)
6. 查看包信息

### 3️⃣ 手动启动

#### SLAM建图

```bash
# 使用Gmapping
roslaunch my_slam_gmapping slam.launch slam_method:=gmapping

# 使用Cartographer(需先安装)
roslaunch my_slam_gmapping slam.launch slam_method:=cartographer

# 保存地图
roslaunch my_slam_gmapping save_map.launch map_name:=map
```

#### 自主导航

```bash
# 启动导航
roslaunch mbot_navigation navigation.launch map_file:=/path/to/map.yaml
```

## 系统要求

### 必需依赖

```bash
# Gmapping
sudo apt-get install ros-noetic-gmapping

# 导航栈
sudo apt-get install ros-noetic-navigation
sudo apt-get install ros-noetic-move-base
sudo apt-get install ros-noetic-amcl
sudo apt-get install ros-noetic-map-server
sudo apt-get install ros-noetic-dwa-local-planner
```

### 可选依赖

```bash
# Cartographer(如需使用)
sudo apt-get install ros-noetic-cartographer-ros

# 键盘控制
sudo apt-get install ros-noetic-teleop-twist-keyboard
```

## 目录结构

```
mybot_ws/
├── src/
│   ├── my_slam_gmapping/        # SLAM建图包
│   │   ├── launch/              # Launch文件
│   │   │   ├── slam.launch      # 统一启动文件
│   │   │   ├── gmapping_slam.launch
│   │   │   ├── cartographer_slam.launch
│   │   │   └── save_map.launch
│   │   ├── config/              # 配置文件
│   │   │   └── cartographer_2d.lua
│   │   ├── maps/                # 地图存储
│   │   └── README.md
│   │
│   ├── mbot_navigation/         # 导航包
│   │   ├── launch/              # Launch文件
│   │   │   ├── navigation.launch  # 主启动文件
│   │   │   ├── map_server.launch
│   │   │   ├── amcl.launch
│   │   │   └── move_base.launch
│   │   ├── param/               # 参数配置
│   │   │   ├── costmap_common_params.yaml
│   │   │   ├── global_costmap_params.yaml
│   │   │   ├── local_costmap_params.yaml
│   │   │   └── base_local_planner_params.yaml
│   │   ├── maps/                # 地图存储
│   │   └── README.md
│   │
│   ├── robot_bringup/           # 机器人启动
│   ├── robot_model/             # 机器人模型
│   ├── rplidar_ros/             # 激光雷达
│   └── ...
│
├── SLAM_NAVIGATION_GUIDE.md     # 详细使用指南
├── start_slam_nav.sh            # 快速启动脚本
└── README.md                    # 本文件
```

## 使用流程

### 阶段一: SLAM建图

1. **启动机器人**
   ```bash
   roslaunch robot_bringup robot.launch
   ```

2. **启动SLAM建图**
   ```bash
   roslaunch my_slam_gmapping slam.launch slam_method:=gmapping
   ```

3. **控制机器人移动**
   ```bash
   rosrun teleop_twist_keyboard teleop_twist_keyboard.py
   ```

4. **保存地图**
   ```bash
   roslaunch my_slam_gmapping save_map.launch \
       map_path:=$(rospack find mbot_navigation)/maps \
       map_name:=office_map
   ```

### 阶段二: 自主导航

1. **启动机器人**
   ```bash
   roslaunch robot_bringup robot.launch
   ```

2. **启动导航系统**
   ```bash
   roslaunch mbot_navigation navigation.launch \
       map_file:=$(rospack find mbot_navigation)/maps/office_map.yaml
   ```

3. **在RViz中操作**
   - 使用 "2D Pose Estimate" 设置初始位姿
   - 使用 "2D Nav Goal" 发送导航目标
   - 机器人自动导航到目标点

## 参数调整

### 速度参数

编辑 `mbot_navigation/param/base_local_planner_params.yaml`:

```yaml
DWAPlannerROS:
  max_vel_x: 0.5        # 最大线速度
  max_vel_theta: 1.0    # 最大角速度
```

### 机器人尺寸

编辑 `mbot_navigation/param/costmap_common_params.yaml`:

```yaml
robot_radius: 0.44      # 机器人半径
```

### 障碍物检测

```yaml
obstacle_layer:
  obstacle_range: 3.0   # 检测范围
  raytrace_range: 3.5   # 清除范围
```

更多参数调整请参考 [SLAM_NAVIGATION_GUIDE.md](SLAM_NAVIGATION_GUIDE.md)

## 常见问题

### Q1: 编译失败,提示找不到cartographer_ros

**A:** Cartographer是可选依赖。如果不需要使用Cartographer,可以忽略此错误。如需使用,请安装:
```bash
sudo apt-get install ros-noetic-cartographer-ros
```

### Q2: 机器人建图时地图模糊

**A:** 
- 减慢机器人移动速度
- 检查里程计精度
- 调整Gmapping参数中的particles数量

### Q3: 导航时机器人不移动

**A:**
- 检查cmd_vel话题: `rostopic echo /cmd_vel`
- 检查TF树: `rosrun tf view_frames`
- 确保已正确设置初始位姿

### Q4: 定位不准确

**A:**
- 重新设置初始位姿(2D Pose Estimate)
- 增加AMCL粒子数量
- 确保地图与实际环境匹配

更多问题解答请参考 [SLAM_NAVIGATION_GUIDE.md](SLAM_NAVIGATION_GUIDE.md)

## 文档

- 📖 [完整使用指南](SLAM_NAVIGATION_GUIDE.md) - 详细的使用说明和参数调优
- 📖 [my_slam_gmapping README](src/my_slam_gmapping/README.md) - SLAM建图包说明
- 📖 [mbot_navigation README](src/mbot_navigation/README.md) - 导航包说明

## 技术栈

- **ROS版本**: ROS1 Noetic
- **操作系统**: Ubuntu 20.04
- **SLAM算法**: Gmapping / Cartographer
- **定位算法**: AMCL
- **路径规划**: move_base + DWA
- **传感器**: 激光雷达(rplidar)

## 支持的硬件

- 差速驱动移动机器人
- 激光雷达(LaserScan)
- 里程计(Odometry)

## 相关资源

- [ROS Navigation官方文档](http://wiki.ros.org/navigation)
- [Gmapping文档](http://wiki.ros.org/gmapping)
- [AMCL文档](http://wiki.ros.org/amcl)
- [move_base文档](http://wiki.ros.org/move_base)

## 许可证

参考各子包的许可证文件

## 贡献者

- 系统集成与配置

---

**最后更新**: 2024年12月

**联系方式**: 如有问题,请查看文档或提交issue
