# Mbot Navigation Package

ROS1 Noetic 移动机器人导航功能包，提供完整的自主导航解决方案。

## 功能特性

- 基于 **move_base** 的自主导航
- **AMCL** 自适应蒙特卡洛定位
- 支持 **DWA** 和 **Trajectory Planner** 局部规划器
- 完整的代价地图配置
- 地图服务器管理

## 依赖包

确保安装以下ROS包:

```bash
sudo apt-get install ros-noetic-navigation
sudo apt-get install ros-noetic-move-base
sudo apt-get install ros-noetic-amcl
sudo apt-get install ros-noetic-map-server
sudo apt-get install ros-noetic-dwa-local-planner
```

## 使用方法

### 1. 完整导航系统启动

```bash
# 使用默认地图启动导航
roslaunch mbot_navigation navigation.launch

# 指定地图文件
roslaunch mbot_navigation navigation.launch map_file:=/path/to/your/map.yaml

# 不启动rviz
roslaunch mbot_navigation navigation.launch open_rviz:=false
```

### 2. 单独启动各个模块

```bash
# 只启动地图服务器
roslaunch mbot_navigation map_server.launch map_file:=/path/to/map.yaml

# 只启动AMCL定位
roslaunch mbot_navigation amcl.launch

# 只启动move_base导航
roslaunch mbot_navigation move_base.launch
```

## 参数配置

### navigation.launch 参数

- `map_file`: 地图文件路径 (默认: `$(find mbot_navigation)/maps/map.yaml`)
- `open_rviz`: 是否启动rviz可视化 (默认: `true`)

### 代价地图参数

可以在以下文件中调整参数:
- `param/costmap_common_params.yaml`: 通用代价地图参数
- `param/global_costmap_params.yaml`: 全局代价地图参数
- `param/local_costmap_params.yaml`: 局部代价地图参数

### 规划器参数

在 `param/base_local_planner_params.yaml` 中配置:
- DWA局部规划器参数
- Trajectory Planner参数
- move_base通用参数

## 使用流程

### 1. 建图阶段 (使用my_slam_gmapping包)

```bash
# 启动机器人
roslaunch robot_bringup robot.launch

# 启动SLAM建图
roslaunch my_slam_gmapping slam.launch slam_method:=gmapping

# 控制机器人移动建图
# 使用键盘或手柄控制

# 保存地图
roslaunch my_slam_gmapping save_map.launch map_name:=office_map
```

### 2. 导航阶段

```bash
# 启动机器人
roslaunch robot_bringup robot.launch

# 启动导航系统
roslaunch mbot_navigation navigation.launch map_file:=/path/to/office_map.yaml

# 在rviz中:
# 1. 使用 "2D Pose Estimate" 设置初始位姿
# 2. 使用 "2D Nav Goal" 设置目标点
# 3. 机器人将自动导航到目标点
```

## 导航参数调优建议

### 速度参数调整

根据机器人实际性能调整速度参数 (在 `base_local_planner_params.yaml` 中):

```yaml
DWAPlannerROS:
  max_vel_x: 0.5      # 根据机器人最大速度调整
  min_vel_x: 0.1      # 最小前进速度
  max_vel_theta: 1.0  # 最大旋转速度
```

### 障碍物检测调整

在 `costmap_common_params.yaml` 中调整:

```yaml
obstacle_layer:
  obstacle_range: 3.0   # 障碍物检测范围
  raytrace_range: 3.5   # 障碍物清除范围
```

### 机器人尺寸设置

```yaml
robot_radius: 0.44  # 圆形机器人半径
# 或使用footprint定义矩形机器人
```

## 目录结构

```
mbot_navigation/
├── launch/              # 启动文件目录
│   ├── navigation.launch
│   ├── map_server.launch
│   ├── amcl.launch
│   └── move_base.launch
├── param/               # 参数配置目录
│   ├── costmap_common_params.yaml
│   ├── global_costmap_params.yaml
│   ├── local_costmap_params.yaml
│   └── base_local_planner_params.yaml
├── maps/                # 地图存放目录
├── rviz/                # rviz配置目录
├── CMakeLists.txt
├── package.xml
└── README.md
```

## 故障排查

### 1. 机器人不移动

- 检查cmd_vel话题是否正常发布
- 检查TF树是否完整
- 检查局部代价地图是否正常

### 2. 定位不准确

- 调整AMCL参数
- 增加粒子数量
- 检查激光雷达数据质量

### 3. 路径规划失败

- 检查全局代价地图
- 调整障碍物膨胀半径
- 检查目标点是否在障碍物内

### 4. 机器人震荡

- 调整DWA规划器参数
- 减小速度采样数
- 调整轨迹评分权重

## 注意事项

1. 导航前必须先完成建图
2. 确保机器人硬件正常工作(底盘、雷达)
3. 正确设置初始位姿以获得准确定位
4. 根据实际环境调整参数
5. 建议在实际部署前进行充分测试
