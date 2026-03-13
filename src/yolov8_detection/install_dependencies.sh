#!/bin/bash

# YOLOv8检测依赖安装脚本

echo "========================================"
echo "YOLOv8依赖安装脚本"
echo "========================================"

# 检查Python版本
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "检测到Python版本: $python_version"

# 安装pip (如果未安装)
if ! command -v pip3 &> /dev/null
then
    echo "pip3未安装，正在安装..."
    sudo apt-get update
    sudo apt-get install -y python3-pip
fi

# 升级pip
echo "升级pip..."
pip3 install --upgrade pip

# 安装ultralytics (YOLOv8)
echo "安装ultralytics (YOLOv8)..."
pip3 install ultralytics

# 安装其他Python依赖
echo "安装其他Python依赖..."
pip3 install opencv-python
pip3 install numpy

# 检查是否有NVIDIA GPU并安装PyTorch GPU版本
if command -v nvidia-smi &> /dev/null
then
    echo "检测到NVIDIA GPU，建议安装PyTorch GPU版本以加速推理"
    echo "请访问 https://pytorch.org/ 根据您的CUDA版本安装对应的PyTorch"
    echo "例如: pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118"
else
    echo "未检测到NVIDIA GPU，将使用CPU进行推理"
fi

# 下载YOLOv8模型 (可选)
echo "========================================"
echo "是否要下载YOLOv8预训练模型？(y/n)"
read -r response
if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]
then
    echo "正在下载YOLOv8n模型..."
    python3 -c "from ultralytics import YOLO; model = YOLO('yolov8n.pt')"
    echo "模型已下载到: ~/.config/Ultralytics/models/"
fi

echo "========================================"
echo "依赖安装完成！"
echo "========================================"
echo ""
echo "注意事项:"
echo "1. 确保已安装ROS和realsense2_camera包"
echo "2. 确保已连接RealSense D435i相机"
echo "3. 如果使用GPU加速，请确保安装了CUDA和对应版本的PyTorch"
echo ""
echo "使用说明请查看README.md"
