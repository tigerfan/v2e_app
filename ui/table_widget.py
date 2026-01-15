# -*- coding: utf-8 -*-
"""
表格组件
"""
from PySide6.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
import pandas as pd
from typing import List, Dict

class MeasurementTable(QTableWidget):
    """测量记录表格"""
    
    cell_changed_signal = Signal(int, int, str)  # row, col, value
    
    def __init__(self, columns: List[str], parent=None):
        super().__init__(parent)
        self.columns = columns
        self._setup_ui()
        self._current_row = 0
    
    def _setup_ui(self):
        """设置界面"""
        # 设置列数
        self.setColumnCount(len(self.columns))
        self.setHorizontalHeaderLabels(self.columns)
        
        # 设置初始行数
        self.setRowCount(20)
        
        # 设置表格样式
        self.setAlternatingRowColors(True)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setSelectionBehavior(QAbstractItemView.SelectItems)
        
        # 设置列宽自适应
        header = self.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)
        
        # 允许编辑
        self.setEditTriggers(QAbstractItemView.DoubleClicked | QAbstractItemView.EditKeyPressed)
        
        # 连接信号
        self.cellChanged.connect(self._on_cell_changed)
    
    def _on_cell_changed(self, row, col):
        """单元格内容改变"""
        item = self.item(row, col)
        if item:
            self.cell_changed_signal.emit(row, col, item.text())
    
    def set_cell_value(self, row: int, col: int, value: str, auto_next: bool = False):
        """设置单元格值"""
        # 如果行不存在，添加新行
        if row >= self.rowCount():
            self.setRowCount(row + 10)
        
        item = QTableWidgetItem(str(value))
        self.setItem(row, col, item)
        
        # 自动跳转到下一个单元格
        if auto_next:
            next_col = col + 1
            if next_col >= self.columnCount():
                next_col = 0
                row += 1
            self.setCurrentCell(row, next_col)
        
        self._current_row = row
    
    def get_cell_value(self, row: int, col: int) -> str:
        """获取单元格值"""
        item = self.item(row, col)
        return item.text() if item else ""
    
    def get_current_position(self):
        """获取当前位置"""
        return self.currentRow(), self.currentColumn()
    
    def set_cell_error(self, row: int, col: int, is_error: bool = True):
        """标记单元格错误"""
        item = self.item(row, col)
        if item:
            if is_error:
                item.setBackground(QColor(255, 200, 200))
            else:
                item.setBackground(QColor(255, 255, 255))
    
    def fill_row_data(self, row: int, data: Dict[str, str]):
        """填充整行数据"""
        for col_name, value in data.items():
            if col_name in self.columns:
                col = self.columns.index(col_name)
                self.set_cell_value(row, col, value)
    
    def get_row_data(self, row: int) -> Dict[str, str]:
        """获取整行数据"""
        data = {}
        for col in range(self.columnCount()):
            col_name = self.columns[col]
            data[col_name] = self.get_cell_value(row, col)
        return data
    
    def get_all_data(self) -> List[Dict[str, str]]:
        """获取所有数据"""
        data = []
        for row in range(self.rowCount()):
            row_data = self.get_row_data(row)
            # 过滤空行
            if any(row_data.values()):
                data.append(row_data)
        return data
    
    def clear_all(self):
        """清空所有数据"""
        self.clearContents()
        self._current_row = 0
    
    def sort_by_column(self, col: int):
        """按列排序（自然排序）"""
        # 获取所有数据
        all_data = []
        for row in range(self.rowCount()):
            row_data = []
            for c in range(self.columnCount()):
                item = self.item(row, c)
                row_data.append(item.text() if item else "")
            if any(row_data):
                all_data.append(row_data)
        
        # 自然排序
        def natural_sort_key(s):
            import re
            return [int(text) if text.isdigit() else text.lower()
                    for text in re.split('([0-9]+)', str(s))]
        
        all_data.sort(key=lambda x: natural_sort_key(x[col]))
        
        # 重新填充
        self.clearContents()
        for row, row_data in enumerate(all_data):
            for c, value in enumerate(row_data):
                if value:
                    self.set_cell_value(row, c, value)
    
    def export_to_dataframe(self) -> pd.DataFrame:
        """导出为 DataFrame"""
        data = self.get_all_data()
        return pd.DataFrame(data)
    
    def import_from_dataframe(self, df: pd.DataFrame):
        """从 DataFrame 导入"""
        self.clear_all()
        self.setRowCount(len(df) + 10)
        
        for row, row_data in df.iterrows():
            for col_name in self.columns:
                if col_name in df.columns:
                    value = row_data[col_name]
                    if pd.notna(value):
                        col = self.columns.index(col_name)
                        self.set_cell_value(row, col, str(value))
