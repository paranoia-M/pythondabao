from PyQt6.QtWidgets import (QMainWindow, QStackedWidget, QListWidget, QHBoxLayout, 
                             QVBoxLayout, QWidget, QLabel, QFrame)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QColor
import importlib

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("建设工程咨询服务管理系统 v1.0")
        self.resize(1280, 850)
        self.init_ui_structure()
        self.apply_styles()
        
    def init_ui_structure(self):
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # --- 左侧专业导航栏 ---
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(240)
        sidebar_layout = QVBoxLayout(self.sidebar)
        
        logo_label = QLabel("")
        logo_label.setObjectName("LogoLabel")
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(logo_label)
        sidebar_layout.addSpacing(20)

        self.menu_list = QListWidget()
        self.menu_list.setObjectName("MenuList")
        self.menu_list.addItems([
            " 招标投标管理", " 工程造价控制", " 施工监理模块", 
            " 质安巡查模块", " 合同生命周期", " 专家资源调度"
        ])
        sidebar_layout.addWidget(self.menu_list)
        sidebar_layout.addStretch()
        
        # --- 右侧内容区域 ---
        self.content_area = QWidget()
        self.content_layout = QVBoxLayout(self.content_area)
        self.content_layout.setContentsMargins(20, 20, 20, 20)
        
        # 顶部当前状态栏
        self.header_bar = QFrame()
        self.header_bar.setObjectName("HeaderBar")
        self.header_bar.setFixedHeight(60)
        header_layout = QHBoxLayout(self.header_bar)
        self.current_menu_title = QLabel("欢迎使用工程咨询系统")
        self.current_menu_title.setObjectName("HeaderTitle")
        header_layout.addWidget(self.current_menu_title)
        header_layout.addStretch()
        
        self.content_stack = QStackedWidget()
        
        self.content_layout.addWidget(self.header_bar)
        self.content_layout.addWidget(self.content_stack)

        self.main_layout.addWidget(self.sidebar)
        self.main_layout.addWidget(self.content_area)

        self.menu_list.currentRowChanged.connect(self.switch_module)
        self.switch_module(0)

    def switch_module(self, index):
        module_map = {
            0: ("modules.bidding", "BiddingModule"),
            1: ("modules.cost_control", "CostModule"),
            2: ("modules.supervision", "SupervisionModule"),
            3: ("modules.inspection", "InspectionModule"),
            4: ("modules.contract", "ContractModule"),
            5: ("modules.expert", "ExpertModule"),
        }
        
        m_path, class_name = module_map[index]
        self.current_menu_title.setText(self.menu_list.item(index).text().strip())
        
        try:
            module = importlib.import_module(m_path)
            importlib.reload(module) # 热更新核心：强制重载
            clazz = getattr(module, class_name)
            
            # 清理旧组件以释放内存并确保热更新生效
            if self.content_stack.count() > 0:
                current_widget = self.content_stack.currentWidget()
                self.content_stack.removeWidget(current_widget)
                current_widget.deleteLater()

            new_widget = clazz()
            self.content_stack.addWidget(new_widget)
            self.content_stack.setCurrentWidget(new_widget)
        except Exception as e:
            print(f"模块加载失败: {e}")

    def apply_styles(self):
        self.setStyleSheet("""
            #Sidebar {
                background-color: #2c3e50;
                border: none;
            }
            #LogoLabel {
                color: #ecf0f1;
                font-size: 18px;
                font-weight: bold;
                padding: 20px;
                border-bottom: 1px solid #34495e;
            }
            #MenuList {
                background-color: transparent;
                border: none;
                color: #bdc3c7;
                font-size: 14px;
                outline: none;
            }
            #MenuList::item {
                height: 50px;
                padding-left: 20px;
                border-left: 5px solid transparent;
            }
            #MenuList::item:selected {
                background-color: #34495e;
                color: #ffffff;
                border-left: 5px solid #3498db;
            }
            #HeaderBar {
                background-color: #ffffff;
                border-radius: 8px;
                border: 1px solid #dcdde1;
            }
            #HeaderTitle {
                font-size: 18px;
                font-weight: bold;
                color: #2f3640;
                padding-left: 10px;
            }
        """)