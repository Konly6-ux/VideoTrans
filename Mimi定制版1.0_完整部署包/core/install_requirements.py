import sys
import subprocess
import pkg_resources

REQUIRED_PACKAGES = [
    'requests',
    'numpy',
    'PySide6',
    'pydub',
    'soundfile',
    'opencv-python',
    'urllib3',
    'faster-whisper',  # 添加关键的语音识别模块
    'zhconv',  # 添加中文转换模块
    'torch',  # 添加PyTorch
    'numba',  # 添加numba
    'openai-whisper',  # 添加OpenAI Whisper
    'edge-tts',  # 添加Edge TTS
    'gtts',  # 添加Google TTS
]

def install_package(package):
    try:
        print(f'正在安装: {package} ...')
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
        print(f'[OK] {package} 安装成功')
    except subprocess.CalledProcessError:
        print(f'[ERROR] {package} 安装失败，请手动安装！')

def main():
    print('[SEARCH] 正在检测依赖包...')
    try:
        installed = set([pkg.key for pkg in pkg_resources.working_set])
        installed_raw = set([pkg.project_name for pkg in pkg_resources.working_set])
    except Exception as e:
        print(f'[WARN] 获取已安装包列表失败: {e}')
        installed = set()
        installed_raw = set()
    missing = []
    for pkg in REQUIRED_PACKAGES:
        key = pkg.lower().replace('-', '_')
        if key not in installed and pkg not in installed and pkg not in installed_raw:
            missing.append(pkg)
    if not missing:
        print('[OK] 所有依赖包已安装')
        return
    print(f'[PACKAGE] 需要安装 {len(missing)} 个依赖包: {missing}')
    for pkg in missing:
        install_package(pkg)
    print('[SUCCESS] 依赖安装完成')

if __name__ == '__main__':
    main() 