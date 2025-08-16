CUDA预打包文件说明

这个目录包含了CUDA运行时的配置文件。

要启用GPU加速，请：

1. 下载并安装CUDA Toolkit 12.1
   - 访问: https://developer.nvidia.com/cuda-12-1-0-download-archive
   - 选择Windows版本，按照安装向导完成安装

2. 安装GPU版本的PyTorch
   pip install torch==2.1.0+cu121 torchvision==0.16.0+cu121 torchaudio==2.1.0+cu121 --index-url https://download.pytorch.org/whl/cu121

3. 重启程序，启用GPU加速

注意：这些文件仅用于配置，实际的CUDA运行时需要从NVIDIA官方下载安装。
