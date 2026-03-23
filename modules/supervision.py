import sys
import random
import time
from datetime import datetime, timedelta
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QPushButton, QLabel, QFrame, 
                             QHeaderView, QListWidget, QListWidgetItem,
                             QSplitter, QTextEdit, QMessageBox, QGroupBox, 
                             QProgressBar, QComboBox, QDateTimeEdit, QSpinBox,
                             QScrollArea, QStackedWidget, QMenu)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QSize, QRectF
from PyQt6.QtGui import QColor, QFont, QAction, QBrush, QPainter, QPen, QRadialGradient

# =================================================================
# 1. 核心业务逻辑：风险评估规则引擎
# =================================================================
class SiteRiskEngine:
    """现场施工风险评估规则引擎"""
    
    # 危险性较大的分部分项工程清单 (危大工程)
    DANGEROUS_WORKS = {
        "深基坑工程": {"threshold": 3.0, "unit": "m", "risk_level": "极高", "must_side_station": True},
        "高支模工程": {"threshold": 8.0, "unit": "m", "risk_level": "高", "must_side_station": True},
        "起重吊装": {"threshold": 10.0, "unit": "t", "risk_level": "中", "must_side_station": False},
        "脚手架工程": {"threshold": 24.0, "unit": "m", "risk_level": "中", "must_side_station": False}
    }

    @classmethod
    def evaluate_work_risk(cls, work_type, scale_value):
        """
        核心算法：基于工程规模参数的风险判定
        返回：风险等级、是否强制旁站、监理要点
        """
        rule = cls.DANGEROUS_WORKS.get(work_type)
        if not rule:
            return "普通", False, "按常规巡视执行"
        
        if scale_value >= rule["threshold"]:
            return rule["risk_level"], rule["must_side_station"], f"超过规模标准，需编制专项方案并专家论证"
        return "受控", False, "常规危大工程管理"

# =================================================================
# 2. 核心业务逻辑：监理资源调度算法
# =================================================================
class SupervisorScheduler:
    """监理人力资源优化调度模型"""

    @staticmethod
    def calculate_match_index(supervisor, task):
        """
        权重匹配算法：
        Match = (专业匹配度 * 0.5) + (剩余负载 * 0.3) + (经验加权 * 0.2)
        """
        # 模拟专业匹配度
        prof_score = 100 if supervisor['major'] == task['required_major'] else 40
        # 负载得分 (任务越少得分越高)
        load_score = max(0, 100 - (supervisor['current_tasks'] * 20))
        # 综合指数
        return (prof_score * 0.5) + (load_score * 0.3) + (supervisor['exp_years'] * 2)

    @classmethod
    def get_best_assignment(cls, supervisors, task):
        """贪心算法寻找当前最优指派"""
        best_candidate = None
        highest_score = -1
        
        for s in supervisors:
            score = cls.calculate_match_index(s, task)
            if score > highest_score:
                highest_score = score
                best_candidate = s
        return best_candidate, round(highest_score, 2)

# =================================================================
# 3. 业务模块主视图
# =================================================================
from . import BaseModule

