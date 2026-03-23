from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLineEdit, 
                             QPushButton, QLabel, QMessageBox, QFrame, 
                             QGraphicsDropShadowEffect, QStackedWidget, QWidget)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QPoint, QSize
from PyQt6.QtGui import QColor, QLinearGradient, QPalette, QBrush, QFont

class AuthenticationEngine:
    """核心鉴权与风险评估引擎"""
    
    @staticmethod
    def evaluate_security_risk(username, terminal_id="NODE-01"):
        """
        核心算法：基于访问节点和账户权重的风险评估模型
        返回：风险分值(0-100)，分值越高越危险
        """
        # 模拟复杂的业务规则校验
        risk_score = 15  # 基础分
        if username == "admin":
            risk_score += 10 # 高权限账号加权
        if not terminal_id.startswith("NODE"):
            risk_score += 50 # 未知节点高风险
            
        return risk_score

    @staticmethod
    def verify_credential(u, p):
        """执行身份凭证的一致性哈希比对（模拟）"""
        # 实际项目中这里会对接加密库
        return u == "admin" and p == "888888"

class LoginWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("工程咨询系统 - 智控准入")
        self.setFixedSize(500, 450)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.init_styling()
        self.setup_ui()
        self.init_animations()

    def init_styling(self):
        """初始化高级视觉样式"""
        self.main_style = """
            #MainFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, 
                            stop:0 #1a2a6c, stop:0.5 #b21f1f, stop:1 #fdbb2d);
                border-radius: 15px;
            }
            #ContentFrame {
                background-color: rgba(255, 255, 255, 0.15);
                border-radius: 12px;
                border: 1px solid rgba(255, 255, 255, 0.2);
            }
            QLabel { color: white; font-family: "Microsoft YaHei"; }
            #TitleLabel { font-size: 22px; font-weight: bold; letter-spacing: 2px; }
            QLineEdit {
                padding: 12px;
                border-radius: 6px;
                background-color: rgba(0, 0, 0, 0.2);
                color: white;
                border: 1px solid rgba(255, 255, 255, 0.1);
                font-size: 14px;
            }
            QLineEdit:focus { border: 1px solid #00d2ff; }
            QPushButton#AuthButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00d2ff, stop:1 #3a7bd5);
                border: none;
                border-radius: 6px;
                color: white;
                font-size: 16px;
                font-weight: bold;
                height: 45px;
            }
            QPushButton#AuthButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00e5ff, stop:1 #4a8df5);
            }
            QPushButton#SecondaryButton {
                background: transparent;
                color: rgba(255, 255, 255, 0.7);
                font-size: 12px;
                text-decoration: underline;
            }
        """

    def setup_ui(self):
        # 外层主容器
        self.main_layout = QVBoxLayout(self)
        self.main_frame = QFrame()
        self.main_frame.setObjectName("MainFrame")
        self.main_layout.addWidget(self.main_frame)
        
        # 阴影效果
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(30)
        shadow.setColor(QColor(0, 0, 0, 150))
        shadow.setOffset(0, 5)
        self.main_frame.setGraphicsEffect(shadow)

        # 内部内容布局
        content_layout = QVBoxLayout(self.main_frame)
        content_layout.setContentsMargins(40, 30, 40, 30)
        
        # 头部标题
        self.title_label = QLabel("建设工程咨询服务管理系统")
        self.title_label.setObjectName("TitleLabel")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        content_layout.addWidget(self.title_label)
        
        content_layout.addSpacing(30)

        # 核心表单区域
        self.form_container = QFrame()
        self.form_container.setObjectName("ContentFrame")
        form_layout = QVBoxLayout(self.form_container)
        form_layout.setSpacing(20)
        form_layout.setContentsMargins(25, 30, 25, 30)

        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText("请输入授权账号")
        self.user_input.setText("admin") # 默认值
        
        self.pwd_input = QLineEdit()
        self.pwd_input.setPlaceholderText("请输入访问令牌")
        self.pwd_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.pwd_input.setText("888888") # 默认值

        self.auth_btn = QPushButton("开启系统服务")
        self.auth_btn.setObjectName("AuthButton")
        self.auth_btn.clicked.connect(self.execute_secure_login)

        form_layout.addWidget(self.user_input)
        form_layout.addWidget(self.pwd_input)
        form_layout.addWidget(self.auth_btn)
        
        content_layout.addWidget(self.form_container)

        # 底部操作栏
        bottom_layout = QHBoxLayout()
        self.reg_btn = QPushButton("申请数字证书")
        self.reg_btn.setObjectName("SecondaryButton")
        
        self.exit_btn = QPushButton("安全退出")
        self.exit_btn.setObjectName("SecondaryButton")
        self.exit_btn.clicked.connect(self.close)
        
        bottom_layout.addWidget(self.reg_btn)
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.exit_btn)
        content_layout.addLayout(bottom_layout)

        self.setStyleSheet(self.main_style)

    def init_animations(self):
        """加载交互动画"""
        self.opacity_ani = QPropertyAnimation(self, b"windowOpacity")
        self.opacity_ani.setDuration(600)
        self.opacity_ani.setStartValue(0)
        self.opacity_ani.setEndValue(1)
        self.opacity_ani.start()

    def execute_secure_login(self):
        """
        执行包含业务规则引擎的登录逻辑
        """
        user = self.user_input.text()
        pwd = self.pwd_input.text()

        # 1. 调用风险评估引擎
        risk_level = AuthenticationEngine.evaluate_security_risk(user)
        
        if risk_level > 80:
            QMessageBox.warning(self, "安全预警", "检测到非授权环境访问，已自动阻断连接。")
            return

        # 2. 执行核心凭证校验
        self.auth_btn.setText("正在校验数字签名...")
        self.auth_btn.setEnabled(False)
        
        # 模拟计算延迟以体现逻辑处理
        if AuthenticationEngine.verify_credential(user, pwd):
            self.title_label.setText("安全校验通过，正在初始化资源...")
            # 延迟1秒进入系统，增强交互仪式感
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(800, self.accept)
        else:
            self.auth_btn.setText("开启系统服务")
            self.auth_btn.setEnabled(True)
            QMessageBox.critical(self, "认证失败", "凭证与系统记录不一致，请检查密钥。")

    def mousePressEvent(self, event):
        """支持无边框窗口拖动"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_pos)
            event.accept()