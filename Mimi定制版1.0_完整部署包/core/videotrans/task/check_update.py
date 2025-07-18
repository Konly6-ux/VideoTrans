import requests
from PySide6.QtCore import QThread

import mimi_custom
from mimi_custom.configure.config import transobj
from mimi_custom.util import tools
from mimi_custom.util.tools import set_process


class CheckUpdateWorker(QThread):

    def __init__(self, parent=None):
        super().__init__(parent=parent)

    def get(self):
        try:
            proxies = None
            proxy = tools.set_proxy()
            if proxy:
                proxies = {"http": proxy, "https": proxy}

            res = requests.get(f"https://pymimi_custom.com/version.json?version={mimi_custom.VERSION_NUM}",
                               proxies=proxies)
            if res.status_code == 200:
                d = res.json()
                if d['version_num'] > mimi_custom.VERSION_NUM:
                    msg = f"{transobj['newversion']}:{d['version']}"
                    set_process(text=msg, type="check_soft_update")
        except Exception as e:
            pass
        return False

    def run(self):
        self.get()
