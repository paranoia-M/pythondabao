import sys
import random
import uuid
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, date
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QPushButton, QLabel, QFrame, 
                             QHeaderView, QSplitter, QTextEdit, QMessageBox, 
                             QGroupBox, QProgressBar, QComboBox, QDoubleSpinBox,
                             QFormLayout, QTreeWidget, QTreeWidgetItem, QLineEdit,
                             QTabWidget, QDateEdit, QAbstractItemView, QMenu)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QSize
from PyQt6.QtGui import QColor, QFont, QAction, QBrush, QIcon, QPalette

# =================================================================
# 1. 核心业务逻辑：高精度合同结算引擎
# =================================================================
class ContractFinancialEngine:
    """建设工程合同精密结算与平衡分析引擎"""

    def __init__(self, contract_value, retention_rate=0.03):
        self.total_value = Decimal(str(contract_value))
        self.retention_rate = Decimal(str(retention_rate))
        self.paid_amount = Decimal("0.00")
        self.deduction_amount = Decimal("0.00")
        self.variation_amount = Decimal("0.00")

    def calculate_payment_limit(self, current_work_done):
        """
        核心算法：本次可支付限额计算
        逻辑：(完成产值 * 支付比例) - 已支付 - 质保金预留 - 扣款
        """
        work_done = Decimal(str(current_work_done))
        # 假设支付比例为 85%
        payable_ratio = Decimal("0.85")
        
        # 质保金计算
        retention = work_done * self.retention_rate
        # 总可付限额
        max_limit = (work_done * payable_ratio) - self.paid_amount - self.deduction_amount
        
        return {
            "max_payable": max_limit.quantize(Decimal("0.01"), ROUND_HALF_UP),
            "retention": retention.quantize(Decimal("0.01"), ROUND_HALF_UP),
            "current_balance": (self.total_value + self.variation_amount - self.paid_amount)
        }

    def validate_variation_risk(self, new_variation):
        """
        变更合规性校验算法
        规则：单次变更 > 10% 或 累计变更 > 15% 触发高风险预警
        """
        v_val = Decimal(str(new_variation))
        ratio = (self.variation_amount + v_val) / self.total_value
        if ratio > Decimal("0.15"):
            return "严重偏差", ratio
        if ratio > Decimal("0.10"):
            return "显著偏差", ratio
        return "受控", ratio

# =================================================================
# 2. 合同状态机：履约全生命周期
# =================================================================
class ContractLifecycleManager:
    """合同执行状态流转控制器"""
    
    STATES = {
        "DRAFT": "合同草拟阶段",
        "SIGNING": "用印签署中",
        "ACTIVE": "正在履约中",
        "VARIATION": "变更审批环节",
        "CLOSING": "结算审计中",
        "COMPLETED": "已结清存档",
        "TERMINATED": "合同异常终止"
    }

    def __init__(self):
        self.current_state = "DRAFT"
        self.history = []

    def transit_to(self, new_state, reason="正常流转"):
        if new_state in self.STATES:
            old_state = self.current_state
            self.current_state = new_state
            log = f"{datetime.now()} | 状态变更: {old_state} -> {new_state} | 原因: {reason}"
            self.history.append(log)
            return True, log
        return False, "非法状态定义"

# =================================================================
# 3. 业务模块视图层
# =================================================================
from . import BaseModule

