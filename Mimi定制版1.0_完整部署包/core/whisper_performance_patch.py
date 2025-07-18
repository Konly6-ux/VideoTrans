
# 性能优化补丁
import os
import warnings
import logging

# 禁用警告
warnings.filterwarnings('ignore')

# 设置Numba日志级别
logging.getLogger('numba').setLevel(logging.ERROR)
logging.getLogger('numba.core').setLevel(logging.ERROR)
logging.getLogger('numba.core.byteflow').setLevel(logging.ERROR)

# 设置环境变量
os.environ['NUMBA_DISABLE_JIT'] = '0'
os.environ['NUMBA_DEBUG'] = '0'
os.environ['NUMBA_LOGGING_LEVEL'] = '30'

# 限制线程数
import torch
if hasattr(torch, 'set_num_threads'):
    torch.set_num_threads(min(os.cpu_count() or 4, 8))
os.environ['OMP_NUM_THREADS'] = str(min(os.cpu_count() or 4, 8))
os.environ['MKL_NUM_THREADS'] = str(min(os.cpu_count() or 4, 8))
