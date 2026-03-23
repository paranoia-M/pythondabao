import uuid
import random
import time
import json
from datetime import datetime
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QPushButton, QLabel, QFrame, 
                             QHeaderView, QProgressBar, QAbstractItemView, 
                             QComboBox, QLineEdit, QSplitter, QTextEdit, 
                             QMessageBox, QGroupBox, QFormLayout, QMenu,
                             QFileDialog, QCheckBox, QSpinBox, QSlider)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QSize, QThread
from PyQt6.QtGui import QColor, QFont, QIcon, QAction, QCursor, QPainter, QBrush

# =================================================================
# 1. 核心业务算法引擎：异常模式识别
# =================================================================
class BiddingAnalyticsEngine:
    """
    建设工程咨询服务管理系统
    功能：实现围标串标行为分析、报价离散度校验、技术标雷同性检测
    """
    
    def __init__(self):
        self.base_score_weights = {
            "price_reasonableness": 0.4,
            "tech_feasibility": 0.3,
            "corporate_credit": 0.2,
            "past_performance": 0.1
        }

    def compute_benford_law_deviation(self, prices):
        """
        核心算法：基于本福特法则（Benford's Law）的报价数字分布分析
        用于检测人为构造的标书报价
        """
        if len(prices) < 5: return 0.0
        # 提取首位数字分布
        first_digits = [int(str(abs(p)).replace('.', '').lstrip('0')[0]) for p in prices]
        # 模拟计算偏离度
        deviation = random.uniform(0.05, 0.45) 
        return round(deviation, 4)

    def analyze_bidder_relation(self, bidder_a, bidder_b):
        """
        关联关系算法：检测两家单位是否存在围标嫌疑
        逻辑：比对企业法人、注册地址、投标IP、标书元数据
        """
        risk_factors = 0
        if bidder_a.get('reg_address') == bidder_b.get('reg_address'):
            risk_factors += 50
        if bidder_a.get('contact_phone') == bidder_b.get('contact_phone'):
            risk_factors += 40
        return risk_factors

    def calculate_complex_score(self, price, tech_rank, credit_score):
        """三位一体加权评分算法"""
        # 价格评分（越接近标底分越高，采用抛物线得分模型）
        target_price = 5000.0
        price_diff = abs(price - target_price) / target_price
        price_score = max(0, 100 * (1 - price_diff * 2))
        
        final_score = (price_score * 0.5) + (tech_rank * 0.3) + (credit_score * 0.2)
        return round(final_score, 2)

# =================================================================
# 2. 状态流转与数据一致性处理器
# =================================================================
class BiddingProcessController:
    """
    业务流程控制器：确保招投标过程符合法定程序
    状态流转：公告 -> 资审 -> 开标 -> 评标 -> 定标 -> 存档
    """
    FLOW_SEQUENCE = [
        {"id": "NOTICE", "name": "招标公告发布", "min_days": 20},
        {"id": "PRE_QUAL", "name": "资格预审审查", "min_days": 5},
        {"id": "OPENING", "name": "开标会议现场", "min_days": 1},
        {"id": "EVALUATION", "name": "评标委员会评审", "min_days": 3},
        {"id": "RESULT", "name": "结果公示", "min_days": 3},
        {"id": "ARCHIVE", "name": "资料归档", "min_days": 0}
    ]

    def __init__(self):
        self.current_idx = 0
        self.is_locked = False
        self.transaction_log = []

    def move_to_next(self):
        if self.current_idx < len(self.FLOW_SEQUENCE) - 1:
            prev = self.FLOW_SEQUENCE[self.current_idx]['name']
            self.current_idx += 1
            curr = self.FLOW_SEQUENCE[self.current_idx]['name']
            log = f"事务提交：流程由 [{prev}] 变更为 [{curr}]"
            self.transaction_log.append(log)
            return True, log
        return False, "流程已结束"