class SupervisionModule(BaseModule):
    """施工监理综合管理中心"""

    def init_business_logic(self):
        """初始化模块专属业务数据与逻辑对象"""
        self.risk_engine = SiteRiskEngine()
        self.scheduler = SupervisorScheduler()
        
        # 模拟监理人员库
        self.supervisors = [
            {"id": "S001", "name": "王建国", "major": "土建", "exp_years": 15, "current_tasks": 2, "status": "在线"},
            {"id": "S002", "name": "李晓明", "major": "安全", "exp_years": 8, "current_tasks": 4, "status": "现场"},
            {"id": "S003", "name": "张工", "major": "机电", "exp_years": 12, "current_tasks": 1, "status": "休假"},
            {"id": "S004", "name": "赵铁柱", "major": "土建", "exp_years": 5, "current_tasks": 0, "status": "在线"},
        ]
        
        # 模拟待处理现场任务
        self.pending_tasks = [
            {"id": "T-101", "work_type": "深基坑工程", "scale": 5.5, "required_major": "土建", "location": "1号楼基坑"},
            {"id": "T-102", "work_type": "起重吊装", "scale": 15.0, "required_major": "安全", "location": "西侧塔吊"},
            {"id": "T-103", "work_type": "室内粉刷", "scale": 2000, "required_major": "土建", "location": "3号楼5-10层"},
        ]

    def init_ui(self):
        """构建多维交互布局"""
        self.setObjectName("SupervisionModule")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        # --- 顶部：现场安全热力态势 ---
        self.top_panel = QFrame()
        self.top_panel.setFixedHeight(120)
        self.top_panel.setStyleSheet("background-color: #2f3640; border-radius: 8px;")
        top_layout = QHBoxLayout(self.top_panel)
        
        self.risk_indicator = self._create_status_gauge("现场综合风险指数", "32.5", "NORMAL")
        self.side_station_count = self._create_status_gauge("实时旁站项", "2", "ACTIVE")
        self.inspector_online = self._create_status_gauge("在线监理员", "4/12", "INFO")
        
        top_layout.addWidget(self.risk_indicator)
        top_layout.addWidget(self.side_station_count)
        top_layout.addWidget(self.inspector_online)
        main_layout.addWidget(self.top_panel)

        # --- 中部：核心业务处理区 ---
        content_splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 1. 任务调度面板
        task_widget = QGroupBox("现场任务智能调度")
        task_layout = QVBoxLayout(task_widget)
        
        self.task_table = QTableWidget(0, 5)
        self.task_table.setHorizontalHeaderLabels(["任务单号", "工序内容", "规模/参数", "风险预判定", "调度操作"])
        self.task_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        task_layout.addWidget(self.task_table)
        
        self._refresh_task_list()
        content_splitter.addWidget(task_widget)
        
        # 2. 监理人员状态监控
        person_widget = QGroupBox("人员负载与实时资源池")
        person_layout = QVBoxLayout(person_widget)
        self.person_list = QListWidget()
        self._refresh_person_list()
        person_layout.addWidget(self.person_list)
        
        btn_refresh_all = QPushButton(" 重新执行全局资源优化 ")
        btn_refresh_all.clicked.connect(self._run_global_optimization)
        person_layout.addWidget(btn_refresh_all)
        
        content_splitter.addWidget(person_widget)
        content_splitter.setSizes([700, 300])
        main_layout.addWidget(content_splitter)

        # --- 底部：监理指令与追溯 ---
        bottom_box = QHBoxLayout()
        
        # 监理指令下达
        order_group = QGroupBox("监理通知单 (智能指令系统)")
        order_layout = QFormLayout(order_group)
        self.combo_order_type = QComboBox()
        self.combo_order_type.addItems(["巡视指令", "平行检验", "旁站指令", "停工整改"])
        self.edit_order_content = QTextEdit()
        self.edit_order_content.setMaximumHeight(80)
        self.btn_send_order = QPushButton(" 签发电子监理指令 ")
        self.btn_send_order.setObjectName("ActionBtn")
        self.btn_send_order.clicked.connect(self._issue_supervision_order)
        
        order_layout.addRow("指令类型:", self.combo_order_type)
        order_layout.addRow("核心要求:", self.edit_order_content)
        order_layout.addRow("", self.btn_send_order)
        bottom_box.addWidget(order_group, stretch=2)
        
        # 实时流水
        log_group = QGroupBox("现场监理日志 (实时流水)")
        log_layout = QVBoxLayout(log_group)
        self.supervision_log = QTextEdit()
        self.supervision_log.setReadOnly(True)
        self.supervision_log.setStyleSheet("background-color: #1e272e; color: #d2dae2; font-family: 'Consolas';")
        log_layout.addWidget(self.supervision_log)
        bottom_box.addWidget(log_group, stretch=3)
        
        main_layout.addLayout(bottom_box)
        self._append_log("监理控制系统已连接现场传感器，数据同步中...")

    # =================================================================
    # 4. 业务逻辑与交互响应
    # =================================================================

    def _refresh_task_list(self):
        """刷新待处理任务并执行风险预判逻辑"""
        self.task_table.setRowCount(0)
        for i, task in enumerate(self.pending_tasks):
            self.task_table.insertRow(i)
            self.task_table.setItem(i, 0, QTableWidgetItem(task['id']))
            self.task_table.setItem(i, 1, QTableWidgetItem(f"{task['location']} {task['work_type']}"))
            self.task_table.setItem(i, 2, QTableWidgetItem(f"{task['scale']}"))
            
            # 调用风险引擎算法
            risk_lv, must_side, note = self.risk_engine.evaluate_work_risk(task['work_type'], task['scale'])
            risk_item = QTableWidgetItem(risk_lv)
            if must_side:
                risk_item.setBackground(QColor("#eb4d4b"))
                risk_item.setToolTip(f"强制旁站：{note}")
            self.task_table.setItem(i, 3, risk_item)
            
            # 调度按钮
            btn_assign = QPushButton("匹配监理员")
            btn_assign.clicked.connect(lambda ch, t=task: self._assign_task_logic(t))
            self.task_table.setCellWidget(i, 4, btn_assign)

    def _refresh_person_list(self):
        """刷新人员状态与负载显示"""
        self.person_list.clear()
        for p in self.supervisors:
            item = QListWidgetItem()
            desc = f"{p['name']} | {p['major']} | 负载: {p['current_tasks']}个项目 | {p['status']}"
            item.setText(desc)
            if p['status'] == "现场":
                item.setForeground(QBrush(QColor("#f9ca24")))
            elif p['status'] == "休假":
                item.setForeground(QBrush(QColor("#95afc0")))
            self.person_list.addItem(item)

    def _assign_task_logic(self, task):
        """
        核心交互：触发指派算法
        """
        self._append_log(f"正在为任务 {task['id']} 寻找最优监理配对...")
        
        # 运行调度算法
        candidate, score = self.scheduler.get_best_assignment(self.supervisors, task)
        
        if candidate:
            reply = QMessageBox.question(
                self, "调度建议", 
                f"算法推荐指派：{candidate['name']}\n"
                f"匹配指数：{score}\n"
                f"推荐理由：{candidate['major']}专业对口，当前负载较低。\n\n是否确认派工？"
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                # 更新状态流转与数据一致性
                candidate['current_tasks'] += 1
                candidate['status'] = "现场"
                self._append_log(f"成功指派 {candidate['name']} 前往 {task['location']} 执行监理任务。")
                self._refresh_person_list()
        else:
            QMessageBox.warning(self, "调度失败", "当前无满足条件的监理人员可用。")

    def _issue_supervision_order(self):
        """签发指令逻辑：包含规则校验"""
        content = self.edit_order_content.toPlainText().strip()
        if not content:
            QMessageBox.warning(self, "校验失败", "监理指令内容不能为空。")
            return
            
        order_type = self.combo_order_type.currentText()
        order_id = f"SUP-ORD-{random.randint(1000, 9999)}"
        
        # 模拟一致性处理：写入系统记录
        self._append_log(f"正式签发 [{order_type}] 编号: {order_id}。内容: {content[:20]}...")
        QMessageBox.information(self, "签发成功", f"指令 {order_id} 已同步至施工单位APP端并抄送业主。")
        self.edit_order_content.clear()

    def _run_global_optimization(self):
        """全局资源调度优化"""
        self._append_log("启动全局负载均衡算法...")
        # 模拟计算过程
        QTimer.singleShot(1500, lambda: self._append_log("全局优化完成：已重新分配3项高负载巡视任务。"))

    def _create_status_gauge(self, title, value, mode):
        frame = QFrame()
        layout = QVBoxLayout(frame)
        t_label = QLabel(title)
        t_label.setStyleSheet("color: #95afc0; font-size: 11px;")
        v_label = QLabel(value)
        
        color = "#ffffff"
        if mode == "NORMAL": color = "#2ecc71"
        elif mode == "ACTIVE": color = "#e67e22"
        elif mode == "INFO": color = "#3498db"
            
        v_label.setStyleSheet(f"color: {color}; font-size: 24px; font-weight: bold;")
        layout.addWidget(t_label, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(v_label, alignment=Qt.AlignmentFlag.AlignCenter)
        return frame

    def _append_log(self, text):
        stamp = datetime.now().strftime("[%H:%M:%S]")
        self.supervision_log.append(f"{stamp} {text}")

    def _apply_styles(self):
        self.setStyleSheet("""
            QGroupBox { font-weight: bold; border: 1px solid #dcdde1; margin-top: 10px; padding-top: 10px; }
            QPushButton#ActionBtn { background-color: #3498db; color: white; border-radius: 4px; padding: 10px; font-weight: bold; }
            QTableWidget { gridline-color: #f1f2f6; }
            QHeaderView::section { background-color: #f8f9fa; border: none; font-weight: bold; color: #2c3e50; }
        """)

# 为了支持 QFormLayout 的导入
from PyQt6.QtWidgets import QFormLayout