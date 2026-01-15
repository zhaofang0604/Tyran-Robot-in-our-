#!/bin/bash

# Cartographer地图保存脚本
# 使用方法: ./finish_slam_and_save_map.sh [map_name]

# 获取地图名称参数，如果没有提供则使用默认名称
MAP_NAME=${1:-"cartographer_map"}
MAP_DIR="$(rospack find my_slam_gmapping)/maps"

echo "============================================"
echo "Cartographer 地图保存脚本"
echo "============================================"
echo "地图名称: $MAP_NAME"
echo "保存目录: $MAP_DIR"
echo "============================================"

# 检查maps目录是否存在，不存在则创建
if [ ! -d "$MAP_DIR" ]; then
    echo "创建maps目录: $MAP_DIR"
    mkdir -p "$MAP_DIR"
fi

# 1. 完成轨迹并保存为.pbstream文件
echo ""
echo "[1/3] 正在完成SLAM轨迹..."
rosservice call /finish_trajectory 0

echo ""
echo "[2/3] 正在保存地图为 .pbstream 文件..."
rosservice call /write_state "{filename: '$MAP_DIR/${MAP_NAME}.pbstream', include_unfinished_submaps: true}"

# 等待一会儿确保文件已保存
sleep 2

# 2. 将.pbstream转换为.pgm和.yaml格式
echo ""
echo "[3/3] 正在将地图转换为导航格式 (.pgm + .yaml)..."
rosrun cartographer_ros cartographer_pbstream_to_ros_map \
    -pbstream_filename=$MAP_DIR/${MAP_NAME}.pbstream \
    -map_filestem=$MAP_DIR/${MAP_NAME}

echo ""
echo "============================================"
echo "地图保存完成！"
echo "============================================"
echo "生成的文件："
echo "  - ${MAP_NAME}.pbstream  (Cartographer原始地图)"
echo "  - ${MAP_NAME}.pgm       (栅格地图图像)"
echo "  - ${MAP_NAME}.yaml      (地图元数据)"
echo ""
echo "使用导航地图："
echo "  roslaunch mbot_navigation navigation.launch map_file:=$MAP_DIR/${MAP_NAME}.yaml"
echo "============================================"
