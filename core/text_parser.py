# -*- coding: utf-8 -*-
"""
文本解析模块 - 从语音识别文本中提取结构化信息
"""
import re
from typing import Optional, Dict

class TextParser:
    """语音文本解析器"""
    
    # 关键词模式
    PATTERNS = {
        "测点编号": r"(?:测点|编号|测点编号)[\s:：]*([A-Za-z0-9]+)",
        "传感器编号": r"(?:传感器编号|传感器|编号)[\s:：]*([A-Za-z0-9]+)",
        "传感器方向": r"(?:方向|朝向)[\s:：]*([XYZxyz轴])",
        "转接电缆号": r"(?:电缆|电缆号|转接电缆)[\s:：]*([A-Za-z0-9]+)",
        "采集通道": r"(?:通道|采集通道|通道号)[\s:：]*([A-Za-z0-9]+)",
        "灵敏度": r"(?:灵敏度)[\s:：]*([0-9.]+)",
        "传感器型号": r"(?:型号|传感器型号)[\s:：]*([A-Za-z0-9\-]+)",
    }
    
    @classmethod
    def parse(cls, text: str) -> Dict[str, Optional[str]]:
        """
        解析语音文本，提取字段信息
        
        Args:
            text: 语音识别的文本
            
        Returns:
            包含提取字段的字典
        """
        result = {
            "测点编号": None,
            "转接电缆号": None,
            "采集通道": None,
            "传感器型号": None,
            "传感器编号": None,
            "传感器方向": None,
            "灵敏度": None,
            "原始文本": text
        }
        
        # 匹配各个字段
        for field, pattern in cls.PATTERNS.items():
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                value = match.group(1).strip()
                # 方向标准化
                if field == "传感器方向":
                    value = value.upper().replace("轴", "")
                result[field] = value
        
        return result
    
    @classmethod
    def extract_command(cls, text: str) -> Optional[str]:
        """
        提取语音命令
        
        Args:
            text: 语音识别的文本
            
        Returns:
            命令类型: "下一行", "保存", "清空", "删除" 等
        """
        text = text.strip().lower()
        
        if any(keyword in text for keyword in ["下一行", "下一个", "下一条"]):
            return "下一行"
        elif any(keyword in text for keyword in ["保存", "存储"]):
            return "保存"
        elif any(keyword in text for keyword in ["清空", "清除"]):
            return "清空"
        elif any(keyword in text for keyword in ["删除", "移除"]):
            return "删除"
        elif any(keyword in text for keyword in ["导出", "输出"]):
            return "导出"
        
        return None
    
    @classmethod
    def is_valid_sensor_id(cls, sensor_id: str) -> bool:
        """验证传感器编号格式"""
        if not sensor_id:
            return False
        # 传感器编号通常是字母+数字组合
        return bool(re.match(r'^[A-Za-z][A-Za-z0-9]{0,9}$', sensor_id))
    
    @classmethod
    def is_valid_sensitivity(cls, sensitivity: str) -> bool:
        """验证灵敏度格式"""
        if not sensitivity:
            return False
        try:
            float(sensitivity)
            return True
        except ValueError:
            return False
