# My SLAM Gmapping Package

ROS1 Noetic SLAM建图功能包，支持Gmapping和Cartographer两种SLAM算法切换。

## 功能特性

- 支持 **Gmapping** 和 **Cartographer** 两种SLAM算法
- 通过launch参数轻松切换算法
- 提供地图保存功能
- 完整的SLAM建图解决方案

## 依赖包

确保安装以下ROS包:

```bash
sudo apt-get install ros-noetic-gmapping
sudo apt-get install ros-noetic-cartographer-ros
sudo apt-get install ros-noetic-map-server
```

## 使用方法

### 1. 使用Gmapping进行SLAM建图

```bash
# 方法1: 直接启动gmapping
roslaunch my_slam_gmapping gmapping_slam.launch

# 方法2: 通过slam.launch指定算法
roslaunch my_slam_gmapping slam.launch slam_method:=gmapping
```

### 2. 使用Cartographer进行SLAM建图

```bash
# 方法1: 直接启动cartographer
roslaunch my_slam_gmapping cartographer_slam.launch

# 方法2: 通过slam.launch指定算法
roslaunch my_slam_gmapping slam.launch slam_method:=cartographer
```

### 3. 保存地图

在SLAM建图过程中或建图完成后，保存地图:

```bash
# 保存地图到默认位置
roslaunch my_slam_gmapping save_map.launch

# 指定地图名称
roslaunch my_slam_gmapping save_map.launch map_name:=my_custom_map

# 指定保存路径
roslaunch my_slam_gmapping save_map.launch map_path:=/path/to/save map_name:=my_map
```

## 参数说明

### slam.launch 参数

- `slam_method`: SLAM算法选择 (默认: `gmapping`)
  - `gmapping`: 使用Gmapping算法
  - `cartographer`: 使用Cartographer算法
- `use_sim_time`: 是否使用仿真时间 (默认: `false`)

### save_map.launch 参数

- `map_name`: 地图名称 (默认: `my_map`)
- `map_path`: 地图保存路径 (默认: `$(find my_slam_gmapping)/maps`)

## 配置文件

- `config/cartographer_2d.lua`: Cartographer 2D SLAM配置文件
- `launch/gmapping_slam.launch`: Gmapping SLAM启动文件
- `launch/cartographer_slam.launch`: Cartographer SLAM启动文件
- `launch/slam.launch`: 统一SLAM启动文件(支持算法切换)
- `launch/save_map.launch`: 地图保存启动文件

## 注意事项

1. 建图前确保已启动机器人底盘和激光雷达节点
2. 建图时需要发布以下话题:
   - `/scan`: 激光雷达数据 (sensor_msgs/LaserScan)
   - `/odom`: 里程计数据 (nav_msgs/Odometry)
3. 需要正确的TF树变换关系: `map -> odom -> base_link -> laser_link`
4. Cartographer对计算资源要求较高，建议在性能较好的设备上使用

## 目录结构

```
my_slam_gmapping/
├── config/              # 配置文件目录
│   └── cartographer_2d.lua
├── launch/              # 启动文件目录
│   ├── gmapping_slam.launch
│   ├── cartographer_slam.launch
│   ├── slam.launch
│   └── save_map.launch
├── maps/                # 保存地图目录
├── CMakeLists.txt
├── package.xml
└── README.md
```
