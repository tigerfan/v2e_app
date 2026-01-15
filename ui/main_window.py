# -*- coding: utf-8 -*-
"""
主窗口界面
"""
import os
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                               QPushButton, QLabel, QLineEdit, QGroupBox, 
                               QMessageBox, QFileDialog, QStatusBar, QProgressBar)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIcon
import pandas as pd

from .table_widget import MeasurementTable
from core import DatabaseManager, TextParser, CryptoUtils, ASRManager
import config

class MainWindow(QMainWindow):
    """主窗口"""
    
    def __init__(self):
        super().__init__()
        self.db_manager = DatabaseManager(config.DATABASE_PATH)
        self.text_parser = TextParser()
        self.crypto_utils = CryptoUtils(config.ENCRYPTION_KEY_FILE)
        self.asr_manager = None
        
        self._init_ui()
        self._init_asr()
    
    def _init_ui(self):
        """初始化界面"""
        self.setWindowTitle("离线语音录入表格生成器 v1.0")
        self.setGeometry(100, 100, 1200, 800)
        
        # 中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        
        # 顶部信息区
        info_group = self._create_info_group()
        main_layout.addWidget(info_group)
        
        # 控制按钮区
        control_layout = self._create_control_buttons()
        main_layout.addLayout(control_layout)
        
        # 表格区
        self.table = MeasurementTable(config.TABLE_COLUMNS)
        self.table.cell_changed_signal.connect(self._on_cell_changed)
        main_layout.addWidget(self.table)
        
        # 状态栏
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_label = QLabel("就绪")
        self.status_bar.addWidget(self.status_label)
        
        # 进度条（用于语音识别时显示）
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.status_bar.addPermanentWidget(self.progress_bar)
    
    def _create_info_group(self) -> QGroupBox:
        """创建信息区"""
        group = QGroupBox("基本信息")
        layout = QHBoxLayout()
        
        # 试验名称
        layout.addWidget(QLabel("试验名称:"))
        self.test_name_edit = QLineEdit()
        self.test_name_edit.setPlaceholderText("请输入试验名称")
        layout.addWidget(self.test_name_edit)
        
        # 试验设备
        layout.addWidget(QLabel("试验设备:"))
        self.test_equipment_edit = QLineEdit()
        self.test_equipment_edit.setPlaceholderText("请输入试验设备")
        layout.addWidget(self.test_equipment_edit)
        
        # 设备编号
        layout.addWidget(QLabel("设备编号:"))
        self.equipment_no_edit = QLineEdit()
        self.equipment_no_edit.setPlaceholderText("请输入设备编号")
        layout.addWidget(self.equipment_no_edit)
        
        # 记录时间
        layout.addWidget(QLabel("记录时间:"))
        self.record_time_edit = QLineEdit()
        from datetime import datetime
        self.record_time_edit.setText(datetime.now().strftime("%Y-%m-%d %H:%M"))
        layout.addWidget(self.record_time_edit)
        
        group.setLayout(layout)
        return group
    
    def _create_control_buttons(self) -> QHBoxLayout:
        """创建控制按钮"""
        layout = QHBoxLayout()
        
        # 语音识别按钮
        self.voice_btn = QPushButton("🎤 语音录入")
        self.voice_btn.setMinimumHeight(40)
        self.voice_btn.clicked.connect(self._on_voice_record)
        layout.addWidget(self.voice_btn)
        
        # 下一行
        next_btn = QPushButton("➡ 下一行")
        next_btn.clicked.connect(self._on_next_row)
        layout.addWidget(next_btn)
        
        # 排序
        sort_btn = QPushButton("⬆⬇ 排序")
        sort_btn.clicked.connect(self._on_sort)
        layout.addWidget(sort_btn)
        
        # 导入
        import_btn = QPushButton("📂 导入")
        import_btn.clicked.connect(self._on_import)
        layout.addWidget(import_btn)
        
        # 导出
        export_btn = QPushButton("💾 导出")
        export_btn.clicked.connect(self._on_export)
        layout.addWidget(export_btn)
        
        # 清空
        clear_btn = QPushButton("🗑 清空")
        clear_btn.clicked.connect(self._on_clear)
        layout.addWidget(clear_btn)
        
        layout.addStretch()
        
        return layout
    
    def _init_asr(self):
        """初始化语音识别"""
        self.asr_manager = ASRManager(config.WHISPER_MODEL_SIZE)
        
        # faster-whisper 会自动下载模型，无需手动检查
    
    def _on_voice_record(self):
        """语音录入"""
        self.voice_btn.setEnabled(False)
        self.status_label.setText("正在录音，请说话...")
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # 不确定进度
        
        # 使用 QTimer 避免阻塞 UI
        QTimer.singleShot(100, self._do_voice_recognition)
    
    def _do_voice_recognition(self):
        """执行语音识别"""
        try:
            text = self.asr_manager.recognize_from_mic(duration=3)
            
            if text and not text.startswith("错误"):
                self.status_label.setText(f"识别结果: {text}")
                self._process_voice_text(text)
            else:
                self.status_label.setText(f"识别失败: {text}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"语音识别错误: {str(e)}")
            self.status_label.setText("识别失败")
        finally:
            self.voice_btn.setEnabled(True)
            self.progress_bar.setVisible(False)
    
    def _process_voice_text(self, text: str):
        """处理语音文本"""
        # 检查是否为命令
        command = self.text_parser.extract_command(text)
        if command:
            if command == "下一行":
                self._on_next_row()
            elif command == "保存":
                self._on_export()
            elif command == "清空":
                self._on_clear()
            return
        
        # 解析文本
        parsed = self.text_parser.parse(text)
        
        # 获取当前位置
        row, col = self.table.get_current_position()
        
        # 填充数据
        for field, value in parsed.items():
            if value and field in config.TABLE_COLUMNS:
                col_index = config.TABLE_COLUMNS.index(field)
                self.table.set_cell_value(row, col_index, value, auto_next=True)
                
                # 如果是传感器编号，自动匹配其他信息
                if field == "传感器编号":
                    self._auto_fill_sensor_info(row, value)
    
    def _auto_fill_sensor_info(self, row: int, sensor_id: str):
        """自动填充传感器信息"""
        sensor = self.db_manager.find_sensor_by_id(sensor_id)
        if sensor:
            # 填充型号
            if sensor.get("model"):
                col = config.TABLE_COLUMNS.index("传感器型号")
                self.table.set_cell_value(row, col, sensor["model"])
            
            # 填充灵敏度
            if sensor.get("sensitivity"):
                col = config.TABLE_COLUMNS.index("灵敏度")
                self.table.set_cell_value(row, col, str(sensor["sensitivity"]))
            
            # 填充方向
            if sensor.get("direction"):
                col = config.TABLE_COLUMNS.index("传感器方向")
                self.table.set_cell_value(row, col, sensor["direction"])
            
            self.status_label.setText(f"已自动填充传感器 {sensor_id} 的信息")
    
    def _on_cell_changed(self, row: int, col: int, value: str):
        """单元格内容改变"""
        col_name = config.TABLE_COLUMNS[col]
        
        # 如果是传感器编号列，尝试自动匹配
        if col_name == "传感器编号" and value:
            self._auto_fill_sensor_info(row, value)
        
        # 数据验证
        if col_name == "灵敏度" and value:
            if not self.text_parser.is_valid_sensitivity(value):
                self.table.set_cell_error(row, col, True)
                self.status_label.setText(f"警告: 灵敏度格式不正确")
            else:
                self.table.set_cell_error(row, col, False)
    
    def _on_next_row(self):
        """下一行"""
        row, _ = self.table.get_current_position()
        self.table.setCurrentCell(row + 1, 0)
    
    def _on_sort(self):
        """排序"""
        # 默认按测点编号排序
        self.table.sort_by_column(0)
        self.status_label.setText("已按测点编号排序")
    
    def _on_import(self):
        """导入"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, 
            "导入 Excel 文件", 
            "", 
            "Excel 文件 (*.xlsx *.xls)"
        )
        
        if file_path:
            try:
                df = pd.read_excel(file_path)
                self.table.import_from_dataframe(df)
                self.status_label.setText(f"已导入: {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "导入失败", f"导入错误: {str(e)}")
    
    def _on_export(self):
        """导出"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, 
            "导出 Excel 文件", 
            "", 
            "Excel 文件 (*.xlsx);;旧版 Excel (*.xls)"
        )
        
        if file_path:
            try:
                df = self.table.export_to_dataframe()
                
                # 添加表头信息
                header_data = {
                    "试验名称": self.test_name_edit.text(),
                    "试验设备": self.test_equipment_edit.text(),
                    "设备编号": self.equipment_no_edit.text(),
                    "记录时间": self.record_time_edit.text()
                }
                
                # 导出
                with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                    # 写入表头信息
                    header_df = pd.DataFrame([header_data])
                    header_df.to_excel(writer, sheet_name='测量记录表', index=False, startrow=0)
                    
                    # 写入数据
                    df.to_excel(writer, sheet_name='测量记录表', index=False, startrow=3)
                
                self.status_label.setText(f"已导出: {file_path}")
                QMessageBox.information(self, "导出成功", f"文件已保存到:\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "导出失败", f"导出错误: {str(e)}")
    
    def _on_clear(self):
        """清空"""
        reply = QMessageBox.question(
            self, 
            "确认清空", 
            "确定要清空所有数据吗？", 
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.table.clear_all()
            self.status_label.setText("已清空所有数据")
    
    def closeEvent(self, event):
        """关闭事件"""
        self.db_manager.close()
        event.accept()
