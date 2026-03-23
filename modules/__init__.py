from PyQt6.QtWidgets import QWidget, QVBoxLayout

class BaseModule(QWidget):
    """所有业务模块的基类"""
    def __init__(self, parent=None):
        super().__init__(parent)
        # 1. 先初始化业务逻辑（规则引擎、状态机等）
        self.init_business_logic()
        # 2. 再构建UI（此时逻辑对象已存在，不会报 AttributeError）
        self.init_ui()

    def init_ui(self):
        pass

    def init_business_logic(self):
        pass