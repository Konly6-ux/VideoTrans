# SSL证书验证配置
# 此文件用于配置SSL证书验证行为

# 禁用SSL证书验证警告
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 设置requests默认不验证SSL
import requests
requests.packages.urllib3.disable_warnings()

# 设置环境变量
import os
os.environ['PYTHONHTTPSVERIFY'] = '0'