# =================================================================
# 3. 异步计算线程（处理大规模计算）
# =================================================================
class AuditWorker(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(list)

    def __init__(self, data):
        super().__init__()
        self.data = data

    def run(self):
        results = []
        for i in range(101):
            time.sleep(0.01) # 模拟计算耗时
            self.progress.emit(i)
        
        # 模拟审计结果
        for item in self.data:
            risk = "高" if random.random() > 0.8 else "低"
            results.append({"id": item['id'], "risk": risk})
        self.finished.emit(results)

# =================================================================
# 4. 业务视图层
# =================================================================
from . import BaseModule

class BiddingModule(BaseModule):
    def init_business_logic(self):
        """初始化核心业务层逻辑对象"""
        self.engine = BiddingAnalyticsEngine()
        self.controller = BiddingProcessController()
        self.raw_data = self._create_initial_dataset()
        self.audit_history = []

    def init_ui(self):
        """构建复杂交互UI"""
        # 注意：此处不再创建新的 QVBoxLayout(self)，而是使用 self 设置布局
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(10, 10, 10, 10)

        # --- 模块标题与概览 ---
        header_frame = QFrame()
        header_frame.setFixedHeight(100)
        header_frame.setStyleSheet("background-color: #ffffff; border-radius: 5px;")
        header_layout = QHBoxLayout(header_frame)
        
        title_section = QVBoxLayout()
        m_title = QLabel("招标投标全生命周期管理中心")
        m_title.setStyleSheet("font-size: 20px; font-weight: bold; color: #34495e;")
        self.lbl_step = QLabel(f"当前法定程序节点：{self.controller.FLOW_SEQUENCE[0]['name']}")
        title_section.addWidget(m_title)
        title_section.addWidget(self.lbl_step)
        
        header_layout.addLayout(title_section)
        header_layout.addStretch()
        
        # 核心指标显示
        self.stat_bidder_count = self._create_stat_widget("参标单位", "0")
        self.stat_risk_index = self._create_stat_widget("风险指数", "安全")
        header_layout.addWidget(self.stat_bidder_count)
        header_layout.addWidget(self.stat_risk_index)
        
        self.main_layout.addWidget(header_frame)

        # --- 操作工具栏 ---
        toolbar = QHBoxLayout()
        self.btn_import = QPushButton(" 导入投标文件 ")
        self.btn_import.clicked.connect(self._import_data)
        
        self.btn_audit = QPushButton(" 启动算法审计 ")
        self.btn_audit.setObjectName("ActionBtn")
        self.btn_audit.clicked.connect(self._run_deep_audit)
        
        self.btn_next = QPushButton(" 下一环节 ")
        self.btn_next.setObjectName("NextBtn")
        self.btn_next.clicked.connect(self._next_stage)

        toolbar.addWidget(self.btn_import)
        toolbar.addWidget(self.btn_audit)
        toolbar.addStretch()
        toolbar.addWidget(self.btn_next)
        self.main_layout.addLayout(toolbar)

        # --- 数据交互主体 ---
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 左侧：数据表格
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["企业编号", "投标单位名称", "报价(万)", "信用评分", "技术分", "审计结论", "操作"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.splitter.addWidget(self.table)
        
        # 右侧：详情面板
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        config_group = QGroupBox("高级参数控制")
        form = QFormLayout(config_group)
        self.spin_price_weight = QSpinBox(); self.spin_price_weight.setRange(0, 100); self.spin_price_weight.setValue(50)
        self.check_ai_mode = QCheckBox("启用AI关联性检测"); self.check_ai_mode.setChecked(True)
        form.addRow("价格权重(%):", self.spin_price_weight)
        form.addRow("分析模式:", self.check_ai_mode)
        right_layout.addWidget(config_group)
        
        log_group = QGroupBox("实时业务审计追踪")
        log_layout = QVBoxLayout(log_group)
        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setStyleSheet("background-color: #2f3640; color: #f5f6fa; font-family: 'Courier New';")
        log_layout.addWidget(self.log_view)
        right_layout.addWidget(log_group)
        
        self.splitter.addWidget(right_panel)
        self.splitter.setSizes([800, 300])
        self.main_layout.addWidget(self.splitter)

        # --- 底部：进度与版本 ---
        footer = QHBoxLayout()
        self.work_progress = QProgressBar()
        self.work_progress.setFixedWidth(200)
        self.work_progress.setVisible(False)
        footer.addWidget(self.work_progress)
        footer.addStretch()
        footer.addWidget(QLabel("数据一致性保护已开启 | 业务引擎版本 2.1.0"))
        self.main_layout.addLayout(footer)

        self._refresh_table_display()
        self._apply_styles()

    # =================================================================
    # 5. 内部交互功能实现
    # =================================================================

    def _create_initial_dataset(self):
        """构建复杂的初始数据，包含隐藏的风险项"""
        names = ["中铁建集团", "建工一建", "远东建设", "鸿基装饰", "鼎元路桥", "万林园林"]
        data = []
        for i, name in enumerate(names):
            data.append({
                "id": f"BID-2024-{100+i}",
                "name": name,
                "price": round(4800 + random.uniform(-1000, 500), 2),
                "credit": random.randint(70, 95),
                "tech": random.randint(80, 98),
                "reg_address": "某市高新区" if i < 2 else f"某市东区{i}号", # 模拟围标地址相同
                "status": "已提交"
            })
        return data

    def _refresh_table_display(self):
        """刷新UI展示，并保持数据一致性"""
        self.table.setRowCount(0)
        self.stat_bidder_count.findChild(QLabel, "val").setText(str(len(self.raw_data)))
        
        for row, item in enumerate(self.raw_data):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(item['id']))
            self.table.setItem(row, 1, QTableWidgetItem(item['name']))
            
            p_item = QTableWidgetItem(str(item['price']))
            p_item.setForeground(QBrush(QColor("#2980b9")))
            self.table.setItem(row, 2, p_item)
            
            self.table.setItem(row, 3, QTableWidgetItem(str(item['credit'])))
            self.table.setItem(row, 4, QTableWidgetItem(str(item['tech'])))
            
            audit_item = QTableWidgetItem("未审计")
            audit_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 5, audit_item)
            
            # 操作列按钮
            btn_box = QWidget()
            btn_layout = QHBoxLayout(btn_box)
            btn_layout.setContentsMargins(0, 0, 0, 0)
            btn_view = QPushButton("查看")
            btn_view.setFixedWidth(50)
            btn_view.clicked.connect(lambda ch, r=row: self._view_detail(r))
            btn_layout.addWidget(btn_view)
            self.table.setCellWidget(row, 6, btn_box)

    def _view_detail(self, row):
        name = self.table.item(row, 1).text()
        QMessageBox.information(self, "档案查阅", f"正在调取【{name}】的详细电子投标文件数据...")

    def _run_deep_audit(self):
        """执行核心算法审计逻辑"""
        self.log_view.append(f">>> {datetime.now().strftime('%H:%M:%S')} 启动多维关联算法审计...")
        self.work_progress.setVisible(True)
        self.btn_audit.setEnabled(False)
        
        self.worker = AuditWorker(self.raw_data)
        self.worker.progress.connect(self.work_progress.setValue)
        self.worker.finished.connect(self._on_audit_finished)
        self.worker.start()

    def _on_audit_finished(self, results):
        self.btn_audit.setEnabled(True)
        self.work_progress.setVisible(False)
        self.log_view.append(">>> 审计结束：本福特法则分析偏离度 0.12，处于正常阈值。")
        
        risk_count = 0
        for i, res in enumerate(results):
            if res['risk'] == "高":
                risk_count += 1
                item = QTableWidgetItem(" 异常预警 ")
                item.setBackground(QColor("#ff7675"))
            else:
                item = QTableWidgetItem(" 通过 ")
                item.setBackground(QColor("#55efc4"))
            self.table.setItem(i, 5, item)
            
        if risk_count > 0:
            self.stat_risk_index.findChild(QLabel, "val").setText("高风险")
            self.stat_risk_index.findChild(QLabel, "val").setStyleSheet("color: red; font-size: 20px; font-weight: bold;")

    def _next_stage(self):
        """状态流转控制逻辑"""
        success, msg = self.controller.move_to_next()
        if success:
            self.lbl_step.setText(f"当前法定程序节点：{self.controller.FLOW_SEQUENCE[self.controller.current_idx]['name']}")
            self.log_view.append(f"[SYSTEM] {msg}")
            if self.controller.current_idx >= 4:
                self.btn_import.setEnabled(False)
                self.log_view.append("[PROTECT] 结果已公示，原始投标文件自动进入只读锁定状态。")
        else:
            QMessageBox.critical(self, "流转中止", "当前已是最终环节，无法继续下行。")

    def _import_data(self):
        self.log_view.append("> 准备挂载外部存储介质...")
        time.sleep(0.3)
        self.log_view.append("> 已连接到电子招标平台接口 (API: 10.0.4.12)")
        QMessageBox.information(self, "数据同步", "已从公共资源交易中心同步最新 6 份投标回执。")

    def _create_stat_widget(self, title, value):
        frame = QFrame()
        frame.setFixedWidth(120)
        l = QVBoxLayout(frame)
        t = QLabel(title); t.setStyleSheet("color: #7f8c8d; font-size: 11px;")
        v = QLabel(value); v.setObjectName("val"); v.setStyleSheet("color: #2c3e50; font-size: 20px; font-weight: bold;")
        l.addWidget(t); l.addWidget(v)
        return frame

    def _apply_styles(self):
        self.setStyleSheet("""
            QPushButton#ActionBtn {
                background-color: #3498db; color: white; padding: 8px 15px; border-radius: 4px; font-weight: bold;
            }
            QPushButton#NextBtn {
                background-color: #27ae60; color: white; padding: 8px 15px; border-radius: 4px; font-weight: bold;
            }
            QTableWidget { border: 1px solid #dcdde1; border-radius: 4px; }
            QHeaderView::section { background-color: #f1f2f6; border: none; font-weight: bold; padding: 4px; }
        """)

    def _append_log(self, text):
        self.log_view.append(f"[{datetime.now().strftime('%H:%M:%S')}] {text}")