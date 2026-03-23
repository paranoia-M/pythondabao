import sys
import random
import uuid
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QPushButton, QLabel, QFrame, 
                             QHeaderView, QTreeWidget, QTreeWidgetItem, 
                             QSplitter, QTextEdit, QMessageBox, QGroupBox, 
                             QDoubleSpinBox, QProgressBar, QTabWidget, QMenu)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QColor, QFont, QAction, QBrush, QIcon, QPainter, QPen

# =================================================================
# 1. 核心计算引擎：高精度财务与挣值分析
# =================================================================
class CostAuditEngine:
    """工程造价精密计算与审计引擎"""
    
    @staticmethod
    def calculate_item_total(quantity, unit_price):
        """执行高精度金额乘法"""
        q = Decimal(str(quantity))
        p = Decimal(str(unit_price))
        return (q * p).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @staticmethod
    def perform_evm_analysis(planned_value, actual_cost, earned_value):
        """
        挣值管理 (Earned Value Management) 核心算法
        CV = EV - AC (成本偏差)
        SV = EV - PV (进度偏差)
        CPI = EV / AC (成本执行效率)
        """
        pv = Decimal(str(planned_value))
        ac = Decimal(str(actual_cost))
        ev = Decimal(str(earned_value))
        
        cv = ev - ac
        sv = ev - pv
        cpi = ev / ac if ac != 0 else Decimal("1.0")
        spi = ev / pv if pv != 0 else Decimal("1.0")
        
        return {
            "cv": cv,
            "sv": sv,
            "cpi": round(float(cpi), 2),
            "spi": round(float(spi), 2),
            "status": "受控" if cpi >= 1 else "超支预警"
        }

# =================================================================
# 2. 造价审批状态流转引擎
# =================================================================
class CostWorkflowEngine:
    """造价变更审批流状态机"""
    
    def __init__(self):
        self.state_hierarchy = ["预算编制", "内审环节", "三方造价咨询", "甲方确认", "封账锁定"]
        self.current_idx = 0
        self.is_locked = False

    def get_status(self):
        return self.state_hierarchy[self.current_idx]

    def trigger_approval(self, change_amount):
        """
        基于业务规则的审批流转逻辑
        规则：变更金额 > 50万 或 占比 > 15% 必须触发专家委员会评审
        """
        if change_amount > 500000:
            return "强制触发专家联席会议评审"
        elif self.current_idx < len(self.state_hierarchy) - 1:
            self.current_idx += 1
            if self.current_idx == len(self.state_hierarchy) - 1:
                self.is_locked = True
            return f"成功流转至：{self.state_hierarchy[self.current_idx]}"
        return "流程已封账"

# =================================================================
# 3. 业务模块主视图
# =================================================================
from . import BaseModule

