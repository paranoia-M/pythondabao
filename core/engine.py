import uuid
from datetime import datetime

class BusinessFlowEngine:
    """建设工程咨询服务管理系统"""
    
    def __init__(self):
        # 定义状态流转规则：当前状态 -> (动作, 下一状态)
        self.state_map = {
            "待提交": {"提交审批": "审批中"},
            "审批中": {"核准": "已执行", "驳回": "已退回"},
            "已退回": {"重新提交": "审批中"},
            "已执行": {"归档": "已结项"}
        }

    def validate_transition(self, current_state, action):
        """校验状态流转合法性"""
        transitions = self.state_map.get(current_state, {})
        if action in transitions:
            return True, transitions[action]
        return False, current_state

class ResourceScheduler:
    """资源平衡调度算法：用于专家与项目的最优匹配"""
    
    @staticmethod
    def calculate_match_score(expert_profile, project_requirements):
        """
        基于加权向量的匹配算法
        expert_profile: 专家资质、过往经验、当前负荷
        project_requirements: 技术难度、预计工期
        """
        # 模拟复杂的权重计算逻辑
        base_score = 100
        load_penalty = expert_profile.get('current_load', 0) * 15
        exp_bonus = 20 if expert_profile.get('cert') in project_requirements else 0
        return base_score - load_penalty + exp_bonus