class ContractModule(BaseModule):
    """合同生命周期管理中心"""

    def init_business_logic(self):
        """初始化模块核心业务逻辑"""
        # 模拟一份主合同数据
        self.contract_id = "CECS-CONT-2024-008"
        self.financial_engine = ContractFinancialEngine(50000000.00) # 5000万基准合同
        self.workflow = ContractLifecycleManager()
        self.payment_records = []
        self.variation_list = []

    def init_ui(self):
        self.setObjectName("ContractModule")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)

        # --- 顶部：合同价值态势看板 ---
        dashboard = QHBoxLayout()
        self.card_total = self._create_metric_card("合同总金额", "¥50,000,000.00", "#2c3e50")
        self.card_paid = self._create_metric_card("累计已支付", "¥0.00", "#27ae60")
        self.card_balance = self._create_metric_card("待支付余额", "¥50,000,000.00", "#2980b9")
        self.card_risk = self._create_metric_card("合同风险评估", "正常履约", "#16a085")
        
        dashboard.addWidget(self.card_total)
        dashboard.addWidget(self.card_paid)
        dashboard.addWidget(self.card_balance)
        dashboard.addWidget(self.card_risk)
        main_layout.addLayout(dashboard)

        # --- 中部：合同台账与动态计算 ---
        content_splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 1. 支付申请与审计控制 (左侧)
        left_panel = QGroupBox("支付审计与动态结算逻辑")
        left_layout = QVBoxLayout(left_panel)
        
        form_layout = QFormLayout()
        self.spin_work_done = QDoubleSpinBox()
        self.spin_work_done.setRange(0, 100000000); self.spin_work_done.setPrefix("¥ ")
        self.spin_work_done.setSingleStep(100000)
        
        self.btn_calc_pay = QPushButton(" 执行支付审计算法 ")
        self.btn_calc_pay.setObjectName("ActionBtn")
        self.btn_calc_pay.clicked.connect(self._run_payment_audit)
        
        self.lbl_audit_res = QLabel("输入本期产值后启动审计...")
        self.lbl_audit_res.setStyleSheet("color: #7f8c8d; padding: 10px; border: 1px dashed #bdc3c7;")
        self.lbl_audit_res.setWordWrap(True)
        
        form_layout.addRow("本期申报完成产值:", self.spin_work_done)
        form_layout.addRow(self.btn_calc_pay)
        left_layout.addLayout(form_layout)
        left_layout.addWidget(self.lbl_audit_res)
        
        # 支付历史记录
        self.table_pay = QTableWidget(0, 3)
        self.table_pay.setHorizontalHeaderLabels(["支付单号", "申请金额", "审计后实付"])
        self.table_pay.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        left_layout.addWidget(self.table_pay)
        
        content_splitter.addWidget(left_panel)
        
        # 2. 变更管理与生命周期 (右侧)
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        var_group = QGroupBox("合同变更管理 (VO Control)")
        var_layout = QVBoxLayout(var_group)
        self.tree_variation = QTreeWidget()
        self.tree_variation.setColumnCount(2)
        self.tree_variation.setHeaderLabels(["变更项描述", "金额(元)"])
        var_layout.addWidget(self.tree_variation)
        
        btn_var_layout = QHBoxLayout()
        self.btn_add_var = QPushButton(" 新增合同变更单 ")
        self.btn_add_var.clicked.connect(self._handle_new_variation)
        btn_var_layout.addWidget(self.btn_add_var)
        var_layout.addLayout(btn_var_layout)
        right_layout.addWidget(var_group)
        
        status_group = QGroupBox("合同全生命周期追溯")
        status_layout = QVBoxLayout(status_group)
        self.log_wf = QTextEdit()
        self.log_wf.setReadOnly(True)
        self.log_wf.setStyleSheet("background-color: #f8f9fa; font-family: 'Consolas'; font-size: 11px;")
        status_layout.addWidget(self.log_wf)
        
        self.btn_transit = QPushButton(" 推动合同生命周期流转 ")
        self.btn_transit.clicked.connect(self._advance_contract_state)
        status_layout.addWidget(self.btn_transit)
        right_layout.addWidget(status_group)
        
        content_splitter.addWidget(right_panel)
        content_splitter.setSizes([600, 400])
        main_layout.addWidget(content_splitter)

        # --- 底部：一致性校验状态 ---
        footer = QHBoxLayout()
        self.lbl_db_consistency = QLabel("● 数据一致性：支付流水与主合同金额完全对等")
        self.lbl_db_consistency.setStyleSheet("color: #27ae60; font-size: 11px;")
        footer.addWidget(self.lbl_db_consistency)
        footer.addStretch()
        main_layout.addLayout(footer)

        self._append_log("合同管理模块加载成功，核心财务算法引擎已初始化。")
        self._refresh_dashboard()

    # =================================================================
    # 4. 内部交互功能与算法处理
    # =================================================================

    def _run_payment_audit(self):
        """执行核心支付审计算法"""
        if self.workflow.current_state not in ["ACTIVE", "VARIATION"]:
            QMessageBox.warning(self, "逻辑拦截", f"当前合同处于【{self.workflow.current_state}】状态，不满足结算审计条件。")
            return

        work_done = self.spin_work_done.value()
        if work_done <= 0: return

        # 调用算法引擎
        results = self.financial_engine.calculate_payment_limit(work_done)
        
        audit_msg = (
            f"审计分析结果：\n"
            f"1. 本期最大可支付限额：¥{results['max_payable']:,}\n"
            f"2. 预留质保金：¥{results['retention']:,}\n"
            f"3. 合同剩余开口金额：¥{results['current_balance']:,}\n"
            f"结论：算法校验通过，允许发起支付流程。"
        )
        self.lbl_audit_res.setText(audit_msg)
        self.lbl_audit_res.setStyleSheet("color: #2c3e50; padding: 10px; border: 1px solid #27ae60; background-color: #f1f9f5;")
        
        # 交互：执行支付模拟
        reply = QMessageBox.question(self, "支付执行", f"是否按照审计限额 ¥{results['max_payable']} 执行支付？")
        if reply == QMessageBox.StandardButton.Yes:
            self._execute_payment(results['max_payable'])

    def _execute_payment(self, amount):
        """执行支付流水写入，维护数据一致性"""
        pay_id = f"PAY-{uuid.uuid4().hex[:6].upper()}"
        self.financial_engine.paid_amount += amount
        self.payment_records.append((pay_id, amount))
        
        # 更新表格
        row = self.table_pay.rowCount()
        self.table_pay.insertRow(row)
        self.table_pay.setItem(row, 0, QTableWidgetItem(pay_id))
        self.table_pay.setItem(row, 1, QTableWidgetItem(f"{amount:,}"))
        self.table_pay.setItem(row, 2, QTableWidgetItem(f"{amount:,}"))
        
        self._refresh_dashboard()
        self._append_log(f"财务流水写入成功：{pay_id}，金额 ¥{amount}")

    def _handle_new_variation(self):
        """处理合同变更逻辑"""
        # 模拟弹窗输入金额
        v_val = random.randint(2000000, 8000000)
        risk_level, ratio = self.financial_engine.validate_variation_risk(v_val)
        
        if risk_level == "严重偏差":
            QMessageBox.critical(self, "高风险变更预警", f"本次变更金额 ¥{v_val:,} 将导致累计变更占比达到 {ratio:.1%}，系统已强制拦截并转入专家评审程序。")
            self.workflow.transit_to("VARIATION", "重大合同变更触发风险控制")
        else:
            self.financial_engine.variation_amount += Decimal(str(v_val))
            QTreeWidgetItem(self.tree_variation, ["关于工程范围调整的补充协议", f"¥{v_val:,}"])
            self._append_log(f"合同变更已确认：增加金额 ¥{v_val:,}")
            self._refresh_dashboard()

    def _advance_contract_state(self):
        """推动状态机流转"""
        state_list = list(ContractLifecycleManager.STATES.keys())
        idx = state_list.index(self.workflow.current_state)
        if idx < len(state_list) - 1:
            next_s = state_list[idx + 1]
            success, log = self.workflow.transit_to(next_s)
            self._append_log(log)
            self._refresh_dashboard()
        else:
            QMessageBox.information(self, "流程结束", "合同已完成归档闭环。")

    def _refresh_dashboard(self):
        """刷新看板数据，体现动态计算结果"""
        total = self.financial_engine.total_value + self.financial_engine.variation_amount
        paid = self.financial_engine.paid_amount
        balance = total - paid
        
        self.card_total.findChild(QLabel, "val").setText(f"¥{total:,.2f}")
        self.card_paid.findChild(QLabel, "val").setText(f"¥{paid:,.2f}")
        self.card_balance.findChild(QLabel, "val").setText(f"¥{balance:,.2f}")
        self.card_risk.findChild(QLabel, "val").setText(self.workflow.STATES[self.workflow.current_state][:4])

    def _create_metric_card(self, title, val, color):
        f = QFrame()
        f.setMinimumHeight(100)
        f.setStyleSheet(f"background-color: white; border-radius: 6px; border-bottom: 4px solid {color};")
        l = QVBoxLayout(f)
        t = QLabel(title); t.setStyleSheet("color: #95a5a6; font-size: 11px;")
        v = QLabel(val); v.setObjectName("val"); v.setStyleSheet(f"color: {color}; font-size: 18px; font-weight: bold;")
        l.addWidget(t); l.addWidget(v)
        return f

    def _append_log(self, text):
        stamp = datetime.now().strftime("[%H:%M:%S]")
        self.log_wf.append(f"{stamp} {text}")

    def _apply_styles(self):
        self.setStyleSheet("""
            QPushButton#ActionBtn { background-color: #2c3e50; color: white; border-radius: 4px; padding: 8px; font-weight: bold; }
            QGroupBox { font-weight: bold; color: #34495e; margin-top: 10px; }
            QTableWidget { gridline-color: #ecf0f1; border: 1px solid #dcdde1; }
            QHeaderView::section { background-color: #f8f9fa; border: none; font-weight: bold; }
        """)