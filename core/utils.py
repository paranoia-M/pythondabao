import os
import sys

def resource_path(relative_path):
    """ 获取程序运行时的绝对路径，兼容开发环境与 PyInstaller 环境 """
    if hasattr(sys, '_MEIPASS'):
        # PyInstaller 打包后的临时路径
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)