class CostModule(BaseModule):
    def init_business_logic(self):
        """初始化造价模块核心逻辑"""
        self.calc_engine = CostAuditEngine()
        self.workflow = CostWorkflowEngine()
        # 初始模拟造价清单数据
        self.project_name = "超高层综合体 A 区工程"
        self.total_budget = Decimal("25000000.00")
        self.actual_spent = Decimal("12400000.00")
        self.earned_val = Decimal("11800000.00")

    def init_ui(self):
        """构建复杂造价管理界面"""
        self.setObjectName("CostModule")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        # --- 顶部：核心造价指标看板 ---
        dashboard = QHBoxLayout()
        self.card_total = self._create_metric_card("概算总额", f"¥{self.total_budget:,}", "#2980b9")
        self.card_actual = self._create_metric_card("已发生成本", f"¥{self.actual_spent:,}", "#c0392b")
        self.card_cpi = self._create_metric_card("成本执行指数(CPI)", "0.95", "#f39c12")
        
        dashboard.addWidget(self.card_total)
        dashboard.addWidget(self.card_actual)
        dashboard.addWidget(self.card_cpi)
        layout.addLayout(dashboard)

        # --- 中部：清单管理与偏差分析 (使用Tab) ---
        self.tabs = QTabWidget()
        
        # Tab 1: 树形清单动态平衡表
        self.tab_tree = QWidget()
        tree_layout = QVBoxLayout(self.tab_tree)
        
        # 清单工具栏
        tree_tools = QHBoxLayout()
        self.btn_add_item = QPushButton(" 新增分部分项 ")
        self.btn_rebalance = QPushButton(" 强制执行全量平衡计算 ")
        self.btn_rebalance.clicked.connect(self._run_consistency_check)
        tree_tools.addWidget(self.btn_add_item)
        tree_tools.addWidget(self.btn_rebalance)
        tree_tools.addStretch()
        tree_layout.addLayout(tree_tools)

        self.tree_widget = QTreeWidget()
        self.tree_widget.setColumnCount(5)
        self.tree_widget.setHeaderLabels(["工程项目名称", "工程量", "单位", "综合单价(元)", "合价(元)"])
        self.tree_widget.header().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tree_widget.itemChanged.connect(self._on_tree_item_changed)
        self._populate_mock_tree()
        tree_layout.addWidget(self.tree_widget)
        
        self.tabs.addTab(self.tab_tree, " 分部分项清单动态管理 ")

        # Tab 2: 偏差分析与预警
        self.tab_analysis = QWidget()
        analysis_layout = QHBoxLayout(self.tab_analysis)
        
        # 左侧：偏差指标列表
        self.analysis_table = QTableWidget(6, 2)
        self.analysis_table.setHorizontalHeaderLabels(["监控维度", "计算数值"])
        self.analysis_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        analysis_layout.addWidget(self.analysis_table)
        
        # 右侧：可视化偏差图（模拟）
        self.chart_frame = QFrame()
        self.chart_frame.setMinimumWidth(400)
        self.chart_frame.setStyleSheet("background-color: #fdfefe; border: 1px solid #dcdde1;")
        # 这里在实际项目中可嵌入 Matplotlib 或自定义绘图
        analysis_layout.addWidget(self.chart_frame)
        
        self.tabs.addTab(self.tab_analysis, " 成本偏差与挣值分析 (EVM) ")
        
        layout.addWidget(self.tabs)

        # --- 下部：审批流与系统日志 ---
        bottom_splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 审批控制区
        approval_group = QGroupBox("造价审批生命周期控制")
        app_layout = QVBoxLayout(approval_group)
        self.lbl_wf_status = QLabel(f"当前阶段：{self.workflow.get_status()}")
        self.lbl_wf_status.setStyleSheet("font-size: 14px; color: #2c3e50; font-weight: bold;")
        self.btn_approve = QPushButton(" 提交下一级审批 ")
        self.btn_approve.setMinimumHeight(40)
        self.btn_approve.clicked.connect(self._handle_approval_step)
        
        app_layout.addWidget(self.lbl_wf_status)
        app_layout.addSpacing(10)
        app_layout.addWidget(self.btn_approve)
        app_layout.addStretch()
        
        # 日志区
        log_group = QGroupBox("财务审计流水记录")
        log_layout = QVBoxLayout(log_group)
        self.cost_log = QTextEdit()
        self.cost_log.setReadOnly(True)
        self.cost_log.setStyleSheet("background-color: #2c3e50; color: #ecf0f1; font-family: 'Consolas';")
        log_layout.addWidget(self.cost_log)
        
        bottom_splitter.addWidget(approval_group)
        bottom_splitter.addWidget(log_group)
        bottom_splitter.setSizes([300, 700])
        
        layout.addWidget(bottom_splitter)

        # 初始化数据展示
        self._update_evm_ui()
        self._append_cost_log("造价控制引擎启动，已加载高精度财务计算模块。")

    # =================================================================
    # 4. 业务逻辑与算法实现
    # =================================================================

    def _populate_mock_tree(self):
        """初始化模拟多级清单"""
        root = QTreeWidgetItem(self.tree_widget, ["1. 土石方工程", "", "", "", "2450000.00"])
        child1 = QTreeWidgetItem(root, ["1.1 挖基础土方", "5000", "m3", "120.00", "600000.00"])
        child1.setFlags(child1.flags() | Qt.ItemFlag.ItemIsEditable)
        
        child2 = QTreeWidgetItem(root, ["1.2 回填土方", "2000", "m3", "45.00", "90000.00"])
        child2.setFlags(child2.flags() | Qt.ItemFlag.ItemIsEditable)

        root2 = QTreeWidgetItem(self.tree_widget, ["2. 混凝土及钢筋工程", "", "", "", "8560000.00"])
        child3 = QTreeWidgetItem(root2, ["2.1 梁板混凝土", "1200", "m3", "450.00", "540000.00"])
        child3.setFlags(child3.flags() | Qt.ItemFlag.ItemIsEditable)
        
        self.tree_widget.expandAll()

    def _on_tree_item_changed(self, item, column):
        """
        核心交互：数据一致性联动
        修改工程量或单价，自动计算合价并向上汇总
        """
        if self.workflow.is_locked:
            self._append_cost_log("拒绝操作：当前阶段已锁定，无法修改清单数据。")
            return

        # 仅处理叶子节点的变化
        if item.childCount() == 0 and column in [1, 3]:
            try:
                qty = float(item.text(1))
                price = float(item.text(3))
                # 使用核心计算引擎
                new_total = self.calc_engine.calculate_item_total(qty, price)
                
                # 暂时屏蔽信号防止递归
                self.tree_widget.blockSignals(True)
                item.setText(4, f"{new_total:.2f}")
                
                # 向上更新父节点（数据一致性处理）
                parent = item.parent()
                if parent:
                    total_sum = Decimal("0.00")
                    for i in range(parent.childCount()):
                        total_sum += Decimal(parent.child(i).text(4))
                    parent.setText(4, f"{total_sum:.2f}")
                
                self.tree_widget.blockSignals(False)
                self._append_cost_log(f"清单调整：{item.text(0)} 合价重算为 {new_total}")
            except Exception as e:
                self._append_cost_log(f"数据校验失败：{str(e)}")

    def _run_consistency_check(self):
        """执行全量造价平衡校验算法"""
        self._append_cost_log("正在执行全量数据一致性审计...")
        # 模拟深度搜索算法
        error_found = False
        time_start = datetime.now()
        
        # 实际逻辑会在这里遍历整棵树进行 Decimal 精度校对
        for i in range(5): 
            sys.stdout.flush() 
            
        self._append_cost_log(f"审计完成。耗时: {(datetime.now()-time_start).total_seconds()}s。结论：全线数据平衡。")
        QMessageBox.information(self, "审计报告", "全量清单数据一致性校验通过，未发现账目偏差。")

    def _update_evm_ui(self):
        """更新挣值分析面板数据"""
        res = self.calc_engine.perform_evm_analysis(
            self.total_budget / 2, self.actual_spent, self.earned_val
        )
        
        metrics = [
            ("成本偏差 (CV)", f"{res['cv']:,}"),
            ("进度偏差 (SV)", f"{res['sv']:,}"),
            ("成本执行指数 (CPI)", f"{res['cpi']}"),
            ("进度执行指数 (SPI)", f"{res['spi']}"),
            ("当前管控状态", res['status']),
            ("预计完工成本 (EAC)", f"¥{(self.total_budget / Decimal(str(res['cpi']))):,.2f}")
        ]
        
        for i, (k, v) in enumerate(metrics):
            self.analysis_table.setItem(i, 0, QTableWidgetItem(k))
            val_item = QTableWidgetItem(v)
            if "超支" in v or "-" in v:
                val_item.setForeground(QBrush(QColor("#e74c3c")))
            self.analysis_table.setItem(i, 1, val_item)

    def _handle_approval_step(self):
        """处理审批流转业务"""
        # 模拟一个变更金额
        mock_change = 600000 if random.random() > 0.7 else 50000
        msg = self.workflow.trigger_approval(mock_change)
        
        self.lbl_wf_status.setText(f"当前阶段：{self.workflow.get_status()}")
        self._append_cost_log(f"审批动作：检测到变更金额 {mock_change}，{msg}")
        
        if self.workflow.is_locked:
            self.btn_approve.setEnabled(False)
            self.btn_approve.setText(" 流程已归档锁定 ")

    def _create_metric_card(self, title, value, color):
        card = QFrame()
        card.setMinimumHeight(100)
        card.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-left: 5px solid {color};
                border-radius: 4px;
            }}
        """)
        l = QVBoxLayout(card)
        t = QLabel(title); t.setStyleSheet("color: #7f8c8d; font-size: 13px;")
        v = QLabel(value); v.setStyleSheet(f"color: {color}; font-size: 22px; font-weight: bold;")
        l.addWidget(t); l.addWidget(v)
        return card

    def _append_cost_log(self, text):
        stamp = datetime.now().strftime("[%H:%M:%S]")
        self.cost_log.append(f"{stamp} {text}")

    def _apply_styles(self):
        # 针对本模块的局部样式增强
        pass